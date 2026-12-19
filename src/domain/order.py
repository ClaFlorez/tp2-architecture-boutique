"""Domaine étudié au livrable 5. Les montants sont exprimés en cents."""

from dataclasses import dataclass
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

    def __post_init__(self) -> None:
        if self.quantity <= 0:
            raise ValueError("La quantité doit être strictement positive.")

    def subtotal(self) -> int:
        return self.quantity * self.unit_price


@dataclass(init=False)
class Order:
    order_id: str
    _items: list[OrderItem]
    status: OrderStatus

    def __init__(
        self,
        order_id: str,
        items: list[OrderItem],
        status: OrderStatus = OrderStatus.CREATED,
    ) -> None:
        self.order_id = order_id
        self._items = list(items)
        self.status = status
        # Avec un constructeur explicite, on appelle la validation ici.
        self.__post_init__()

    def __post_init__(self) -> None:
        if not self._items:
            raise ValueError("La commande doit contenir au moins un produit.")
        if not isinstance(self.status, OrderStatus):
            raise ValueError("État de commande invalide.")

    @property
    def items(self) -> tuple[OrderItem, ...]:
        return tuple(self._items)

    def total(self) -> int:
        return sum(item.subtotal() for item in self.items)

    def can_pay(self) -> bool:
        return self.status == OrderStatus.CREATED

    def mark_as_paid(self) -> None:
        if not self.can_pay():
            raise ValueError("Cette commande ne peut pas être payée.")
        self.status = OrderStatus.PAID

    def can_cancel(self) -> bool:
        return self.status == OrderStatus.CREATED

    def cancel(self) -> None:
        if not self.can_cancel():
            raise ValueError("Cette commande ne peut pas être annulée.")
        self.status = OrderStatus.CANCELLED

    def add_item(self, item: OrderItem) -> None:
        if self.status == OrderStatus.CANCELLED:
            raise ValueError("Une commande annulée ne peut pas être modifiée.")
        self._items.append(item)
