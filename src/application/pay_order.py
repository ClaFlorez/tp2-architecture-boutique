from dataclasses import dataclass, field
from threading import RLock

from src.application.ports import (
    OrderRepository, PaymentGateway, PayOrderCommand, PayOrderResponse,
    PaymentResult, PendingPayment, PersistenceError, PayOrderUseCase,
)
from src.domain.order import OrderStatus


@dataclass
class PaymentJournal:
    """État partagé dans une seule instance de la boutique de démonstration."""
    pending: dict[str, PayOrderCommand] = field(default_factory=dict)
    confirmed: dict[str, PaymentResult] = field(default_factory=dict)
    lock: RLock = field(default_factory=RLock)


class PayOrder(PayOrderUseCase):
    def __init__(self, repository: OrderRepository, gateway: PaymentGateway,
                 journal: PaymentJournal):
        self.repository = repository
        self.gateway = gateway
        self.journal = journal

    def execute(self, command: PayOrderCommand) -> PayOrderResponse:
        with self.journal.lock:
            return self._pay(command)

    def _pay(self, command: PayOrderCommand) -> PayOrderResponse:
        oid, key = command.order_id, command.idempotency_key
        if not isinstance(key, str) or not key.strip():
            raise ValueError("Clé d’idempotence obligatoire.")
        order = self.repository.get(oid)
        if type(command.amount) is not int or command.amount != order.total():
            raise ValueError("Le montant ne correspond pas à la commande.")
        if order.status == OrderStatus.PAID and order.payment_key == key:
            self.journal.pending.pop(oid, None)
            self.journal.confirmed.pop(oid, None)
            return PayOrderResponse(oid, order.status, order.total(), order.transaction_id)
        if not order.can_pay():
            raise ValueError("Cette commande ne peut pas être payée.")
        if oid in self.journal.pending and self.journal.pending[oid] != command:
            raise PendingPayment("Paiement en cours de vérification. Ne payez pas de nouveau.")

        # Après un débit confirmé, une reprise ne refait que la sauvegarde.
        result = self.journal.confirmed.get(oid)
        if result is None:
            try:
                result = self.gateway.charge(oid, command.amount, key)
            except TimeoutError:
                self.journal.pending[oid] = command
                raise PendingPayment("Débit à vérifier. Conserver la même clé.") from None
            if not result.confirmed:
                self.journal.pending.pop(oid, None)
                raise ValueError("Paiement refusé.")
            self.journal.pending[oid] = command
            self.journal.confirmed[oid] = result

        paid = order.mark_as_paid(key, result.transaction_id)
        try:
            self.repository.save(paid)
        except PersistenceError:
            raise PendingPayment("Paiement confirmé. Sauvegarde en attente. "
                                 "Ne payez pas de nouveau.") from None
        del self.journal.pending[oid]
        del self.journal.confirmed[oid]
        return PayOrderResponse(oid, paid.status, paid.total(), result.transaction_id)
