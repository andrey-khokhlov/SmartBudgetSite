"""One-time SmartBudget production catalog transfer. Run from the app image."""

import argparse
import hashlib
import json
import sys
from contextlib import closing
from datetime import datetime
from decimal import Decimal

from botocore.exceptions import BotoCoreError, ClientError
from sqlalchemy import func, insert, select, text, update, delete
from sqlalchemy.exc import SQLAlchemyError

from app.core.config import settings
from app.core.db import engine
from app.models.payment_provider_offer import PaymentProviderOffer
from app.models.product import Product
from app.models.product_price import ProductPrice
from app.models.product_release import ProductRelease
from app.models.service_addon import ServiceAddon
from app.models.service_payment_provider_offer import ServicePaymentProviderOffer
from app.services.storage.r2_storage_service import (
    R2StorageOperationError,
    R2StorageService,
)

products = Product.__table__
prices = ProductPrice.__table__
releases = ProductRelease.__table__
product_mappings = PaymentProviderOffer.__table__
services = ServiceAddon.__table__
service_mappings = ServicePaymentProviderOffer.__table__
WRITABLE = {
    table.name: table
    for table in (prices, releases, product_mappings, services, service_mappings)
}

REVISION = "9f3b1a7c2d84"
PRODUCTS = {1: "smartbudget-int-standard", 2: "smartbudget-ru-standard"}
PRICES = {1: ("EUR", Decimal("35.00")), 2: ("RUB", Decimal("2990.00"))}
PREFIX = "product-releases-review-20261026"
RELEASES = (
    (
        1,
        "EN",
        "f4dc8c34595740e2baf77c68fc753275",
        7519274,
        "04a73ae37b3a002be7982b292f4cd58e3f9707ae9f62366f6a7095573ac41a45",
        "2026-11-06T11:16:06.024446+00:00",
        "2026-11-06T11:13:20.063373+00:00",
    ),
    (
        2,
        "RU",
        "c1da441dbd74486288104b5b6f85bc98",
        7787741,
        "f51c7caccb66361bedf30e2954ce6695afd70d3e0a3b40407e11ee250e456bbf",
        "2026-11-06T11:10:01.425514+00:00",
        "2026-11-06T11:05:36.590372+00:00",
    ),
)
SERVICES = (
    ("8f3df166-daee-48d6-95cf-f14b7142e903", "INT", "EUR", "69.00"),
    ("02e46782-465e-4c46-8982-49e35cd05372", "RU", "RUB", "5900.00"),
)


class TransferError(Exception):
    pass


def require(condition, message):
    if not condition:
        raise TransferError(message)


def release_rows():
    for product_id, language, token, size, sha256, published, created in RELEASES:
        yield {
            "product_id": product_id,
            "version": "1.0",
            "release_notes": None,
            "storage_provider": "cloudflare_r2",
            "storage_key": f"{PREFIX}/{product_id}/1.0/{token}",
            "original_filename": f"SmartBudget_v1.0_{language}.zip",
            "file_size": size,
            "sha256_hash": sha256,
            "is_active": True,
            "released_at": datetime.fromisoformat(published),
            "created_at": datetime.fromisoformat(created),
        }


def verify_storage():
    try:
        storage = R2StorageService()
    except (R2StorageOperationError, BotoCoreError):
        raise TransferError(
            "Production R2 client configuration is unavailable"
        ) from None
    for release in release_rows():
        filename = release["original_filename"]
        try:
            response = storage.client.get_object(
                Bucket=settings.R2_BUCKET_NAME, Key=release["storage_key"]
            )
            # StreamingBody.__enter__ returns the raw HTTP response.
            with closing(response["Body"]) as body:
                digest = hashlib.sha256()
                for chunk in body.iter_chunks(chunk_size=1024 * 1024):
                    digest.update(chunk)
            require(
                response["ContentLength"] == release["file_size"],
                f"R2 size mismatch for {filename}",
            )
            require(
                digest.hexdigest() == release["sha256_hash"],
                f"R2 SHA-256 mismatch for {filename}",
            )
        except (BotoCoreError, ClientError, OSError):
            raise TransferError(
                f"Cannot verify {filename} with the configured production R2 access"
            ) from None
        print(f"Verified R2 read for {filename}", file=sys.stderr)


def offer_values(data):
    keys = set(PRODUCTS.values()) | {"consultation-int", "consultation-ru"}
    require(
        isinstance(data, dict) and set(data) == keys,
        "Supply four verified Lava.top Offer IDs",
    )
    require(
        all(
            isinstance(value, str)
            and 0 < len(value) <= 200
            and not any(char.isspace() for char in value)
            and not value.startswith("<")
            for value in data.values()
        ),
        "Invalid Lava.top Offer ID input",
    )
    return data


def prepare(connection, *, rollback=False):
    connection.execute(text("SET LOCAL lock_timeout = '5s'"))
    connection.execute(text("SET LOCAL statement_timeout = '60s'"))
    connection.execute(text("SET LOCAL TIME ZONE 'UTC'"))
    require(
        connection.scalar(text("SELECT current_database()")) == "smartbudget",
        "Wrong target database",
    )
    require(
        connection.execute(text("SELECT version_num FROM alembic_version"))
        .scalars()
        .all()
        == [REVISION],
        "Unexpected Alembic revision",
    )
    connection.execute(text("""
        LOCK TABLE products, product_prices, product_releases, payment_provider_offers,
                   service_addons, service_payment_provider_offers IN SHARE ROW EXCLUSIVE MODE
    """))
    if rollback:
        connection.execute(
            text("LOCK TABLE sales, sale_items, download_entitlements IN SHARE MODE")
        )


def row_image(connection, table, row_id):
    return connection.scalar(
        select(func.to_jsonb(table.table_valued())).where(table.c.id == row_id)
    )


def add(connection, journal, table, expected):
    row_id = connection.scalar(insert(table).values(**expected).returning(table.c.id))
    journal["inserted"].append(
        {"table": table.name, "row": row_image(connection, table, row_id)}
    )
    return row_id


def reuse_or_add(connection, journal, table, identity, expected, context):
    existing = (
        connection.execute(select(table).filter_by(**identity)).mappings().one_or_none()
    )
    if existing is None:
        return add(connection, journal, table, expected)
    require(
        all(existing[column] == value for column, value in expected.items()),
        f"Conflicting {context}",
    )
    return existing["id"]


def transfer(connection, offers):
    prepare(connection)
    journal = {
        "revision": REVISION,
        "started_at": connection.scalar(text("SELECT clock_timestamp()")).isoformat(),
        "inserted": [],
        "retired_price": None,
    }

    for product_id, slug in PRODUCTS.items():
        product = (
            connection.execute(select(products).where(products.c.id == product_id))
            .mappings()
            .one_or_none()
        )
        require(
            product is not None
            and product["slug"] == slug
            and product["family_slug"] == "smartbudget"
            and product["edition"] == "Standard"
            and product["status"] in ("in_sale", "in_development"),
            f"Unexpected production product identity or status for {slug}",
        )
        currency, amount = PRICES[product_id]
        current = (
            connection.execute(
                select(prices).filter_by(product_id=product_id, is_active=True)
            )
            .mappings()
            .all()
        )
        if current:
            require(
                len(current) == 1 and current[0]["currency_code"] == currency,
                f"Unexpected active currencies for {slug}",
            )
            price = current[0]
            if price["amount"] == amount:
                continue
            require(
                product_id == 1
                and price["amount"] in (Decimal("39.00"), Decimal("49.00")),
                f"Unexpected active price for {slug}",
            )
            connection.execute(
                update(prices).where(prices.c.id == price["id"]).values(is_active=False)
            )
            journal["retired_price"] = row_image(connection, prices, price["id"])
        add(
            connection,
            journal,
            prices,
            dict(
                product_id=product_id,
                currency_code=currency,
                amount=amount,
                is_active=True,
            ),
        )

    for release in release_rows():
        release_id = connection.scalar(
            select(releases.c.id).filter_by(
                product_id=release["product_id"], version="1.0"
            )
        )
        if release_id is not None:
            existing = (
                connection.execute(select(releases).where(releases.c.id == release_id))
                .mappings()
                .one()
            )
            require(
                all(
                    existing[column] == value
                    for column, value in release.items()
                    if column != "created_at"
                ),
                f"Conflicting existing release for product {release['product_id']}",
            )
        else:
            add(connection, journal, releases, release)

    for product_id, slug in PRODUCTS.items():
        identity = dict(product_id=product_id, provider="lava_top")
        reuse_or_add(
            connection,
            journal,
            product_mappings,
            identity,
            dict(identity, external_offer_id=offers[slug]),
            f"Lava.top mapping for {slug}",
        )

    for code, package, currency, amount in SERVICES:
        identity = dict(
            family_slug="smartbudget",
            package_code=package,
            service_type="consultation",
            usage_type="standalone",
            currency_code=currency,
            is_active=True,
        )
        name = "Личная консультация" if package == "RU" else "1:1 Consultation"
        expected = dict(identity, name=name, amount=Decimal(amount))
        existing = (
            connection.execute(select(services).filter_by(**identity))
            .mappings()
            .one_or_none()
        )
        if existing is None:
            service_id = add(connection, journal, services, dict(expected, code=code))
        else:
            require(
                all(existing[column] == value for column, value in expected.items()),
                f"Conflicting active {package} standalone consultation",
            )
            service_id = existing["id"]
        identity = dict(service_addon_id=service_id, provider="lava_top")
        reuse_or_add(
            connection,
            journal,
            service_mappings,
            identity,
            dict(identity, external_offer_id=offers[f"consultation-{package.lower()}"]),
            f"Lava.top mapping for {package} standalone consultation",
        )
    return journal


def undo(connection, journal):
    prepare(connection, rollback=True)
    require(journal["revision"] == REVISION, "Unexpected rollback journal version")
    require(
        not connection.scalar(
            text("SELECT EXISTS (SELECT 1 FROM sales WHERE created_at >= :started_at)"),
            {"started_at": datetime.fromisoformat(journal["started_at"])},
        ),
        "Sales exist after the transfer started. Use a reviewed forward correction.",
    )
    for entry in reversed(journal["inserted"]):
        table = WRITABLE[entry["table"]]
        row = entry["row"]
        require(
            row_image(connection, table, row["id"]) == row,
            f"Inserted {table.name} row changed or is missing",
        )
        if table is services:
            require(
                connection.scalar(
                    select(service_mappings.c.id)
                    .filter_by(service_addon_id=row["id"])
                    .limit(1)
                )
                is None,
                "A new service mapping would be removed by cascade",
            )
        connection.execute(delete(table).where(table.c.id == row["id"]))
    retired = journal["retired_price"]
    if retired is not None:
        require(
            row_image(connection, prices, retired["id"]) == retired,
            "The prior INT price changed or is missing",
        )
        connection.execute(
            update(prices).where(prices.c.id == retired["id"]).values(is_active=True)
        )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("apply", "rollback"))
    args = parser.parse_args()
    try:
        require(
            settings.APP_ENV == "prod", "Expected the production application settings"
        )
        data = json.load(sys.stdin)
        if args.mode == "apply":
            require(
                not settings.BUNDLE_CHECKOUT_ENABLED,
                "Disable bundle checkout before the first-release transfer",
            )
            offers = offer_values(data)
            verify_storage()
            with engine.begin() as connection:
                journal = transfer(connection, offers)
                # Keep the private journal even if the client loses the commit acknowledgement.
                print(json.dumps(journal), flush=True)
            print("Catalog transfer committed", file=sys.stderr)
        else:
            with engine.begin() as connection:
                undo(connection, data)
            print("Catalog rollback committed", file=sys.stderr)
    except TransferError as exc:
        print(f"Stopped: {exc}", file=sys.stderr)
        return 1
    except (SQLAlchemyError, KeyError, ValueError, TypeError) as exc:
        print(
            f"Stopped: {type(exc).__name__}. Check target state and inspect details privately.",
            file=sys.stderr,
        )
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
