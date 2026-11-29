import os
import secrets
import sqlite3
from datetime import datetime, timezone

from flask import Flask, abort, flash, g, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY") or secrets.token_hex(32)
app.config["DATABASE"] = os.environ.get("DATABASE_PATH", os.path.join(os.path.dirname(__file__), "techstore.sqlite3"))
app.config.update(SESSION_COOKIE_HTTPONLY=True, SESSION_COOKIE_SAMESITE="Lax")

PRODUCTS = [
    {"id": 1, "name": "NovaBook Pro 14", "short": "A powerful everyday laptop.", "price": 1200, "image": "laptop.jpg", "category": "Computers", "badge": "Bestseller", "accent": "blue"},
    {"id": 2, "name": "Pulse X Smartphone", "short": "A vivid display. All-day battery.", "price": 800, "image": "phone.jpg", "category": "Phones", "badge": "New", "accent": "violet"},
    {"id": 3, "name": "Studio Wireless Headphones", "short": "Lose yourself in the sound.", "price": 150, "image": "headphones.jpg", "category": "Audio", "badge": "Popular", "accent": "pink"},
    {"id": 4, "name": "Orbit Smart Watch", "short": "Your day, in sync.", "price": 250, "image": "watch.jpg", "category": "Wearables", "badge": "Just in", "accent": "orange"},
    {"id": 5, "name": "Glide Pro Gaming Mouse", "short": "Fast, precise, and ready to play.", "price": 60, "image": "mouse.jpg", "category": "Gaming", "badge": "Under $100", "accent": "green"},
    {"id": 6, "name": "Keycraft Mechanical Keyboard", "short": "A satisfying feel for every key.", "price": 120, "image": "keyboard.jpg", "category": "Gaming", "badge": "Fan favorite", "accent": "blue"},
    {"id": 7, "name": "Boom Mini Speaker", "short": "Big sound, take-anywhere size.", "price": 90, "image": "speaker.jpg", "category": "Audio", "badge": "Under $100", "accent": "orange"},
    {"id": 8, "name": "Canvas 11 Tablet", "short": "Room for ideas, work, and play.", "price": 500, "image": "tablet.jpg", "category": "Computers", "badge": "Staff pick", "accent": "violet"},
    {"id": 9, "name": "NovaBook Air 13", "short": "Light to carry, ready to create.", "price": 999, "image": "laptop1.jpg", "category": "Computers", "badge": "Lightweight", "accent": "blue"},
    {"id": 10, "name": "NovaBook Studio 16", "short": "More screen for your big projects.", "price": 1499, "image": "laptop.jpg", "category": "Computers", "badge": "Creator pick", "accent": "violet"},
    {"id": 11, "name": "Canvas Mini Tablet", "short": "Big ideas fit in your backpack.", "price": 329, "image": "tablet.jpg", "category": "Computers", "badge": "Compact", "accent": "pink"},
    {"id": 12, "name": "Canvas Pro 12 Tablet", "short": "A bright, roomy canvas for every day.", "price": 649, "image": "tablet.jpg", "category": "Computers", "badge": "Pro pick", "accent": "blue"},
    {"id": 13, "name": "Pulse X Plus", "short": "More room for photos, maps, and plans.", "price": 949, "image": "phone.jpg", "category": "Phones", "badge": "Big screen", "accent": "orange"},
    {"id": 14, "name": "Pulse Lite Smartphone", "short": "The everyday essentials, beautifully done.", "price": 499, "image": "phone.jpg", "category": "Phones", "badge": "Great value", "accent": "green"},
    {"id": 15, "name": "Pulse Fold Smartphone", "short": "A pocket-sized phone with room to unfold.", "price": 1299, "image": "phone.jpg", "category": "Phones", "badge": "Next-gen", "accent": "violet"},
    {"id": 16, "name": "Studio Max Headphones", "short": "Soft fit and rich, immersive sound.", "price": 249, "image": "headphones.jpg", "category": "Audio", "badge": "Best for travel", "accent": "blue"},
    {"id": 17, "name": "Studio Buds", "short": "Pocket-sized sound for your daily loop.", "price": 89, "image": "headphones.jpg", "category": "Audio", "badge": "Under $100", "accent": "pink"},
    {"id": 18, "name": "Boom Room Speaker", "short": "Fill the room with your favorite sound.", "price": 179, "image": "speaker.jpg", "category": "Audio", "badge": "Room-filler", "accent": "orange"},
    {"id": 19, "name": "Boom Pocket Speaker", "short": "A little speaker for a lot of adventures.", "price": 49, "image": "speaker.jpg", "category": "Audio", "badge": "Under $100", "accent": "green"},
    {"id": 20, "name": "Orbit Watch Active", "short": "Lightweight tracking for everyday moves.", "price": 179, "image": "watch.jpg", "category": "Wearables", "badge": "Move more", "accent": "green"},
    {"id": 21, "name": "Orbit Watch Luxe", "short": "A polished look with smart essentials.", "price": 399, "image": "watch.jpg", "category": "Wearables", "badge": "New style", "accent": "pink"},
    {"id": 22, "name": "Glide Wireless Mouse", "short": "A clean desk starts with a smooth click.", "price": 45, "image": "mouse.jpg", "category": "Gaming", "badge": "Under $100", "accent": "blue"},
    {"id": 23, "name": "Glide Ultra Gaming Mouse", "short": "Extra precision for split-second plays.", "price": 99, "image": "mouse.jpg", "category": "Gaming", "badge": "Competitive", "accent": "green"},
    {"id": 24, "name": "Keycraft TKL Keyboard", "short": "A compact layout with a satisfying feel.", "price": 109, "image": "keyboard.jpg", "category": "Gaming", "badge": "Desk favorite", "accent": "violet"},
    {"id": 25, "name": "Keycraft Wireless Keyboard", "short": "A little more freedom for your setup.", "price": 139, "image": "keyboard.jpg", "category": "Gaming", "badge": "Wireless", "accent": "pink"},
    {"id": 26, "name": "PlayWave Gaming Headset", "short": "Hear every detail. Stay in the game.", "price": 129, "image": "headphones.jpg", "category": "Gaming", "badge": "Game on", "accent": "blue"},
    {"id": 27, "name": "HomeHub Smart Speaker", "short": "Set the mood and bring your room to life.", "price": 119, "image": "speaker.jpg", "category": "Smart home", "badge": "Smart pick", "accent": "violet"},
    {"id": 28, "name": "HomeHub Mini Speaker", "short": "A helpful little voice for any room.", "price": 59, "image": "speaker.jpg", "category": "Smart home", "badge": "Under $100", "accent": "orange"},
    {"id": 29, "name": "HomeView Indoor Camera", "short": "Keep an eye on home while you’re away.", "price": 79, "image": "phone.jpg", "category": "Smart home", "badge": "Peace of mind", "accent": "green"},
    {"id": 30, "name": "HomeGlow Smart Display", "short": "Your day at a glance, right in the kitchen.", "price": 149, "image": "tablet.jpg", "category": "Smart home", "badge": "Home favorite", "accent": "pink"},
    {"id": 31, "name": "SnapShot Pocket Camera", "short": "Save the moments worth keeping.", "price": 349, "image": "phone.jpg", "category": "Cameras", "badge": "Creative pick", "accent": "orange"},
    {"id": 32, "name": "SnapShot Creator Camera", "short": "Take your photo and video ideas further.", "price": 699, "image": "phone.jpg", "category": "Cameras", "badge": "Creator pick", "accent": "violet"},
]
CATEGORIES = ["All gear", "Computers", "Phones", "Audio", "Wearables", "Gaming", "Smart home", "Cameras"]
_initialized_databases = set()


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(app.config["DATABASE"])
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db


@app.teardown_appcontext
def close_db(_error=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    database_path = app.config["DATABASE"]
    if database_path in _initialized_databases:
        return
    os.makedirs(os.path.dirname(database_path) or ".", exist_ok=True)
    db = get_db()
    db.executescript("""
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY, name TEXT NOT NULL, short TEXT NOT NULL,
            price INTEGER NOT NULL CHECK(price >= 0), image TEXT NOT NULL,
            category TEXT NOT NULL, badge TEXT NOT NULL, accent TEXT NOT NULL,
            stock INTEGER NOT NULL DEFAULT 20 CHECK(stock >= 0), active INTEGER NOT NULL DEFAULT 1
        );
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE COLLATE NOCASE, password_hash TEXT NOT NULL,
            created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS wishlists (
            user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
            product_id INTEGER NOT NULL REFERENCES products(id) ON DELETE CASCADE,
            created_at TEXT NOT NULL, PRIMARY KEY(user_id, product_id)
        );
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT, order_number TEXT NOT NULL UNIQUE,
            user_id INTEGER REFERENCES users(id) ON DELETE SET NULL,
            customer_name TEXT NOT NULL, email TEXT NOT NULL, address TEXT NOT NULL,
            city TEXT NOT NULL, region TEXT NOT NULL, postal_code TEXT NOT NULL,
            country TEXT NOT NULL, subtotal INTEGER NOT NULL, shipping INTEGER NOT NULL,
            discount INTEGER NOT NULL, total INTEGER NOT NULL, status TEXT NOT NULL DEFAULT 'Processing',
            created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS order_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT, order_id INTEGER NOT NULL REFERENCES orders(id) ON DELETE CASCADE,
            product_id INTEGER REFERENCES products(id) ON DELETE SET NULL,
            product_name TEXT NOT NULL, unit_price INTEGER NOT NULL, quantity INTEGER NOT NULL
        );
        CREATE TABLE IF NOT EXISTS reviews (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_id INTEGER NOT NULL REFERENCES products(id) ON DELETE CASCADE,
            user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
            rating INTEGER NOT NULL CHECK(rating BETWEEN 1 AND 5),
            body TEXT NOT NULL, created_at TEXT NOT NULL,
            UNIQUE(product_id, user_id)
        );
        CREATE INDEX IF NOT EXISTS orders_user_date ON orders(user_id, created_at);
    """)
    db.executemany("""INSERT OR IGNORE INTO products
        (id, name, short, price, image, category, badge, accent, stock) VALUES
        (:id, :name, :short, :price, :image, :category, :badge, :accent, 20)""", PRODUCTS)
    db.commit()
    _initialized_databases.add(database_path)


@app.before_request
def prepare_request():
    init_db()
    if "csrf" not in session:
        session["csrf"] = secrets.token_urlsafe(32)
    if request.method == "POST" and request.form.get("csrf_token") != session.get("csrf"):
        abort(400, description="Your form expired. Please reload the page and try again.")


def current_user():
    user_id = session.get("user_id")
    if user_id:
        return get_db().execute("SELECT id, name, email FROM users WHERE id = ?", (user_id,)).fetchone()
    return None


def current_products():
    return [dict(row) for row in get_db().execute("SELECT * FROM products WHERE active = 1 ORDER BY id")]


def require_admin():
    user = current_user()
    admin_email = os.environ.get("ADMIN_EMAIL", "").strip().lower()
    if not user or not admin_email or user["email"].lower() != admin_email:
        abort(403)
    return user


@app.context_processor
def cart_summary():
    user = current_user()
    is_admin = bool(user and os.environ.get("ADMIN_EMAIL", "").strip().lower() == user["email"].lower())
    return {"cart_count": sum(session.get("cart", {}).values()), "current_user": user, "is_admin": is_admin, "csrf_token": session["csrf"]}


@app.get("/health")
def health_check():
    return {"status": "ok"}


@app.route("/")
def home():
    search = request.args.get("search", "").strip()
    category = request.args.get("category", "All gear")
    sort = request.args.get("sort", "featured")
    visible = [p for p in current_products() if (not search or search.casefold() in (p["name"] + " " + p["category"] + " " + p["short"]).casefold()) and (category == "All gear" or p["category"] == category)]
    if sort == "price-low":
        visible.sort(key=lambda p: p["price"])
    elif sort == "price-high":
        visible.sort(key=lambda p: p["price"], reverse=True)
    elif sort == "name":
        visible.sort(key=lambda p: p["name"])
    saved = set()
    user = current_user()
    if user:
        saved = {row[0] for row in get_db().execute("SELECT product_id FROM wishlists WHERE user_id = ?", (user["id"],))}
    return render_template("index.html", products=visible, search=search, category=category, categories=CATEGORIES, sort=sort, saved=saved)


@app.route("/product/<int:product_id>")
def product_detail(product_id):
    product = get_db().execute("SELECT * FROM products WHERE id = ? AND active = 1", (product_id,)).fetchone()
    if product is None:
        abort(404)
    related = get_db().execute("SELECT * FROM products WHERE category = ? AND id != ? AND active = 1 LIMIT 3", (product["category"], product_id)).fetchall()
    saved = set()
    if current_user():
        saved = {row[0] for row in get_db().execute("SELECT product_id FROM wishlists WHERE user_id = ?", (current_user()["id"],))}
    reviews = get_db().execute("SELECT reviews.*, users.name AS reviewer FROM reviews JOIN users ON users.id = reviews.user_id WHERE product_id = ? ORDER BY reviews.id DESC", (product_id,)).fetchall()
    return render_template("product.html", product=product, related=related, saved=saved, reviews=reviews)


@app.post("/cart/add/<int:product_id>")
def add_to_cart(product_id):
    product = get_db().execute("SELECT stock, name FROM products WHERE id = ? AND active = 1", (product_id,)).fetchone()
    if product is None:
        abort(404)
    cart = session.get("cart", {})
    key = str(product_id)
    if product["stock"] < 1:
        flash("That item is currently out of stock.", "info")
    else:
        cart[key] = min(product["stock"], int(cart.get(key, 0)) + 1)
    session["cart"] = cart
    if product["stock"] > 0:
        flash(f"{product['name']} added to your bag.", "success")
    next_page = request.form.get("next", "")
    if next_page.startswith("/") and not next_page.startswith("//"):
        return redirect(next_page)
    return redirect(url_for("cart"))


@app.get("/cart")
def cart():
    quantities = session.get("cart", {})
    rows = get_db().execute("SELECT * FROM products WHERE active = 1").fetchall()
    products = {row["id"]: dict(row) for row in rows}
    items = [{"product": products[int(key)], "quantity": min(qty, products[int(key)]["stock"])} for key, qty in quantities.items() if int(key) in products and qty > 0 and products[int(key)]["stock"] > 0]
    session["cart"] = {str(row["product"]["id"]): row["quantity"] for row in items}
    subtotal = sum(row["product"]["price"] * row["quantity"] for row in items)
    shipping = 0 if subtotal == 0 or subtotal >= 100 else 8
    coupon = session.get("coupon", "")
    discount = int(subtotal * 0.10) if coupon == "WELCOME10" else 0
    return render_template("cart.html", items=items, subtotal=subtotal, shipping=shipping, discount=discount, coupon=coupon, total=subtotal + shipping - discount)


@app.post("/cart/update/<int:product_id>")
def update_cart(product_id):
    product = get_db().execute("SELECT stock FROM products WHERE id = ? AND active = 1", (product_id,)).fetchone()
    if product is None:
        abort(404)
    cart = session.get("cart", {})
    quantity = min(product["stock"], max(0, request.form.get("quantity", type=int) or 0))
    if quantity:
        cart[str(product_id)] = quantity
    else:
        cart.pop(str(product_id), None)
    session["cart"] = cart
    return redirect(url_for("cart"))


@app.post("/cart/coupon")
def apply_coupon():
    code = request.form.get("code", "").strip().upper()
    if code == "WELCOME10":
        session["coupon"] = code
        flash("WELCOME10 applied — 10% off your items.", "success")
    else:
        session.pop("coupon", None)
        flash("That code isn’t active. Try WELCOME10 for 10% off.", "info")
    return redirect(url_for("cart"))


@app.route("/checkout", methods=["GET", "POST"])
def checkout():
    cart = session.get("cart", {})
    if not cart:
        flash("Your bag is empty. Find something you love first.", "info")
        return redirect(url_for("home"))
    if request.method == "GET":
        user = current_user()
        return render_template("checkout.html", user=user)

    fields = {key: request.form.get(key, "").strip() for key in ("customer_name", "email", "address", "city", "region", "postal_code", "country")}
    if any(not value for value in fields.values()) or "@" not in fields["email"]:
        flash("Please complete every delivery field with a valid email.", "info")
        return render_template("checkout.html", user=current_user(), values=fields), 400

    db = get_db()
    product_rows = {}
    for product_id, quantity in cart.items():
        row = db.execute("SELECT * FROM products WHERE id = ? AND active = 1", (int(product_id),)).fetchone()
        if not row or quantity > row["stock"]:
            flash("Some items changed stock. Review your bag and try again.", "info")
            return redirect(url_for("cart"))
        product_rows[int(product_id)] = dict(row)

    subtotal = sum(product_rows[int(key)]["price"] * quantity for key, quantity in cart.items())
    shipping = 0 if subtotal == 0 or subtotal >= 100 else 8
    discount = int(subtotal * .10) if session.get("coupon") == "WELCOME10" else 0
    total = subtotal + shipping - discount
    order_number = "TS-" + datetime.now(timezone.utc).strftime("%y%m%d") + "-" + secrets.token_hex(3).upper()
    try:
        with db:
            db.execute("""INSERT INTO orders (order_number,user_id,customer_name,email,address,city,region,postal_code,country,subtotal,shipping,discount,total,status,created_at)
                VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,'Processing',?)""", (order_number, session.get("user_id"), fields["customer_name"], fields["email"], fields["address"], fields["city"], fields["region"], fields["postal_code"], fields["country"], subtotal, shipping, discount, total, datetime.now(timezone.utc).isoformat()))
            order_id = db.execute("SELECT id FROM orders WHERE order_number = ?", (order_number,)).fetchone()[0]
            for key, quantity in cart.items():
                product = product_rows[int(key)]
                changed = db.execute("UPDATE products SET stock = stock - ? WHERE id = ? AND stock >= ?", (quantity, int(key), quantity)).rowcount
                if not changed:
                    raise ValueError("stock changed")
                db.execute("INSERT INTO order_items (order_id,product_id,product_name,unit_price,quantity) VALUES (?,?,?,?,?)", (order_id, int(key), product["name"], product["price"], quantity))
    except ValueError:
        flash("Some items just sold out. Review your bag and try again.", "info")
        return redirect(url_for("cart"))
    session["cart"] = {}
    session.pop("coupon", None)
    session["last_order"] = order_number
    return redirect(url_for("order_complete"))


@app.get("/order-complete")
def order_complete():
    order_number = session.get("last_order")
    if not order_number:
        return redirect(url_for("home"))
    order = get_db().execute("SELECT * FROM orders WHERE order_number = ?", (order_number,)).fetchone()
    if order is None:
        return redirect(url_for("home"))
    return render_template("success.html", order_number=order_number, order=order)


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        if len(name) < 2 or "@" not in email or len(password) < 8:
            flash("Add your name, a valid email, and a password of at least 8 characters.", "info")
        else:
            try:
                db = get_db()
                cursor = db.execute("INSERT INTO users (name,email,password_hash,created_at) VALUES (?,?,?,?)", (name, email, generate_password_hash(password), datetime.now(timezone.utc).isoformat()))
                db.commit()
                session.clear()
                session["user_id"] = cursor.lastrowid
                session["csrf"] = secrets.token_urlsafe(32)
                flash("Your account is ready. Welcome to TechStore!", "success")
                next_page = request.args.get("next", "")
                if next_page.startswith("/") and not next_page.startswith("//"):
                    return redirect(next_page)
                return redirect(url_for("account"))
            except sqlite3.IntegrityError:
                flash("There’s already an account for that email. Try signing in.", "info")
    return render_template("auth.html", mode="register")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        user = get_db().execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
        if user and check_password_hash(user["password_hash"], request.form.get("password", "")):
            session.clear()
            session["user_id"] = user["id"]
            session["csrf"] = secrets.token_urlsafe(32)
            next_page = request.args.get("next", "")
            if next_page.startswith("/") and not next_page.startswith("//"):
                return redirect(next_page)
            return redirect(url_for("account"))
        flash("Email and password didn’t match. Try again.", "info")
    return render_template("auth.html", mode="login")


@app.post("/logout")
def logout():
    session.clear()
    return redirect(url_for("home"))


@app.get("/account")
def account():
    user = current_user()
    if not user:
        return redirect(url_for("login", next=url_for("account")))
    orders = [dict(order) for order in get_db().execute("SELECT * FROM orders WHERE user_id = ? ORDER BY id DESC", (user["id"],)).fetchall()]
    for order in orders:
        order["items"] = get_db().execute("SELECT product_name, quantity FROM order_items WHERE order_id = ?", (order["id"],)).fetchall()
        ordered_at = datetime.fromisoformat(order["created_at"])
        order["return_eligible"] = (datetime.now(timezone.utc) - ordered_at).days <= 30 and order["status"] not in {"Return requested", "Return received", "Cancelled"}
    return render_template("account.html", user=user, orders=orders)


@app.route("/wishlist")
def wishlist():
    user = current_user()
    if not user:
        return redirect(url_for("login", next=url_for("wishlist")))
    items = get_db().execute("SELECT products.* FROM wishlists JOIN products ON products.id = wishlists.product_id WHERE wishlists.user_id = ? ORDER BY wishlists.created_at DESC", (user["id"],)).fetchall()
    return render_template("wishlist.html", products=items)


@app.post("/wishlist/toggle/<int:product_id>")
def toggle_wishlist(product_id):
    user = current_user()
    if not user:
        return redirect(url_for("login", next=url_for("product_detail", product_id=product_id)))
    db = get_db()
    if not db.execute("SELECT id FROM products WHERE id = ?", (product_id,)).fetchone():
        abort(404)
    saved = db.execute("SELECT 1 FROM wishlists WHERE user_id = ? AND product_id = ?", (user["id"], product_id)).fetchone()
    if saved:
        db.execute("DELETE FROM wishlists WHERE user_id = ? AND product_id = ?", (user["id"], product_id))
        flash("Removed from your saved gear.", "info")
    else:
        db.execute("INSERT INTO wishlists (user_id,product_id,created_at) VALUES (?,?,?)", (user["id"], product_id, datetime.now(timezone.utc).isoformat()))
        flash("Saved for later.", "success")
    db.commit()
    next_page = request.form.get("next", "")
    return redirect(next_page if next_page.startswith("/") and not next_page.startswith("//") else url_for("wishlist"))


@app.post("/product/<int:product_id>/review")
def review_product(product_id):
    user = current_user()
    if not user:
        return redirect(url_for("login"))
    rating = request.form.get("rating", type=int)
    body = request.form.get("body", "").strip()[:1000]
    if not get_db().execute("SELECT id FROM products WHERE id = ?", (product_id,)).fetchone():
        abort(404)
    if rating not in range(1, 6) or not body:
        flash("Choose a rating and write a short review.", "info")
    else:
        get_db().execute("INSERT INTO reviews (product_id,user_id,rating,body,created_at) VALUES (?,?,?,?,?) ON CONFLICT(product_id,user_id) DO UPDATE SET rating=excluded.rating, body=excluded.body, created_at=excluded.created_at", (product_id, user["id"], rating, body, datetime.now(timezone.utc).isoformat()))
        get_db().commit()
        flash("Thanks for sharing your review.", "success")
    return redirect(url_for("product_detail", product_id=product_id))


@app.get("/admin")
def admin_dashboard():
    require_admin()
    db = get_db()
    products = db.execute("SELECT * FROM products ORDER BY category, name").fetchall()
    orders = db.execute("SELECT * FROM orders ORDER BY id DESC LIMIT 25").fetchall()
    return render_template("admin.html", products=products, orders=orders, categories=CATEGORIES, images=sorted({product["image"] for product in PRODUCTS}))


@app.post("/admin/product/<int:product_id>")
def admin_update_product(product_id):
    require_admin()
    price = request.form.get("price", type=int)
    stock = request.form.get("stock", type=int)
    active = 1 if request.form.get("active") == "on" else 0
    if price is None or price < 0 or stock is None or stock < 0:
        flash("Price and stock must be zero or more.", "info")
    else:
        changed = get_db().execute("UPDATE products SET price=?, stock=?, active=? WHERE id=?", (price, stock, active, product_id)).rowcount
        get_db().commit()
        if not changed:
            abort(404)
        flash("Product inventory updated.", "success")
    return redirect(url_for("admin_dashboard"))


@app.post("/admin/product/new")
def admin_new_product():
    require_admin()
    name = request.form.get("name", "").strip()[:100]
    short = request.form.get("short", "").strip()[:240]
    category = request.form.get("category", "").strip()
    image = request.form.get("image", "").strip()
    badge = request.form.get("badge", "New").strip()[:40]
    price = request.form.get("price", type=int)
    stock = request.form.get("stock", type=int)
    valid_images = {product["image"] for product in PRODUCTS}
    if not name or not short or category not in CATEGORIES[1:] or image not in valid_images or price is None or price < 0 or stock is None or stock < 0:
        flash("Complete the new product fields with a valid category, image, price, and stock count.", "info")
    else:
        accent = request.form.get("accent", "blue")
        if accent not in {"blue", "violet", "pink", "orange", "green"}:
            accent = "blue"
        db = get_db()
        db.execute("INSERT INTO products (name,short,price,image,category,badge,accent,stock) VALUES (?,?,?,?,?,?,?,?)", (name, short, price, image, category, badge or "New", accent, stock))
        db.commit()
        flash("New product added to the catalog.", "success")
    return redirect(url_for("admin_dashboard"))


@app.post("/admin/order/<int:order_id>")
def admin_update_order(order_id):
    require_admin()
    status = request.form.get("status", "")
    if status not in {"Processing", "Packed", "Shipped", "Delivered", "Return requested", "Return received"}:
        flash("Choose a valid fulfillment status.", "info")
    else:
        changed = get_db().execute("UPDATE orders SET status=? WHERE id=?", (status, order_id)).rowcount
        get_db().commit()
        if not changed:
            abort(404)
        flash("Order status updated.", "success")
    return redirect(url_for("admin_dashboard"))


@app.post("/account/order/<int:order_id>/return")
def request_return(order_id):
    user = current_user()
    if not user:
        return redirect(url_for("login"))
    order = get_db().execute("SELECT id,status,created_at FROM orders WHERE id=? AND user_id=?", (order_id, user["id"])).fetchone()
    if not order:
        abort(404)
    try:
        ordered_at = datetime.fromisoformat(order["created_at"])
        if ordered_at.tzinfo is None:
            ordered_at = ordered_at.replace(tzinfo=timezone.utc)
    except ValueError:
        ordered_at = datetime.now(timezone.utc)
    days_old = (datetime.now(timezone.utc) - ordered_at).days
    if days_old > 30 or order["status"] in {"Return requested", "Return received", "Cancelled"}:
        flash("This order is outside its return window or already has a return request.", "info")
    else:
        get_db().execute("UPDATE orders SET status='Return requested' WHERE id=?", (order_id,))
        get_db().commit()
        flash("Return request received. The store team will follow up.", "success")
    return redirect(url_for("account"))


if __name__ == "__main__":
    app.run(debug=os.environ.get("FLASK_DEBUG") == "1")
