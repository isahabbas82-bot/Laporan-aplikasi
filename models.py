"""Model data: Abstraction (Entity), Inheritance, Polymorphism, Encapsulation."""
from abc import ABC, abstractmethod


class Entity(ABC):
    """Kelas abstrak untuk semua objek yang tersimpan di database."""

    def __init__(self, entity_id=None):
        self._id = entity_id

    @property
    def id(self):
        return self._id

    @abstractmethod
    def to_dict(self):
        """Representasi dictionary."""

    @abstractmethod
    def describe(self):
        """Deskripsi singkat (polymorphism: berbeda di tiap subclass)."""


class NamedEntity(Entity):
    """Entity yang punya nama dan gambar."""

    def __init__(self, name, image="", entity_id=None):
        super().__init__(entity_id)
        self.name = name
        self.image = image

    @property
    def name(self):
        return self.__name

    @name.setter
    def name(self, value):
        value = (value or "").strip()
        if not value:
            raise ValueError("Name cannot be empty.")
        self.__name = value

    @property
    def image(self):
        return self.__image

    @image.setter
    def image(self, value):
        self.__image = (value or "").strip()

    def to_dict(self):
        return {"id": self.id, "name": self.name, "image": self.image}


class RatedEntity(NamedEntity):
    """NamedEntity yang punya rating 0-5."""

    def __init__(self, name, image="", rating=0, entity_id=None):
        super().__init__(name, image, entity_id)
        self.rating = rating

    @property
    def rating(self):
        return self.__rating

    @rating.setter
    def rating(self, value):
        value = float(value or 0)
        if not 0 <= value <= 5:
            raise ValueError("Rating must be between 0 and 5.")
        self.__rating = value


class Category(NamedEntity):
    def __init__(self, name, image="", restaurant_count=0, entity_id=None):
        super().__init__(name, image, entity_id)
        self.restaurant_count = int(restaurant_count or 0)

    def describe(self):
        return f"{self.name} ({self.restaurant_count} restaurants)"

    @classmethod
    def from_row(cls, row):
        return cls(row["name"], row["image"], row.get("restaurant_count", 0), row["id"])


class Restaurant(RatedEntity):
    def __init__(self, name, address="", description="", rating=0, image="",
                 category_id=None, is_favorite=False, entity_id=None):
        super().__init__(name, image, rating, entity_id)
        self.address = address
        self.description = description
        self.category_id = category_id
        self.is_favorite = bool(is_favorite)

    def describe(self):
        return f"{self.name} - {self.rating:.1f} stars"

    def to_dict(self):
        data = super().to_dict()
        data.update(address=self.address, description=self.description,
                    rating=self.rating, is_favorite=self.is_favorite)
        return data

    @classmethod
    def from_row(cls, row):
        return cls(row["name"], row["address"], row["description"], row["rating"], row["image"],
                   row["category_id"], row.get("is_favorite", 0), row["id"])


class Food(RatedEntity):
    def __init__(self, name, price, rating=0, image="", category_id=None, restaurant_id=None,
                 restaurant_name="", sold=0, entity_id=None):
        super().__init__(name, image, rating, entity_id)
        self.price = price
        self.category_id = category_id
        self.restaurant_id = restaurant_id
        self.restaurant_name = restaurant_name
        self.sold = int(sold or 0)

    @property
    def price(self):
        return self.__price

    @price.setter
    def price(self, value):
        value = float(value)
        if value < 0:
            raise ValueError("Price cannot be negative.")
        self.__price = value

    def describe(self):
        return f"{self.name} - ${self.price:.2f}"

    def to_dict(self):
        data = super().to_dict()
        data.update(price=self.price, rating=self.rating, sold=self.sold)
        return data

    @classmethod
    def from_row(cls, row):
        return cls(row["name"], row["price"], row["rating"], row["image"], row["category_id"],
                   row["restaurant_id"], row.get("restaurant_name", ""), row["sold"], row["id"])


class User(Entity):
    def __init__(self, username, full_name, address="", note="", card_number="",
                 card_expiry="", balance=0, avatar="avatar.png", entity_id=None):
        super().__init__(entity_id)
        self.username = username
        self.full_name = full_name
        self.address = address
        self.note = note
        self.card_number = card_number
        self.card_expiry = card_expiry
        self.avatar = avatar
        self.balance = balance

    @property
    def full_name(self):
        return self.__full_name

    @full_name.setter
    def full_name(self, value):
        value = (value or "").strip()
        if not value:
            raise ValueError("Name cannot be empty.")
        self.__full_name = value

    @property
    def first_name(self):
        return self.full_name.split()[0]

    @property
    def balance(self):
        return self.__balance

    @balance.setter
    def balance(self, value):
        value = float(value or 0)
        if value < 0:
            raise ValueError("Balance cannot be negative.")
        self.__balance = value

    def describe(self):
        return f"{self.full_name} (@{self.username})"

    def to_dict(self):
        return {"id": self.id, "username": self.username, "full_name": self.full_name,
                "address": self.address, "note": self.note, "balance": self.balance}

    @classmethod
    def from_row(cls, row):
        return cls(row["username"], row["full_name"], row["address"], row["note"],
                   row["card_number"], row["card_expiry"], row["balance"], row["avatar"], row["id"])


class OrderItem(Entity):
    def __init__(self, food_id, name, price, quantity=1, image="", entity_id=None):
        super().__init__(entity_id)
        self.food_id = food_id
        self.name = name
        self.price = float(price)
        self.image = image
        self.quantity = quantity

    @property
    def quantity(self):
        return self.__quantity

    @quantity.setter
    def quantity(self, value):
        value = int(value)
        if value < 1:
            raise ValueError("Quantity must be at least 1.")
        self.__quantity = value

    @property
    def subtotal(self):
        return self.price * self.quantity

    def describe(self):
        return f"{self.quantity} x {self.name} (${self.subtotal:.2f})"

    def to_dict(self):
        return {"food_id": self.food_id, "name": self.name, "price": self.price,
                "quantity": self.quantity, "subtotal": self.subtotal}

    @classmethod
    def from_food(cls, food, quantity=1):
        return cls(food.id, food.name, food.price, quantity, food.image)

    @classmethod
    def from_row(cls, row):
        return cls(row["food_id"], row["name"], row["price"], row["quantity"],
                   row["image"], row.get("id"))


class Order(Entity):
    STATUSES = ("Pending", "Delivered", "Cancelled")

    def __init__(self, user_id, order_time, address, note, total, status="Pending",
                 items=None, entity_id=None):
        super().__init__(entity_id)
        self.user_id = user_id
        self.order_time = order_time
        self.address = address
        self.note = note
        self.total = float(total)
        self.status = status
        self.items = items or []

    @property
    def status(self):
        return self.__status

    @status.setter
    def status(self, value):
        if value not in self.STATUSES:
            raise ValueError("Invalid order status.")
        self.__status = value

    @property
    def is_pending(self):
        return self.status == "Pending"

    def describe(self):
        return f"Order #{self.id} - ${self.total:.2f} ({self.status})"

    def to_dict(self):
        return {"id": self.id, "order_time": self.order_time, "total": self.total,
                "status": self.status, "items": [i.to_dict() for i in self.items]}

    @classmethod
    def from_row(cls, row):
        return cls(row["user_id"], row["order_time"], row["address"], row["note"],
                   row["total"], row["status"], [], row["id"])


class Cart:
    """Keranjang pesanan. Memberi tahu pendengar (observer) setiap ada perubahan."""

    def __init__(self, address="", note=""):
        self.__items = {}
        self.__listeners = []
        self.address = address
        self.note = note

    def add_listener(self, callback):
        self.__listeners.append(callback)

    def __notify(self):
        for callback in self.__listeners:
            callback()

    @property
    def items(self):
        return list(self.__items.values())

    @property
    def total(self):
        return sum(item.subtotal for item in self.__items.values())

    @property
    def count(self):
        return sum(item.quantity for item in self.__items.values())

    @property
    def is_empty(self):
        return not self.__items

    def add(self, food):
        if food.id in self.__items:
            self.__items[food.id].quantity += 1
        else:
            self.__items[food.id] = OrderItem.from_food(food)
        self.__notify()

    def increase(self, food_id):
        if food_id in self.__items:
            self.__items[food_id].quantity += 1
            self.__notify()

    def decrease(self, food_id):
        item = self.__items.get(food_id)
        if item is None:
            return
        if item.quantity <= 1:
            del self.__items[food_id]
        else:
            item.quantity -= 1
        self.__notify()

    def remove(self, food_id):
        if self.__items.pop(food_id, None) is not None:
            self.__notify()

    def clear(self):
        self.__items.clear()
        self.__notify()
