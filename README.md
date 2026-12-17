# Reflex Inventory & Store

Reflex + MySQL/MariaDB app with a customer storefront and an admin back office.

## Run
```bash
python -m venv .venv && .venv\Scripts\activate      # (Linux/macOS: source .venv/bin/activate)
pip install -r requirements.txt
reflex run
```
MySQL/MariaDB must be running (XAMPP is fine). Defaults: `127.0.0.1:3306`, user `root`, empty password, database
`reflex_inventory` (override with `MYSQL_HOST / MYSQL_PORT / MYSQL_USER / MYSQL_PASSWORD / MYSQL_DATABASE`).
On start the app **creates/migrates its own tables** (new columns are added to your existing `products` and `orders`
tables; no data is removed).

Accounts (stored hashed — PBKDF2-SHA256 + salt — in the `users` table): `admin / admin123`, `user / user123`.
Customers can also sign up at `/register`.

## Layout
```
rxconfig.py
assets/                      chime.wav, pop.wav (notification sounds)
ReflexInventoryProject/
  ReflexInventoryProject.py  app + routes only
  config.py                  DB settings, currency, thresholds, refresh interval, tracking stages
  core/                      database (connection, schema, migration), security (hashing), formatting
  repositories/              SQL: users, products, orders, notifications, analytics
  state/                     Reflex states: auth -> notifications -> catalog -> cart -> customer_orders,
                             admin_dashboard / admin_products / admin_add_product / admin_orders
  components/                layout (navbars), common, notification_bell, tracking timeline
  pages/                     one file per screen
```

## Pages
Customer: `/store`, `/cart`, `/orders` (tracking) — Admin: `/admin` (charts), `/admin/products`,
`/admin/products/new`, `/admin/orders`.

Tweaks: currency symbol, low-stock limit, refresh interval and tracking stages are all in `config.py`.
Product pictures: choose a photo (or paste an image link) when adding/editing a product. Uploads are saved in the
`uploaded_files/` folder next to `rxconfig.py` — keep that folder when moving the project. Products without a photo
show a coloured category tile.
