"""Contrats et données échangées. Les montants sont exprimés en cents."""

from dataclasses import dataclass
from typing import Protocol

from src.domain.order import Order, OrderStatus


class OrderRepository(Protocol):
    def get(self, order_id: str) -> Order:
        ...

    def save(self, order: Order) -> None:
        ...

    def list(self, status: OrderStatus | None = None) -> list[Order]:
        ...


@dataclass(frozen=True)
class PaymentResult:
    confirmed: bool
    transaction_id: str


class PaymentGateway(Protocol):
    def charge(
        self, order_id: str, amount: int, idempotency_key: str
    ) -> PaymentResult:
        ...


@dataclass(frozen=True)
class PayOrderCommand:
    order_id: str
    amount: int
    idempotency_key: str


@dataclass(frozen=True)
class PayOrderResponse:
    order_id: str
    status: OrderStatus
    amount: int
    transaction_id: str


class PayOrderUseCase(Protocol):
    def execute(self, command: PayOrderCommand) -> PayOrderResponse:
        ...
