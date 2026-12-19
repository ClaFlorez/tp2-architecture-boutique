# Livrable 5 — Implémentation minimale en Python

[Accueil](../README.md) · [Questions à partir de 103](Questions-reponses.md#python)

Les cinq opérations passent par une fonction d’entrée locale. Les diapositives 1 à 5 du [support](Livrables-5-8-Claudia-Florez.pdf) illustrent leur fonctionnement.

🔵 Domaine · 🟣 Application · 🟠 Port · 🟡 Adaptateur · ⚫ Composition

## 1. Une commande et ses lignes

[Lire le code de OrderItem, OrderStatus et Order](../src/domain/order.py)

```mermaid
flowchart TD
    A["Order · 195,00 $"] --> B["Clavier · 2 × 30 $ = 60 $"]
    A --> C["Souris · 1 × 15 $ = 15 $"]
    A --> D["Écran · 1 × 120 $ = 120 $"]
    style A fill:#BAD6FF,stroke:#3175DB,stroke-width:2px,color:#111111
    style B fill:#BAD6FF,stroke:#3175DB,stroke-width:2px,color:#111111
    style C fill:#BAD6FF,stroke:#3175DB,stroke-width:2px,color:#111111
    style D fill:#BAD6FF,stroke:#3175DB,stroke-width:2px,color:#111111
```

Trois lignes représentent quatre unités. Chaque ligne calcule son sous-total. La commande additionne les sous-totaux en cents.

```python
def subtotal(self) -> int:
    return self.quantity * self.unit_price

# Dans Order
def total(self) -> int:
    return sum(item.subtotal() for item in self.items)
```

## 2. États et règles métier

```mermaid
flowchart TD
    A["CREATED"] -->|"mark_as_paid() après confirmation"| B["PAID"]
    A -->|"cancel()"| C["CANCELLED"]
    style A fill:#BAD6FF,stroke:#3175DB,stroke-width:2px,color:#111111
    style B fill:#BAD6FF,stroke:#3175DB,stroke-width:2px,color:#111111
    style C fill:#BAD6FF,stroke:#3175DB,stroke-width:2px,color:#111111
```

| Méthode | Question vérifiée |
|---|---|
| `OrderItem.__post_init__()` | La quantité est-elle strictement positive ? |
| `Order.__post_init__()` | La commande contient-elle des articles et un état de type OrderStatus ? |
| `can_pay()` et `can_cancel()` | L’état est-il CREATED ? |
| `mark_as_paid()` et `cancel()` | La transition demandée est-elle autorisée ? |
| `add_item()` | La commande a-t-elle été annulée ? |

SHIPPED et DELIVERED sont reconnus. L’expédition et la livraison ne font pas partie des opérations à programmer ici.

### Encapsulation et immuabilité

Order et OrderItem sont des dataclasses gelées. Le constructeur généré appelle __post_init__ et les lignes sont converties en tuple. Chaque transition produit une nouvelle valeur. Il faut donc conserver le résultat de `commande = commande.cancel()`.

## 3. Ports et objets échangés

[Lire les trois Protocol et les classes de données](../src/application/ports.py)

```mermaid
flowchart TD
    A["HttpController"] -->|"utilise"| B["PayOrderUseCase"]
    C["PayOrder"] -->|"implémente"| B
    C -->|"utilise"| D["OrderRepository"]
    C -->|"utilise"| E["PaymentGateway"]
    F["MemoryOrderRepository"] -->|"implémente"| D
    G["FakePaymentGateway"] -->|"implémente"| E

    style C fill:#E1DCFF,stroke:#605DC8,stroke-width:2px,color:#111111
    style B fill:#FFD6D1,stroke:#D84839,stroke-width:2px,color:#111111
    style D fill:#FFD6D1,stroke:#D84839,stroke-width:2px,color:#111111
    style E fill:#FFD6D1,stroke:#D84839,stroke-width:2px,color:#111111
    style A fill:#FFF4CD,stroke:#F4D94C,stroke-width:2px,color:#111111
    style F fill:#FFF4CD,stroke:#F4D94C,stroke-width:2px,color:#111111
    style G fill:#FFF4CD,stroke:#F4D94C,stroke-width:2px,color:#111111
```

| Opération | Entrée | Sortie |
|---|---|---|
| `get()` | Identifiant de type str | Order |
| `save()` | Order | None |
| `list()` | OrderStatus facultatif | list[Order], éventuellement vide |
| `charge()` | Identifiant, montant entier et clé d’idempotence | PaymentResult |
| `execute()` | PayOrderCommand | PayOrderResponse |

## 4. Quel objet circule pendant un paiement ?

```mermaid
flowchart TD
    A["HttpController"] -->|"construit à partir du JSON"| B["PayOrderCommand"]
    B -->|"entrée de execute()"| C["PayOrder"]
    C -->|"demande le débit via PaymentGateway"| D["Adaptateur de paiement"]
    D -->|"renvoie"| E["PaymentResult"]
    E -->|"confirmation et référence"| C
    C -->|"après sauvegarde"| F["PayOrderResponse"]
    F -->|"réponse à transmettre"| A

    style B fill:#E1DCFF,stroke:#605DC8,stroke-width:2px,color:#111111
    style C fill:#E1DCFF,stroke:#605DC8,stroke-width:2px,color:#111111
    style E fill:#E1DCFF,stroke:#605DC8,stroke-width:2px,color:#111111
    style F fill:#E1DCFF,stroke:#605DC8,stroke-width:2px,color:#111111

    style A fill:#FFF4CD,stroke:#F4D94C,stroke-width:2px,color:#111111
    style D fill:#FFF4CD,stroke:#F4D94C,stroke-width:2px,color:#111111
```

Pour ORD-1042, le montant de 89,90 $ est représenté par 8990 cents. La demande contient la clé PAY-1042-01. La confirmation du prestataire indique le résultat et une référence comme TXN-789456. La réponse de l’application ajoute l’identifiant, l’état et le montant.

## 5. Création avec CreateOrder

![Schéma de CreateOrder fourni par Claudia](diagrammes/L5-CreateOrder.webp)

Le contrôleur transmet les données. CreateOrder demande au domaine de créer et valider la commande, puis demande sa sauvegarde. Le paiement est une opération séparée.

[CreateOrder](../src/application/create_order.py) reçoit un `OrderRepository`. Il vérifie aussi que l’identifiant est disponible avec get() avant de sauvegarder. Cette vérification supplémentaire protège une commande existante dans la démonstration séquentielle. En base, une contrainte unique reste nécessaire.

## 6. Essai dans PowerShell

Lancer `python demo.py` depuis la racine. La [fonction handle](../src/adapters/http_controller.py) reçoit une action et un dictionnaire JSON déjà décodé. Elle renvoie un code et des données sans démarrer de serveur.

| Action | Cas d’utilisation | Appels sur le chemin nominal |
|---|---|---|
| create | CreateOrder | Construction, get pour vérifier l’absence, save |
| get | GetOrder | get et restitution des articles |
| list | ListOrders | Validation du filtre puis list |
| pay | PayOrder | get, validation, charge, mark_as_paid, save |
| cancel | CancelOrder | get, cancel, save |

[build()](../src/composition/bootstrap.py) fournit à tous les cas le même [dépôt](../src/adapters/memory_order_repository.py). [PayOrder](../src/application/pay_order.py) reçoit aussi le [faux prestataire](../src/adapters/fake_payment_gateway.py). Un verrou partagé avec CancelOrder protège les opérations de paiement et d’annulation dans cette instance. Le journal mémorise les paiements incertains et les reçus en attente de sauvegarde. Il disparaît à la fermeture.

[Suite • Tests](Livrable-6.md)
