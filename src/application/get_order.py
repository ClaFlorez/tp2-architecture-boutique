from src.application.ports import OrderRepository
from src.domain.order import Order


class GetOrder:
    def __init__(self, repository: OrderRepository):
        self.repository = repository

    def execute(self, order_id: str) -> Order:
        return self.repository.get(order_id)
