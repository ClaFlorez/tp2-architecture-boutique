"""Fonction d’entrée pour des données JSON déjà décodées, sans serveur."""
from dataclasses import asdict
from src.application.ports import (
    OrderNotFound, PaymentUnavailable, PendingPayment, PersistenceError,
    PayOrderCommand, PayOrderUseCase,
)
from src.domain.order import OrderItem


def view(order):
    return dict(order_id=order.order_id, status=order.status.value, amount=order.total())


class HttpController:
    def __init__(self, create, get, listing, pay: PayOrderUseCase, cancel):
        self.create, self.get, self.listing = create, get, listing
        self.pay, self.cancel = pay, cancel

    def handle(self, action, data):
        try:
            if not isinstance(data, dict):
                raise ValueError("Objet JSON attendu.")
            if action == "list":
                return 200, [view(o) for o in self.listing.execute(data.get("status"))]
            oid = data["order_id"]
            if not isinstance(oid, str) or not oid.strip():
                raise ValueError("Identifiant invalide.")
            if action == "create":
                if not isinstance(data["items"], list):
                    raise ValueError("Liste de produits attendue.")
                items = [OrderItem(**item) for item in data["items"]]
                return 201, view(self.create.execute(oid, items))
            if action == "get":
                order = self.get.execute(oid)
                return 200, dict(view(order), items=[asdict(i) for i in order.items])
            if action == "cancel":
                return 200, view(self.cancel.execute(oid))
            if action == "pay":
                command = PayOrderCommand(oid, data["amount"], data["idempotency_key"])
                result = self.pay.execute(command)
                return 200, dict(asdict(result), status=result.status.value)
            return 400, {"error": "Action inconnue."}
        except OrderNotFound:
            return 404, {"error": "Commande introuvable."}
        except PendingPayment as error:
            return 202, {"message": str(error)}
        except PersistenceError:
            return 503, {"error": "Stockage indisponible."}
        except PaymentUnavailable:
            return 503, {"error": "Service de paiement indisponible."}
        except (KeyError, TypeError):
            return 400, {"error": "Données incomplètes ou invalides."}
        except ValueError as error:
            return 400, {"error": str(error)}
