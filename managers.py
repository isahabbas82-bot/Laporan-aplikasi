"""Manager: logika bisnis dan query MySQL untuk setiap entitas."""
from datetime import date, timedelta

from database import Database, hash_password
from models import Category, Food, Order, OrderItem, Restaurant, User
from theme import Theme


class OrderError(Exception):
    """Kesalahan aturan bisnis pada pesanan."""


class BaseManager:
    def __init__(self, database: Database):
        self._db = database


class UserManager(BaseManager):
    def authenticate(self, username, password):
        row = self._db.fetch_one("SELECT * FROM users WHERE username = %s AND password = %s",
                                 (username.strip(), hash_password(password)))
        return User.from_row(row) if row else None

    def get(self, user_id):
        row = self._db.fetch_one("SELECT * FROM users WHERE id = %s", (user_id,))
        return User.from_row(row) if row else None

    def update_profile(self, user: User):
        self._db.execute("UPDATE users SET full_name=%s, address=%s, note=%s WHERE id=%s",
                         (user.full_name, user.address, user.note, user.id))


class FoodManager(BaseManager):
    _SELECT = ("SELECT f.*, r.name AS restaurant_name FROM foods f "
               "JOIN restaurants r ON r.id = f.restaurant_id ")

    def categories(self):
        rows = self._db.fetch_all(
            "SELECT c.*, COUNT(r.id) AS restaurant_count FROM categories c "
            "LEFT JOIN restaurants r ON r.category_id = c.id GROUP BY c.id ORDER BY c.id")
        return [Category.from_row(r) for r in rows]

    def by_category(self, category_id):
        rows = self._db.fetch_all(self._SELECT + "WHERE f.category_id = %s ORDER BY f.name",
                                  (category_id,))
        return [Food.from_row(r) for r in rows]

    def search(self, keyword):
        rows = self._db.fetch_all(self._SELECT + "WHERE f.name LIKE %s ORDER BY f.name",
                                  (f"%{keyword}%",))
        return [Food.from_row(r) for r in rows]

    def top_meals(self, limit=4):
        rows = self._db.fetch_all(self._SELECT + "ORDER BY f.sold DESC, f.rating DESC LIMIT %s",
                                  (limit,))
        return [Food.from_row(r) for r in rows]


class RestaurantManager(BaseManager):
    _SELECT = ("SELECT r.*, (f.user_id IS NOT NULL) AS is_favorite FROM restaurants r "
               "LEFT JOIN favorites f ON f.restaurant_id = r.id AND f.user_id = %s ")

    def all(self, user_id):
        rows = self._db.fetch_all(self._SELECT + "ORDER BY r.name", (user_id,))
        return [Restaurant.from_row(r) for r in rows]

    def favorites(self, user_id):
        rows = self._db.fetch_all(self._SELECT + "WHERE f.user_id IS NOT NULL ORDER BY r.name",
                                  (user_id,))
        return [Restaurant.from_row(r) for r in rows]

    def top_rated(self, user_id, limit=6):
        rows = self._db.fetch_all(self._SELECT + "ORDER BY r.rating DESC, r.name LIMIT %s",
                                  (user_id, limit))
        return [Restaurant.from_row(r) for r in rows]

    def search(self, user_id, keyword):
        rows = self._db.fetch_all(self._SELECT + "WHERE r.name LIKE %s ORDER BY r.name",
                                  (user_id, f"%{keyword}%"))
        return [Restaurant.from_row(r) for r in rows]

    def toggle_favorite(self, user_id, restaurant_id):
        """Mengembalikan True jika sekarang menjadi favorit."""
        exists = self._db.fetch_one(
            "SELECT 1 AS x FROM favorites WHERE user_id=%s AND restaurant_id=%s",
            (user_id, restaurant_id))
        if exists:
            self._db.execute("DELETE FROM favorites WHERE user_id=%s AND restaurant_id=%s",
                             (user_id, restaurant_id))
            return False
        self._db.execute("INSERT INTO favorites (user_id, restaurant_id) VALUES (%s, %s)",
                         (user_id, restaurant_id))
        return True


class OrderManager(BaseManager):
    def checkout(self, user_id, cart, address, note):
        """Menyimpan pesanan + item, menambah 'sold', dan memotong saldo (satu transaksi)."""
        if cart.is_empty:
            raise OrderError("Your order is empty.")
        total = cart.total
        with self._db.transaction() as cur:
            cur.execute("SELECT balance FROM users WHERE id = %s FOR UPDATE", (user_id,))
            row = cur.fetchone()
            if row is None:
                raise OrderError("User not found.")
            if float(row["balance"]) + 1e-9 < total:
                raise OrderError(f"Insufficient funds.\nBalance {Theme.money(row['balance'])}, "
                                 f"order total {Theme.money(total)}.")
            cur.execute("INSERT INTO orders (user_id, address, note, total, status) "
                        "VALUES (%s, %s, %s, %s, 'Pending')", (user_id, address, note, total))
            order_id = cur.lastrowid
            for item in cart.items:
                cur.execute("INSERT INTO order_items (order_id, food_id, quantity, price) "
                            "VALUES (%s, %s, %s, %s)",
                            (order_id, item.food_id, item.quantity, item.price))
                cur.execute("UPDATE foods SET sold = sold + %s WHERE id = %s",
                            (item.quantity, item.food_id))
            cur.execute("UPDATE users SET balance = balance - %s WHERE id = %s", (total, user_id))
        return order_id

    def history(self, user_id, status=None):
        sql, params = "SELECT * FROM orders WHERE user_id = %s", [user_id]
        if status in Order.STATUSES:
            sql += " AND status = %s"
            params.append(status)
        orders = [Order.from_row(r) for r in
                  self._db.fetch_all(sql + " ORDER BY order_time DESC, id DESC", params)]
        if orders:
            marks = ", ".join(["%s"] * len(orders))
            rows = self._db.fetch_all(
                "SELECT oi.*, f.name, f.image FROM order_items oi JOIN foods f ON f.id = oi.food_id "
                f"WHERE oi.order_id IN ({marks}) ORDER BY oi.id", [o.id for o in orders])
            by_id = {o.id: o for o in orders}
            for row in rows:
                by_id[row["order_id"]].items.append(OrderItem.from_row(row))
        return orders

    def set_status(self, order_id, status):
        """Hanya order Pending yang bisa diubah. Cancelled mengembalikan saldo."""
        if status not in ("Delivered", "Cancelled"):
            raise OrderError("Invalid status.")
        with self._db.transaction() as cur:
            cur.execute("SELECT status, total, user_id FROM orders WHERE id = %s FOR UPDATE",
                        (order_id,))
            row = cur.fetchone()
            if row is None:
                raise OrderError("Order not found.")
            if row["status"] != "Pending":
                raise OrderError("Only pending orders can be changed.")
            cur.execute("UPDATE orders SET status = %s WHERE id = %s", (status, order_id))
            if status == "Cancelled":
                cur.execute("UPDATE users SET balance = balance + %s WHERE id = %s",
                            (row["total"], row["user_id"]))

    def pending_count(self, user_id):
        row = self._db.fetch_one(
            "SELECT COUNT(*) AS n FROM orders WHERE user_id = %s AND status = 'Pending'", (user_id,))
        return row["n"]

    def summary(self, user_id):
        row = self._db.fetch_one(
            "SELECT COALESCE(SUM(total), 0) AS spent, COUNT(*) AS orders FROM orders "
            "WHERE user_id = %s AND status <> 'Cancelled'", (user_id,))
        spent, count = float(row["spent"]), row["orders"]
        return {"spent": spent, "orders": count, "average": spent / count if count else 0.0}

    def series(self, user_id, mode="Daily"):
        """Daftar (label, total). Daily = 7 hari terakhir, Monthly = 6 bulan terakhir."""
        today = date.today()
        if mode == "Monthly":
            months = []
            y, m = today.year, today.month
            for _ in range(6):
                months.append((y, m))
                m -= 1
                if m == 0:
                    y, m = y - 1, 12
            months.reverse()
            rows = self._db.fetch_all(
                "SELECT YEAR(order_time) AS y, MONTH(order_time) AS m, SUM(total) AS t FROM orders "
                "WHERE user_id = %s AND status <> 'Cancelled' AND order_time >= %s "
                "GROUP BY y, m", (user_id, date(months[0][0], months[0][1], 1)))
            data = {(r["y"], r["m"]): float(r["t"]) for r in rows}
            return [(date(y, m, 1).strftime("%b %y"), data.get((y, m), 0.0)) for y, m in months]
        start = today - timedelta(days=6)
        rows = self._db.fetch_all(
            "SELECT DATE(order_time) AS d, SUM(total) AS t FROM orders "
            "WHERE user_id = %s AND status <> 'Cancelled' AND order_time >= %s "
            "GROUP BY DATE(order_time)", (user_id, start))
        data = {r["d"]: float(r["t"]) for r in rows}
        days = [start + timedelta(days=i) for i in range(7)]
        return [(d.strftime("%a %d"), data.get(d, 0.0)) for d in days]
