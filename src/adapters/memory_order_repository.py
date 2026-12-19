from src.application.ports import OrderNotFound, PersistenceError, OrderRepository
from src.domain.order import Order, OrderStatus


class MemoryOrderRepository(OrderRepository):
    def __init__(self):
        self.orders: dict[str, Order] = {}
        self.fail_read = self.fail_write = False
        self.writes = 0

    def get(self, order_id: str) -> Order:
        if self.fail_read:
            raise PersistenceError()
        if order_id not in self.orders:
            raise OrderNotFound()
        return self.orders[order_id]

    def save(self, order: Order) -> None:
        if self.fail_write:
            raise PersistenceError()
        self.orders[order.order_id] = order
        self.writes += 1

    def list(self, status: OrderStatus | None = None) -> list[Order]:
        if self.fail_read:
            raise PersistenceError()
        return [o for o in self.orders.values() if status is None or o.status == status]
