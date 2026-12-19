import ast
import unittest
from concurrent.futures import ThreadPoolExecutor
from dataclasses import FrozenInstanceError
from pathlib import Path
from src.domain.order import Order, OrderItem, OrderStatus
from src.composition.bootstrap import build
from src.adapters.memory_order_repository import MemoryOrderRepository
from src.adapters.fake_payment_gateway import FakePaymentGateway

ITEM = dict(product_id="A", name="Livre", quantity=3, unit_price=2500)


class TestDomaine(unittest.TestCase):
    def test_creation(self):
        order = Order("A", [OrderItem(**ITEM)])
        self.assertEqual((order.status, order.total()), (OrderStatus.CREATED, 7500))

    def test_vide(self):
        with self.assertRaises(ValueError):
            Order("A", ())

    def test_quantite(self):
        for q in (0, -1, True, 1.5):
            with self.subTest(q=q), self.assertRaises(ValueError):
                OrderItem(**dict(ITEM, quantity=q))

    def test_etat_inconnu(self):
        with self.assertRaises(ValueError):
            Order("A", [OrderItem(**ITEM)], "INVENTED")

    def test_annulee_immuable(self):
        items = [OrderItem(**ITEM)]
        order = Order("A", items).cancel()
        items.clear()
        self.assertEqual(order.total(), 7500)
        with self.assertRaises(ValueError):
            order.add_item(order.items[0])
        with self.assertRaises(FrozenInstanceError):
            order.status = OrderStatus.CREATED
        with self.assertRaises(FrozenInstanceError):
            order.items[0].quantity = 9

    def test_transitions_interdites(self):
        for state in OrderStatus:
            if state != OrderStatus.CREATED:
                order = Order("A", [OrderItem(**ITEM)], state)
                with self.subTest(state=state), self.assertRaises(ValueError):
                    order.mark_as_paid("K", "T")
                with self.subTest(state=state), self.assertRaises(ValueError):
                    order.cancel()


class TestBoutique(unittest.TestCase):
    def setUp(self):
        self.repo, self.gateway = MemoryOrderRepository(), FakePaymentGateway()
        self.app = build(self.repo, self.gateway)
        self.assertEqual(self.call("create", items=[ITEM])[0], 201)

    def call(self, action, **data):
        return self.app.handle(action, {"order_id": "A", **data})

    def pay(self, key="K", amount=7500):
        return self.call("pay", amount=amount, idempotency_key=key)

    def test_memoire(self):
        self.assertEqual(self.call("get")[1]["items"], [ITEM])
        self.assertEqual(self.call("list", status="PAID"), (200, []))
        self.assertEqual(len(self.call("list", status="CREATED")[1]), 1)
        self.assertEqual(self.repo.writes, 1)

    def test_doublon(self):
        self.assertEqual(self.call("create", items=[ITEM])[0], 400)
        self.assertEqual(self.repo.writes, 1)

    def test_filtre_inconnu(self):
        self.assertEqual(self.call("list", status="INVENTED")[0], 400)

    def test_introuvable(self):
        self.assertEqual(self.call("get", order_id="B")[0], 404)

    def test_paiement(self):
        self.assertEqual(self.pay(), (200, dict(order_id="A", amount=7500,
                                               status="PAID", transaction_id="TXN-000001")))
        self.assertEqual(self.repo.get("A").status, OrderStatus.PAID)

    def test_refus(self):
        self.pay()
        self.assertEqual(self.call("cancel")[0], 400)
        self.assertEqual(self.repo.get("A").status, OrderStatus.PAID)

    def test_annulation(self):
        self.assertEqual(self.call("cancel")[1]["status"], "CANCELLED")
        self.assertEqual(self.pay()[0], 400)
        self.assertEqual(self.gateway.calls, 0)

    def test_double_clic(self):
        first = self.pay()
        self.assertEqual(first[0], 200)
        self.assertEqual(first, self.pay())
        self.assertEqual(self.pay("K2")[0], 400)
        self.assertEqual((self.gateway.calls, self.repo.writes), (1, 2))

    def test_concurrence(self):
        with ThreadPoolExecutor(4) as pool:
            replies = list(pool.map(self.pay, ["K"] * 8))
        self.assertTrue(all(r == replies[0] and r[0] == 200 for r in replies))
        self.assertEqual(self.gateway.calls, 1)

    def test_montant_et_cle(self):
        self.assertEqual(self.pay(amount=1)[0], 400)
        self.assertEqual(self.pay(" ")[0], 400)
        self.assertEqual(self.gateway.calls, 0)

    def test_indisponible(self):
        self.gateway.mode = "indisponible"
        self.assertEqual(self.pay()[0], 503)
        self.assertEqual(self.repo.get("A").status, OrderStatus.CREATED)

    def test_debit_refuse(self):
        self.gateway.mode = "refus"
        self.assertEqual(self.pay()[0], 400)
        self.assertFalse(self.gateway.results)

    def test_panne_lecture(self):
        self.repo.fail_read = True
        self.assertEqual(self.pay(), (503, {"error": "Stockage indisponible."}))
        self.assertEqual(self.gateway.calls, 0)

    def test_reprise(self):
        self.repo.fail_write = True
        self.assertEqual(self.pay()[0], 202)
        self.assertEqual(self.call("cancel")[0], 202)
        self.assertEqual(self.pay("K2")[0], 202)
        self.repo.fail_write = False
        self.assertEqual(self.pay()[1]["status"], "PAID")
        self.assertEqual(self.gateway.calls, 1)

    def test_timeout(self):
        self.gateway.mode = "timeout"
        self.assertEqual(self.pay()[0], 202)
        self.assertEqual(self.pay()[1]["status"], "PAID")
        self.assertEqual(len(self.gateway.results), 1)

    def test_dependances(self):
        root = Path(__file__).resolve().parents[1] / "src"
        for layer in ("domain", "application"):
            for path in (root / layer).rglob("*.py"):
                for node in ast.walk(ast.parse(path.read_text(encoding="utf8"))):
                    if isinstance(node, ast.ImportFrom):
                        self.assertEqual(node.level, 0)
                        names = [node.module]
                    elif isinstance(node, ast.Import):
                        names = [a.name for a in node.names]
                    else:
                        continue
                    for name in names:
                        if layer == "domain":
                            self.assertIn(name, ("enum", "dataclasses"))
                        self.assertFalse(name.startswith(("src.adapters", "src.composition")))
