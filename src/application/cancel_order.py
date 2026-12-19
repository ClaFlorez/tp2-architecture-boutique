from src.application.pay_order import PaymentJournal
from src.application.ports import OrderRepository, PendingPayment
from src.domain.order import Order


class CancelOrder:
    def __init__(self, repository: OrderRepository, journal: PaymentJournal):
        self.repository = repository
        self.journal = journal

    def execute(self, order_id: str) -> Order:
        with self.journal.lock:
            if order_id in self.journal.pending:
                raise PendingPayment("Annulation suspendue pendant la vérification du paiement.")
            cancelled = self.repository.get(order_id).cancel()
            self.repository.save(cancelled)
            return cancelled
