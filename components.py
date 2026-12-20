"""Komponen UI yang dipakai ulang: kartu, sidebar, top bar, panel My Order, login."""
import functools
import tkinter as tk
from datetime import datetime
from tkinter import messagebox

import customtkinter as ctk

from database import DatabaseError
from managers import OrderError
from theme import ImageStore, Theme, font, plural, shorten, stars


def guarded(func):
    """Decorator: menampilkan dialog jika terjadi error database / aturan pesanan."""
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except (DatabaseError, OrderError) as err:
            messagebox.showerror("Error", str(err))
    return wrapper


def bind_click(widget, command):
    """Membuat seluruh area kartu (termasuk anak-anaknya) bisa diklik."""
    def handler(_event=None):
        command()

    def _bind(w):
        if isinstance(w, ctk.CTkButton):
            return
        try:
            w.bind("<Button-1>", handler, add="+")
            w.configure(cursor="hand2")
        except Exception:
            pass
        for child in w.winfo_children():
            _bind(child)
    _bind(widget)


def center_on(window, parent, width, height):
    x = parent.winfo_rootx() + (parent.winfo_width() - width) // 2
    y = parent.winfo_rooty() + (parent.winfo_height() - height) // 2
    window.geometry(f"{width}x{height}+{max(x, 0)}+{max(y, 0)}")


class Card(ctk.CTkFrame):
    def __init__(self, master, **kwargs):
        kwargs.setdefault("fg_color", Theme.CARD)
        kwargs.setdefault("corner_radius", 14)
        super().__init__(master, **kwargs)


class CategoryCard(Card):
    def __init__(self, master, category, on_click):
        super().__init__(master)
        img = ImageStore.get(category.image, (124, 84), category.name, radius=10)
        ctk.CTkLabel(self, text="", image=img).pack(padx=8, pady=(8, 4))
        ctk.CTkLabel(self, text=shorten(category.name, 16), font=font(13, True),
                     text_color=Theme.TEXT, anchor="w").pack(fill="x", padx=12)
        ctk.CTkLabel(self, text=plural(category.restaurant_count, "restaurant"), font=font(11),
                     text_color=Theme.MUTED, anchor="w").pack(fill="x", padx=12, pady=(0, 10))
        bind_click(self, lambda: on_click(category))


class MealCard(Card):
    def __init__(self, master, food, on_click):
        super().__init__(master)
        img = ImageStore.get(food.image, (124, 84), food.name, radius=10)
        ctk.CTkLabel(self, text="", image=img).pack(padx=8, pady=(8, 4))
        ctk.CTkLabel(self, text=shorten(food.name, 17), font=font(13, True),
                     text_color=Theme.TEXT, anchor="w").pack(fill="x", padx=12)
        ctk.CTkLabel(self, text=stars(food.rating), font=font(11), text_color=Theme.GOLD,
                     anchor="w").pack(fill="x", padx=12)
        ctk.CTkLabel(self, text=f"{Theme.money(food.price)}  +  Add", font=font(12, True),
                     text_color=Theme.GREEN, anchor="w").pack(fill="x", padx=12, pady=(0, 10))
        bind_click(self, lambda: on_click(food))


class RestaurantCard(Card):
    def __init__(self, master, restaurant, on_favorite):
        super().__init__(master)
        img = ImageStore.get(restaurant.image, (250, 118), restaurant.name, radius=12)
        ctk.CTkLabel(self, text="", image=img).pack(padx=8, pady=(8, 4))
        top = ctk.CTkFrame(self, fg_color="transparent")
        top.pack(fill="x", padx=12)
        ctk.CTkLabel(top, text=shorten(restaurant.name, 22), font=font(14, True),
                     text_color=Theme.TEXT, anchor="w").pack(side="left")
        ctk.CTkButton(top, text="♥" if restaurant.is_favorite else "♡", width=30, height=26,
                      fg_color="transparent", hover_color=Theme.GREEN_PALE,
                      text_color=Theme.RED, font=font(16),
                      command=lambda: on_favorite(restaurant)).pack(side="right")
        ctk.CTkLabel(self, text=f"{stars(restaurant.rating)}  {restaurant.rating:.1f}",
                     font=font(12), text_color=Theme.GOLD, anchor="w").pack(fill="x", padx=12)
        ctk.CTkLabel(self, text=f"📍 {shorten(restaurant.address, 34)}", font=font(11),
                     text_color=Theme.GREEN_DARK, anchor="w").pack(fill="x", padx=12, pady=(2, 0))
        ctk.CTkLabel(self, text=restaurant.description, font=font(11), text_color=Theme.MUTED,
                     anchor="w", justify="left", wraplength=230).pack(fill="x", padx=12, pady=(2, 12))


class OrderInfoDialog(ctk.CTkToplevel):
    """Dialog untuk mengubah alamat dan catatan pada pesanan yang sedang dibuat."""

    def __init__(self, master, cart, on_done):
        super().__init__(master, fg_color=Theme.CARD)
        self.cart, self.on_done = cart, on_done
        self.title("Edit Order Info")
        self.resizable(False, False)
        self.transient(master)
        center_on(self, master, 420, 330)
        ctk.CTkLabel(self, text="Edit Order Info", font=font(20, True),
                     text_color=Theme.TEXT).pack(anchor="w", padx=26, pady=(22, 6))
        self.entries = {}
        for key, label in (("address", "Delivery address"), ("note", "Order note")):
            ctk.CTkLabel(self, text=label, font=font(12, True),
                         text_color=Theme.MUTED).pack(anchor="w", padx=26, pady=(8, 2))
            entry = ctk.CTkEntry(self, height=38, corner_radius=10, border_color=Theme.BORDER,
                                 fg_color="#F8FAFC", text_color=Theme.TEXT)
            entry.insert(0, getattr(cart, key))
            entry.pack(fill="x", padx=26)
            self.entries[key] = entry
        row = ctk.CTkFrame(self, fg_color="transparent")
        row.pack(fill="x", padx=26, pady=24)
        ctk.CTkButton(row, text="Cancel", fg_color="#E2E8F0", hover_color="#CBD5E1",
                      text_color=Theme.TEXT, height=38, corner_radius=12,
                      command=self.destroy).pack(side="left", expand=True, fill="x", padx=(0, 6))
        ctk.CTkButton(row, text="Save", fg_color=Theme.GREEN, hover_color=Theme.GREEN_DARK,
                      height=38, corner_radius=12, command=self._save
                      ).pack(side="left", expand=True, fill="x", padx=(6, 0))
        self.after(150, self._grab)

    def _grab(self):
        try:
            self.grab_set()
            self.focus_force()
        except Exception:
            pass

    def _save(self):
        self.cart.address = self.entries["address"].get().strip()
        self.cart.note = self.entries["note"].get().strip()
        self.on_done()
        self.destroy()


class CartPanel(Card):
    """Panel 'My Order' di sisi kanan dashboard."""

    def __init__(self, master, app):
        super().__init__(master, width=330, corner_radius=18)
        self.app = app
        self.pack_propagate(False)
        app.cart.add_listener(self.refresh)

        head = ctk.CTkFrame(self, fg_color="transparent")
        head.pack(fill="x", padx=18, pady=(18, 8))
        ctk.CTkLabel(head, text="My Order", font=font(18, True), text_color=Theme.TEXT).pack(side="left")
        ctk.CTkButton(head, text="Edit", width=44, height=24, fg_color="transparent",
                      hover_color=Theme.GREEN_PALE, text_color=Theme.GREEN, font=font(12, True),
                      command=self._edit).pack(side="right")

        info = ctk.CTkFrame(self, fg_color="transparent")
        info.pack(fill="x", padx=18)
        self.time_label = self._info_row(info, "🕘")
        self.address_label = self._info_row(info, "📍")
        self.note_label = self._info_row(info, "💬")

        # bagian bawah dipack lebih dulu agar selalu terlihat
        ctk.CTkButton(self, text="Checkout", height=44, corner_radius=22, font=font(14, True),
                      fg_color=Theme.GREEN, hover_color=Theme.GREEN_DARK,
                      command=app.checkout).pack(side="bottom", fill="x", padx=18, pady=(4, 18))
        total_row = ctk.CTkFrame(self, fg_color="transparent")
        total_row.pack(side="bottom", fill="x", padx=18, pady=(6, 4))
        ctk.CTkLabel(total_row, text="Total", font=font(14), text_color=Theme.MUTED).pack(side="left")
        self.total_label = ctk.CTkLabel(total_row, text="", font=font(17, True), text_color=Theme.TEXT)
        self.total_label.pack(side="right")
        self._build_payment_card()

        self.items_frame = ctk.CTkScrollableFrame(self, fg_color="transparent")
        self.items_frame.pack(fill="both", expand=True, padx=8, pady=(8, 0))
        self.refresh()

    @staticmethod
    def _info_row(parent, icon):
        row = ctk.CTkFrame(parent, fg_color="transparent")
        row.pack(fill="x", pady=3)
        ctk.CTkLabel(row, text=icon, width=30, height=30, corner_radius=8, fg_color=Theme.GREEN_LIGHT,
                     font=font(12)).pack(side="left")
        label = ctk.CTkLabel(row, text="", font=font(12), text_color=Theme.TEXT, anchor="w",
                             justify="left", wraplength=230)
        label.pack(side="left", padx=10, fill="x")
        return label

    def _build_payment_card(self):
        card = ctk.CTkFrame(self, fg_color=Theme.GREEN, corner_radius=14)
        card.pack(side="bottom", fill="x", padx=18, pady=(8, 4))
        ctk.CTkLabel(card, text="✔", width=22, height=22, corner_radius=11, fg_color="white",
                     text_color=Theme.GREEN, font=font(11, True)).grid(
            row=0, column=0, sticky="w", padx=14, pady=(12, 0))
        self.card_number = ctk.CTkLabel(card, text="", font=font(14, True), text_color="white")
        self.card_number.grid(row=1, column=0, columnspan=3, sticky="w", padx=14, pady=(4, 6))
        heads = ("AVAILABLE FUNDS", "EXPIRES", "CVV")
        self.card_values = []
        for col, head in enumerate(heads):
            ctk.CTkLabel(card, text=head, font=font(8), text_color="#CDEFD9").grid(
                row=2, column=col, sticky="w", padx=(14, 6))
            value = ctk.CTkLabel(card, text="", font=font(11, True), text_color="white")
            value.grid(row=3, column=col, sticky="w", padx=(14, 6), pady=(0, 12))
            self.card_values.append(value)

    def _edit(self):
        OrderInfoDialog(self.winfo_toplevel(), self.app.cart, self.refresh)

    def refresh(self):
        user, cart = self.app.user, self.app.cart
        if user is None:
            return
        self.time_label.configure(text=datetime.now().strftime("%I:%M %p"))
        self.address_label.configure(text=cart.address or "-")
        self.note_label.configure(text=cart.note or "Orders must stay warm" if not cart.note else cart.note)
        self.card_number.configure(text=user.card_number)
        self.card_values[0].configure(text=Theme.money(user.balance))
        self.card_values[1].configure(text=user.card_expiry)
        self.card_values[2].configure(text="•••")
        self.total_label.configure(text=Theme.money(cart.total))

        for widget in self.items_frame.winfo_children():
            widget.destroy()
        if cart.is_empty:
            ctk.CTkLabel(self.items_frame, text="Your order is empty.\nClick a meal to add it.",
                         font=font(12), text_color=Theme.MUTED).pack(pady=26)
        for item in cart.items:
            self._item_row(item)

    def _item_row(self, item):
        cart = self.app.cart
        row = ctk.CTkFrame(self.items_frame, fg_color="transparent")
        row.pack(fill="x", pady=5, padx=6)
        row.grid_columnconfigure(1, weight=1)
        ctk.CTkLabel(row, text="", image=ImageStore.get(item.image, (44, 44), item.name, radius=8)
                     ).grid(row=0, column=0, rowspan=2, padx=(0, 8))
        ctk.CTkLabel(row, text=shorten(item.name, 18), font=font(12, True), text_color=Theme.TEXT,
                     anchor="w").grid(row=0, column=1, sticky="w")
        ctk.CTkLabel(row, text=Theme.money(item.subtotal), font=font(12, True),
                     text_color=Theme.TEXT).grid(row=0, column=2, sticky="e")
        ctrl = ctk.CTkFrame(row, fg_color=Theme.GREEN_PALE, corner_radius=8)
        ctrl.grid(row=1, column=1, sticky="w", pady=(2, 0))
        for text, cmd in (("−", lambda: cart.decrease(item.food_id)),):
            ctk.CTkButton(ctrl, text=text, width=24, height=22, corner_radius=6, fg_color="transparent",
                          hover_color=Theme.GREEN_LIGHT, text_color=Theme.GREEN, font=font(13, True),
                          command=cmd).pack(side="left")
        ctk.CTkLabel(ctrl, text=str(item.quantity), width=22, font=font(12, True),
                     text_color=Theme.TEXT).pack(side="left")
        ctk.CTkButton(ctrl, text="+", width=24, height=22, corner_radius=6, fg_color="transparent",
                      hover_color=Theme.GREEN_LIGHT, text_color=Theme.GREEN, font=font(13, True),
                      command=lambda: cart.increase(item.food_id)).pack(side="left")
        ctk.CTkButton(row, text="✕", width=24, height=22, fg_color="transparent",
                      hover_color="#FDE8E8", text_color=Theme.RED, font=font(12),
                      command=lambda: cart.remove(item.food_id)).grid(row=1, column=2, sticky="e")


class Sidebar(ctk.CTkFrame):
    ITEMS = (("Dashboard", "▦"), ("Orders", "🧾"), ("Restaurants", "📍"), ("Finance", "💰"))

    def __init__(self, master, app):
        super().__init__(master, width=220, corner_radius=22, fg_color=Theme.GREEN)
        self.app = app
        self.pack_propagate(False)
        self.avatar = ctk.CTkLabel(self, text="")
        self.avatar.pack(pady=(28, 10))
        self.hello = ctk.CTkLabel(self, text="", font=font(15, True), text_color="white")
        self.hello.pack()
        self.sub = ctk.CTkLabel(self, text="", font=font(10), text_color="#D7F1E1")
        self.sub.pack(pady=(0, 24))
        self.buttons = {}
        for name, icon in self.ITEMS:
            self.buttons[name] = self._nav(f"  {icon}   {name}", lambda n=name: app.navigate(n))
        self._nav("  ⎋   Logout", app.logout)
        ctk.CTkButton(self, text="Start new order", height=40, corner_radius=20, font=font(13, True),
                      fg_color=Theme.ORANGE, hover_color=Theme.ORANGE_HOVER, text_color="white",
                      command=app.start_new_order).pack(side="bottom", fill="x", padx=22, pady=22)
        self.update_user(app.user)

    def _nav(self, text, command):
        btn = ctk.CTkButton(self, text=text, anchor="w", height=42, corner_radius=12,
                            fg_color="transparent", hover_color=Theme.GREEN_DARK, text_color="white",
                            font=font(13, True), command=command)
        btn.pack(fill="x", padx=16, pady=3)
        return btn

    @staticmethod
    def _lunch_text():
        now = datetime.now()
        lunch = now.replace(hour=12, minute=0, second=0, microsecond=0)
        if now < lunch:
            hours = max(1, round((lunch - now).seconds / 3600))
            return "It's 1 hour until lunch!" if hours == 1 else f"It's {hours} hours until lunch!"
        return "Time for something tasty!"

    def update_user(self, user):
        self.avatar.configure(image=ImageStore.get(user.avatar, (88, 88), user.full_name, circle=True))
        self.hello.configure(text=f"Hello {user.first_name}")
        self.sub.configure(text=self._lunch_text())

    def set_active(self, name):
        for key, btn in self.buttons.items():
            if key == name:
                btn.configure(fg_color="white", text_color=Theme.GREEN, hover_color="white")
            else:
                btn.configure(fg_color="transparent", text_color="white", hover_color=Theme.GREEN_DARK)


class TopBar(ctk.CTkFrame):
    def __init__(self, master, app):
        super().__init__(master, fg_color="transparent")
        self.app = app
        self._after_id = None
        self.grid_columnconfigure(0, weight=1)
        self.entry = ctk.CTkEntry(self, placeholder_text="🔍  Search meals or restaurants", height=42,
                                  corner_radius=16, fg_color=Theme.GREEN_LIGHT, border_width=0,
                                  text_color=Theme.TEXT, font=font(13))
        self.entry.grid(row=0, column=0, sticky="ew", padx=(0, 16))
        self.entry.bind("<KeyRelease>", self._on_key)
        for col, (icon, cmd) in enumerate((("?", app.show_help), ("⚙", app.open_settings),
                                           ("🔔", app.show_notifications)), 1):
            ctk.CTkButton(self, text=icon, width=36, height=36, corner_radius=18, fg_color=Theme.CARD,
                          hover_color=Theme.GREEN_LIGHT, text_color=Theme.TEXT, font=font(14),
                          command=cmd).grid(row=0, column=col, padx=3)
        profile = ctk.CTkFrame(self, fg_color="transparent")
        profile.grid(row=0, column=4, padx=(10, 0))
        self.avatar = ctk.CTkLabel(profile, text="")
        self.avatar.pack(side="left")
        self.name = ctk.CTkLabel(profile, text="", font=font(13, True), text_color=Theme.TEXT)
        self.name.pack(side="left", padx=(8, 0))
        self.update_user(app.user)

    def _on_key(self, _event=None):
        if self._after_id:
            self.after_cancel(self._after_id)
        self._after_id = self.after(300, lambda: self.app.search(self.entry.get()))

    def clear(self):
        self.entry.delete(0, "end")

    def update_user(self, user):
        self.avatar.configure(image=ImageStore.get(user.avatar, (34, 34), user.full_name, circle=True))
        self.name.configure(text=user.first_name + "  ⌄")


class LoginFrame(ctk.CTkFrame):
    def __init__(self, master, on_login):
        super().__init__(master, fg_color=Theme.GREEN, corner_radius=0)
        self.on_login = on_login
        card = Card(self, width=400, height=500, corner_radius=24)
        card.place(relx=0.5, rely=0.5, anchor="center")
        card.pack_propagate(False)
        ctk.CTkLabel(card, text="🍽", width=64, height=64, corner_radius=32, fg_color=Theme.GREEN_LIGHT,
                     font=font(28)).pack(pady=(34, 10))
        ctk.CTkLabel(card, text="Food Delivery", font=font(26, True), text_color=Theme.GREEN).pack()
        ctk.CTkLabel(card, text="Sign in to continue", font=font(13), text_color=Theme.MUTED).pack(pady=(0, 18))
        self.username = ctk.CTkEntry(card, placeholder_text="Username", height=42, corner_radius=12,
                                     border_color=Theme.BORDER, fg_color="#F8FAFC", text_color=Theme.TEXT)
        self.username.pack(fill="x", padx=36, pady=6)
        self.password = ctk.CTkEntry(card, placeholder_text="Password", show="•", height=42,
                                     corner_radius=12, border_color=Theme.BORDER, fg_color="#F8FAFC",
                                     text_color=Theme.TEXT)
        self.password.pack(fill="x", padx=36, pady=6)
        self.error = ctk.CTkLabel(card, text="", font=font(12), text_color=Theme.RED, wraplength=320)
        self.error.pack(pady=(4, 0))
        ctk.CTkButton(card, text="Login", height=44, corner_radius=22, font=font(14, True),
                      fg_color=Theme.GREEN, hover_color=Theme.GREEN_DARK,
                      command=self._submit).pack(fill="x", padx=36, pady=(10, 8))
        ctk.CTkLabel(card, text="Demo account:  james  /  james123", font=font(11),
                     text_color=Theme.MUTED).pack(pady=(6, 0))
        for entry in (self.username, self.password):
            entry.bind("<Return>", lambda _e: self._submit())
        self.after(200, self.username.focus_set)

    def _submit(self):
        message = self.on_login(self.username.get(), self.password.get())
        if message:                       # None = sukses (frame ini sudah dihancurkan)
            self.error.configure(text=message)
            self.password.delete(0, "end")


class BarChart(tk.Canvas):
    """Grafik batang sederhana yang menggambar ulang saat ukuran berubah."""

    def __init__(self, master, **kwargs):
        super().__init__(master, bg=Theme.CARD, highlightthickness=0, **kwargs)
        self.data = []
        self.bind("<Configure>", lambda _e: self.redraw())

    def set_data(self, data):
        self.data = data
        self.redraw()

    def redraw(self):
        self.delete("all")
        w, h = self.winfo_width(), self.winfo_height()
        if w < 80 or h < 80 or not self.data:
            return
        left, right, top, bottom = 56, 16, 20, 34
        peak = max(v for _, v in self.data)
        step = max(1, int(peak / 4 + 0.999)) if peak else 1
        top_value = step * 4
        plot_h = h - top - bottom
        for i in range(5):
            y = top + plot_h * i / 4
            self.create_line(left, y, w - right, y, fill=Theme.BORDER)
            self.create_text(left - 8, y, text=Theme.money(top_value * (4 - i) / 4).replace(".00", ""),
                             anchor="e", fill=Theme.MUTED, font=(Theme.FONT, 9))
        slot = (w - left - right) / len(self.data)
        bar_w = min(54, slot * 0.55)
        for idx, (label, value) in enumerate(self.data):
            x0 = left + slot * idx + (slot - bar_w) / 2
            y1 = h - bottom
            y0 = y1 - plot_h * value / top_value
            if value > 0:
                self.create_rectangle(x0, y0, x0 + bar_w, y1, fill=Theme.GREEN, outline="")
                self.create_text(x0 + bar_w / 2, y0 - 9, text=Theme.money(value),
                                 fill=Theme.TEXT, font=(Theme.FONT, 9, "bold"))
            else:
                self.create_rectangle(x0, y1 - 2, x0 + bar_w, y1, fill=Theme.BORDER, outline="")
            self.create_text(x0 + bar_w / 2, h - bottom + 16, text=label, fill=Theme.MUTED,
                             font=(Theme.FONT, 9))
