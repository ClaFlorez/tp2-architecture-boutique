from src.application.ports import PaymentGateway, PaymentResult, PaymentUnavailable


class FakePaymentGateway(PaymentGateway):
    """Simulation locale, sans données bancaires ni débit réel."""
    def __init__(self):
        self.results = {}
        self.mode = "ok"
        self.calls = 0

    def charge(self, order_id: str, amount: int, idempotency_key: str) -> PaymentResult:
        self.calls += 1
        if idempotency_key in self.results:
            oid, total, receipt = self.results[idempotency_key]
            if (oid, total) != (order_id, amount):
                raise ValueError("Clé déjà utilisée pour une autre demande.")
            return receipt
        if self.mode == "indisponible":
            raise PaymentUnavailable()
        if self.mode == "refus":
            return PaymentResult(False, "")
        receipt = PaymentResult(True, f"TXN-{len(self.results)+1:06d}")
        self.results[idempotency_key] = (order_id, amount, receipt)
        if self.mode == "timeout":
            raise TimeoutError()
        return receipt
