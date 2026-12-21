# Operations

This is the authoritative source for local development commands, environment
configuration rules, deployment preparation, and operational validation.

## Development commands

## Run application

The single supported local development setup is:

- Python interpreter: the repository `.venv`.
- Environment file: repository-root `.env` only.
- Database: Docker PostgreSQL database `smartbudget`, reached from Windows at
  `localhost:5433`.
- Application URL: `http://127.0.0.1:8800`.

Before each local startup from PowerShell, clear inherited process-level
settings that could select another environment or database, then start the
application with the project interpreter:

```powershell
Remove-Item Env:ENV_FILE -ErrorAction SilentlyContinue
Remove-Item Env:DATABASE_URL -ErrorAction SilentlyContinue
.\.venv\Scripts\python.exe run.py
```

This leaves `ENV_FILE` unset so the application selects `.env`, and allows
`DATABASE_URL` to be loaded from that file. Do not define `ENV_FILE` or
`DATABASE_URL` in a persistent PowerShell profile or PyCharm Run Configuration
for normal local development. Stop the running server with `Ctrl+C` before
starting it again; do not start parallel application processes on port `8800`.

`run.py` binds Uvicorn to `APP_HOST` and `APP_PORT`. Settings precedence is:

```text
process environment
    -> selected environment file
        -> Settings default
```

`ENV_FILE` selects the environment file and defaults to `.env`. Process
environment values override the selected file. `Settings.APP_PORT = 8000` is
only the fallback when neither source supplies `APP_PORT`.

## Retired visual-only UI/UX review environment (DO NOT USE)

The separate local review environment is retired from all future routine use.
The database `smartbudget_review` and configuration file
`.env.review.local` are retained as legacy artifacts only; they are not an
approved or supported environment for development, diagnostics, visual review,
browser tests, manual acceptance, migrations, data setup, or debugging.

All future local application work and verification must use the single
`.env` / `smartbudget` setup described above. Do not set
`ENV_FILE=.env.review.local`; do not connect to, migrate, seed, reset, or
otherwise alter `smartbudget_review`. The legacy database and file are
intentionally retained and must not be deleted or modified as part of routine
cleanup. Any exception requires explicit owner approval and a separately
scoped task.

The external review tunnel, Cloudflare perimeter, and validation details in
the subsections below are historical evidence only. They do not authorize a
new review workflow and must not be restarted or reconfigured during routine
development.

### Historical external HTTPS review access

The validated review endpoint is `https://smartbudget-review.neocitrix.com`,
served by the locally managed named Cloudflare Tunnel `smartbudget-review`
(UUID `aff8bb9a-4a82-4f4b-9596-c718371abf72`). Its local origin is
`http://127.0.0.1:8800`. The dedicated local configuration is
`C:\Users\Admin\.cloudflared\config-smartbudget-review.yml`, with
`protocol: http2` explicitly configured. The tunnel credentials JSON remains
private local material and must not be copied into repository documentation.

The default `C:\Users\Admin\.cloudflared\config.yml` belongs to the separate
Ollama tunnel. Do not reuse or modify it for SmartBudget review.

### Review-only Cloudflare perimeter

A fail-closed WAF custom rule on the review hostname permits only `GET` and
`HEAD` requests to explicitly approved public visual-review routes and
`/static/*`. All other methods and paths are blocked at the Cloudflare edge.
In particular, external access is blocked to `/admin*`, `/v1/*`, `/download/*`,
`/consultation/book/*`, `/docs`, `/redoc`, `/openapi.json`, administrative
product-release routes, and POST checkout. This permits visual inspection,
not external administrative, API, capability, or purchase operations.

A Response Header Transform Rule adds
`X-Robots-Tag: noindex, nofollow, noarchive`. A Cache Rule bypasses cache for
`smartbudget-review.neocitrix.com`.

### Confirmed external validation

Manual checks from outside the local origin verified:

| Check | Observed result |
| --- | --- |
| Public `/` GET | HTTP 200 |
| EN checkout GET | HTTP 200; `sb_lang=en` preserved |
| `/admin` | Cloudflare HTTP 403 |
| POST checkout | Cloudflare HTTP 403 |
| `/v1/health` | Cloudflare HTTP 403 |
| `/download/test` | Cloudflare HTTP 403 |
| Response headers | `X-Robots-Tag` present; `cf-cache-status: DYNAMIC` |
| Five consecutive public root GETs | HTTP 200 for all five |

This evidence validates temporary review access and its review-only perimeter;
it is not production deployment or production security validation.

### VPN and network constraints

Hiddify/VLESS caused unstable long-lived Cloudflare Tunnel edge connections,
with repeated control-stream disconnects and intermittent HTTP 502/520/530
responses. AmneziaWG produced stable review access in the validation run;
prefer AmneziaWG over Hiddify while `cloudflared` is running for review sessions.
Keep `protocol: http2` explicitly configured.

The connectivity pre-check under AmneziaWG found `region1.v2.argotunnel.com`
reachable and `region2.v2.argotunnel.com` unavailable. This reduces network
redundancy and was accepted only for the temporary review environment because
repeated public requests succeeded. It is not suitable evidence of production
deployment readiness.

### Historical review tunnel cleanup notes

The following checklist is retained as historical context only. Do not execute
it as part of routine local-development work or the review-environment
retirement:

1. Stop `cloudflared` for the review tunnel.
2. Remove the review DNS route/hostname.
3. Remove the review-only WAF rule.
4. Remove the review `X-Robots-Tag` transform rule.
5. Remove the review cache-bypass rule.
6. Delete the `smartbudget-review` tunnel if it is no longer needed.
7. Remove the dedicated local review tunnel configuration and credentials only
   after the tunnel is deleted and no longer required.

Do not touch the existing `ha-cloudflare` or `ollama-tunnel` tunnels.

## Port contract

| Port | Purpose | Environment scope | Port role |
|---:|---|---|---|
| `8000` | Fallback `APP_PORT` from `Settings` | Any environment without an `APP_PORT` override | Application bind port |
| `8800` | Normal configured local SmartBudgetSite listener | Local development through `.env`, initially copied from `.env.example` | Application bind port |
| `4000` | Internal SmartBudgetSite listener in the production environment | Production Docker configuration | Application bind port |
| `80`, `443` | Caddy HTTP and HTTPS listeners | Production Docker configuration | Public IPv4 host ports |
| `5433` | Local host access to the development PostgreSQL container | Local Docker development | Host-side database port mapping |
| `5432` | PostgreSQL listener inside the container | Local Docker network/container | Container port |
| `5173` | Allowed origin for a separately run frontend development server | Local frontend development only | Frontend development origin; not a SmartBudgetSite bind port |
| `587` | Configured outbound SMTP submission endpoint | Environments using the example SMTP configuration | External provider port; not a local bind port |

Development Compose maps host port `5433` to PostgreSQL container port `5432`.
Production Compose publishes only Caddy's HTTP and HTTPS ports.

## Production Docker configuration (REL-002)

`compose.prod.yml` uses `Dockerfile.prod` for the FastAPI image, PostgreSQL 16
for the database and the official Caddy 2.11 image with
`deploy/Caddyfile.prod` for automatic HTTPS. Use `-f compose.prod.yml` explicitly
from the repository root. Its project name is `smartbudget-production`.
Development still uses `docker-compose.yml` and `python run.py`.

The Caddy service belongs to the `public` Compose profile. Start it only for
an owner-authorized validation window or commercial activation. Follow the
[controlled HTTPS procedure](#controlled-https-access-and-rollback) for the
validation perimeter.

### Runtime and configuration contract

- FastAPI runs as an unprivileged user with `APP_ENV=prod`, port `4000`,
  exactly one Uvicorn worker and reload disabled. The application rate limiter
  remains enabled. PostgreSQL and FastAPI have no published host ports.
- FastAPI's production `TrustedHostMiddleware` accepts the configured
  `SMARTBUDGET_HOST` and `127.0.0.1` for the container healthcheck. It rejects
  other hosts with HTTP 400. Development and test can use arbitrary local hosts.
- Only FastAPI and PostgreSQL join the internal database network. FastAPI and
  Caddy share the proxy bridge, which also provides outbound access for
  application integrations and Caddy's certificate automation. Keep other
  containers off the proxy bridge and verify its `172.30.192.0/28` subnet
  does not overlap a route on the deployment host. Dynamic allocation is
  restricted to `172.30.192.8/29`. Caddy's static `172.30.192.2` stays within
  the subnet and outside that allocation range.
- Caddy is the direct public IPv4 edge. It strips incoming `Forwarded`,
  `X-Forwarded-*` and `X-Real-IP` values. Its reverse proxy sets the standard
  forwarded client IP, scheme and host from the connection and request.
  Uvicorn runs with `--no-proxy-headers` so the production ASGI middleware sees
  the TCP peer. The middleware accepts one valid IP and one HTTP(S) scheme
  from Caddy's fixed bridge address (`172.30.192.2`) and saves that socket
  address for the internal perimeter check. Compose supplies the same address
  to Caddy and to the app as `SMARTBUDGET_CADDY_PEER`.
  Keep DNS IPv4-only for this topology. Adding IPv6 ingress, a CDN or another
  proxy requires separate client-IP and trust-boundary validation.
- Caddy adds `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`,
  and `Strict-Transport-Security: max-age=31536000` to proxied HTTPS responses.
  HSTS is scoped to the configured hostname. Caddy defaults `Referrer-Policy`
  to `strict-origin-when-cross-origin` when the upstream sends no policy.
  Capability responses retain `Referrer-Policy: no-referrer`.
- The `postgres_data`, `feedback_data`, `caddy_data` and `caddy_config` named
  volumes retain database files, private uploads, certificate state and Caddy
  configuration state across container replacement. Keep the same project
  name on redeploy and omit `--volumes` from teardown. Keep the upload volume
  writable by the app's UID/GID `10001` when restoring it. Caddy has no mount
  of the upload volume.
- The database probe checks that the server accepts TCP connections. Compose
  starts the app after that probe passes, and Caddy after the app responds on
  its loopback `/v1/health`. These probes cover process startup only.
  Database authentication, schema, persistence, public HTTPS and provider
  readiness require separate checks.

Use two restricted runtime files, for example `/etc/smartbudget/compose.env`
and `/etc/smartbudget/app.env`. Base them on `.env.production.example` and
`.env.production.app.example` respectively. Point `SMARTBUDGET_APP_ENV_FILE`
at the absolute app file. The Compose file supplies the database bootstrap
values only to PostgreSQL and passes the bare `SMARTBUDGET_HOST` DNS hostname
to Caddy and FastAPI. Production application startup requires a valid hostname.
Use the corresponding `https://` origin as the app's `PUBLIC_BASE_URL`.
Keep private settings outside Git and the image. Limit file and parent directory
access to the deployment owners and the processes that need it. Use the
production examples as the starting point and consult `.env.example` for the
existing optional provider settings. Keep delivery switches off until their
prerequisites are verified. Use a dedicated shell with the intended environment
and avoid printing a rendered Compose configuration containing real values.

The database bootstrap login is separate from the app login. Provision or
restore the `POSTGRES_DB` database with a dedicated non-superuser database
owner before the first application migration. Set the app's `DATABASE_URL`
to use that role with `postgresql+psycopg`, host `db` and port `5432`.
Use a generated URL-safe password such as random hex to avoid URL escapes in
the existing Alembic configuration interpolation. PostgreSQL bootstrap
environment values initialize an empty volume only. Verify the roles and
credentials in the target database when using an existing volume.

### Local verification

In a dedicated PowerShell session, use only the example files and a synthetic
database value for Compose interpolation. This check creates no containers
and avoids dumping the rendered environment.

```powershell
$env:SMARTBUDGET_APP_ENV_FILE = ".env.production.app.example"
$env:POSTGRES_PASSWORD = "local-config-check-only"
docker compose --env-file .env.production.example -f compose.prod.yml config --quiet
```

With the production Caddy image cached, validate the Caddyfile in a disposable
Compose project using the example hostname. `run --no-deps` starts only the
validation container and publishes no host ports.

```powershell
$caddyCheckProject = "smartbudget-caddy-check-" + [guid]::NewGuid().ToString("N")
docker compose -p $caddyCheckProject --env-file .env.production.example -f compose.prod.yml --profile public run --rm --no-deps --pull never -T caddy caddy validate --config /etc/caddy/Caddyfile --adapter caddyfile
docker compose -p $caddyCheckProject --env-file .env.production.example -f compose.prod.yml down --volumes
```

Set `SMARTBUDGET_TEST_CADDY=1` when running `tests/test_production_perimeter.py`
with the [Codex pytest options](#codex-pytest-validation-environment) to check
public routing, HTTPS redirects, internal endpoint denial, response headers,
and perimeter authorization with the cached Caddy image. The HTTP tests use
internal TLS and a stub upstream inside a container with no external network
access or published ports. Also set
`SMARTBUDGET_TEST_APP_IMAGE` to a cached build of `Dockerfile.prod` to run the
real Caddy-to-Uvicorn test. It mounts the current app and Caddyfile, uses the
Compose Uvicorn flags on an internal Docker network, and publishes no ports.

In an authorized disposable release environment, validate the image build,
application upload permissions and volume retention across recreation.
Use an external client on the intended Linux host topology to verify that
only Caddy is reachable, that the app observes the actual client IP and
HTTPS scheme, and that client-provided forwarding headers do not change its
rate-limit identity. Local Docker Desktop behavior cannot establish those
Linux ingress results.

### Recreate the Stage 1 proxy network after the IPAM change

An existing proxy bridge must be recreated to apply the new dynamic range.
During an authorized Stage 1 maintenance window, keep Caddy and its `public`
profile inactive. Confirm the production project name, the current database
container and named volume mounts, and that only the app uses the proxy bridge.
Record the database container ID and volume names for comparison after the
change.

Stop and remove only `app`, without volume removal. Verify the Compose proxy
network has no remaining endpoints before deleting it. With the default
production project name, the commands are:

```bash
docker compose --env-file /etc/smartbudget/compose.env -f compose.prod.yml rm --stop --force app
docker network inspect --format '{{json .Containers}}' smartbudget-production_proxy
```

After verifying the empty network and its Compose ownership, remove only that
proxy bridge. Start `app` without recreating its database dependency:

```bash
docker network rm smartbudget-production_proxy
docker compose --env-file /etc/smartbudget/compose.env -f compose.prod.yml up -d --no-deps app
```

Keep the database container, database network, and all persistent volumes in
place. Avoid project-wide teardown, volume removal, and pruning. Verify that
the database container ID and volume names match the recorded values and the
app uses its existing upload volume and passes loopback `/v1/health`.

Before enabling Caddy, inspect the recreated bridge for `172.30.192.0/28` and
`172.30.192.8/29`, confirm the app IP is in the dynamic range and that no
endpoint holds `172.30.192.2`, and verify the exact Caddy address and
`SMARTBUDGET_CADDY_PEER` in the intended configuration. Recheck route overlap.
Keep Caddy inactive if any check fails. When approved Stage 2 begins, confirm
that only Caddy receives `172.30.192.2` and perform the existing perimeter
validation.

### Controlled migrations and release prerequisites

The application startup command runs Uvicorn only. During an authorized
deployment window, build the app image, start and check the database, and
complete the backup and database-role checks. Run migration commands as
separate one-off app containers on the private database network with the
intended deployment settings. Record the starting revision and plan recovery
before applying changes.

```bash
docker compose --env-file /etc/smartbudget/compose.env -f compose.prod.yml run --rm --no-deps app python -m alembic current
docker compose --env-file /etc/smartbudget/compose.env -f compose.prod.yml run --rm --no-deps app python -m alembic upgrade head
docker compose --env-file /etc/smartbudget/compose.env -f compose.prod.yml run --rm --no-deps app python -m alembic current
```

For Stage 1, verify the intended revision, runtime configuration, private
PostgreSQL access, persistent database and upload storage, backup and recovery
prerequisites, and the app's loopback `/v1/health`. Check that Uvicorn and
PostgreSQL are unpublished and the Caddy profile remains inactive. Review the
[owner-confirmed evidence](#private-deployment-evidence-and-pending-work) before
deploying newer revisions. The following release obligations remain open.

- **OPS-001 backup and restore.** Continue production backup validation
  and the remaining recovery work in the [OPS-001 runbook](#automated-postgresql-backup-and-retention-ops-001).
  Treat certificate storage as sensitive.
- **SEC-012 perimeter.** The controlled HTTPS stage preceded public activation.
  See the [public production perimeter review](#public-production-perimeter-review-sec-012)
  for verified controls, prior runtime evidence, and deferred validation.
- **DNS and HTTPS.** Verify the public DNS A record, host reachability on
  TCP 80/443, certificate issuance and renewal, and HTTPS redirects.
- **Live integrations.** Verify payment, storage, email and Calendly in the
  release environment using the approved validation paths.
- **Operational monitoring.** Validate production startup, recovery, the
  scheduled jobs and their external heartbeats, plus host, database and
  public availability monitoring under G13D-3. Container health is only one
  input to that work.

### Controlled HTTPS access and rollback

The final Caddy configuration exposes both checkout flows and the existing
provider webhooks with the permanent security controls. For live validation,
confirm the public HTTPS access and webhook perimeter configuration for the
owner-authorized validation window. Caddy may remain running during a routine
app-only deployment; see the app-only replacement procedure below. The owner
authorizes the validation window and commercial launch separately. Record
owner-authorized validation purchases and refunds as tests. Any purchase by an
ordinary customer during public validation is a real order and must be fulfilled
under normal customer obligations. Recheck ingress or ACME details when
configuration changes or a concrete failure warrants it.

If a material problem occurs, stop only Caddy. Keep the app, database and
backups running. Preserve payments and operational evidence and reconcile
missed provider deliveries before resuming. The earlier restrictive revision
`ed448d5443dfd91f88b6a30dbc9593ada886248d` remains in Git for emergency rollback.

```sh
sudo docker compose --env-file /etc/smartbudget/compose.env -f compose.prod.yml --profile public stop caddy
```

### Production recovery and commercial catalog transfer

**Commercial recovery checkpoint, 2026-12-01.** Application revision
`df49c04758a5e8351a97a0919e3c29e8aa767a70` deployed to production successfully
and the container is healthy. The one-time transfer committed. At that
checkpoint Caddy was intentionally stopped. The owner subsequently authorized
public HTTPS access for live validation on 2026-12-04; see the current production
state in [Current State](current_state.md#3-production-deployment-and-live-validation).
Revisit completed infrastructure preparation only for a concrete defect or
changed prerequisite.

Steps 1–3 retain the deployment, backup and transfer procedure for reference.
The transfer uses `scripts/transfer_commercial_catalog.py` from the reviewed
app image. Keep `BUNDLE_CHECKOUT_ENABLED=false`. During catalog maintenance,
pause concurrent catalog and commerce writers and keep backup automation active.

#### Commercial catalog ownership

Production is the sole authoritative source of the live commercial catalog,
prices, release metadata, and provider mappings. Local development and review
databases are test environments. This transfer is a one-time recovery operation.
Apply subsequent live catalog changes in production through the existing
operator procedures.

Production now owns the two commercial R2 objects at their exact keys,
including the original review prefix. Local review operations and storage
cleanup must leave those objects untouched.

1. **App deployed and healthy.** On 2026-11-29 the owner verified Alembic
   current and head at `9f3b1a7c2d84` and confirmed
   `DOWNLOAD_TOKEN_TTL_HOURS=24`. The app with the R2 streaming fix was deployed
   successfully on 2026-12-01. Retain the private app settings and registered
   webhooks. The commands below replace only the app container and preserve the
   existing database and storage.

   Caddy can remain running during this app-only replacement. The app and Caddy
   share the `proxy` network, and both Caddy `forward_auth` and `reverse_proxy`
   target the stable Compose service name `app:4000`. Docker gives a recreated
   container a new IP while retaining its service name, so service discovery
   resolves the replacement. Caddy's `depends_on: condition: service_healthy`
   controls its startup ordering; it does not require an already-running Caddy
   container to be stopped or recreated when `app` is updated. No
   `depends_on.restart: true` is configured. The targeted
   `up -d --no-deps --wait app` operation leaves Caddy and PostgreSQL running.
   See [Compose networking](https://docs.docker.com/compose/how-tos/networking/)
   and [Compose startup order](https://docs.docker.com/compose/how-tos/startup-order/).

   This is not a zero-downtime deployment. Existing connections to the old app
   container close, and requests during replacement/startup may receive HTTP
   502 until the new app is healthy and reachable. Compose `--wait` waits for
   the app healthcheck before returning; it does not remove this brief
   interruption. The owner accepts this window for routine app-only deployment.
   Stopping Caddy is an optional way to suppress incoming requests during a
   planned maintenance window, not a technical prerequisite. Stop Caddy on a
   material failure to suspend public ingress.

   ```bash
   set -euo pipefail
   umask 077
   cd /opt/smartbudget
   compose=(sudo docker compose --env-file /etc/smartbudget/compose.env -f compose.prod.yml)
   public=("${compose[@]}" --profile public)
   "${public[@]}" config --quiet

   app_before=$("${compose[@]}" ps -q app)
   db_before=$("${compose[@]}" ps -q db)
   caddy_before=$("${public[@]}" ps -q caddy)
   test -n "$app_before"
   test -n "$db_before"

   "${compose[@]}" build app
   current=$("${compose[@]}" run --rm --no-deps app python -m alembic current)
   head=$("${compose[@]}" run --rm --no-deps app python -m alembic heads)
   printf 'Database: %s\nApp head: %s\n' "$current" "$head"
   test "$current" = '9f3b1a7c2d84 (head)'
   test "$head" = '9f3b1a7c2d84 (head)'

   "${compose[@]}" up -d --no-deps --wait app

   app_after=$("${compose[@]}" ps -q app)
   db_after=$("${compose[@]}" ps -q db)
   caddy_after=$("${public[@]}" ps -q caddy)
   test -n "$app_after"
   test "$app_before" != "$app_after"
   test "$db_before" = "$db_after"
   test "$caddy_before" = "$caddy_after"
   printf 'App replaced: %s -> %s\n' "$app_before" "$app_after"
   printf 'Database container unchanged: %s\n' "$db_after"
   printf 'Caddy container unchanged (empty means it was stopped): %s\n' "$caddy_after"
   "${public[@]}" ps
   ```

2. **Catalog inputs and backup.** On 2026-11-29, a read-only Lava.top API request
   using the production app configuration returned one product. It was
   `SmartBudget`, type `DIGITAL_PRODUCT`, with product ID
   `1fa401ab-a8bd-4704-b591-60fc7ff8fe8a` and Offer ID
   `cc1137ac-f8dd-4d51-bd37-738431d6461d`. Dynamic pricing was enabled for RUB,
   EUR, and USD, with `ONE_TIME` periodicity and zero provider amounts as
   dynamic-pricing placeholders. The same offer can serve both SmartBudget SKUs
   through separate product mappings. The approved catalog prices still apply.

   The owner subsequently confirmed all four Offer ID entries required by
   `scripts/transfer_commercial_catalog.py`, including the two standalone
   consultation mappings. Keep the confirmed product offer scoped to product
   mappings. Consultation routing still requires owner approval for live
   validation.

   The successful transfer reused the verified pre-transfer backup. The commands
   below document its creation and verification using the production
   socket-authenticated `smartbudget` role. Keep API keys and signing secrets in
   the existing runtime files.

   ```bash
   work=$(mktemp -d /var/backups/smartbudget/catalog-transfer.XXXXXXXX)
   printf 'Private recovery directory: %s\n' "$work"
   "${compose[@]}" exec -T db pg_dump -w -U smartbudget -d smartbudget -Fc \
     > "$work/pre-catalog.dump.partial"
   "${compose[@]}" exec -T db pg_restore --file=/dev/null < "$work/pre-catalog.dump.partial"
   mv -- "$work/pre-catalog.dump.partial" "$work/pre-catalog.dump"
   (cd "$work" && sha256sum pre-catalog.dump > pre-catalog.dump.sha256)
   ```

   The current full transfer expects `$work/offers.json` in this form. Run it
   only with verified inputs for all four mappings and an approved scope:

   ```json
   {
     "smartbudget-int-standard": "cc1137ac-f8dd-4d51-bd37-738431d6461d",
     "smartbudget-ru-standard": "cc1137ac-f8dd-4d51-bd37-738431d6461d",
     "consultation-int": "<verified INT standalone offer ID>",
     "consultation-ru": "<verified RU standalone offer ID>"
   }
   ```

3. **Catalog transfer committed.** The corrected app successfully
   read both v1.0 R2 archives and verified their sizes and SHA-256 hashes against
   the release records. The owner verified SmartBudget RU at RUB 2,990 and INT
   at EUR 35, standalone consultation RU at RUB 5,900 and INT at EUR 69, and
   all four Lava.top offer mappings. The private rollback journal is
   `/var/backups/smartbudget/catalog-transfer.C8aAbVl4/catalog-journal-retry.json`.

   The one-time transfer reads both Gate 2 archives in chunks through the
   production app's configured R2 access. It checks size and SHA-256 against
   the release metadata before any database writes. It then
   applies catalog changes in one transaction, preserves existing products
   and price history, and stops on conflicting target data or mappings. It
   excludes add-ons and all review transactional records. R2 keys, filenames,
   hashes, and objects remain intact. The full review prefix is intentional.

   ```bash
   (cd "$work" && sha256sum -c pre-catalog.dump.sha256)
   test -s "$work/offers.json"
   journal="$work/catalog-journal.json"
   test ! -e "$journal"
   "${compose[@]}" exec -T app python -m scripts.transfer_commercial_catalog apply \
     < "$work/offers.json" > "$journal"
   ```

   Require `Catalog transfer committed`. If the connection is interrupted
   near commit, keep the journal and establish the database state before a
   retry. Verify product IDs `1` (INT) and `2` (RU), active prices 35 EUR and
   2,990 RUB, one active v1.0 release per SKU, and the two product mappings.
   Check the two standalone offers at 69 EUR and 5,900 RUB and their mappings.
   Verify existing product status, private configuration, consultation
   capacity, and readiness before public validation. Use these read-only checks:

   ```bash
   "${compose[@]}" exec -T db psql -X -w -U smartbudget -d smartbudget -v ON_ERROR_STOP=1 <<'SQL'
   BEGIN READ ONLY;
   SELECT p.id, p.slug, p.status, pp.currency_code, pp.amount
   FROM products p JOIN product_prices pp ON pp.product_id=p.id AND pp.is_active
   WHERE p.id IN (1,2) ORDER BY p.id;
   SELECT product_id, version, original_filename, file_size, sha256_hash
   FROM product_releases WHERE product_id IN (1,2) AND is_active ORDER BY product_id;
   SELECT product_id, provider FROM payment_provider_offers
   WHERE product_id IN (1,2) AND provider='lava_top' ORDER BY product_id;
   SELECT a.package_code, a.currency_code, a.amount, m.provider
   FROM service_addons a LEFT JOIN service_payment_provider_offers m
     ON m.service_addon_id=a.id AND m.provider='lava_top'
   WHERE a.family_slug='smartbudget' AND a.service_type='consultation'
     AND a.usage_type='standalone' AND a.is_active ORDER BY a.package_code;
   ROLLBACK;
   SQL
   ```

4. **Controlled HTTPS and live customer validation.** Confirm the public
   HTTPS access and webhook perimeter for the owner-authorized validation
   window. Caddy may already be running; verify its state and do not restart it
   unnecessarily. If it is stopped, start only Caddy after confirming that the
   validation window is authorized. Reuse the registered
   `POST /v1/webhooks/lava-top/payment-result`, `POST /v1/webhooks/calendly`, and
   `POST /v1/webhooks/resend` endpoints. Verify access under the approved
   perimeter and confirm production Admin access using the production token.
   Proceed to the authorized product-only purchase, payment confirmation,
   purchase email, and download. Check the downloaded archive contents against
   the approved final commercial release. Then validate standalone consultation
   purchase, email, and booking. Stop Caddy on a material failure or if the
   owner elects to close validation ingress. Record the commercial cutoff only
   after the separate launch decision. [Release prerequisites](release_readiness.md#gate-4--production-deployment-and-live-integration-validation)

   If Caddy is stopped and opening is authorized, start it from
   `/opt/smartbudget`:

   ```bash
   sudo docker compose --env-file /etc/smartbudget/compose.env -f compose.prod.yml --profile public up -d --no-deps --wait caddy
   ```

   To suspend ingress:

   ```bash
   sudo docker compose --env-file /etc/smartbudget/compose.env -f compose.prod.yml --profile public stop caddy
   ```

5. **Catalog rollback if needed.** Keep Caddy stopped and commerce writers
   paused. An uncommitted transfer rolls back automatically. For a committed
   transfer, use the private journal recorded in step 3. The undo transaction
   checks row images, refuses newer sales, and uses existing foreign keys. It
   restores the prior active INT price when one was retired. If the undo
   refuses, restore the backup into an isolated PostgreSQL database for
   comparison and plan a reviewed forward correction. Preserve live data and
   R2 objects.

   ```bash
   journal=/var/backups/smartbudget/catalog-transfer.C8aAbVl4/catalog-journal-retry.json
   "${compose[@]}" exec -T app python -m scripts.transfer_commercial_catalog rollback \
     < "$journal"
   ```

## Automated PostgreSQL backup and retention (OPS-001)

### Verified manual recovery evidence

On 2026-11-24, the owner verified encrypted upload and download through the
existing `gdrive_crypt` remote, plaintext SHA-256 equality and an isolated
PostgreSQL 16 restore of the 2026-11-23 post-migration dump. The restored
database contained 29 tables and Alembic revision `9f3b1a7c2d84`. The
temporary database and test files were removed.

### Verified production automation and restore

The production `smartbudget-postgres-backup` service and timer were installed
and validated. The timer is enabled and active for 03:00 UTC daily with
`Persistent=true`. A manual systemd start succeeded on 2026-11-24.
Scheduled backups succeeded from 2026-11-25 through 2026-11-28. The first two
scheduled runs each took about 16 seconds.
Local and encrypted off-site archive inventories were independently confirmed.
Local archives are root-owned with mode `0600` in the root-owned
`/var/backups/smartbudget` directory with mode `0700`. The 2026-11-28
pre-deployment backup `smartbudget-auto-20261128T095901457722Z.dump` succeeded
and exercised local retention (`local_pruned=1`). Independent verification of
off-site retention and timer catch-up after downtime remained open at that
checkpoint. The 2026-12-19 review below verifies off-site retention.

The owner downloaded an automated archive created on 2026-11-24 from Google
Drive, independently verified its SHA-256 and restored it into an isolated
PostgreSQL database. The restore contained 29 tables at Alembic revision
`9f3b1a7c2d84`. The temporary database and downloaded archive were removed.

Manual backup cleanup (WQ-008) was completed on 2026-12-13 with owner
approval. Removed the obsolete `pre-migration-20261123T174033Z.dump`,
`post-migration-20261123T180024Z.dump`, and the empty
`catalog-transfer.C8aAbVl4/catalog-journal.json`. Preserved the catalog
recovery journal, offer inputs, pre-catalog archive and checksum, and the
partial archive because byte-for-byte identity was not established.
Before deletion, the owner confirmed seven local and fifteen encrypted
off-site automated archives, matching local and remote SHA-256 for
`smartbudget-auto-20261213T123620910404Z.dump`, and the pre-catalog archive
checksum. The final local inventory retained all seven automated archives,
the catalog recovery artifacts and backup lock; the backup timer remained
active. No off-site files were deleted during this cleanup.

A fresh pre-deployment backup was manually triggered on 2026-12-06 before the
Feedback alert release. The service completed at 17:50:17 UTC and published
`smartbudget-auto-20261206T174957618471Z.dump` (117,659 bytes), reporting
`status=completed`, `local_pruned=1`, and `remote_pruned=1`. The backup job's
normal read-back SHA-256 verification is part of the documented publication
path above. This successful run does not close the remaining OPS-001 retention,
catch-up, heartbeat, failure-monitoring, or disaster-recovery obligations.
The [2026-12-07 workspace deployment backup](#2026-12-07-feedback-support-workspace-deployment-evidence)
also completed successfully and reported both local and remote pruning.

#### 2026-12-19 backup and recovery review

The owner reviewed the production systemd journal for 2026-12-14 through
2026-12-19: all six scheduled runs started at 03:00 UTC, completed in 20–21
seconds, and reported `status=completed`, `local_pruned=1`, `remote_pruned=1`.
Independent read-only local and encrypted off-site listings on 2026-12-19
confirmed seven local and fifteen off-site automated archives, including all
seven local names in the off-site inventory and the latest scheduled archive.
This verifies automatic retention and pruning under the observed workload;
no archives were deleted manually and no additional backup or restore ran.
Better Stack reported the production backup heartbeat Up, 24-hour interval,
one-hour grace, email enabled, 100% availability, zero downtime and zero
incidents for 2026-12-14 through 2026-12-19. Together with successful service
completions this corroborates scheduled heartbeat operation; individual ping
timestamps were not retrieved. Persistent catch-up and production failure
notification remain unverified.

### Approved schedule and retention

- Run daily at 03:00 UTC. The persistent systemd timer runs once on return
  after a missed schedule.
- Keep seven successful automated local archives and fifteen successful
  encrypted off-site archives. The job uses PostgreSQL CUSTOM format and
  orders backups by the UTC timestamp in
  `smartbudget-auto-YYYYMMDDTHHMMSSffffffZ.dump`.
- Local archives live under `/var/backups/smartbudget`. Off-site archives
  use `gdrive_crypt:postgresql-automated`, a dedicated directory under the
  existing encrypted Drive remote. Preserve the existing OAuth and crypt
  settings. Manual, pre-migration, post-migration and unrelated files are
  outside automated retention.

### Job behavior and prerequisites

The host runs `python3 -m scripts.backup_postgres` from `/opt/smartbudget`.
It uses `docker compose` with `compose.prod.yml` and the existing private
`/etc/smartbudget/compose.env`. It executes `pg_dump` in the running `db`
service as the `smartbudget` database role through the container's local
PostgreSQL socket. Verify that this role can dump the app database without
a password prompt using existing socket authentication. Keep both production
environment files root-only. The job does not read, copy or log the app
database password, and it does not fall back to the bootstrap role.

Before installing the rendered unit, verify the host's Python 3.11+
interpreter, Compose access, existing root rclone configuration and
available disk space. Restrict write access to the deployment checkout to
authorized administrators because the unit runs it as root. The job requires
a real backup directory owned by the service user with no group or other
permissions. Use mode `0700`. If the root rclone config is outside rclone's
default location, set `RCLONE_CONFIG` to the existing private path in a local
systemd drop-in. Keep credentials
and encryption settings outside the repository and unit templates.

The script holds a nonblocking host file lock for the entire run.
It creates a private temporary archive and runs `pg_restore --file=/dev/null`
to read and decompress it without restoring a database. It uploads a
uniquely named pending object, streams the decrypted bytes back through
rclone and compares SHA-256. It then promotes that verified object within
the same encrypted remote and atomically publishes the local archive.
Both retention plans must be valid before the job removes prior archives.
Remote listing errors, malformed or duplicate entries, and a missing or
out-of-order new backup fail closed. A failed deletion stops the remaining
retention work and can leave extra backups until a subsequent successful run.

The job deletes exact expired names using `rclone deletefile
--drive-use-trash=false`. This bypasses Drive trash for the targeted objects.
It makes no account-wide trash changes. Temporary files are removed on
handled failures and the job attempts exact-name cleanup of its own pending
object. After an abrupt interruption or cleanup failure, review the journal
and reconcile leftover temporary files or pending objects individually while
the job is inactive. These artifacts are excluded from retention counts.
The selected rclone commands and Drive flag are present in upstream
1.60.1. Validate the behavior with the installed `1.60.1-DEV` build and
the actual permission scope before relying on the scheduled policy.

### Systemd installation and monitoring

When reinstalling, render the reviewed
`deploy/systemd/smartbudget-postgres-backup.service.in` with the approved
production values and use the matching `smartbudget-postgres-backup.timer`.

| Placeholder | Production value |
| --- | --- |
| `@JOB_USER@` | `root` |
| `@JOB_WORKING_DIRECTORY@` | `/opt/smartbudget` |
| `@PYTHON_COMMAND@` | `/usr/bin/python3` |

The backup job uses a 30-second stop timeout. The extra time beyond the
standard 15 seconds allows the interrupted job to remove local temporary
files and attempt to remove its pending encrypted upload before systemd
forces termination.

On reinstall, validate the rendered files with `systemd-analyze verify` and
the schedule with `systemd-analyze calendar '*-*-* 03:00:00 UTC'`. Confirm the
non-public database deployment before enablement. Keep the public Compose
profile disabled.

Production monitoring uses the Better Stack heartbeat **SmartBudgetSite —
PostgreSQL Backup**, with a 24-hour interval, a one-hour grace period, and
email notifications. The job exits `0` and logs `status=completed` on
success. Failures exit `1` and a lock skip exits `75`. The production
systemd drop-in at
`/etc/systemd/system/smartbudget-postgres-backup.service.d/override.conf`
uses a success-only `ExecStartPost`. Failed executions are recorded in the
systemd journal. Better Stack sends a missed-heartbeat alert only after the
configured interval and grace period have elapsed without a success heartbeat.

```ini
[Service]
ExecStartPost=/usr/bin/curl --silent --fail --output /dev/null --max-time 10 --config /etc/smartbudget/postgres-backup-heartbeat.curl
```

The curl configuration is root-owned with mode `0600`. Use this format with
the private heartbeat URL.

```ini
url = "YOUR_HEARTBEAT_URL"
```

The KeePassXC entry is
**SmartBudgetSite — Better Stack PostgreSQL Heartbeat**. The URL was
inadvertently exposed during configuration review. On 2026-12-19 the owner
reported that disclosure was limited to the ChatGPT conversation and explicitly
accepted the residual risk of false success heartbeats, judging rotation effort
disproportionate. Rotation is not a remaining release requirement; it was not
performed. Reopen the decision if additional exposure or suspicious heartbeat
activity is identified. If rotation becomes necessary, update the private curl
file and vault entry and confirm receipt with the new URL.

Better Stack received the production heartbeat after a manually initiated
systemd backup, and the test notification email arrived.
A separate temporary heartbeat with a one-minute interval and one-minute
grace period detected a missed heartbeat, created an incident, sent email,
and resolved the incident automatically after the next heartbeat. The
temporary heartbeat and demonstration monitor were removed.

Scheduled heartbeat operation is corroborated by the
[2026-12-19 review](#2026-12-19-backup-and-recovery-review). Production backup
failure monitoring remains unverified. Check the
sanitized failure stage with
`journalctl -u smartbudget-postgres-backup.service`, confirm the failed run
sends no success heartbeat, and verify the independent email alert after
the configured interval and grace period expire.
Before public commercial release, confirm eligibility for the intended Better
Stack plan. The provider describes its free tier as intended for personal
projects. [Better Stack pricing](https://betterstack.com/pricing)

### Independent Windows recovery from Google Drive

Recovery requires access to the original Google account and the original
dedicated OAuth desktop client. Use a new rclone configuration and obtain
fresh OAuth authorization. The verified procedure used Windows rclone
v1.76.0 and KeePassXC.

| KeePassXC entry | Recovery value |
| --- | --- |
| `SmartBudgetSite — Account Email` | Original Google account for browser authorization |
| `SmartBudgetSite — Google Drive OAuth` | OAuth client ID in Username and client secret in Password |
| `SmartBudgetSite — rclone Crypt Encryption` | Original primary password in Password and original second password in the `rclone_password2` custom attribute |

1. Create an empty, access-restricted Windows recovery directory. Start the
   interactive setup with `rclone --config <recovery-config-path> config`
   and use that same isolated config path in every command.
2. Create a Google Drive remote named `gdrive` using the original desktop
   client ID and secret. Select `drive.file` scope and authorize in the
   browser with the original Google account. Keep the new OAuth tokens in the
   isolated config.
3. Create a crypt remote named `gdrive_crypt` targeting
   `gdrive:SmartBudgetSite/backups-encrypted`. Set filename encryption to
   `standard` and directory name encryption to `true`. Enter both original
   encryption passwords in the interactive setup. Preserve the existing
   production encryption parameters. [rclone Drive configuration](https://rclone.org/drive/) · [rclone crypt configuration](https://rclone.org/crypt/)
4. List the automated archives through the crypt remote and select an
   available archive. Download it to the private recovery directory and
   compare its SHA-256 with an independently recorded reference if one is
   available for that archive.

```powershell
$recoveryDir = "C:\path\to\private\recovery"
$recoveryConfig = Join-Path $recoveryDir "rclone-recovery.conf"
rclone --config $recoveryConfig lsf gdrive_crypt:postgresql-automated --files-only
$archive = Read-Host "Enter an available archive filename from the listing"
$download = Join-Path $recoveryDir $archive
rclone --config $recoveryConfig copyto "gdrive_crypt:postgresql-automated/$archive" $download
Get-FileHash -Algorithm SHA256 -LiteralPath $download
```

On 2026-11-26, this isolated setup listed existing encrypted objects, decrypted
the filenames, and accessed all five automated archives without copying VPS
configuration or OAuth tokens. The archive
`smartbudget-auto-20261124T182037355263Z.dump` matched the independently
verified SHA-256
`6f1f438274b96ae26a1b5ada38bb3f1ce1d54338a57181482104ea31ff98214b`.
The filename and checksum are historical verification evidence. Retention
will eventually remove that archive. The owner removed the temporary
configuration and downloaded archive.

Independent reference hashes are currently retained for selected archives
only, so a later download may lack a reference for an independent SHA-256
comparison. Before publishing each completed backup, the job reads back the
decrypted upload and compares its SHA-256 with the local archive. rclone crypt
separately authenticates the encrypted data as it decrypts it.

Keep secrets out of command arguments and reports. Perform any database restore
against an isolated target and remove the recovery artifacts when finished.

### 2026-12-21 Recovery Readiness review

- Vultr Backup History showed two available weekly backups dated December 7
  and 14, automatic backups enabled, Monday 17:00 UTC schedule, next backup
  December 21 17:00 UTC, and Restore actions. No restore was executed.
- Owner confirmed an independently accessible backup of KeePassXC and the
  RU/EN SmartBudget v1.0 release archives on Google Drive. No inspection of
  KeePassXC contents or new comparison of product archive bytes was performed;
  retain the previously verified release artifact evidence.
- The owner created and uploaded
  `smartbudget-config-20261221T151245Z.tar.gz` to the existing encrypted
  rclone remote's `configuration` directory, separate from PostgreSQL
  automated retention. The archive contained current `app.env`,
  `compose.env`, five heartbeat curl configurations and the matching
  SmartBudget systemd unit/drop-in paths. The decrypted remote read-back SHA-256
  matched the local archive:
  `614a3a3d9214a0dcefc6929223ab0fcfd4a9c3a47cb05e47f3395feb8916599d`.
  Temporary local staging was removed by the backup command. No config
  contents or credentials were printed, and no service was restarted.
- After successful verification and explicit owner approval, nine exact
  historical environment file copies were deleted. A subsequent inventory
  confirmed only the seven current files in `/etc/smartbudget`.
- Keep a verified encrypted configuration archive independently of the VPS;
  refresh it after material production configuration or unit changes, using
  the existing crypt remote, restricted temporary staging, explicit current
  file selection and read-back SHA-256 verification. Do not copy obsolete
  environment backups, publish config contents, or put secrets in Git.
  The earlier independently reconstructed Windows rclone procedure provides
  the recovery access route. Do not apply database backup pruning to the
  configuration directory.
- The owner accepted the existing weekly VPS backup coverage of private
  feedback attachments for the current workload. Attachments created after
  the last usable VPS backup may be lost even if their database rows survive
  through a newer PostgreSQL restore. No independent attachment backup or
  new backup automation is required under this decision.
- Recovery Readiness was completed for the agreed evidence-based scope.
  Full infrastructure recovery, independent configuration restore and actual
  attachment restore were not performed; availability of backup material is
  not proof that a complete VPS restore will succeed.

### Remaining OPS-001 obligations

- Scheduled backup operation, local and off-site retention and pruning, and
  scheduled heartbeat availability were verified on 2026-12-19. Persistent
  catch-up after downtime remains open.
- Verify production failure monitoring and commercial plan eligibility.
  Heartbeat URL rotation was explicitly removed as a release obligation by the
  owner accepting residual risk; it was not performed.
- Recovery material availability and verified configuration backup are covered
  by the December 21 review above. Full infrastructure restore was not
  rehearsed; the owner accepted the bounded review without a destructive
  recovery drill or new independent attachment backup.

## Codex pytest validation environment

Codex pytest runs must keep temporary and cache data outside the repository.
Use these locations:

```text
C:\Users\Admin\AppData\Local\SmartBudgetSite\pytest-temp\<task-name>
C:\Users\Admin\AppData\Local\SmartBudgetSite\pytest-cache
```

Replace `<task-name>` with a short task-specific name. Every focused or full
Codex validation command must specify both locations:

```powershell
python -m pytest [test paths] `
  --basetemp="C:\Users\Admin\AppData\Local\SmartBudgetSite\pytest-temp\<task-name>" `
  -o cache_dir="C:\Users\Admin\AppData\Local\SmartBudgetSite\pytest-cache"
```

The task-specific basetemp directory may be removed after validation. The shared
external pytest cache may be retained between runs. Repository-local
`.codex-pytest-*` directories are a configuration error and must not be created.

## Alembic (database migrations)
```
# Show current applied migration (version in DB)
alembic current

# Show full migration history
alembic history

# Generate new migration based on model changes
alembic revision --autogenerate -m "message"

# Apply all pending migrations (upgrade DB to latest state)
alembic upgrade head

# Rollback last migration (use carefully)
alembic downgrade -1
```

## Docker (PostgreSQL)
```
# Start containers in background
docker compose up -d

# Stop containers
docker compose down

# Stop and REMOVE volumes (⚠️ will delete database data)
docker compose down -v
```

## PostgreSQL checks
```
-- List all tables in public schema
SELECT schemaname, tablename
FROM pg_catalog.pg_tables
WHERE schemaname = 'public'
ORDER BY tablename;

-- Check current database and user
SELECT current_database(), current_user;
```

## Notes
* Keep all committed Alembic migration files in alembic/versions (this is your DB history).
* Do NOT delete migrations unless you clearly understand consequences.
* Delete temporary/debug scripts (like check_db.py) before commit.

## Environment variables rule

- For normal local development, use `.env` only. Clear inherited `ENV_FILE`
  and `DATABASE_URL` process overrides before startup because process
  environment values take precedence over the file. The legacy review
  configuration is retired and must not be selected; see the
  [retired review-environment policy](#retired-visual-only-uiux-review-environment-do-not-use).
  Restrict access to local files with credentials, keep them out of Git, and
  document variables in `.env.example` with example values only.
- For production, follow the
  [runtime-file contract](#runtime-and-configuration-contract). Its restricted
  Compose and application files supply production secrets outside Git and the
  image. Keep deployment credentials, provider secrets, and signing keys in
  their approved server-owned configuration.

## Configuration completion rule

Use `.env.production.example` for Compose-owned hostname, app environment
file path, and PostgreSQL bootstrap inputs. Compose supplies the production
mode, bind address and port, Caddy peer and persistent upload path. Use
`.env.production.app.example` for application-owned settings. Reuse the
existing populated production files during recovery. The production Admin
token is independent of the development token and is stored separately.

| Application group | Production inputs and activation |
| --- | --- |
| Base and Admin | Non-superuser `DATABASE_URL`, production `ADMIN_TOKEN`, `SECRET_KEY`, HTTPS `PUBLIC_BASE_URL`, and enabled application rate limiting. |
| R2 | `R2_ACCOUNT_ID`, `R2_ACCESS_KEY_ID`, `R2_SECRET_ACCESS_KEY`, and `R2_BUCKET_NAME`. Release prefix and upload size have code defaults. |
| Lava.top | Checkout API key and a separate webhook secret. Offer mappings are database configuration. API base and recovery limits have code defaults. |
| Calendly | Personal access token, approved consultation event type URI, and webhook signing secret. Capacity limit and warning threshold have code defaults. |
| Resend | API key, verified sender email and name, and webhook signing secret. The purchase-email switch enables delivery. |
| Operational notifications | SMTP host, port, TLS, credentials and Admin recipient where used. Telegram requires a bot token and chat ID. Alert and reminder switches default off. Enable only with the required transports, jobs, and monitoring validated. |
| Seller and customer delivery | Localized seller address, shared contact phone, approved policy publication date, and download TTL and attempt limits. Optional settings and defaults are commented in the template. |

The owner approved `DOWNLOAD_TOKEN_TTL_HOURS=24` for production and verified
that value in the running app on 2026-11-29. It matches the code default and
the 24-hour wording in the RU/EN FAQ, purchase emails, and refund policy.
[Recovery procedure](#production-recovery-and-commercial-catalog-transfer)

Whenever a setting is introduced:

- add it to `.env.example` with a placeholder;
- add it to the active local development `.env`;
- determine whether deployment documentation and production environment
  variables must also be updated.

A configuration change is not complete until the example and active development
configuration are updated. Secrets, tokens, credentials, and provider signing
secrets must never be committed or accepted from request input.

G15-A Seller Information uses `SELLER_ADDRESS_RU` and `SELLER_ADDRESS_EN`
for the localized representations of the same complete geographical address,
and `SELLER_CONTACT_PHONE` for the shared contact telephone. Add the
owner-supplied values securely to the application's release environment,
outside version control. All three settings must contain non-blank text for
`/legal/seller-information` and the neutral footer link to appear. Incomplete
configuration hides the footer link and yields HTTP 404 on direct requests.
Keep development values empty or fictional and verify both languages and the
footer link after configuring the release environment.

G15-B uses `REFUND_POLICY_PUBLICATION_DATE` for the public policy's displayed
last-updated date. Keep it blank until the approved publication rollout and
the [publication prerequisites](release_readiness.md#refund--cancellation-policy-and-consent--mandatory-pre-sale-gate)
are satisfied. At rollout, set the approved date as `YYYY-MM-DD` in the
release environment. A configured date makes the policy available immediately
when the seller details are complete, even if the date is in the future.
Invalid non-blank dates fail Settings validation. With a blank date or
incomplete seller details, `/legal/refund-policy` returns HTTP 404 and its
footer link is hidden. After configuring publication, verify the date, both
languages, and the Refund Request, Legal Information and Feedback links.

`BUNDLE_CHECKOUT_ENABLED` defaults to `false`. Keep it false for the first
public release. It controls new public product-plus-consultation purchases.
Product-only and standalone consultation checkout use separate Sales and
payments. Reconciliation, fulfillment, email and refunds for existing Sales
continue under their original composition. Production reactivation requires
explicit owner approval and provider, refund, regression and operational
validation before enabling the setting.

Purchase-email delivery is controlled by
`PURCHASE_EMAIL_DELIVERY_ENABLED`. When enabled, `RESEND_API_KEY`,
`MAIL_FROM_EMAIL`, `MAIL_FROM_NAME`, and an absolute server-owned
`PUBLIC_BASE_URL` are required at startup. `PUBLIC_BASE_URL` owns customer
download and consultation link construction. Keep delivery disabled in local
environments unless a deliberate provider send is intended. Automated tests
always use fake transports.

When `LAVA_TOP_API_KEY` is configured in production, `PUBLIC_BASE_URL` must be
the HTTPS origin served by `SMARTBUDGET_HOST`, regardless of the email switch.
For example, `SMARTBUDGET_HOST=shop.example.test` uses
`PUBLIC_BASE_URL=https://shop.example.test`. A root slash and explicit port
443 are accepted. The URL must omit credentials, query strings, and fragments.
Each final return URL must fit Lava.top's 512-character limit. Local development
can use an HTTP base URL. Checkout omits the return fields when the local base
URL is HTTP or unset.

`PRODUCT_RELEASE_MAX_UPLOAD_BYTES` owns the application-level administrative
release archive limit. Its default and production value are 52,428,800 bytes
(50 MiB), and the value must remain strictly positive. The inclusive limit is
enforced while size and SHA-256 metadata are calculated in bounded 1 MiB chunks;
larger archives receive HTTP 413 before storage upload or database persistence.

The deployment reverse proxy must set its request-body limit slightly above the
50 MiB application file limit to allow multipart overhead. This perimeter limit
is not configured in the current repository. Without it, Starlette can receive
and temporarily spool the complete multipart body before the application-level
release check runs, even though the route no longer buffers the complete archive
in process memory.

## Capability URL protection

The public download and consultation booking paths contain bearer capabilities:

```text
/download/{token}
/consultation/book/{token}
```

Every response for these path families, including errors and redirects, uses:

```text
Cache-Control: private, no-store, max-age=0
Pragma: no-cache
Expires: 0
Referrer-Policy: no-referrer
```

Uvicorn access logging remains enabled, but its configured filter removes every
query string and replaces download and booking token segments with
`[REDACTED]`, including capability paths embedded literally or percent-encoded
inside another request target. Application code must not log raw capability
tokens, full capability URLs, raw request targets, signed R2 URLs, or redirect
`Location` values. SQLAlchemy hides bound parameters globally so database
exceptions do not disclose token lookup values.

Signed R2 GET responses specify `private, no-store, max-age=0` and an already
expired response date while retaining the configured short TTL and attachment
content disposition.

The production Docker Caddyfile leaves HTTP access logging disabled and
excludes HTTP and upstream request error logs. It does not cache responses.
The deployed reverse proxy and any CDN must:

- disable access logging for both capability route families;
- avoid request-line, URI, query-string, and Referer values in related error
  logging;
- bypass all proxy and CDN caching for capability routes;
- avoid exporting signed R2 query strings into general operational logs.

Release-environment validation must confirm those perimeter rules and actual
provider behavior. Future customer emails may contain capability links only as
the required delivery context; email click tracking and provider link rewriting
must be disabled for them.

## Rate limiting and trusted client identity

`RATE_LIMIT_ENABLED` defaults to `true` and cannot be `false` in production.
`RATE_LIMIT_MAX_IDENTITIES` defaults to 10,000 and must be positive. It bounds
application identities and separately bounds perimeter policy/IP buckets.
Thresholds are version-controlled. Both limiters are process-local.

Initial production must run exactly one application worker. Multi-worker
production is unsupported until a shared atomic limiter backend is approved.
Restarting the process resets application and perimeter counters. Application
rate limiting remains mandatory.

Both native checkout forms also rely on the same single worker for
[single-use checkout attempts](architecture/commerce_and_delivery.md#checkout-form-attempts).
A worker restart or deployment invalidates open forms. Customers can reopen
checkout to continue after checking the outcome of any previous submission.

Application policies:

| Boundary | Application policy |
|---|---|
| `POST /v1/feedback` | 5/15 min and 20/24 h per client IP |
| `POST /v1/check-purchase` | 12/10 min per IP and 10/60 min per normalized-email HMAC |
| Product and standalone consultation checkout POST | Shared 8/10 min per client IP |
| download GET | 60/15 min per IP and 30/15 min per capability HMAC |
| download POST | 10/15 min per IP and 5/15 min per capability HMAC |
| unsupported download methods | 10/15 min per IP and 5/15 min per capability HMAC |
| consultation booking GET | 60/15 min per IP and 30/15 min per capability HMAC |
| consultation Share POST | 10/15 min per IP and 5/15 min per capability HMAC |
| unsupported booking methods | 10/15 min per IP and 5/15 min per capability HMAC |
| admin authentication | shared 5/15 min per IP across login and invalid-cookie access |
| Calendly pre-verification | 120/min per IP |
| Calendly post-verification | 300/5 min provider-wide and 10/3 min per signature HMAC |
| Lava.top pre-verification | 120/min per IP |
| Lava.top post-verification | 300/5 min provider-wide |

Caddy uses `forward_auth` for the nine groups below. They share a global
rolling limit of 3,000 admissions per 60 seconds. Each group also has an
independent per-client token bucket, initially full to the listed burst and
refilled at the listed rate. IPv4 uses `/32` and IPv6 uses `/64`.

| Boundary | Per minute | Burst |
|---|---:|---:|
| `POST /v1/feedback` | 10 | 5 |
| `POST /v1/check-purchase` | 30 | 10 |
| `GET /download/{token}` family | 120 | 20 |
| `POST /download/{token}` family | 30 | 10 |
| `/consultation/book/{token}` family | 120 | 20 |
| `POST /admin/login` | 20 | 5 |
| Generic Admin | 120 | 20 |
| `POST /v1/webhooks/calendly` | 300 | 100 |
| `POST /v1/webhooks/lava-top/payment-result` | 300 | 100 |

Generic Admin covers `/admin` and `/admin/*` except the separate login POST.
It also covers `GET /v1/feedback/recent`, `PATCH /v1/feedback/{feedback_id}/resolve`,
`GET` and `POST /products/{product_id}/releases/new`,
`GET /products/{product_id}/releases`, and
`POST /products/{product_id}/releases/{release_id}/publish`.

Ordinary public pages, static assets, and healthchecks skip perimeter checks.
Caddy rejects public requests to the authorization endpoint. Its internal
request preserves `Host` for TrustedHost and supplies the socket client IP,
scheme, and fixed policy name. It omits the original URI, query, body, and
other client headers. FastAPI checks the saved TCP peer and hashes the
validated client IP. The authorization request consumes perimeter quota only.
An admitted original request still runs through the application policies.

Perimeter denials return HTTP 429 and an integer `Retry-After`. Limiter
failure or exhausted storage returns HTTP 503. The middleware rejects
malformed, missing, or ambiguous forwarding values from the trusted peer with
HTTP 400. Caddy stops forwarding if authorization fails. Capability quota
denials and limiter errors retain the SEC-009 cache and referrer headers.

The application limiter uses the validated ASGI `request.client.host`.
It never parses `Forwarded` or `X-Forwarded-For`. IPv4 is canonicalized normally
and IPv6 is grouped by `/64`, then the identity is HMAC-protected before storage.
Local `python run.py` explicitly disables proxy-header interpretation.
Production must:

- trust forwarded headers only from exact proxy peers or controlled sockets;
- never use a wildcard trusted-proxy setting;
- overwrite or remove incoming `Forwarded` and `X-Forwarded-*` values;
- prevent public traffic from reaching Uvicorn directly;
- keep the application worker count at exactly one.

Application and webhook 429 responses use
`{"detail":"Too many requests. Please try again later."}`. HTML routes use a
localized non-redirecting page. All 429 responses include integer
`Retry-After`; capability responses additionally retain the SEC-009 cache and
referrer headers.

Rate-limit logs contain only policy name, method, route template, identity kind,
retry duration, safe status, and provider name when applicable. Only the first
rejection for a policy/key/window is logged. Raw IPs, capability tokens,
purchase references, emails, credentials, cookies, webhook signatures, signed
URLs, request targets, queries, and HMAC keys are forbidden.

Release-environment validation must confirm both quota layers, the global cap,
HTTP 429 and `Retry-After` through Caddy, trusted-header handling, internal
endpoint isolation, the one-worker process model, and continued SEC-009
logging/cache behavior.

## Feedback attachment reconciliation

Feedback attachments use private local storage below `UPLOAD_DIR/feedback`.
Database rows contain relative `feedback/<random-name>.<extension>` keys, not
physical filesystem paths.

Run non-destructive reconciliation with:

```bash
python scripts/reconcile_feedback_attachments.py
```

This reports database rows whose files are missing, filesystem files without a
matching attachment row, unsafe persisted keys, and unsafe filesystem entries.
It does not mutate database rows or files.

To delete only validated generated orphan files below the feedback storage root,
run:

```bash
python scripts/reconcile_feedback_attachments.py --delete-orphans
```

The deletion flag never removes database rows, repairs missing rows, or deletes
outside the validated feedback root. Review the read-only report before using
the flag. Reconciliation is founder-operated and does not run at application
startup.

## Product release reconciliation

Run the founder-operated, non-destructive R2/database comparison with:

```bash
python scripts/reconcile_product_releases.py
```

The report covers database rows with missing objects, object size or SHA-256
mismatches, orphaned objects under the managed release prefix, unexpected
legacy keys, and inspection failures. Output uses short key digests rather than
raw object keys. It does not mutate R2 or the database.

The reconciliation command checks ownership against its connected database.
Before using deletion mode, verify candidates against the authoritative
production release metadata. Restrict local review cleanup to a test-only
prefix that contains no production-owned objects, including the transferred
Gate 2 archives. [Commercial catalog ownership](#commercial-catalog-ownership)

After reviewing the report, deletion of eligible stale orphans may be requested:

```bash
python scripts/reconcile_product_releases.py --delete-orphans
```

Deletion applies only to current-format opaque release keys older than the
configured minimum age (24 hours by default). The command rolls back any
ambient database transaction and rechecks ownership immediately before every
delete. It skips objects referenced by the connected database and leaves
database rows intact. The command runs on demand. A failed or uncertain delete
remains reported for manual follow-up.

After the [Gate 2 review reset](release_readiness.md#gate-2--review-productrelease-artifact-replacement),
independent verification confirmed zero `ProductRelease` references for both old
review objects. The owner confirmed targeted manual deletion of both through
the Cloudflare R2 Dashboard without using `--delete-orphans`.

## Product checkout configuration

Use the protected product Admin workflow for normal Lava.top checkout setup:

1. Create the Product with its initial active price, normally using
   `in_development` until its remaining commerce configuration is complete.
2. Upload and publish an active `ProductRelease` through the release Admin
   workflow.
3. Open the Product's Edit page and create or update its explicit `lava_top`
   external Offer ID. Price-by-request Offer IDs may be shared by multiple
   Products.
4. Review the informational missing-prerequisite list. When price, release, and
   provider mapping are present, set the Product to `in_sale` through the normal
   product form.
5. Return to the Edit page and verify `Checkout ready: Yes` before exercising
   public checkout.

The Admin provider form does not call Lava.top or validate the Offer ID
remotely. It does not create mappings automatically during Product creation and
does not change Product status. The existing founder-operated CLI remains a
fallback when the Admin UI is unavailable:

```powershell
.\.venv\Scripts\python.exe .\scripts\set_payment_provider_offer.py `
  --product-slug <exact-product-slug> `
  --provider lava_top `
  --external-offer-id <lava-offer-id>
```

Public checkout continues to resolve the exact active price, active release,
and Product/provider mapping server-side and fails closed when configuration is
missing.

When an HTTPS public base is configured, checkout supplies all three Lava.top
return URLs with the persisted purchase language. The result page uses only
the exact returned `invoiceId` to read one payment status from the existing
provider/invoice index. Missing, malformed, or ambiguous identifiers skip the
database lookup. Browser `status` is ignored. The result has `no-store` and
`no-referrer`, and the language switch carries only `lang`. Access logging
continues to omit the query string.

Mocked checkout and local browser regressions cover the implemented return
flow. Release validation still needs the real hosted success, failure, and
cancellation behaviors and a refresh after authoritative confirmation. Verify
the customer journey under REL-001 in the deployed HTTPS environment.

## G13D-1 purchase delivery monitoring

After applying Alembic migrations, run one pass from the repository root
using the configured interpreter and database:

```powershell
.\.venv\Scripts\python.exe -m scripts.monitor_purchase_delivery
```

Exit code 0 means the scan committed, including when it found incidents.
Standard output contains JSON counts for paid Sales scanned, open, opened and
resolved incidents, and open incidents by rule and severity. An operational
failure exits 1 and prints a sanitized JSON error to standard error. The scan
writes only monitoring incidents and makes no provider calls. Development and
review test Sales can produce expected incidents.

Detection depends on when this command runs. Five-minute stall warnings plus
scan cadence and execution time determine detection latency. The
[approved G13D architecture](architecture/commerce_and_delivery.md#purchase-delivery-monitoring-g13d)
covers scheduled monitoring, Lava.top polling, Resend webhook delivery events,
safe recovery, critical alerts, and the external heartbeat. Lava.top recovery
has a separate one-pass command. Scheduled execution and subsequent
integration remain open.

## G13D-2a Lava.top payment recovery

After migrating PostgreSQL, run one pass with the server-owned Lava.top
configuration:

```powershell
.\.venv\Scripts\python.exe -m scripts.recover_lava_top_payments
```

The first lookup is due five minutes after Sale creation. After `NEW` or
`IN_PROGRESS`, check again in five minutes before age one hour, 15 minutes
from one hour to 24 hours, one hour from 24 hours to seven days, and one day
from seven days onward while aged individual recovery is enabled. Age alone
never changes payment state.

`LAVA_TOP_RECOVERY_MAX_LOOKUPS` defaults to 20.
`LAVA_TOP_RECOVERY_REQUEST_WINDOW_SECONDS` defaults to 120 and limits when new
lookups can start. An in-flight request can finish after that window. Each
pass reserves four slots for Sales aged 24 hours or more at the default
budget, with unused capacity shared between age groups. It processes the
earliest due invoices within each group. HTTP 429 stops the pass and persists
a provider-wide cooldown using `Retry-After` or 15 minutes when unavailable.
Timeouts and provider outages stop the pass and back off globally for
5, 10, 20, then up to 30 minutes.

Exit code 0 returns aggregate JSON for due, processed and deferred lookups by
age, plus sanitized outcome counts. An overlapping invocation skips the pass
and reports `already_running`. An operational failure exits 1 and returns a
sanitized JSON error. Parked invoices stay pending and are excluded from the
automatic due count. Find their internal Sale IDs and review reasons with
this read-only query, then use Sales Admin and the manual verification path:

```sql
SELECT r.sale_id, r.last_checked_at, r.last_outcome
FROM lava_top_payment_recovery AS r
JOIN sales AS s ON s.id = r.sale_id
WHERE s.payment_status = 'pending' AND r.next_check_at IS NULL
ORDER BY r.last_checked_at;
```

The 30-minute detection SLO applies to actively monitored recent purchases
when provider evidence is available and polling capacity is sufficient. Aged
invoices use best-effort detection. Backlogs, provider cooldowns and pauses
for operator review can extend latency. Lava.top Recovery completed a scheduled
production run. Live recovery validation remains open.

### WQ-023 daily Lava.top reconciliation

The same recovery systemd pair runs both paths. The app setting
`LAVA_TOP_BATCH_MODE` defaults to `disabled` and runs the existing individual
schedule. `validate` adds daily reconciliation and retains aged individual
polling. Set `active` after the release gate's staged validation and explicit
owner approval. It suppresses ordinary individual polling of pending Sales
aged 24 hours or more while a successful checkpoint is less than 48 hours
behind and the last batch attempt has no error. A stale or missing checkpoint,
or a recorded batch failure, restores bounded aged polling on the next pass.
An active provider-wide cooldown still pauses all requests. Manual
reconciliation and the webhook remain available.

Set `LAVA_TOP_BATCH_START_DATE` to an explicit first UTC day, after checking
which historical SmartBudgetSite payments the initial pass must cover. For
the approved production dataset this is December 4, 2026. Cover any earlier
unreconciled SmartBudgetSite payment windows before final activation. The
first enabled execution persists the chosen start. Changing the environment
value afterwards does not move the stored start or checkpoint. Configure
`LAVA_TOP_BATCH_CONTROL_INVOICE`, `LAVA_TOP_BATCH_CONTROL_CREATED_AT` and
`LAVA_TOP_BATCH_CONTROL_EXECUTED_AT` using an independently verified historical
completed invoice and exact timezone-aware timestamps. The creation and
execution windows are disjoint, centered on those timestamps, with a radius
of up to one minute. Select a different independently verified control if the
old control becomes unavailable. Replace all three values together and run
the read-only check again. Keep the existing checkpoint during replacement.

After migrating to `1f52ddcbfa73`, set `validate` and run the local or deployed
command from the configured app environment. The first command checks the
control and first or next window without applying payments or moving recovery
state. The second runs the existing recovery pass, including the batch when due.

```powershell
.\.venv\Scripts\python.exe -m scripts.recover_lava_top_payments --check-list
.\.venv\Scripts\python.exe -m scripts.recover_lava_top_payments
```

Inspect the JSON `batch` result and the stored checkpoint. The upper boundary
is a closed UTC day at midnight. In steady state one new day is reconciled
daily. After a missed run or outage, each subsequent pass can complete one
additional historical day until caught up. Each window rereads one prior day
of execution time without reading before the stored start. Both endpoints are
accepted during validation and repeat observations are safe. Delays beyond
the overlap, provider retention and consistent ordering across pages remain
provider limitations.

The request budget and deadline are shared with individual polling. When a
batch is due, individual work can start during the first half of the usual
deadline and uses up to half the lookup slots. The batch gets the remaining
slots, including unused individual slots. The enabled mode requires at least
five slots. The batch uses 20 records per page and checks the deadline before
each request and each payment. An in-flight provider or email request can
finish after the deadline. Incomplete pages, request budget exhaustion and
contract faults leave the checkpoint in place. If a valid window consistently
exceeds the configured request budget, keep fallback coverage and review the
bounded budget against observed page volume and provider limits. Once the
provider is healthy, a normal pass resumes from the stored checkpoint.

An unexpected processing or persistence failure rolls back the failed
transaction and records `processing_failed` in a separate transaction.
Earlier committed payments are preserved. If the failure marker cannot be
saved, the batch exits unsuccessfully with `failure_state_unavailable`.
Automatic fallback on the next pass depends on the durable marker or a stale
or missing checkpoint. If the database cannot record the failure, use
`validate` or `disabled` to restore aged polling once database access returns.

Use read-only SQL in the authorized operator environment to inspect progress,
open diagnostics and sanitized evidence. Keep invoice IDs in the operator
environment. Alert payloads contain the incident and condition only.

```sql
SELECT start_at, completed_through, last_attempt_at, last_success_at,
       last_error, provider_failure_streak
FROM lava_top_batch_checkpoint;

SELECT id, provider, condition, first_detected_at, last_observed_at
FROM provider_recovery_incidents WHERE resolved_at IS NULL;

SELECT invoice_id, condition, sale_id, executed_at, amount, currency,
       first_observed_at, last_observed_at
FROM lava_top_batch_evidence WHERE reviewed_at IS NULL
ORDER BY first_observed_at;
```

`missing_control` means the control could not be found in its expected
execution window. `semantic_contract_violation` means the control was found
in its creation window or returned with a different execution time. A response
contract fault, three provider outage observations, or 48 hours without
progress on a due checkpoint opens a deduplicated provider incident. A valid
window resolves those faults. For unknown ownership or conflicting evidence,
independently verify the invoice and mark its exact evidence row as reviewed
by setting `reviewed_at`. The next enabled pass resolves the episode only
when all rows for that condition are reviewed. Repeated observations of the
same evidence do not reopen it. New or changed evidence remains reviewable.

To roll back aged suppression immediately while leaving batch diagnostics
available, return to `validate`. To pause the batch as well, use `disabled`.
Apply the app environment change through the usual deployment procedure. Retain
the migration and checkpoint for resumption. A schema downgrade refuses to
discard any recorded checkpoint, evidence or provider incident history.

## G13D-2b Resend webhook operations

The externally verified Resend Forge configuration for `neocitrix.com` has
domain status **Verified** and Forge status **Ready**. Sending is enabled and
receiving is disabled. The sending region is Ireland (`eu-west-1`). The
Return-Path is `mail.neocitrix.com`, with CNAME `mail` pointing to
`send.forge.rmta.net`, proxy mode **DNS Only**, and TTL **Auto**. The existing
production API key remains at **Sending access**. No further DNS or Forge
changes are required. Ireland is the sending region. Resend stores webhook
payloads, message content, delivery logs and account records in the US.
See [Resend's GDPR and data storage policy](https://resend.com/security/gdpr/).

The production endpoint is registered. Reuse it for live delivery validation
when the owner resumes ingress. For a new installation, register it through
Resend Dashboard using the [approved event subscription and signing requirements](architecture/commerce_and_delivery.md#g13d-2b-resend-webhook-delivery-monitoring).
The endpoint is `POST /v1/webhooks/resend`. Set the dedicated
`RESEND_WEBHOOK_SIGNING_SECRET` in server-owned configuration. The application
limits requests to 64 KiB and applies a dedicated 120 requests per minute
per-client-IP policy. It acknowledges authenticated events after their receipts
commit, including malformed or unsupported events recorded without payloads.
Use the Dashboard for endpoint management, delivery history and manual replay.
Webhook event history and replay are limited to the account's plan retention
window.
Resend retries failed webhook deliveries. If Resend disables the endpoint,
restore it and re-enable it in the Dashboard before replaying events. Do not
create or use a Full Access key for management or replay. See
[Resend's retry and replay documentation](https://resend.com/docs/webhooks/retries-and-replays).

Resend delivery monitoring uses webhooks. During release validation, verify
live webhook delivery and the Dashboard fallback separately from the
Better Stack scheduled-job heartbeat.

Use the existing monitoring pass to surface deferred confirmation after five
minutes and remove receipts at 90 days from first receipt. Resolve a reviewed
operator-required incident with:

```powershell
.\.venv\Scripts\python.exe -m scripts.resolve_purchase_delivery_incident --incident-id 42 --operator ops --reason "Reviewed provider history" --confirm
```

Use an operator identifier and a reason free of customer data, protected URLs
and tokens. This command records the resolution and leaves email state intact.
Before rollout, review unresolved pre-tag sends. Retrying one with the new tag
can produce an idempotency conflict and require operator reconciliation under
the existing stable-key policy.

## G13D-2c purchase email recovery

Apply the Alembic migration, then use the configured PostgreSQL environment
and interpreter from the repository root:

```powershell
.\.venv\Scripts\python.exe -m scripts.recover_purchase_emails --dry-run
.\.venv\Scripts\python.exe -m scripts.recover_purchase_emails
```

The dry run reports candidates without contacting Resend or changing delivery
state. It previews sending eligibility even when delivery is disabled and
reports the configured sending state. A live pass can still escalate expired
ambiguity while sending is disabled. Exit 0 prints sanitized JSON with due,
selected, deferred and processed counts and outcomes. An overlapping
invocation reports `already_running`. Operational failure exits 1 with a
sanitized error.

`PURCHASE_EMAIL_RECOVERY_PENDING_DELAY_MINUTES` defaults to five minutes.
Each pass selects at most 20 deliveries. It prioritizes expired ambiguity,
then orders by the oldest attempt or creation timestamp and delivery ID.
Retries wait at least ten minutes and use the existing three-attempt ceiling
for automatic recovery. The 23-hour ambiguity boundary applies regardless
of attempts remaining. Explicit operator authorization remains available
through the existing protected flow and emits a sanitized authorization log.

The production Purchase Email Recovery service and timer are installed. Manual
systemd activation succeeded. Verify scheduled execution, live recovery, and
external monitoring before public sales.

## G13D-3 operational monitoring target

G13D-3a implements the PostgreSQL outbox. G13D-3b adds the one-pass
Alert Dispatcher, which invokes materialization itself. The four G13D-3c pairs
are installed in production. On 2026-12-06, migration `d70fa8bc2194` and the
updated app were deployed. The existing Alert Dispatcher timer remained active,
and scheduled runs completed successfully. The Feedback pass reported
`status=completed` with zero selected and attempted rows. This verifies scheduled
runtime invocation and empty-queue handling only. No production test Feedback
was created and no real Telegram/SMTP notification was sent; live business-event
delivery and external monitoring remain open. [Production job evidence](#production-operational-job-evidence)

```powershell
.\.venv\Scripts\python.exe -m scripts.dispatch_purchase_alerts --dry-run
```

Dry-run inspects existing outbox candidates without writing or sending. Live
dispatch uses the same command without `--dry-run` and requires
`PURCHASE_ALERT_DELIVERY_ENABLED=true`, which defaults to false. Telegram uses
`TELEGRAM_BOT_TOKEN` and `TELEGRAM_CHAT_ID`. SMTP uses the existing
`MAIL_SMTP_*` settings, `MAIL_FROM_EMAIL`, and `ADMIN_NOTIFICATION_EMAIL`.
SMTP alert delivery requires STARTTLS with certificate and hostname verification.
The command runs independent bounded passes for urgent Feedback, purchase
delivery incidents, and consultation capacity, in that order. Apply migration
`d70fa8bc2194` before running the updated application and dispatcher. Urgent
Feedback uses the same delivery flag and channel settings. Its aggregate
results appear under `feedback`, including in `--dry-run` output. Dry runs
select due entries without claiming or sending them. Timeouts can be ambiguous,
so a subsequent retry or fallback can deliver a duplicate.

### G13D-3c systemd unit templates

The four pairs are in [deploy/systemd](../deploy/systemd). Calendar times are UTC.

| Job | Unit stem | Interval and offset | Start timeout |
| --- | --- | --- | --- |
| Incident Scanner | `smartbudget-incident-scanner` | Every 5 minutes at :00, starting at minute 0 | 60 seconds |
| Lava.top Recovery | `smartbudget-lava-top-recovery` | Every 5 minutes at :00, starting at minute 1 | 240 seconds |
| Purchase Email Recovery | `smartbudget-purchase-email-recovery` | Every 5 minutes at :00, starting at minute 2 | 300 seconds |
| Alert Dispatcher | `smartbudget-alert-dispatcher` | Every minute at :30 | 600 seconds |

The scanner is database-only. Lava.top recovery stops initiating lookups after
at most 120 seconds and can still finish a lookup and fulfillment with initial
email dispatch. Email recovery can attempt 20 sends per pass. Each Alert
Dispatcher invocation can process up to five Feedback messages, 20 purchase
delivery incidents, and five capacity episodes. It attempts each due channel
at most once per item per pass, including SMTP setup, authentication, and
message submission. The unit timeout bounds the full invocation.
Network timeouts apply to individual operations. Validate these initial budgets
under deployed load, particularly when a pass can exceed its interval.

Each timer activates its matching oneshot. A running service is not started
again by its timer. `Restart=no` leaves the next activation to the calendar,
and `Persistent=false` prevents replay of calendar ticks missed while the timer
was inactive. Offsets separate start times, while different jobs may still
run concurrently. Each service has a 15-second stop timeout.

For a new installation or reinstallation, resolve these placeholders in each
`.service.in`, then save it with the `.service` suffix. The `.timer` files need
no substitution.

| Placeholder | Deployment value |
| --- | --- |
| `@JOB_USER@` | Host service account authorized to run the chosen job command |
| `@JOB_WORKING_DIRECTORY@` | Absolute host directory from which the job command runs |
| `@PYTHON_COMMAND@` | Absolute Python executable for a host deployment, or the approved absolute container execution command and arguments through the container's Python executable |

Preserve the `-m scripts.…` suffix and use systemd command quoting. The
container option must run in the chosen application context and propagate
exit status and termination so timeout cleanup cannot leave a detached job.
For a new deployment, define how the job receives server-owned settings,
how application and database readiness are established, and what dependencies
the rendered unit needs. Keep secrets outside unit files and Git. The
production app image includes the existing Python job modules. Compose
starts no job timers.

Before a new installation, verify the selected runtime, account access,
working directory, migrated PostgreSQL database, and provider settings.
Run `systemd-analyze verify` on the rendered services and matching timers and
`systemd-analyze calendar` on each calendar expression. In an isolated release
validation environment, exercise safe CLI invocations and validate active-run
non-overlap, timeouts, and the next timer activation after failure or reboot.
Email recovery and alert dispatch support `--dry-run`. The scanner writes
incidents and Lava.top recovery has no dry run, so use a disposable database
and mocked provider transport for those checks.

For a new installation or reinstallation, install the verified pairs, reload
systemd, and enable the timers after prerequisites and operational safeguards
are in place. Use `systemctl list-timers`, `systemctl status`, and
`journalctl -u` to check activation, exit codes, and sanitized CLI summaries.
For failed or missed
runs, check readiness, runtime permissions, configured delivery switches,
the service timeout, and the next calendar activation. The templates keep
the existing CLI safety switches and send stdout and stderr to the journal.

Stagger the scheduled runs, prevent overlapping executions of each job, and
keep their failures independent. Use Better Stack for external scheduled-job
heartbeats and a separate check for public HTTP/HTTPS availability. Verify
that missed-job and availability failures can be detected even when the local
Alert Dispatcher is unavailable.

Measure execution duration, last successful execution, failed, missed, and
overlapping executions, due and deferred work counts, backlog size and oldest
item age, retry and provider-error outcomes, and notification delivery
failures. Record execution outcomes and sanitized diagnostics.

| Surface | Required measurements |
| --- | --- |
| VPS | CPU, RAM and swap, free disk space, disk I/O and I/O wait |
| PostgreSQL | Active connections, long-running queries, locks and deadlocks, database growth |
| Public application | External HTTP/HTTPS availability, response latency, HTTP 5xx errors |

Use the [verified Vultr monitoring and pre-deployment baseline](#vultr-monitoring-and-pre-deployment-baseline)
as a starting point. Select additional tools and production thresholds during
REL-002 using the deployed environment and observed workload. Previously
discussed CPU, RAM, and disk thresholds are provisional examples.

### Production operational job evidence

As of 2026-12-01, eight operational systemd service/timer pairs are installed from
the repository templates. Services execute in the existing production app
container with bounded in-container timeouts. Seven jobs completed successfully
through scheduled execution. They were Incident Scanner, Lava.top Recovery,
Alert Dispatcher, Calendly Share Revocation, Refund Request Alerts, Refund Receipt
Recovery, and Refund Request Reminders. Purchase Email Recovery completed
successfully through manual systemd activation. All eight runs exited with code
zero in 3–4 seconds. The existing PostgreSQL backup timer brings the installed
total to nine. A scheduled Purchase Email Recovery run, real business-event delivery,
and external Better Stack monitoring for the new jobs remain open. The
2026-12-06 Feedback alert deployment and scheduled dispatcher evidence are
recorded below.

Production Telegram and SMTP transport tests succeeded. All four operational
notification flags are enabled in production.

- `PURCHASE_ALERT_DELIVERY_ENABLED`
- `CONSULTATION_CAPACITY_ALERT_DELIVERY_ENABLED`
- `REFUND_REQUEST_ALERT_DELIVERY_ENABLED`
- `REFUND_REQUEST_REMINDER_DELIVERY_ENABLED`

`CONSULTATION_CAPACITY_LIMIT` is 4 and
`CONSULTATION_CAPACITY_WARNING_THRESHOLD` is 3. Seller information is configured
and `REFUND_POLICY_PUBLICATION_DATE` is `2026-12-01`. Verify the legal pages and
pre-payment links during controlled release validation.

The observed production VPS baseline was 2 vCPU and 3.8 GiB RAM, with 3.1 GiB
available RAM, negligible swap usage, and 57 GiB available disk space. There was
no sustained CPU or I/O pressure. The observed baseline requires no scaling.

#### 2026-12-06 Feedback alert deployment evidence

The owner deployed application revision
`cfaa8ea4e5580d4cdc3a5ab121bdb4a23c12a1b8` after a successful pre-deployment
PostgreSQL backup. Alembic advanced from `9f3b1a7c2d84` to
`d70fa8bc2194`; the new `feedback_notifications` table existed and contained
zero rows at verification. The app container was replaced and became healthy.
The PostgreSQL and Caddy container IDs did not change.

The internal `/v1/health` endpoint returned HTTP 200. Public `/products`
returned HTTP 308 to `/`, and the final root response returned HTTP 200 with
the Products catalogue. `smartbudget-alert-dispatcher.timer` was active. Its
scheduled invocations from 17:55:30 to 18:04:30 UTC completed with exit status
zero; the Feedback pass returned `status=completed`,
`selected_feedback=0`, and `attempted=0`. The running app reported
`PURCHASE_ALERT_DELIVERY_ENABLED=True`.

No production test Feedback record was created and no real Telegram or SMTP
notification was sent. The deployment and scheduled empty-queue processing
are verified; live Feedback notification delivery and fallback are not.

#### 2026-12-07 Feedback Support Workspace deployment evidence

The owner verified a fast-forward-only update from
`cfaa8ea4e5580d4cdc3a5ab121bdb4a23c12a1b8` to
`f5f8dbccb4adf63d3144609877cb4c676a7e70a6`. The production checkout was clean
and synchronized with `origin/main`. The read-only [legacy-category
check](#feedback-classification-pre-deployment-check) found zero rows in
`feedback_messages`. The rollout required no historical Feedback migration
or record deletion.

The pre-deployment PostgreSQL backup completed at 14:48:52 UTC and produced
`smartbudget-auto-20261207T144832362016Z.dump`. The backup service and
heartbeat exited successfully. The job reported `local_pruned=1` and
`remote_pruned=1`.

The application image built successfully. Alembic current in the database
and head in the new image both matched `d70fa8bc2194`, so the deployment
required no schema migration. The replacement application container became
healthy. PostgreSQL remained healthy, and Caddy stayed running. Neither
PostgreSQL nor Caddy was restarted.

The smoke checks returned HTTP 200 for `/v1/health`, `/` and `/feedback`.
See the [workspace closeout](current_state.md#feedback-purchase-and-download-support-workspace-closeout)
for the owner’s production browser observations and the scope of deferred
live validation.

#### 2026-12-08 checkout and payment reconciliation deployment evidence

The production checkout fast-forwarded from
`f5f8dbccb4adf63d3144609877cb4c676a7e70a6` to
`44449dfa74e4da65380cdfaa60e8741f414b75cd` with a clean working tree.
The pre-deployment PostgreSQL backup completed at 19:17:10 UTC:
`smartbudget-auto-20261208T191649995039Z.dump`, with successful service status
and `local_pruned=1`, `remote_pruned=1`. The app image built and Alembic
upgraded `d70fa8bc2194` to `1f52ddcbfa73`. The replacement app became healthy;
PostgreSQL and Caddy were not restarted. Public smoke checks returned HTTP 200
for `/v1/health`, `/`, `/products`, `/consultations`, `/faq` and `/feedback`.

The read-only batch preview validated the December 4 UTC window and two
completed invoices using the existing paid Sale 3 as the historical control.
The first reconciliation in temporary `validate` mode returned `completed`,
`already_paid=1`, `already_refunded=1`, three requests and `aged_polling=true`.
The durable checkpoint reached December 5 00:00 UTC at 19:23:19 UTC with no
error. Sales 1, 2 and 5 remained pending, Sale 3 paid and Sale 4 refunded.
Counts remained one download entitlement, one consultation entitlement and two
purchase-email delivery records. Review evidence, provider incidents and
provider notifications were all empty.

The production app environment was backed up with restricted permissions at
`/etc/smartbudget/app.env.pre-batch-20261208T192636Z.bak` before persisting
`validate`, start date December 4, and the verified control values. The app
was recreated and healthy; its loaded batch mode and control configuration
were confirmed. The protected configuration backup was retained until activation
was verified. Do not copy configuration backup contents into documentation or
logs.

The existing five-minute recovery timer completed an automatic historical
catch-up pass at 19:31:09 UTC: three requests, one already-paid and one
already-refunded outcome, `aged_polling=true`, and checkpoint December 6
00:00 UTC. No new timer was installed. See the
[production visual evidence](current_state.md#checkout-and-download-ux-hardening).

#### 2026-12-09 daily reconciliation activation evidence

The existing timer completed catch-up at 19:36 and 19:41 UTC on December 8,
advancing through December 7 and December 8 00:00 UTC respectively. At
00:01:06 UTC on December 9 the scheduled daily pass completed with three
requests, `aged_polling=true`, and checkpoint December 9 00:00 UTC. A read-only
check confirmed `last_error` null, zero provider failure streak, unchanged
Sales 1, 2 and 5 pending, Sale 3 paid and Sale 4 refunded, one download
entitlement, one consultation entitlement and two purchase-email delivery
records. Batch evidence, provider incidents and notifications remained empty.
Stage C passed.

With explicit owner approval, only `LAVA_TOP_BATCH_MODE` was changed from
`validate` to `active` in `/etc/smartbudget/app.env`. The app alone was
recreated and became healthy; its runtime setting confirmed `active`. The
scheduled 16:21:03 UTC pass returned `aged_polling=false`, batch `not_due`,
zero due or processed individual lookups, and overall `completed`. Systemd
reported successful completion at 16:21:04 UTC. Stage D passed. With separate
owner approval the temporary `app.env.pre-batch-20261208T192636Z.bak` was
removed and the live configuration was confirmed to retain `active`.
Rollback remains a mode change to `validate` followed by app recreation;
retain the checkpoint. Live late-payment recovery and actual provider-incident
notification delivery remain externally unverified. See the completed
[activation gate](release_readiness.md#wq-023-lavatop-batch-activation-gate).

#### 2026-12-13 production application deployment evidence

Production moved from `44449dfa74e4da65380cdfaa60e8741f414b75cd` to
`1813a8f3b9ec8f4503eb85eacf11b029bcd7e37f`. The image at that checkpoint was
`sha256:ba34122f4016382b3703dea0ce48ce3879de60227355491899238fa01a74b935`.
The previous app image was retained as
`smartbudget-production-app:rollback-44449dfa`.

The pre-deployment backup `smartbudget-auto-20261213T123620910404Z.dump`
completed successfully at 12:36:41 UTC with exit status 0, `local_pruned=1`,
and `remote_pruned=1`. Operational timers were paused, running jobs drained,
and the app stopped before the final database checks and migrations. The
pre-cutover checks found zero unfinished purchase email deliveries, zero
unresolved Calendly Share claims, and the required cancellation notification
configuration present.

Alembic applied `1f52ddcbfa73` → `57bd2a6e804f` → `ca1679e50cf2` →
`d24bc8f741e6` and verified `d24bc8f741e6` as the final revision. The app was
recreated successfully. PostgreSQL and Caddy continued running through the
cutover. The running app confirmed
`CONSULTATION_CANCELLATION_ALERT_DELIVERY_ENABLED=true` and
`LAVA_TOP_BATCH_MODE=active`. All nine timers were registered and scheduled
after deployment.

Public checks returned HTTP 200 for `/v1/health`, `/`, `/products`,
`/consultations`, `/faq`, and `/feedback`. The Alert Dispatcher completed its
`consultation_cancellation` pass at 12:42:13 and 12:42:33 UTC, each with zero
selected notifications and zero attempted deliveries.

Post-deployment checks found three pending Sales, one paid Sale, one refunded
Sale, one download entitlement, one consultation entitlement, two sent
purchase email deliveries, and zero cancellation notifications. The observed
commercial counts and payment statuses were stable across the deployment.

Infrastructure and operational deployment validation passed. The
[release validation boundary](release_readiness.md#2026-12-13-deployment-validation-boundary)
tracks the remaining customer-journey evidence.

#### 2026-12-13 WQ-024 deployment evidence

Production subsequently moved from `1813a8f3b9ec8f4503eb85eacf11b029bcd7e37f`
to `3c05347ec6cca28b508d543b9d12eafc103fa9f1`. The running image was verified
as `sha256:46ba3e7bcc5a2048e3da20bd1c80020aa14bdf05c64454c41749cc55ba115320`.
The previous image was retained as
`smartbudget-production-app:rollback-1813a8f`.

No additional database backup was taken for this app-only cutover: the
same-day pre-deployment archive had been verified locally and off-site,
the observed commercial counts were unchanged, and no schema migration
was required. No configuration or systemd unit changes were made. All
nine timers were paused, jobs drained, and only the app was recreated.
PostgreSQL and Caddy continued running. All nine timers resumed and the
app was healthy.

All six public endpoints (`/v1/health`, `/`, `/products`, `/consultations`,
`/faq`, `/feedback`) returned HTTP 200. Alembic remained at
`d24bc8f741e6`. Before and after deployment, the database checks found
one paid, three pending and one refunded Sale, two sent purchase email
deliveries, and zero open purchase delivery incidents. The running app
confirmed `PURCHASE_ALERT_DELIVERY_ENABLED=true`,
`CONSULTATION_CANCELLATION_ALERT_DELIVERY_ENABLED=true` and
`LAVA_TOP_BATCH_MODE=active`.

The Incident Scanner completed at 13:24:02 UTC (one paid Sale scanned,
zero opened or resolved incidents). The Alert Dispatcher completed at
13:24:05 UTC (zero selected incidents, zero attempted deliveries,
including an empty consultation cancellation pass).

Infrastructure and operational checks passed. No artificial production
incidents or dedicated paid validation transactions were created.
Live Share incident creation, recovery and notification delivery remain
unverified; see the [release validation boundary](release_readiness.md#2026-12-13-deployment-validation-boundary).

#### 2026-12-14 final release remediation deployment evidence

Production advanced from `3c05347ec6cca28b508d543b9d12eafc103fa9f1` to
`cf6e5853f392158419a4c909e877e672388c2e08`, matching GitHub `main`. The
working tree was clean. The deployment rebuilt and recreated only the FastAPI
application container. No application configuration or systemd unit changes
were made, and no Alembic migration was required; the database remained at
`d24bc8f741e6`.

The existing daily PostgreSQL archive
`smartbudget-auto-20261214T030000727498Z.dump` was present before deployment.
No additional backup was created for this app-only cutover; archive integrity
was not re-verified during this deployment session. PostgreSQL and Caddy
continued running. The app and database containers were healthy after cutover.

All nine systemd timers were paused before the app replacement. The eight
scheduled job services were not running at the pre-cutover check. Timers were
restarted by explicit unit names after systemd warned that a glob passed to
`systemctl start` would not load inactive units. Final verification confirmed
all nine timers active and no failed units. The post-resume Lava.top Recovery
run completed with exit status 0, `status=completed`, `due=0`,
`processed=0`, and a successful Better Stack heartbeat.

The public `/v1/health`, `/`, `/consultations`, `/faq`, and `/feedback`
endpoints returned HTTP 200. `/products` intentionally redirects with HTTP 308
to `/`, which renders the Products catalogue and returns HTTP 200; this matches
the route implementation. No purchase, payment, or refund was created during
the deployment.

This confirms the application deployment and infrastructure smoke checks only.
It does not close the outstanding live customer-journey checks or mandatory
release gates in the [release validation boundary](release_readiness.md#2026-12-13-deployment-validation-boundary).

#### 2026-12-20 SEO-001 deployment and public validation

The production checkout fast-forwarded from `cf6e585` to
`0aa2421c897879a3d63b0dfe0779150c5648d9ad` with a clean working tree.
The previous running app image was tagged
`smartbudget-production-app:rollback-cf6e585-20261220`. The daily archive
`smartbudget-auto-20261220T030000730750Z.dump` was present by filename;
no additional backup or archive integrity verification was performed.
The new app image built successfully. Alembic current and heads both
reported `d24bc8f741e6 (head)`; no migration was needed.

Nine active systemd timers were paused and their corresponding services
reported inactive before replacement. The app became healthy in 7.3 seconds;
PostgreSQL and Caddy container IDs were unchanged. All nine timers were
restarted and listed; no failed systemd units were reported. The immediate
timer output included some next-run values pending job completion; individual
post-resume job executions were not independently verified in this review.

Public HTTPS checks completed successfully:

- `/robots.txt` and `/sitemap.xml` returned 200. Robots advertised the
  configured absolute sitemap. Exactly 14 unique expected canonical URLs
  for seven available RU/EN content pages were listed.
- All 14 URLs returned 200 with correct language, localized title and
  description, self-canonical, reciprocal language links and social URL/image.
- Eleven representative non-indexable paths returned `X-Robots-Tag: noindex`:
  Admin login, denied Admin products (403), product checkout (200),
  product selection, payment result, synthetic invalid download and booking
  capabilities (404), Feedback, refund form, refund confirmation and API
  health. Payment result and invalid capabilities retained `no-store` and
  `no-referrer`. Admin and checkout omitted canonical and social metadata.
  Product selection retained its existing share preview. Checkout was
  opened only; no form was submitted or payment initiated.
- Favicon returned 200 and the Open Graph PNG returned 200 with dimensions
  1200 x 630. The owner verified the Russian catalogue preview in Telegram
  Saved Messages: localized title and description and the branded image.
  Search engine indexing and other social-platform rendering were not tested.

This closes the technical SEO-001 production review for the inspected scope.
No purchase, payment, refund or booking was created; no provider,
configuration, migration or systemd unit changes were made. Other release
gates remain independent.

### External monitoring provider

On 2026-11-26, the owner replaced Healthchecks.io with Better Stack for
external job heartbeats. Healthchecks.io registration and login emails did
not arrive across repeated attempts, including alternative registrations.
The owner sent a support request on 2026-11-24 and had received no response
when making the decision. The cause of the missing emails was unconfirmed.

The [production PostgreSQL backup heartbeat](#systemd-installation-and-monitoring)
is the first verified Better Stack integration.

#### 2026-12-18 operational monitoring review

Read-only Better Stack inspection confirmed five configured and Up heartbeats:
PostgreSQL Backup (24h + 1h grace), Lava.top Recovery (5m + 5m), Purchase
Email Recovery (5m + 10m), Incident Scanner (5m + 5m), and Alert Dispatcher
(1m + 15m). These are provider-side status observations, not proof of all nine
jobs, every scheduled execution, or failure notification delivery.
The public HTTPS status monitor uses GET every 180 seconds, verifies TLS,
and checks EU, US, Asia and Australia. Better Stack reported 100% availability,
zero downtime and zero incidents for 2026-12-14 through 2026-12-18. The reported
weighted response time averages for the last approximately 24 hours were 36 ms,
339 ms, 573 ms and 824 ms respectively.

Vultr Usage Graphs showed CPU around 17–18% with brief peaks near 20%, disk
operations and network graphs, and low monthly bandwidth usage. The owner
ran `uptime; free -h; df -h /; vmstat 1 5` on the production VPS: uptime 36 days,
load averages 0.06/0.04/0.05, 857 MiB RAM used of 3.8 GiB with 3.0 GiB
available, 780 KiB swap used, root filesystem 21% used (57 GB available), and
0–1% I/O wait over the sampled intervals.
A read-only PostgreSQL snapshot showed five other connections, zero active
queries, zero long-running queries (>30s), zero lock waits, zero recorded
deadlocks and a 10 MB database. These point-in-time diagnostics do not establish
continuous monitoring, growth trends, or production workload capacity limits.

The owner accepted the recommendation not to install an OpenTelemetry Collector
or add paid services solely for this review. Retain the existing monitoring and
native diagnostics; decide any additional continuous resource or database
monitoring only against observed risk and existing release obligations.
Failure-detection/alert delivery, monitoring coverage gaps (RAM, swap, free disk,
I/O wait, database trends and HTTP 5xx), and plan eligibility remain open where
not otherwise verified. No production configuration was changed.

The Telegram bot `@SmartBudgetOpsAlertBot` passed a local direct Bot API test.
The production Telegram and SMTP transport checks also passed. Live alert
delivery and fallback remain open. Keep the bot token and chat ID in
server-owned configuration and out of documentation and Git.

## G13 purchase email template cutover

On the legacy release, inspect unfinished deliveries using the target
environment's database.

```sql
SELECT id, sale_id, status, sending_started_at
FROM purchase_email_deliveries
WHERE status IN ('sending', 'reconciliation_required')
ORDER BY id;
```

Resolve any `sending` entries through the existing reconciliation process
before upgrading. Once the 23-hour window has elapsed, the existing Admin retry
action transitions an unresolved attempt to `reconciliation_required` without
contacting Resend. Leave those records subject to the existing explicit
provider reconciliation and resend authorization. An existing delivery keeps
its original idempotency key.

After reconciliation, stop application processes that can start email delivery
and repeat the query. With zero `sending` entries, apply migration
`eb63c5a92f10` and start the G13 application. The migration locks the delivery
table during the check and refuses to change the schema while a `sending`
entry exists. Apply the same operational check before rolling back the renderer.

Repeat this cutover procedure for migration `8c40f6a2e517` and the purchase
reference templates. Stop Sale creation and email workers before upgrading.
The migration backfills references and blocks upgrade while a delivery is
`sending`. On a populated database, keep the new schema and references
when recovering from an application deployment failure. Downgrade blocks
removal of assigned purchase references. Recovery code must still generate
references for new Sales because the column has no database default.

## G13B/G13C purchase access recovery

Apply Alembic revision `4a2d8c71ef36` before starting the updated web and
purchase-email workers. The revision refuses downgrade when recovery history
exists. Keep that history with the order data. If application rollback is
required after a recovery, disable purchase-email delivery in both environments
before running code that predates the recovery send guard.

On Admin Sale Detail, use the following procedure for a paid product-only Sale
with one product item and no refund operation:

1. Verify the original payment and the claimant's ownership independently
   using trusted payment-provider evidence. Match the provider payment ID
   and order details to the Sale. Treat the purchase reference and email as
   lookup details. Use the verification method and a short operational reason
   in Admin. Omit card details, identity documents, and capability links.
2. Use **Prepare recovery** with the corrected email if needed. This replaces
   the app download token, sets a fresh 24-hour window for the purchased
   release and saves the previous attempt summary. An original email still
   in `sending` must settle or reach reconciliation before preparation.
3. Check the recovery recipient and use **Send recovery email**. This uses
   the existing Resend settings and `PURCHASE_EMAIL_DELIVERY_ENABLED`.
   `accepted` records Resend acceptance. Check provider delivery separately.
   An ambiguous send can be retried only for the same recovery, within its
   safety window and while the grant is usable. A stalled send claim can be
   retried after its two-minute lease when those checks pass.
4. For `reconciliation_required`, inspect Resend using the available message
   ID, recovery correlation tag, recipient and attempt time. Record verified
   evidence in the support case and escalate unresolved cases. The workflow
   blocks replacement recovery while a send remains unresolved. G13D can
   still show incidents for the original delivery. Check the recovery status
   on Sale Detail and use the recovery-specific Resend evidence.

In production, verify the migration, both preparation paths, exact release
and attempt audit, old-token rejection, and separate Resend delivery and
original-retry suppression. Track evidence in the
[release checklist](release_readiness.md#g13c--reissue-download-access).

### Feedback Admin purchase support

Validate live support operations through genuine customer requests. The owner
excluded artificial production Feedback records created solely for validation.
The [workspace closeout](current_state.md#feedback-purchase-and-download-support-workspace-closeout)
tracks the deferred checks.

Open the case from Feedback Overview. Check the stored reference or search by
purchase email and confirm the intended Sale. Compare the displayed contact and
purchase email addresses before sending anything. The ordinary reply uses the
contact address. Purchase access recovery uses the Sale purchase email and
purchase language.

- Use [payment confirmation and reconciliation](#lavatop-payment-confirmation-and-reconciliation)
  for an unresolved payment. Verify the provider evidence independently before
  preparing recovery.
- Use [G13D monitoring](#g13d-1-purchase-delivery-monitoring) to investigate
  missing or inconsistent fulfillment. Use the existing Sale and incident
  procedures to reconcile it.
- If Resend acceptance is uncertain, use the reconciliation procedure above.
  Review the existing recovery before another send or preparation.
- Resolve or reopen the Feedback case manually after reviewing the outcome.

### Manual consultation support

For consultation-only or mixed Sales, independently verify the original payment
using provider evidence. Inspect the entitlement in `/admin/consultations`
and check the Calendly Share, any provisioning or revocation in progress, and the
actual booking or invitee state in Calendly. An existing booking capability or
Share keeps its own lifecycle when a customer reports an email correction.
Describe the actual access status to the customer.

Resolve the case individually through supported Admin and Calendly operations.
Use the [consultation cancellation procedure](#consultation-cancellation-in-admin-sale-detail)
when a cancellation or refund is appropriate. Escalate unresolved access,
Share, booking, or refund issues for operator review. Keep database changes
within supported operations and record only the needed provider reference and
outcome in the support case.

## Manual Lava.top checkout smoke test

The Lava.top checkout smoke command is a deliberate live-provider operation.
Running it creates a real Lava.top invoice and a corresponding SmartBudgetSite
`Sale`; it must be invoked manually and must not be included in automated test
or deployment startup commands.

Use an existing product, active release, active currency-specific catalog price,
and `PaymentProviderOffer` mapping:

```powershell
.\.venv\Scripts\python.exe .\scripts\smoke_lava_top_checkout.py `
  --product-slug smartbudget-int-standard `
  --customer-email <customer-email> `
  --currency EUR
```

The command does not accept an amount. It selects the exact active
`ProductPrice` for the requested currency, uses the existing payment services,
and prints only non-secret sale and invoice diagnostics. It never prints the
customer email, API key, hosted payment URL, request headers, or full provider
response.

### Lava.top payment confirmation and reconciliation

Configure two different server-owned secrets:

```dotenv
LAVA_TOP_API_KEY=<outbound API credential>
LAVA_TOP_WEBHOOK_SECRET=<dedicated inbound Payment-result key>
```

The inbound secret is configured as Lava.top's Payment-result webhook API key
and arrives in `X-Api-Key`; it must never equal the outbound API credential.
When outbound Lava.top checkout is enabled in production, application startup
fails if the inbound webhook secret is empty. The webhook URL is
`/v1/webhooks/lava-top/payment-result`. Do not log either key, raw webhook
payloads, customer data, or hosted payment URLs.

Lava.top may retry webhook delivery. For an unresolved invoice, inspect the
Payment-result webhook history in the Lava.top dashboard and resend the exact
event. Same-outcome replay is safe. HTTP 409 means the event needs operator
reconciliation; do not alter payment status manually in SQL.

For explicit server-to-server verification of one known Sale/invoice pair:

```powershell
.\.venv\Scripts\python.exe .\scripts\reconcile_lava_top_invoice.py `
  --sale-id <sale-id> `
  --external-payment-id <lava-invoice-id>
```

This command is the founder-operated fallback for a known invoice and a live
validation tool. It is not the normal automatic production completion path;
that path is the authenticated Payment-result webhook.

The command queries `GET /api/v2/invoices/{id}` with the outbound credential,
requires the returned invoice identity to match, and applies a terminal
`COMPLETED` or `FAILED` result through the same domain transaction used by the
webhook. `NEW` and `IN_PROGRESS` remain unresolved payment truth. After the
response identity and Sale snapshot are validated under the Sale lock, the
command commits only a provider-independent `non_terminal` observation and its
last-check timestamp, then reports that the invoice is not terminal. Repeating
the lookup safely refreshes that observation. Provider lookup, identity,
reconciliation, database, or commit failures do not record a successful check.

Live validation on 2026-08-10 used this command for two real 50 RUB Sales. Lava.top
reported Sale #6's invoice as terminal and successful; reconciliation changed
Sale #6 from pending to paid, created exactly one product
`DownloadEntitlement`, created no consultation entitlement, and returned
idempotent without duplicate fulfillment when repeated. Lava.top reported Sale
#5's invoice as non-terminal (`NEW`/`IN_PROGRESS` equivalent), so Sale #5
remained pending and no status was forced manually.

On 2026-08-11, the same explicit authoritative path successfully reconciled
real Sale #7. Its purchase email was sent through Resend, its protected product
access page opened, and its protected download completed successfully. This is
product-only manual reconciliation evidence; live automatic Lava.top webhook
delivery remains unvalidated pending public HTTPS.

On 2026-08-14, the same manual path reconciled real Sale #8 after Lava.top
reported its 100 RUB invoice as `COMPLETED` (50 RUB product plus 50 RUB
consultation). The Sale became paid with exactly one product entitlement and
one consultation entitlement available, the purchase email was sent, and both
protected access pages opened. This validated the bundle path without executing
a live webhook or a browser return from Lava.top.

Live Payment-result webhook delivery remains unvalidated. Public HTTPS
access to SmartBudgetSite opened for live validation on 2026-12-04, so public
reachability is no longer the blocker. Two real production payments on that
date resulted in confirmed provider payments and SmartBudgetSite customer
emails, but email delivery alone does not establish whether each payment was
processed by the webhook or by recovery processing. Inspect the exact invoices
in Lava.top Payment-result webhook history and confirm delivery evidence before
claiming live webhook validation. Use the existing idempotent resend/recovery
procedures only for an identified event or invoice; never force payment status
manually in SQL.

Interpret Admin payment state as follows:

- `paid`: authoritative success committed with complete item fulfillment;
- `failed`: authoritative provider failure for a formerly pending Sale;
- `pending`: no terminal provider result has been committed;
- `Awaiting payment`: a pending checkout less than 24 hours old with no
  recorded non-terminal observation or evidence requiring review.
- `No confirmed payment`: the equivalent neutral label for an older checkout.
- `Provider reported payment pending`: a manual check or the latest
  individual recovery outcome recorded a non-terminal provider response.
- `Review payment evidence`: an actionable individual recovery outcome for a
  pending Sale, or an unreviewed batch conflict linked to the exact Sale and
  Lava.top invoice.

The Sales list opens on **Paid or refunded**. Use **All records** for the full
history, an individual status for a narrower view, or **Needs payment review**
for Sale-linked exceptions. Email and product/service filters apply before
pagination. Classification reads persisted Sale evidence in every batch mode.
Provider-wide incidents, unmatched invoices, and batch checkpoints alone do
not add a Sale to that view. Use the existing manual verification controls
when investigating a specific invoice.

### Manual Lava.top full refund

Use only the protected Sales Admin workflow. SmartBudgetSite supports full-Sale
refunds only and does not call a Lava.top refund API.

The owner observed `Successful refund` in the authenticated Lava.top webhook
configuration UI on 2026-11-29. Payload, correlation identifiers, delivery
guarantees, and refund completion semantics remain unverified. Continue the
manual workflow and keep refund events unsubscribed from the existing
payment-result endpoint. The observation records provider capability.

Lava.top support confirms that only one refund is possible per provider
transaction; do not attempt a second provider refund. See the authoritative
[Lava.top refund contract](architecture/commerce_and_delivery.md#lavatop-mvp-contract)
for confirmed capabilities, settlement timing, and pending verification research.

1. Open the paid Sale and verify its exact amount, currency, provider, and
   external payment ID.
2. Select **Start refund** and accept the explicit acknowledgement. This creates
   one `pending` `RefundOperation`; it does not issue money or change the Sale
   from `paid`.
3. Use **Find this transaction in Lava.top** in the **Full refund** section.
   In Lava.top Sales, set the purchase date range and search for the customer’s
   email. Match the purchased items, purchase date, exact amount, and currency,
   then open the transaction and verify the available payment details. The
   tested Sales search did not match External Payment ID. Email or amount alone
   is insufficient. Manually refund the exact full Sale amount on the verified
   transaction and use the existing SmartBudgetSite operation.
4. Verify the amount and provider-side refund evidence in Lava.top. The observed
   `SENT` label is provider UI metadata, not a SmartBudgetSite lifecycle state
   and not proof of bank/card settlement.
5. Return to the Sale, accept **I verified the full refund in Lava.top.** and
   select **Confirm verified full refund**. This records `original_provider`,
   changes the Sale to `refunded`, and revokes future access atomically.
6. If the Admin reports a conflict or persistence error, do not edit SQL or
   start another refund. Preserve the provider evidence and investigate the
   existing Sale/refund operation.

### Manual alternative full refund

Apply Alembic revision `1c6ea8b50d37` before starting the updated application.
Legacy confirmations retain an unknown method. Downgrade across this revision
is blocked once a confirmation method has been recorded, which protects refund
history.

1. If Lava.top cannot process the required full refund, review the payment and
   confirm that the original provider has executed no refund for the Sale.
   Use the same pending full-Sale operation. Escalate conflicting evidence
   before transferring funds. Apply the existing
   [consultation disposition checks](#consultation-cancellation-in-admin-sale-detail)
   when the Sale includes a consultation.
2. Obtain the customer's explicit agreement to the alternative method.
   Complete and verify the exact full refund externally using the agreed
   phone-number or card-based method. Keep the agreement, execution evidence,
   and any payment details outside SmartBudgetSite.
3. In Admin Sale Detail, acknowledge the customer's agreement, verified
   execution of the full transfer, external evidence retention, and the
   absence of an executed original-provider refund. Select **Confirm
   alternative refund**. If the consultation verification exception applies,
   acknowledge it and select the consultation reason.
4. Verify that the operation shows **Alternative transfer** and the Sale
   shows `refunded`. This records verification of execution. Confirm any bank
   or card settlement separately.

Rehearse the protected Admin flow in the release environment up to the
confirmation step. Record verified execution and confirm the alternative
refund on the first genuine case.

### Refund request customer receipt recovery

Apply `24d760e4bc31` before deploying R53-3. Run
`python -m scripts.recover_refund_request_receipts --dry-run` for a read-only
count of up to 20 due receipts, or omit `--dry-run` for one live pass using
the existing customer SMTP settings. Live recovery uses a PostgreSQL advisory
lock. The installed `smartbudget-refund-receipt-recovery` timer runs each minute
at :15 UTC and triggered a successful production pass. Live receipt recovery
and external monitoring remain open.

After the initial attempt, temporary or ambiguous outcomes retry after
1, 2, 5, 15, 30 and 60 minutes, up to seven total attempts. Expired
two-minute sending leases are classified as ambiguous and enter the same
bounded retry schedule. Configuration and permanent failures stop retries.
The transport uses a five-second socket timeout and verifies the certificate
and hostname when STARTTLS is enabled. An ambiguous outcome may yield a
duplicate if SMTP accepted the message before acceptance was recorded.

Use the protected Refund Requests Admin list to review receipt status,
attempts, timestamps and sanitized failure classification. Investigate
failed receipts through the existing operator follow-up. SMTP acceptance
does not establish inbox delivery. Older requests have no receipt record.

### Refund request lifecycle

Apply Alembic revision `6e4f8c2a9b17` before starting R53-4A code. It adds
nullable UTC response and closure timestamps. Existing requests remain
`pending` with both timestamps empty. Downgrade is blocked once lifecycle
history exists.

In Admin Refund Requests, review the request status and its associated Sale
and Refund Operation. Use **Prepare email in Gmail** with the appropriate
draft. Drafts use the language chosen on the Refund Request. The processed
refund draft becomes available after internal confirmation and describes
execution separately from bank settlement. If a browser blocks the new tab,
use **open the draft in this tab**. Review the recipient, complete any
placeholders, and edit the message before sending it yourself.

After sending a substantive reply, return to Admin and use **Mark first
response sent**. Use **Close request** after completing the review and required
follow-up. The actions record attestations, and their timestamps remain
unchanged on replay. Keep request follow-up separate from Sale Detail refund
execution. Opening Gmail, confirming a Refund Operation, and sending the
automated receipt each leave the request lifecycle unchanged.

### Refund request deadline reminders

Apply revision `9f3b1a7c2d84` before starting the reminder job. The migration
adds a separate outbox without backfilling delivery history. Downgrade is
blocked once reminder history exists. The flag
`REFUND_REQUEST_REMINDER_DELIVERY_ENABLED` defaults to `false` and is enabled
in production.
Use `python -m scripts.dispatch_refund_request_reminders --dry-run` to
inspect up to 20 eligible requests without writing or sending. The live
one-pass command uses a PostgreSQL advisory lock and the existing operator
Telegram and administrative SMTP settings. The installed timer runs every
minute at :50 UTC and triggered a successful production pass. A pass selects up
to 20 requests and retires up to 20 old or expired cycles. Each selected
request allows at most one attempt per channel in that pass.

The job calculates each weekday slot from the request's UTC submission time.
After downtime it starts with the current eligible weekday slot and skips
unsent older cycles. After a definitive temporary rejection, retry at
1, 2, 5, 15, 30 and 60 minutes, up to seven attempts per channel within the
same cycle. Confirmed configuration or permanent failures stop that channel.
An ambiguous result or a two-minute expired send lease ends that cycle as
unconfirmed. Investigate ambiguous and failed outcomes in the journal and
durable outbox. The next eligible weekday cycle starts with Telegram.
The job rechecks status before each claim. A provider call already in flight
can finish after an operator records a response or closes the request.

During release validation, provision a dedicated
[Better Stack heartbeat](#external-monitoring-provider) with the timer
cadence and a grace period that covers the validated runtime. Configure
the release job wrapper to report success only
after a live run exits successfully with `status=completed`. Exclude dry runs,
disabled passes and lock skips from success heartbeats. Deliver missed or
failed heartbeat alerts independently of the app host and its dispatchers.
Verify detection by stopping the job in the validation environment.
Use journal and outbox outcomes separately to verify provider acceptance,
fallback, and backlog age. Live reminder delivery and external monitoring
validation remain open.

### Pre-release refund operations

`REFUND_REQUEST_ALERT_DELIVERY_ENABLED` defaults to `false` and controls
operator delivery only. Apply `ae416d0f278b` before deploying R53-2 code.
Earlier requests have no outbox rows and remain visible for operator review.
Run `python -m scripts.dispatch_refund_request_alerts --dry-run` to read due
counts without sending or mutating rows. Live one-pass mode uses the existing
Telegram and administrative SMTP settings and selects up to 20 requests.

The PostgreSQL advisory lock prevents overlapping live passes. An interrupted
claim becomes ambiguous after its two-minute lease. Each channel allows one
initial attempt and up to six retries at 1, 2, 5, 15, 30 and 60 minutes.
Configuration and permanent failures stop that channel immediately.
Confirmed transport acceptance suppresses future sends. An ambiguous outcome
can result in duplicate alerts if a provider accepted a send before its result
could be recorded. Review terminal failures in Admin.

The installed `smartbudget-refund-request-alerts` systemd units schedule one
pass each minute at :45 UTC and triggered a successful production pass.
Live alert delivery and external monitoring remain open.

Validate the implemented R42 refund and R53 request workflows in the release
environment before public sales. The [approved refund rules](architecture/commerce_and_delivery.md#approved-refund-rules-and-customer-requests-d4)
govern eligibility, amounts, item access and customer confirmations.

1. Record the customer request, acknowledge receipt, and provide the operator
   with backend-owned purchase context and the status of the voluntary deadline.
   R53-2 persists the notification obligation at intake and uses Telegram
   with administrative SMTP fallback. Track pending request age
   and failed delivery evidence. Apply the policy targets of 3 business days
   for initial response and normally 5 for review, counting Monday–Friday
   without holiday exclusions. Mandatory deadlines take precedence.
2. Prepare the exact full-Sale refund amount for the applicable separate
   purchase. For an exceptional or historical case, review applicable rights,
   original item amounts and provider evidence under the
   [first-release amendment](architecture/commerce_and_delivery.md#first-release-sales-model-amendment).
   Use the documented exception procedure when the existing full-Sale path
   cannot execute the required outcome.
3. Have the operator execute the refund manually through the
   [original provider](#manual-lavatop-full-refund) or the approved
   [alternative procedure](#manual-alternative-full-refund) when the provider
   cannot process it. Verify execution and apply the
   [consultation disposition safeguards](architecture/consultations.md#cancellation-and-refund-coordination)
   before confirming the internal outcome.
4. Record the evidence and follow-up. Use the approved recovery procedure for
   conflicting evidence or a later required refund that the original provider
   path cannot process.

`SENT` is evidence of provider-side processing. Final bank or card settlement
requires separate evidence. The public estimate is up to 10 business days
after processing, subject to the bank and method. Authoritative machine-readable refund verification
remains unconfirmed. Optional assisted tooling can be reviewed separately.

## Production VPS provisioning (2026-11-12)

### Status and infrastructure

A dedicated Vultr VPS was provisioned on 2026-11-12. The details below record
that initial infrastructure baseline. The owner later verified the private
application deployment described below.

- Provider: Vultr.
- Instance label: `SmartBudgetSite Production`.
- Hostname: `smartbudgetsite-prod`.
- Region: Amsterdam, Netherlands.
- Plan: Regular Cloud Compute, 2 vCPU, 4 GB RAM, 80 GB SSD.
- Operating system: Ubuntu 24.04 LTS.
- Automatic Vultr instance backups: enabled; restore not yet tested.
- Expected monthly infrastructure cost at provisioning: USD 24
  (USD 20 server + USD 4 backups).
- The production VPS is separate from the existing VPN server.

Infrastructure access details and credentials are stored privately in
KeePassXC and must not be committed to the repository.

### Vultr monitoring and pre-deployment baseline

Verified on 2026-11-12:

- Vultr Usage Graphs provide vCPU, Disk Operations, Network, and Monthly
  Bandwidth. CPU, disk, and network graphs appeared after refreshing the
  dashboard.
- Outage and Maintenance email notifications are enabled.
- Bandwidth email alerts are enabled at 75%, 90%, and 100%.
- Invoice email notification remains enabled.

The VPS measurements below were taken before application deployment.
Production sizing requires measurements under the deployed workload.

| Metric | Pre-deployment result |
| --- | --- |
| vCPU | 2 |
| Load average | 0.00 / 0.00 / 0.00 |
| RAM total | 3.8 GiB |
| RAM used | 434 MiB |
| RAM available | 3.4 GiB |
| Swap | 7.7 GiB, 0 used |
| Root filesystem | 75 GB, 12 GB used, 60 GB available (17%) |
| Running Docker containers | None reported by `docker ps` |
| System PostgreSQL service | Inactive |

### Verified initial configuration

The following checks and configuration steps were completed:

- `cloud-init status --long` reported `done` with no errors.
- The server's ED25519 SSH host fingerprint was independently
  verified through the Vultr console before the first SSH connection.
- The administrative user `andrey` was created.
- SSH public-key authentication for `andrey` was verified.
- `sudo` access was verified successfully.
- SSH hardening was configured through
  `/etc/ssh/sshd_config.d/00-smartbudget-hardening.conf`:
  - `PermitRootLogin no`
  - `PasswordAuthentication no`
  - `PubkeyAuthentication yes`
  - `KbdInteractiveAuthentication no`
- `sshd -t` passed and effective settings were checked with `sshd -T`.
- The SSH service was reloaded successfully and remained active.
- A fresh SSH connection as `andrey` succeeded after hardening.
- Original SSH configuration was backed up under
  `/root/ssh-hardening-backup/`.

### Network access

The Vultr Firewall group `SmartBudgetSite Production` restricts
inbound connections:

- TCP 22: allowed only from the existing VPN server's public
  egress address, `95.179.135.13/32`.
- TCP 80 and 443: allowed from all IPv4 addresses for future
  public HTTP/HTTPS service.
- Other unsolicited inbound traffic: blocked by the Vultr Firewall.
- PostgreSQL port 5432 is not publicly exposed.

The host-level firewall configuration has not yet been validated.

Administrative SSH access currently depends on the VPN egress IP.
If that IP changes or the VPN becomes unavailable, update the
Vultr Firewall rule through the Vultr control panel before
attempting a new SSH connection.

The Vultr web console is an alternative administrative access path.
Do not disable or alter emergency access without validating recovery.

### System updates

- Ubuntu package indexes were refreshed on 2026-11-12.
- Available security and system updates were installed.
- Kernel `6.8.0-149-generic` was installed through `apt-get full-upgrade`.
- The VPS was rebooted successfully.
- SSH connectivity as `andrey` was verified after the reboot.
- `uname -r` confirmed the running kernel is `6.8.0-149-generic`.
- `systemctl is-active ssh` returned `active`.
- `apt-get check` completed without dependency errors.
- Three packages were deferred by Ubuntu phased updates;
  no forced installation was attempted.

### Private deployment evidence and pending work

**2026-11-28 Stage 1 technical closeout, verified by the owner.**

- The clean production checkout was synchronized at
  `d76adb8e5e12f4f8b946966ac221aba5e558f503`. The deployed application image
  was built from `5c894f0` with digest
  `sha256:8bfad947193cd8ce807896e4596e74c07c7369b6b6899fc9af6d2ea8eb90c08d`.
  The subsequent IPAM fix changed Compose, tests, and documentation only.
  SEC-012 application controls and Lava.top Checkout Return Flow are deployed.
  The rollback image is `smartbudget-production-app:rollback-3168bdc`.
- FastAPI and PostgreSQL 16 were healthy. Alembic current and head both
  reported `9f3b1a7c2d84`, and `alembic check` reported `No new upgrade
  operations detected.` Application initialization and required security
  middleware were verified, including one Uvicorn worker,
  `--no-proxy-headers`, and enabled application rate limiting. Private HTTP
  smoke tests returned 200 for health and both RU and EN Landing pages, and
  400 for an invalid Host.
- The proxy bridge was recreated with subnet `172.30.192.0/28`, dynamic range
  `172.30.192.8/29`, and effective gateway `172.30.192.8`. The app received
  `172.30.192.9`. Caddy's intended `172.30.192.2` was free and matched the
  configured trusted peer. The host route check found no overlap. The database
  container ID, database network ID, app image, and persistent volume mounts
  stayed the same during recreation. Post-recreation checks verified app
  database access over the internal network, a writable upload directory,
  and HTTP health.
- Caddy stayed inactive. There were no HTTP/HTTPS host listeners or published
  app or database ports. The pre-deployment backup and retention evidence are
  recorded in the [OPS-001 runbook](#verified-production-automation-and-restore).

The subsequent [Stage 2 closeout](#controlled-https-deployment-evidence)
records activation and validation of the temporary allowlist. The following
work remains open:

- Remaining [OPS-001 checks](#remaining-ops-001-obligations), including
  catch-up and failure monitoring; see the later 2026-12-19 backup review.
- Deployment lifecycle verification for the subsequent rollout stages.
- First observed ACME renewal and deferred runtime perimeter validation; see
  the [2026-12-19 review](#public-production-perimeter-review-sec-012).
- Monitoring for other jobs and public availability, and full infrastructure
  recovery drills.
- End-to-end production payment and delivery validation.

Vultr instance backups alone are not considered sufficient evidence
of application/database recovery readiness.

### Controlled HTTPS deployment evidence

**2026-11-28 Stage 2 closeout, verified by the owner.** The production checkout
was at `8b62247d68c61ff4ee61c12e917a16634d735355` and the running application
image was built from `5c894f0`. A pre-deployment PostgreSQL backup, Compose
preflight, and Caddy configuration validation passed. Caddy 2.11.9 activated
with the operator VPN IPv4 `/32` allowlist. FastAPI and PostgreSQL remained
healthy throughout. The existing application image and schema were used.

- **Network and TLS.** The DNS A record was verified. There was no AAAA record
  or effective public IPv6 ingress. Caddy published IPv4 TCP 80 and 443 only.
  FastAPI, PostgreSQL, and Caddy administration were unreachable externally.
  Caddy's deployed address matched the application's trusted proxy peer. HTTP
  redirected to HTTPS with `308`. The VPN received `200` for the landing page
  and health endpoint. Let's Encrypt issued a certificate valid from
  2026-11-28 through 2027-02-26, with hostname and chain verified. Persistent
  Caddy data and configuration volumes, restart policy, and the read-only
  Caddyfile mount were verified. ACME renewal readiness was confirmed. The
  first actual renewal remains unobserved.
- **Access isolation.** From an independent non-allowlisted network, GET
  requests to landing, health, admin login, download, and consultation
  capability paths returned `403`. Ten GET and POST probes from the
  non-allowlisted production VPS returned `403` with spoofed forwarding
  headers. The owner accepted the combined evidence and approved omitting
  POST testing from a second independent external network. Checkout and all
  three provider webhooks remain restricted. The internal perimeter
  authorization endpoint returned `404` to an authorized external request.
- **Response protection.** Required security headers were verified. Download
  and consultation responses retained cache and referrer protection, and the
  payment result retained `no-store` and `no-referrer`. The tested Caddy `403`
  and application `429` responses preserved the applicable capability
  protection headers.
- **Rate limiting.** Production logs confirmed the two policy identifiers,
  real client IP attribution, and coalesced perimeter warnings. No synthetic
  capability tokens appeared in the inspected output. Runtime quota
  verification covered the two policies below. The other policies and the
  shared global quota remain outside this evidence.

  | Policy | Result | `Retry-After` |
  | --- | --- | --- |
  | Application `download_post_ip_15m` | 10 admitted, 11th returned `429`. Varying the spoofed client IP left the quota in effect. | 868 seconds |
  | Perimeter `perimeter_download_get` | 25 parallel requests, 20 admitted and 5 returned `429`. | 1 second |

- **Lava.top purchase isolation.** Price by request through API was enabled.
  The provider UI indicated that this mode prevents direct platform purchases.
  The anonymous storefront showed an empty product catalogue, and the direct
  product page offered no purchase action. Public tipping remained visible as
  a separate feature. The validation evidence cites the provider FAQ for
  payment-link validity of 15 minutes for USD and EUR and 24 hours for RUB.
  The owner confirmed that no real payment contracts were created in the
  preceding 24 hours. A complete provider-side contract inventory remains
  unverified. The checks ran without provider settings changes or real payments.

At Stage 2 closeout, controlled HTTPS was active behind the temporary
allowlist and provider webhook exceptions were disabled. The public activation
procedure and restrictive rollback point are documented in the
[controlled access runbook](#controlled-https-access-and-rollback).

### Public production perimeter review (SEC-012)

**2026-12-19 owner-verified review: completed with deferred validation.**
Read-only checks on the live public deployment recorded the following:

- HTTP GET to the public root returned `308` with an HTTPS Location; HTTPS
  GET to the root and `/v1/health` returned `200`. The tested HTTPS responses
  included HSTS `max-age=31536000`, `nosniff` and `DENY`. The root and health
  used `strict-origin-when-cross-origin`.
- GET `/payment/result` without an invoice ID returned `200` with
  `Cache-Control: no-store` and `Referrer-Policy: no-referrer`.
  External GET `/_internal/perimeter/check` returned `404`.
- Compose reported healthy app and database containers; only Caddy published
  host TCP ports 80 and 443. App port 4000, database port 5432, Caddy port
  2019 and UDP 443 were not published by Compose.
- Direct app loopback health requests returned `200` with both the loopback
  and configured production Host values, and `400` with an untrusted Host.
- The live app process command contained `--workers 1` and
  `--no-proxy-headers`. The configured trusted Caddy peer and the resolved
  Caddy container address both reported `172.30.192.2`.
- Caddy reported `Valid configuration` for the mounted Caddyfile. Two
  non-fatal warnings concerned explicit forwarding headers. Its Git blob SHA
  was `0b93a655d6281bfaa82c2445e45e36d5e2f06f8c`, matching
  `deploy/Caddyfile.prod` at repository revision `c99b38d`.
  This verifies the mounted file, not a separate inspection of the loaded
  in-memory configuration.

The owner accepted deferral of additional public runtime rate-limit verification
(including the shared global quota) and concurrent Payment Result requests as
non-blocking. The two Stage 2 quota checks above remain the existing runtime
evidence; the other policies, renewed forwarding-spoofing and capability
logging/route checks, and concurrency effects were not revalidated during
this review. Revisit on concrete signs of abuse, latency or database pressure
or in a separately approved controlled validation. No restart, configuration
change, load test or new payment was performed.

## Deployment and external integration validation

Before deploying the intended revision, verify production environment settings,
domain integration for the planned stage, startup checks, and operational logging.

For the next authorized session, follow the controlled opening and customer
journey sequence in
[release readiness](release_readiness.md#gate-4--production-deployment-and-live-integration-validation).
Keep ingress stopped outside the validation window. Use the completed
commercial recovery checks unless a concrete defect or changed prerequisite
warrants repeating them.

1. During the authorized product journey, verify customer download and check
   the archive contents against the approved final commercial release.
2. Use the registered production Calendly subscription. Verify delivery and
   capture a real `invitee.created` payload during an authorized consultation
   journey. Verify first-booking matching, replay and rescheduling. Validate
   cancellation and provider-side revocation in their separate release slices.

For separate R2 release workflow validation, reuse the production archive read
checks and prior test-artifact upload and persistence evidence. Validate
identical retry behavior, compensation after a forced database failure, and
read-only reconciliation against paginated production-like listings.

Use `current_state.md` to identify completed external validation and current
blockers. Test the existing implementation from the deployed environment before
introducing architecture changes or repeating local integration troubleshooting.

### Feedback classification pre-deployment check

Before deploying the category retirement to a database that may contain old
Feedback, run the check in an authorized read-only PostgreSQL session.
Record the date and counts. The production check for this rollout was completed
on 2026-12-07. See the [deployment
evidence](#2026-12-07-feedback-support-workspace-deployment-evidence).

```sql
BEGIN READ ONLY;
SELECT count(*) AS feedback_rows,
       count(*) FILTER (WHERE type = 'purchase_or_download_issue') AS legacy_rows
FROM feedback_messages;
COMMIT;
```

If any legacy rows exist, hold the category retirement for an owner decision
on their disposition. This release has no legacy reclassification or cleanup.

### Calendly Share configuration and recovery

Set `CALENDLY_CONSULTATION_EVENT_TYPE_URI` to the Calendly API URI of the
approved one-on-one Event Type. Configure `CALENDLY_PERSONAL_ACCESS_TOKEN` with
`shares:write` for creation, `shares:read` for recovery, `users:read` for
`/users/me`, and `scheduled_events:read` for Event and Invitee verification.
Calendly documents that `shares:write` includes `shares:read`. Event Type
discovery requires `event_types:read`. Webhook setup uses `webhooks:write`
and the event-family read scope. Set `CALENDLY_WEBHOOK_SIGNING_SECRET` for
transport verification. Keep `SECRET_KEY` stable across the lifetime of
outstanding signed Share URLs. Rotating it invalidates their correlation and
requires operational review before rollout.

R39-A persists the Share claim before contacting Calendly. Following a timeout
or failed local write, reopening the protected page and submitting again
attempts paginated recovery for the pinned Event Type and the exact name
`SmartBudget Consultation:<provisioning_reference>`. It does not issue another
create request. If no single valid Share
can be recovered, inspect the Share in the owning Calendly account and escalate
the unresolved claim. Do not clear it or create a replacement based only on
an empty search. Migration downgrade is supported before claims exist. It is
blocked once claim history exists to avoid losing Share ownership.

Verify live Share provisioning, signed tracking, timely booking, replay and
rescheduling after the local window in the release environment.

### Calendly Share provisioning incidents

`calendly_share_provisioning_failed` identifies an eligible paid booking POST
whose final Calendly Share provisioning or recovery failed. Alerts use the
existing `PURCHASE_ALERT_DELIVERY_ENABLED` setting and Alert Dispatcher, with
Telegram first and SMTP fallback. Use the alert's internal Sale and consultation
entitlement IDs to inspect the purchase and entitlement in Admin and check the
owning Calendly account. Keep booking capabilities and provider response data
out of operational notes and logs.

A later successful verified booking POST closes the episode, including reuse
of a valid stored Share. Further failures update the same open episode, and
the Incident Scanner leaves it open. Preserve unresolved claims for recovery.
When incident persistence fails, the customer still receives the generic
failure response and the app logs a sanitized recording error. Verify actual
production alert delivery during an applicable event following deployment.

### Final Calendly cancellation emails

Apply migration `57bd2a6e804f` before running the updated app and Alert
Dispatcher. Verify that the existing Calendly webhook subscription includes
both `invitee.created` and `invitee.canceled`. The app uses the existing
`scheduled_events:read` scope and webhook signature configuration.

The webhook uses `ADMIN_NOTIFICATION_EMAIL` to snapshot the cancellation
recipient. A first delivery for a verified final cancellation returns a
retryable HTTP 503 when the recipient address is missing or invalid. The
existing `scripts.dispatch_purchase_alerts`
command reports a separate `consultation_cancellation` pass. Sending is off by
default. Set `CONSULTATION_CANCELLATION_ALERT_DELIVERY_ENABLED=true` in the
application configuration available to the dispatcher to enable it. Set
`RESEND_API_KEY`, `MAIL_FROM_EMAIL`, and `MAIL_FROM_NAME` for the verified
Resend sender. The flag pauses delivery while the webhook continues to queue
verified final cancellations. `--dry-run` reports due rows without sending
or updating them.

The dispatcher commits a two-minute send lease before contacting Resend.
Retries use the original recipient and sender, the saved message details, and
the same `consultation-cancellation/<id>` idempotency key. A temporary or
ambiguous attempt retries with the existing Alert Dispatcher backoff. At 23
hours from the first unresolved ambiguous attempt, or on an idempotency
conflict, the dispatcher moves the row to `reconciliation_required` and stops
automatic sends. Review Resend history and the saved notification before
deciding whether delivery occurred. Retain the row for investigation and
webhook deduplication. The migration downgrade blocks while history exists.
Treat the outbox and the administrator email as customer data and keep message
contents out of operational logs.

During subsequent applicable customer journeys, verify one final cancellation
and one reschedule. Check that only the final cancellation produces one
accepted Resend message and that replaying its webhook creates no new row.
Use the details in the email to verify that the canceled event no longer blocks
availability. Google Calendar may retain the event with transparent availability
and a declined attendee. The owner accepts retaining that event. Remove it
manually if it still blocks availability or for deliberate calendar cleanup.
See the [deployment validation boundary](release_readiness.md#2026-12-13-deployment-validation-boundary).

### Calendly Share expiry revocation

`python -m scripts.revoke_calendly_shares --dry-run` selects due records
without writing to the database or contacting Calendly. Running without
`--dry-run` performs one bounded pass. The configured Calendly token needs
`shares:write` to delete and the Share listing and user scopes above to recover
unresolved claims or verify booking conflicts.

The installed `smartbudget-calendly-share-revocation` systemd units run every
minute at second 20 UTC and triggered a successful production pass. The
selection includes overdue records from missed ticks. Each pass
selects at most 20 rows and stops starting new rows after 40 seconds. Provider
requests use a five-second HTTP timeout. Local access expiry is exact, while
provider deletion can lag because of timer granularity, backlog or outages.

Review the journal summary and unresolved outcome on Admin Sale Detail. An
attempt starts with a durable retry time and backs off from one minute to one
hour. A longer provider `Retry-After` takes precedence. If a crash occurs after
DELETE, a later 404 stays unconfirmed. Check the owning Calendly account using
the persisted Share identity or exact provisioning marker. Do not infer
deletion from an empty listing. A verified provider-booked outcome stops
deletion attempts and requires booking reconciliation or operator review.
Compare `calendly_revoked_at` against `expires_at` to measure confirmed
provider revocation lag. A null confirmation time leaves the outcome unresolved.
Downgrade is allowed before attempts exist and preserves evidence by refusing
to downgrade after revocation work starts.

Validate a controlled unused Share DELETE, a provider booking race, and external
monitoring in the release environment.

### Consultation sales capacity

Alembic revision `8e21d4f6ab93` seeds the single PostgreSQL capacity row with
sales unsuspended. An absent or unreadable row closes new consultation checkout.
Before a downgrade across this revision, close new consultation checkout at
the deployment perimeter and preserve any state or alert history needed for
recovery. The downgrade drops both capacity tables.

`/admin/consultation-offers` shows the current workload and has persistent
suspend and resume controls. Resume removes the manual pause and leaves the
workload limit in effect.

The existing `smartbudget-alert-dispatcher` runs the capacity pass once per
activation through `python -m scripts.dispatch_purchase_alerts`. The command
reports its result under `consultation_capacity` and uses a separate session
from purchase delivery alerts. `--dry-run` checks for due outbox entries
without observing new episodes, writing, or sending.

Both channels use the existing Telegram and administrative SMTP settings.
Telegram is tried first when both channels are due. An unconfirmed Telegram
attempt leaves SMTP eligible. The two-minute send lease supports recovery
after interruption. Temporary and ambiguous outcomes back off by 1, 2, 5,
15, 30, and 60 minutes, with up to seven attempts per channel. Configuration
and permanent failures terminate that channel. An accepted send suppresses
further attempts for the episode. Ambiguous acceptance can still produce a
duplicate through retry or fallback.

Observation is periodic, so a crossing that begins and ends between samples
can go unreported. Public checkout evaluates current workload on each initiation.

#### Consultation Capacity Management production deployment checklist

Use steps 1–6 for new deployments or when the configuration changes. Production
has the configured thresholds and enabled alerts, and the Alert Dispatcher
completed a scheduled pass. Steps 7–9 still apply to live validation.

1. Confirm the intended capacity limit (default `4`) and warning threshold
   (default `3`). The warning threshold must be a positive integer below the
   limit.
2. Set identical `CONSULTATION_CAPACITY_LIMIT` and
   `CONSULTATION_CAPACITY_WARNING_THRESHOLD` values in the web and dispatcher
   environments.
3. Prepare and verify the existing [Telegram and administrative SMTP settings](#g13d-3-operational-monitoring-target),
   including the destinations and SMTP STARTTLS requirements.
4. Once both transports are ready, explicitly set
   `CONSULTATION_CAPACITY_ALERT_DELIVERY_ENABLED=true` in the dispatcher
   environment. The flag defaults to `false`.
5. Apply Alembic revision `8e21d4f6ab93` before starting the updated
   application or dispatcher.
6. Deploy or restart the application and alert dispatcher. Verify that the
   existing `smartbudget-alert-dispatcher.timer` is active and triggers a
   successful scheduled pass.
7. Verify the seeded capacity row, Admin suspend and resume, and persistence
   of a manual suspension across a restart. Check that RU/EN consultation
   checkout blocks at the limit and reopens below it. Confirm that a payment
   initiated before the limit was reached can still complete and grant the
   booking entitlement.
8. Verify live dispatch of both the warning and exhaustion alerts. Confirm
   Telegram delivery and use a controlled Telegram failure to verify that
   the alert reaches the administrative SMTP recipient.
9. Record production validation results, supporting evidence, and any
   remaining issues in the release readiness review.

### Consultation cancellation in Admin Sale Detail

A standalone consultation refund request permanently closes booking access.
Starting a founder-initiated full refund does the same for consultation
entitlements on that Sale. The revocation timer picks up unused Shares,
including those with time remaining in the original booking window.
If a meeting exists, use **Verify meeting and cancel if still upcoming**.
The action requires a configured `SECRET_KEY` and a fresh Sale Detail form.
Reload Sale Detail if the form expires. The button is disabled while the
request is processing, and the page reports the result when it returns.
Use the booking history, access closure, meeting disposition, and verification
time in the item details to interpret the outcome. Review refund request and
refund operation statuses separately in their Sale Detail sections.

The Calendly credential needs `scheduled_events:write` for cancellation and
the read scopes for Event, Invitee and Event Type verification. The page
distinguishes a cancellation verified after the request from verification of
an already cancelled meeting. For an unresolved or unrecorded check, review
the current evidence and retry after the displayed time if one is shown.
If the page reports a save error, verify the meeting in Calendly and reload
Sale Detail before retrying. Verification runs before any repeat cancellation.
Review unresolved ownership in the owning Calendly account and never target
a meeting by email alone.

An elapsed meeting with no outstanding successor is a verified provider
disposition. Review actual delivery and refund eligibility separately. When
provider verification is unavailable and a refund must proceed, acknowledge
the exception and record the reason without customer secrets. Always perform
and verify the refund manually in Lava.top. The confirmation stores the
reason and timestamp. Validate the live provider paths and race handling
before release.

See `current_state.md` for current priorities and blockers.

## Validation policy

Critical user-facing flows require automated browser validation where it is
appropriate and at least one real manual browser check before release. A
technically successful request or persisted record is not sufficient when the
rendered interface is incomplete, misleading, or unusable.

Manual browser checks validate the complete rendered experience, including:

- field and control completeness;
- conditional visibility and dynamic state transitions;
- polite announcement of progress and successful completion, prompt
  announcement and control association for errors, and cleanup of stale
  invalid state in both supported public locales;
- keyboard operation and focus behavior across asynchronous state changes;
- JavaScript initialization and error-free execution;
- the intended customer interaction from entry point through confirmation;
- behavior after a normal refresh with previously cached static assets.

Playwright is a development/test-only layer and is not a production runtime
dependency. Browser tests remain separate from ordinary pytest discovery, use
Chromium as the supported browser, and should capture page errors and console
errors while exercising dynamic behavior and critical journeys. The single
source for local Playwright setup and browser-test commands is
`../browser_tests/README.md`; do not duplicate those installation instructions
here. The ordinary non-browser suite uses the Codex pytest validation
environment and command options documented above.

Migration-sensitive behavior must also be validated against PostgreSQL through
Alembic. SQLite schemas created from SQLAlchemy metadata are useful for tests but
do not prove production schema parity. See `architecture/backend.md` for the
authoritative database-parity rule.

# Operational Reviews

## Sprint Closing Review

Purpose: capture everything that must survive beyond the current chat and
sprint.

The review covers:

- implemented functionality;
- architecture decisions;
- intentionally deferred decisions;
- technical debt;
- engineering observations;
- required documentation updates;
- required updates to `current_state.md`;
- required updates to the relevant architecture documents;
- preparation of the next sprint opening message.

Review every unresolved item in the external
`SmartBudgetSite — Working Queue`. Transfer only information that must survive
the sprint, using the authoritative-document classification and review process
defined in `../AGENTS.md`; do not promote the queue itself into repository
documentation. Remove an item from the Working Queue only after an independent
review confirms the repository change and the transfer is explicitly
confirmed. The queue should normally be empty when Sprint Closeout is complete.

Perform the Sprint Closing Review before the final commit of every sprint.

## Release Readiness Review

Purpose: verify that the product is genuinely ready for public release.

The owner authorized the first public commercial release on December 21, 2026
with a UTC cutoff of `2026-12-21T15:23:41Z`. The
[final decision](release_readiness.md#2026-12-21-final-release-closeout)
records accepted limitations of the original pre-release validation plan
below. The site now enters Operations & Maintenance: use the existing
monitoring, recovery, security and operator runbooks; validate remaining
exceptional cases upon demonstrated need or genuine applicable events.
Do not manufacture outages, payments or customer incidents for routine
closeout. For subsequent releases, choose focused validation based on changed
behavior and concrete risk rather than automatically repeating the full
initial launch checklist.

### Engineering

Review test results, migrations, documentation synchronization, security,
deployment readiness, logging, and monitoring.

### Product

Review feature completeness, UX, pricing, licensing, consultation flow, and
consistency with product positioning.

### Marketing

Review the landing page, screenshots, product descriptions, FAQ, and release
notes.

### Operations

Review payment-provider readiness, download delivery, support workflow, backup,
recovery, and production configuration.

Verify the [G13D-3 job schedules, measurements, and independent checks](#g13d-3-operational-monitoring-target),
bounded Lava.top polling, Resend webhook delivery and replay, safe recovery
and operator escalation, and independent SMTP and Telegram delivery. Validate
the 30-minute critical detection SLO
against observable evidence and record
provider visibility limits. Walk through refund intake, operator execution,
confirmation, and recovery.
Verify consultation capacity warnings, purchase availability at the approved
limit, and restoration of availability under the approved rules. Confirm
operators can handle routine work and exceptions without jeopardizing customer
obligations.

### Required end-to-end journeys

Before the first public release, manually execute every supported customer
journey end to end. Validation is scenario-based rather than page-based: opening
individual pages does not prove that the customer can complete a workflow or
that the corresponding admin follow-up is usable.

At minimum, verify:

- successful purchase;
- protected download;
- failed payment;
- download failure followed by the support flow;
- product feedback after purchase verification;
- general question submission and follow-up;
- site issue submission and follow-up;
- consultation booking;
- the related admin review and follow-up for each applicable journey.

The original first-release requirement was to complete every supported
journey in the release environment. The owner-approved first-release
closeout documents which exceptional and recovery variations remain
externally unverified and accepted for operation. Preserve this distinction
from actual end-to-end pass evidence.

Perform the Release Readiness Review before any public product release.
