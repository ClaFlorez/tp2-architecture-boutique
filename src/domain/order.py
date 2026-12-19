"""Modèle métier. Tous les prix sont exprimés en cents."""
from dataclasses import dataclass, field, replace
from enum import Enum


class OrderStatus(Enum):
    CREATED = "CREATED"
    PAID = "PAID"
    SHIPPED = "SHIPPED"
    DELIVERED = "DELIVERED"
    CANCELLED = "CANCELLED"


@dataclass(frozen=True)
class OrderItem:
    product_id: str
    name: str
    quantity: int
    unit_price: int

    def __post_init__(self):
        if type(self.quantity) is not int or self.quantity <= 0:
            raise ValueError("La quantité doit être un entier strictement positif.")
        if type(self.unit_price) is not int or self.unit_price < 0:
            raise ValueError("Prix invalide.")
        if not all(isinstance(s, str) and s.strip() for s in (self.product_id, self.name)):
            raise ValueError("Produit incomplet.")

    def subtotal(self) -> int:
        return self.quantity * self.unit_price


@dataclass(frozen=True)
class Order:
    order_id: str
    items: tuple[OrderItem, ...]
    status: OrderStatus = OrderStatus.CREATED
    payment_key: str | None = field(default=None, repr=False)
    transaction_id: str | None = None

    def __post_init__(self):
        if not isinstance(self.order_id, str) or not self.order_id.strip():
            raise ValueError("Identifiant invalide.")
        if not isinstance(self.status, OrderStatus):
            raise ValueError("État de commande invalide.")
        # Une liste reçue du client ne doit pas rester modifiable par référence.
        object.__setattr__(self, "items", tuple(self.items))
        if not self.items or not all(isinstance(i, OrderItem) for i in self.items):
            raise ValueError("La commande doit contenir au moins un produit valide.")

    def total(self) -> int:
        return sum(item.subtotal() for item in self.items)

    def can_pay(self) -> bool:
        return self.status == OrderStatus.CREATED

    def mark_as_paid(self, key: str, reference: str) -> "Order":
        if not self.can_pay() or not key or not reference:
            raise ValueError("Cette commande ne peut pas être payée.")
        return replace(self, status=OrderStatus.PAID, payment_key=key,
                       transaction_id=reference)

    def can_cancel(self) -> bool:
        return self.status == OrderStatus.CREATED

    def cancel(self) -> "Order":
        if not self.can_cancel():
            raise ValueError("Cette commande ne peut pas être annulée.")
        return replace(self, status=OrderStatus.CANCELLED)

    def add_item(self, item: OrderItem) -> "Order":
        if self.status != OrderStatus.CREATED:
            raise ValueError("Cette commande ne peut pas être modifiée.")
        return replace(self, items=self.items + (item,))
