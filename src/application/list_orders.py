from src.application.ports import OrderRepository
from src.domain.order import Order, OrderStatus


class ListOrders:
    def __init__(self, repository: OrderRepository):
        self.repository = repository

    def execute(self, status: str | None = None) -> list[Order]:
        try:
            state = OrderStatus(status) if status is not None else None
        except ValueError:
            raise ValueError("État inconnu.") from None
        return self.repository.list(state)
