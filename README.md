# TechStore

A Flask tech shop with a 32-item catalog, eight browse categories, responsive product pages, search and sorting, an inventory-aware cart, promo codes, accounts, saved products, product reviews, delivery checkout, persisted orders, and a store management page.

## Run locally

1. Create and activate a virtual environment in PyCharm or your terminal.
2. Install dependencies with `pip install -r requirements.txt`.
3. Set `SECRET_KEY` to a private random value before deployment.
4. Run `python app.py` and open `http://127.0.0.1:5000`.

The app creates `techstore.sqlite3` beside `app.py` on first launch. Accounts, saved gear, reviews, stock, and orders persist there. `WELCOME10` applies a 10% demo discount.

## Store management

Create a normal account using the email you want to manage the store with, then set `ADMIN_EMAIL` to that same email and sign in again. The **Manage** page lets that account add products, adjust prices and stock, hide listings, and update order fulfillment statuses.

## Put it online

This repository includes `render.yaml` for Render. It matches the existing `kuscotech` service linked to this repository. Push the project to GitHub, then sync the Blueprint in Render so it updates that service to Python and attaches persistent storage. Enter the email to use for `ADMIN_EMAIL` when Render prompts for it. The blueprint generates `SECRET_KEY`, runs Gunicorn, and stores SQLite under a persistent 1 GB disk. The deployed store starts with the catalog; this computer's local database and its accounts/orders are intentionally not uploaded.

Render's current small always-on web service is about **$7/month**, and a 1 GB persistent disk adds about **$0.25/month**. Render offers free services for previews, but their file system is temporary, so this shop's accounts, stock, and orders would not reliably persist there. See [Render's Flask deployment guide](https://render.com/docs/deploy-flask), [persistent disk documentation](https://render.com/docs/disks), and [current pricing](https://render.com/pricing).

## Payments and shipping

Checkout stores an order and deducts local stock, but it deliberately does not collect card details, charge money, create shipping labels, or send emails. Connect a payment processor and shipping/email provider before using it for real transactions. Guest checkouts are allowed; signing in keeps order history together in the account page.
