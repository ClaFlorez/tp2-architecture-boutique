from src.application.ports import OrderRepository, OrderNotFound
from src.domain.order import Order, OrderItem


class CreateOrder:
    def __init__(self, repository: OrderRepository):
        self.repository = repository

    def execute(self, order_id: str, items: list[OrderItem]) -> Order:
        order = Order(order_id, tuple(items))
        try:
            self.repository.get(order_id)
        except OrderNotFound:
            self.repository.save(order)
            return order
        raise ValueError("Identifiant déjà utilisé.")
