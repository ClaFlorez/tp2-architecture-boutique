from src.adapters.fake_payment_gateway import FakePaymentGateway
from src.adapters.memory_order_repository import MemoryOrderRepository
from src.adapters.http_controller import HttpController
from src.application.create_order import CreateOrder
from src.application.get_order import GetOrder
from src.application.list_orders import ListOrders
from src.application.pay_order import PayOrder, PaymentJournal
from src.application.cancel_order import CancelOrder


def build(repository=None, gateway=None):
    repo = MemoryOrderRepository() if repository is None else repository
    gateway = FakePaymentGateway() if gateway is None else gateway
    journal = PaymentJournal()
    return HttpController(CreateOrder(repo), GetOrder(repo), ListOrders(repo),
                          PayOrder(repo, gateway, journal), CancelOrder(repo, journal))
