"""Lapisan database MySQL: koneksi, skema, data contoh (Encapsulation + Abstraction)."""
import hashlib
from contextlib import contextmanager

import mysql.connector
from mysql.connector import Error, errorcode


class DatabaseError(Exception):
    """Exception khusus untuk semua masalah database."""


def hash_password(password):
    return hashlib.sha256(password.encode("utf-8")).hexdigest()


SCHEMA = [
    """CREATE TABLE IF NOT EXISTS users (
        id INT AUTO_INCREMENT PRIMARY KEY,
        username VARCHAR(50) NOT NULL UNIQUE,
        password VARCHAR(64) NOT NULL,
        full_name VARCHAR(100) NOT NULL,
        address VARCHAR(200) NOT NULL DEFAULT '',
        note VARCHAR(200) NOT NULL DEFAULT '',
        card_number VARCHAR(25) NOT NULL DEFAULT '**** **** **** 0000',
        card_expiry VARCHAR(7) NOT NULL DEFAULT '12/34',
        balance DECIMAL(10,2) NOT NULL DEFAULT 0,
        avatar VARCHAR(100) NOT NULL DEFAULT 'avatar.png'
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4""",
    """CREATE TABLE IF NOT EXISTS categories (
        id INT AUTO_INCREMENT PRIMARY KEY,
        name VARCHAR(60) NOT NULL,
        image VARCHAR(100) NOT NULL
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4""",
    """CREATE TABLE IF NOT EXISTS restaurants (
        id INT AUTO_INCREMENT PRIMARY KEY,
        category_id INT NOT NULL,
        name VARCHAR(100) NOT NULL,
        address VARCHAR(200) NOT NULL,
        description VARCHAR(255) NOT NULL DEFAULT '',
        rating DECIMAL(2,1) NOT NULL DEFAULT 0,
        image VARCHAR(100) NOT NULL,
        FOREIGN KEY (category_id) REFERENCES categories(id)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4""",
    """CREATE TABLE IF NOT EXISTS foods (
        id INT AUTO_INCREMENT PRIMARY KEY,
        category_id INT NOT NULL,
        restaurant_id INT NOT NULL,
        name VARCHAR(100) NOT NULL,
        price DECIMAL(8,2) NOT NULL,
        rating DECIMAL(2,1) NOT NULL DEFAULT 0,
        image VARCHAR(100) NOT NULL,
        sold INT NOT NULL DEFAULT 0,
        FOREIGN KEY (category_id) REFERENCES categories(id),
        FOREIGN KEY (restaurant_id) REFERENCES restaurants(id)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4""",
    """CREATE TABLE IF NOT EXISTS orders (
        id INT AUTO_INCREMENT PRIMARY KEY,
        user_id INT NOT NULL,
        order_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
        address VARCHAR(200) NOT NULL DEFAULT '',
        note VARCHAR(200) NOT NULL DEFAULT '',
        total DECIMAL(10,2) NOT NULL,
        status ENUM('Pending','Delivered','Cancelled') NOT NULL DEFAULT 'Pending',
        FOREIGN KEY (user_id) REFERENCES users(id)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4""",
    """CREATE TABLE IF NOT EXISTS order_items (
        id INT AUTO_INCREMENT PRIMARY KEY,
        order_id INT NOT NULL,
        food_id INT NOT NULL,
        quantity INT NOT NULL,
        price DECIMAL(8,2) NOT NULL,
        FOREIGN KEY (order_id) REFERENCES orders(id) ON DELETE CASCADE,
        FOREIGN KEY (food_id) REFERENCES foods(id)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4""",
    """CREATE TABLE IF NOT EXISTS favorites (
        user_id INT NOT NULL,
        restaurant_id INT NOT NULL,
        PRIMARY KEY (user_id, restaurant_id),
        FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
        FOREIGN KEY (restaurant_id) REFERENCES restaurants(id) ON DELETE CASCADE
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4""",
]

DEFAULT_ADDRESS = "1234 Street Name, City Name"
DEFAULT_NOTE = "Orders must stay warm"

SEED_TABLES = [
    ("users", ("username", "password", "full_name", "address", "note", "card_number",
               "card_expiry", "balance", "avatar"),
     [("james", hash_password("james123"), "James", DEFAULT_ADDRESS, DEFAULT_NOTE,
       "**** **** **** 1234", "12/34", 500.00, "avatar_james.png")]),
    ("categories", ("name", "image"),
     [("Pizza", "cat_pizza.png"), ("Burger", "cat_burger.png"),
      ("Fried Chicken", "cat_chicken.png"), ("Noodles", "cat_noodles.png")]),
    ("restaurants", ("category_id", "name", "address", "description", "rating", "image"),
     [(3, "Best Restaurant", DEFAULT_ADDRESS,
       "Crispy fried chicken and golden wings cooked fresh every day, served hot and fast.", 4.5, "rest_best.png"),
      (1, "Pizza Corner", "88 Oak Avenue, City Name",
       "Stone-baked pizzas with fresh dough, rich tomato sauce and plenty of cheese.", 4.0, "rest_pizza_corner.png"),
      (2, "Burger Town", "17 Market Street, City Name",
       "Juicy handmade burgers with toasted buns and crispy fries on the side.", 4.0, "rest_burger_town.png"),
      (4, "Noodle House", "52 River Road, City Name",
       "Warm ramen and spicy noodles inspired by classic Asian street food.", 5.0, "rest_noodle_house.png"),
      (1, "Napoli Slice", "9 Garden Lane, City Name",
       "Neapolitan style pizza baked in a wood-fired oven with imported ingredients.", 4.5, "rest_napoli.png"),
      (2, "Grill House", "301 Central Plaza, City Name",
       "Flame-grilled beef burgers, loaded sandwiches and thick milkshakes.", 3.5, "rest_grill_house.png")]),
    ("foods", ("category_id", "restaurant_id", "name", "price", "rating", "image", "sold"),
     [(1, 2, "Margherita Pizza", 4.50, 4.5, "food_margherita.png", 42),
      (1, 2, "Pepperoni Pizza", 5.50, 4.0, "food_pepperoni.png", 38),
      (1, 5, "Four Cheese Pizza", 6.00, 5.0, "food_four_cheese.png", 25),
      (2, 3, "Classic Burger", 4.50, 5.0, "food_classic_burger.png", 55),
      (2, 3, "Cheese Burger", 5.00, 4.0, "food_cheese_burger.png", 47),
      (2, 6, "Double Beef Burger", 7.00, 4.5, "food_double_burger.png", 30),
      (3, 1, "Crispy Chicken", 5.50, 5.0, "food_crispy_chicken.png", 60),
      (3, 1, "Chicken Wings", 4.00, 4.0, "food_wings.png", 35),
      (4, 4, "Shoyu Ramen", 6.00, 5.0, "food_ramen.png", 44),
      (4, 4, "Spicy Noodles", 5.00, 4.0, "food_spicy_noodles.png", 28)]),
]
SEED_FAVORITES = [(1, 1), (1, 4), (1, 3)]
# (hari yang lalu, status, [(food_id, jumlah)])
SEED_ORDERS = [
    (0, "Pending", [(7, 1), (4, 1)]),
    (1, "Delivered", [(7, 2), (8, 1)]),
    (2, "Delivered", [(4, 1), (5, 2)]),
    (4, "Delivered", [(1, 2), (9, 1)]),
    (6, "Cancelled", [(10, 1)]),
    (35, "Delivered", [(3, 1), (2, 1)]),
    (70, "Delivered", [(6, 2), (9, 1)]),
]


class Database:
    """Mengelola koneksi MySQL. Atribut koneksi bersifat private (encapsulation)."""

    def __init__(self, host="localhost", user="root", password="",
                 database="food_delivery", port=3306):
        self.__params = {"host": host, "user": user, "password": password, "port": int(port)}
        self.__database = database
        self.__connection = None

    @property
    def host(self):
        return self.__params["host"]

    @property
    def name(self):
        return self.__database

    # ---------- koneksi ----------
    def connect(self):
        try:
            try:
                self.__connection = mysql.connector.connect(
                    database=self.__database, autocommit=True, **self.__params)
            except Error as err:
                if err.errno != errorcode.ER_BAD_DB_ERROR:
                    raise
                self.__create_database()
                self.__connection = mysql.connector.connect(
                    database=self.__database, autocommit=True, **self.__params)
        except Error as err:
            raise DatabaseError(self.__explain(err)) from err

    def __create_database(self):
        conn = mysql.connector.connect(**self.__params)
        try:
            cur = conn.cursor()
            cur.execute(f"CREATE DATABASE IF NOT EXISTS `{self.__database}` CHARACTER SET utf8mb4")
            cur.close()
        finally:
            conn.close()

    @staticmethod
    def __explain(err):
        if err.errno == errorcode.ER_ACCESS_DENIED_ERROR:
            return ("Username atau password MySQL salah.\n"
                    "Atur DB_USER / DB_PASSWORD di main.py atau lewat environment variable.")
        if err.errno in (2003, 2002, 2005):
            return ("Tidak dapat terhubung ke server MySQL.\n"
                    "Jalankan MySQL di XAMPP Control Panel (tombol Start) lalu coba lagi.")
        return f"Kesalahan database: {err}"

    def __ensure(self):
        if self.__connection is None:
            self.connect()
            return
        try:
            self.__connection.ping(reconnect=True, attempts=2, delay=1)
        except Error:
            self.connect()

    def is_connected(self):
        try:
            self.__ensure()
            return True
        except DatabaseError:
            return False

    def close(self):
        if self.__connection is not None:
            try:
                self.__connection.close()
            except Error:
                pass
            self.__connection = None

    # ---------- operasi ----------
    def execute(self, query, params=None):
        """INSERT / UPDATE / DELETE. Mengembalikan lastrowid."""
        self.__ensure()
        cur = self.__connection.cursor()
        try:
            cur.execute(query, params or ())
            return cur.lastrowid
        except Error as err:
            raise DatabaseError(f"Query gagal: {err}") from err
        finally:
            cur.close()

    def fetch_all(self, query, params=None):
        self.__ensure()
        cur = self.__connection.cursor(dictionary=True)
        try:
            cur.execute(query, params or ())
            return cur.fetchall()
        except Error as err:
            raise DatabaseError(f"Query gagal: {err}") from err
        finally:
            cur.close()

    def fetch_one(self, query, params=None):
        rows = self.fetch_all(query, params)
        return rows[0] if rows else None

    @contextmanager
    def transaction(self):
        """Transaksi atomik: commit jika sukses, rollback jika ada error apa pun."""
        self.__ensure()
        conn = self.__connection
        cur = conn.cursor(dictionary=True)
        try:
            conn.start_transaction()
            yield cur
            conn.commit()
        except Error as err:
            conn.rollback()
            raise DatabaseError(f"Transaksi gagal: {err}") from err
        except Exception:
            conn.rollback()
            raise
        finally:
            cur.close()

    # ---------- inisialisasi ----------
    def initialize(self):
        """Membuat tabel bila belum ada dan mengisi data contoh bila kosong."""
        for statement in SCHEMA:
            self.execute(statement)
        if self.fetch_one("SELECT COUNT(*) AS n FROM users")["n"] == 0:
            self.__seed()

    def __seed(self):
        with self.transaction() as cur:
            for table, columns, rows in SEED_TABLES:
                marks = ", ".join(["%s"] * len(columns))
                cur.executemany(
                    f"INSERT INTO {table} ({', '.join(columns)}) VALUES ({marks})", rows)
            cur.executemany("INSERT INTO favorites (user_id, restaurant_id) VALUES (%s, %s)",
                            SEED_FAVORITES)
            prices = {i + 1: row[3] for i, row in enumerate(SEED_TABLES[3][2])}
            for number, (days, status, items) in enumerate(SEED_ORDERS, 1):
                total = sum(prices[food] * qty for food, qty in items)
                cur.execute(
                    "INSERT INTO orders (id, user_id, order_time, address, note, total, status) "
                    "VALUES (%s, 1, NOW() - INTERVAL %s DAY, %s, %s, %s, %s)",
                    (number, days, DEFAULT_ADDRESS, DEFAULT_NOTE, total, status))
                for food, qty in items:
                    cur.execute(
                        "INSERT INTO order_items (order_id, food_id, quantity, price) "
                        "VALUES (%s, %s, %s, %s)", (number, food, qty, prices[food]))
