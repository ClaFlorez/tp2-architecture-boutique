from src.composition.bootstrap import build
from src.adapters.memory_order_repository import MemoryOrderRepository
from src.adapters.fake_payment_gateway import FakePaymentGateway


def main():
    repo, gateway = MemoryOrderRepository(), FakePaymentGateway()
    app = build(repo, gateway)
    items = [dict(product_id="A", name="Livre", quantity=2, unit_price=3000),
             dict(product_id="B", name="Carnet", quantity=1, unit_price=2990)]

    def show(title, action, **data):
        code, result = app.handle(action, dict(order_id=oid, **data))
        print(f"{title} ({code})  {result}")

    print("Simulation locale | 2 x 30,00 $ + 29,90 $ = 89,90 $")
    oid = "ORD-1042"
    show("Création", "create", items=items)
    show("Consultation", "get")
    show("Paiement", "pay", amount=8990, idempotency_key="K1")
    show("Double clic", "pay", amount=8990, idempotency_key="K1")
    print("Débits simulés après deux clics :", len(gateway.results))
    show("Filtre", "list", status="PAID")
    show("Annulation interdite", "cancel")
    oid = "ORD-1043"
    show("Autre commande", "create", items=items)
    show("Annulation autorisée", "cancel")
    oid = "ORD-1044"
    show("Scénario de panne", "create", items=items)
    repo.fail_write = True
    show("Écriture impossible", "pay", amount=8990, idempotency_key="K2")
    repo.fail_write = False
    show("Reprise avec K2", "pay", amount=8990, idempotency_key="K2")
    print("Débits simulés au total pour deux commandes payées :", len(gateway.results))


if __name__ == "__main__":
    main()
