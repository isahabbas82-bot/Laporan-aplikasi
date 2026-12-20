"""Food Delivery Dashboard - titik masuk aplikasi.

Jalankan:  python main.py
"""
import os
import sys
from tkinter import messagebox

import customtkinter as ctk

from components import LoginFrame, Sidebar, TopBar
from database import Database, DatabaseError
from managers import FoodManager, OrderError, OrderManager, RestaurantManager, UserManager
from models import Cart
from theme import Theme
from views.dashboard_view import DashboardView
from views.finance_view import FinanceView
from views.orders_view import OrdersView
from views.restaurants_view import RestaurantsView
from views.settings_view import SettingsView

# ====== KONFIGURASI MYSQL (XAMPP: user root, password kosong) ======
DB_CONFIG = {
    "host": os.getenv("DB_HOST", "localhost"),
    "port": int(os.getenv("DB_PORT", "3306")),
    "user": os.getenv("DB_USER", "root"),
    "password": os.getenv("DB_PASSWORD", ""),
    "database": os.getenv("DB_NAME", "food_delivery"),
}


class FoodDeliveryApp(ctk.CTk):
    """Kelas utama: merakit manager, login, sidebar, top bar, dan semua view."""

    def __init__(self, database):
        super().__init__()
        ctk.set_appearance_mode("light")
        self.db = database
        self.users = UserManager(database)
        self.foods = FoodManager(database)
        self.restaurants = RestaurantManager(database)
        self.orders = OrderManager(database)
        self.user, self.cart = None, None
        self.views, self.current, self.screen = {}, None, None

        self.title("Food Delivery Dashboard")
        self.geometry("1366x800")
        self.minsize(1100, 700)
        self.configure(fg_color=Theme.BG)
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)
        self.protocol("WM_DELETE_WINDOW", self._on_close)
        self.show_login()

    # ---------- layar ----------
    def _new_screen(self, **kwargs):
        if self.screen is not None:
            self.screen.destroy()
        self.screen = ctk.CTkFrame(self, **kwargs)
        self.screen.grid(row=0, column=0, sticky="nsew")
        return self.screen

    def show_login(self):
        self.user, self.cart, self.views = None, None, {}
        self.screen.destroy() if self.screen is not None else None
        self.screen = LoginFrame(self, self.login)
        self.screen.grid(row=0, column=0, sticky="nsew")

    def login(self, username, password):
        """Mengembalikan pesan error, atau None jika berhasil."""
        if not username.strip() or not password:
            return "Please enter username and password."
        try:
            user = self.users.authenticate(username, password)
        except DatabaseError as err:
            return str(err)
        if user is None:
            return "Wrong username or password."
        self.user = user
        self.cart = Cart(user.address, user.note)
        self.build_main()
        return None

    def build_main(self):
        screen = self._new_screen(fg_color=Theme.BG, corner_radius=0)
        screen.grid_columnconfigure(1, weight=1)
        screen.grid_rowconfigure(0, weight=1)
        self.sidebar = Sidebar(screen, self)
        self.sidebar.grid(row=0, column=0, sticky="ns", padx=(14, 8), pady=14)
        right = ctk.CTkFrame(screen, fg_color="transparent")
        right.grid(row=0, column=1, sticky="nsew", padx=(8, 14), pady=14)
        right.grid_columnconfigure(0, weight=1)
        right.grid_rowconfigure(1, weight=1)
        self.topbar = TopBar(right, self)
        self.topbar.grid(row=0, column=0, sticky="ew", pady=(0, 12))
        content = ctk.CTkFrame(right, fg_color="transparent")
        content.grid(row=1, column=0, sticky="nsew")
        content.grid_columnconfigure(0, weight=1)
        content.grid_rowconfigure(0, weight=1)
        self.views = {"Dashboard": DashboardView(content, self), "Orders": OrdersView(content, self),
                      "Restaurants": RestaurantsView(content, self), "Finance": FinanceView(content, self),
                      "Settings": SettingsView(content, self)}
        for view in self.views.values():
            view.grid(row=0, column=0, sticky="nsew")
        self.navigate("Dashboard")

    # ---------- navigasi ----------
    def navigate(self, name):
        self.current = name
        self.views[name].tkraise()
        self.sidebar.set_active(name)
        self.views[name].refresh()          # polymorphism: semua view punya refresh()

    def open_settings(self):
        self.navigate("Settings")

    def search(self, keyword):
        self.views["Dashboard"].set_search(keyword.strip())
        self.navigate("Dashboard")

    def start_new_order(self):
        self.topbar.clear()
        self.views["Dashboard"].reset()
        if self.cart.is_empty:
            self.cart.address, self.cart.note = self.user.address, self.user.note
        self.navigate("Dashboard")

    # ---------- user ----------
    def apply_user(self, user):
        self.user = user
        self.sidebar.update_user(user)
        self.topbar.update_user(user)

    def reload_user(self):
        self.apply_user(self.users.get(self.user.id))

    # ---------- aksi ----------
    def checkout(self):
        cart = self.cart
        if cart.is_empty:
            messagebox.showinfo("My Order", "Your order is empty. Click a meal to add it first.")
            return
        lines = "\n".join(item.describe() for item in cart.items)
        if not messagebox.askyesno(
                "Confirm Checkout",
                f"{lines}\n\nTotal: {Theme.money(cart.total)}\nDeliver to: {cart.address or '-'}\n\n"
                "Place this order?"):
            return
        try:
            order_id = self.orders.checkout(self.user.id, cart, cart.address, cart.note)
            total = cart.total
            self.reload_user()
        except (DatabaseError, OrderError) as err:
            messagebox.showerror("Checkout failed", str(err))
            return
        cart.clear()
        messagebox.showinfo("Order placed", f"Order #{order_id} has been placed.\n"
                                            f"{Theme.money(total)} was charged to your card.")
        self.views[self.current].refresh()

    def logout(self):
        if messagebox.askyesno("Logout", "Do you want to log out?"):
            self.show_login()

    def show_help(self):
        messagebox.showinfo("Help", "• Click a category to see its meals.\n• Click a meal to add it "
                                    "to My Order.\n• Use + / − in My Order to change the quantity.\n"
                                    "• Press Checkout to place the order.\n• Use the search box to "
                                    "find meals or restaurants.")

    def show_notifications(self):
        try:
            count = self.orders.pending_count(self.user.id)
        except DatabaseError as err:
            messagebox.showerror("Error", str(err))
            return
        messagebox.showinfo("Notifications", f"You have {count} pending order(s)." if count
                            else "No new notifications.")

    def _on_close(self):
        self.db.close()
        self.destroy()


def main():
    database = Database(**DB_CONFIG)
    try:
        database.connect()
        database.initialize()
    except DatabaseError as err:
        root = ctk.CTk()
        root.withdraw()
        messagebox.showerror("Database Connection Failed", str(err))
        root.destroy()
        sys.exit(1)
    FoodDeliveryApp(database).mainloop()


if __name__ == "__main__":
    main()
