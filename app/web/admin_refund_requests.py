from urllib.parse import urlencode

from app.core.i18n import t
from app.models.refund_operation import RefundOperationStatus
from app.models.refund_request import RefundRequest


def gmail_refund_drafts(entry: RefundRequest) -> dict[str, str]:
    if entry.status == "closed":
        return {}

    sale = entry.sale
    operation = sale.refund_operation
    details = {"reference": entry.purchase_reference}
    if operation and operation.status == RefundOperationStatus.CONFIRMED:
        items = ", ".join(item.item_name for item in sale.items)
        details.update(
            items=items or entry.purchase_reference,
            amount=str(sale.amount),
            currency=sale.currency,
        )
        draft_types = [("Refund processed", "processed")]
    else:
        draft_types = [
            ("Under review", "review"),
            ("Cannot complete as requested", "unavailable"),
        ]

    drafts = {}
    for label, kind in draft_types:
        query = urlencode(
            {
                "view": "cm",
                "fs": "1",
                "to": entry.customer_email,
                "su": t(entry.language, f"refund_reply_{kind}_subject"),
                "body": t(entry.language, f"refund_reply_{kind}_body").format(
                    **details
                ),
            }
        )
        drafts[label] = f"https://mail.google.com/mail/?{query}"
    return drafts
