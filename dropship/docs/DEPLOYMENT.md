# Deployment

The app is one Python process plus a SQLite file. A $5-6/month VPS (1 vCPU, 1 GB) is enough to start.

## 1. Server setup (Ubuntu example)

```bash
sudo apt install -y python3-venv caddy
git clone <your repo> && cd <repo>/dropship
python3 -m venv .venv && . .venv/bin/activate
pip install .
cp .env.example .env            # then edit it
python -m dropship gen-key      # paste into DROPSHIP_SECRET_KEY in .env
set -a; . ./.env; set +a
dropship init
dropship create-user you@yourstore.com --role owner
```

Keep `DROPSHIP_SECRET_KEY` somewhere safe outside the server too. Losing it
makes stored credentials unreadable (re-enter them in Settings).

## 2. Run the app (systemd)

`/etc/systemd/system/dropship.service`:

```ini
[Unit]
Description=Dropship OS
After=network.target

[Service]
WorkingDirectory=/srv/dropship/dropship
EnvironmentFile=/srv/dropship/dropship/.env
ExecStart=/srv/dropship/dropship/.venv/bin/dropship serve --host 127.0.0.1 --port 8000
Restart=on-failure
User=dropship

[Install]
WantedBy=multi-user.target
```

Run a single worker: rate limits and SQLite writes assume one process.

## 3. HTTPS (Caddy)

`/etc/caddy/Caddyfile`:

```
yourstore.com {
    reverse_proxy 127.0.0.1:8000
}
```

Set `DROPSHIP_BASE_URL=https://yourstore.com` and `DROPSHIP_COOKIE_SECURE=1`.

## 4. Payments

Selling on Shopify? Shopify takes the payments: follow [SHOPIFY.md](SHOPIFY.md) and skip the Stripe steps.

1. In Stripe, create a restricted or secret key and add it in Settings (or `STRIPE_SECRET_KEY`).
2. Add a webhook endpoint `https://yourstore.com/webhooks/stripe` for `checkout.session.completed`; put its signing secret in Settings (`STRIPE_WEBHOOK_SECRET`).
3. Make sure `DROPSHIP_ALLOW_TEST_PAYMENTS` is **not** set in production.

## 5. Scheduled jobs (crontab of the service user)

```cron
SHELL=/bin/bash
0 */4 * * *  cd /srv/dropship/dropship && set -a && . ./.env && .venv/bin/dropship agents >> agents.log 2>&1
*/5 * * * *  cd /srv/dropship/dropship && set -a && . ./.env && .venv/bin/dropship send-outbox >> mail.log 2>&1
30 2 * * *   cd /srv/dropship/dropship && set -a && . ./.env && .venv/bin/dropship backup --dir /srv/backups
0 7 * * 1    cd /srv/dropship/dropship && set -a && . ./.env && .venv/bin/dropship report weekly --out reports/weekly-$(date +\%F).md
```

Copy `/srv/backups` off the server (e.g. `rclone` to object storage); a backup on the same disk doesn't survive the disk.

## 6. Docker (alternative)

```bash
docker build -t dropship .
docker run -d --name dropship -p 127.0.0.1:8000:8000 --env-file .env -v dropship-data:/data dropship
docker exec -it dropship dropship create-user you@yourstore.com
```

## Going live checklist

- [ ] `dropship shopify-check` reports Scopes OK (if selling on Shopify)
- [ ] `dropship cj-check "dog bed"` returns products (if using CJ)
- [ ] A real $1 test purchase goes through Stripe, appears in Orders and Approvals
- [ ] Refund of that test purchase works from Approvals
- [ ] Store has a real support email, refund policy and shipping times on the site
- [ ] Backups copied off-server
- [ ] Owner password is long and unique; operators have their own accounts
