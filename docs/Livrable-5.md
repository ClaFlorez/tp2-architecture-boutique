# Livrable 5 — Implémentation minimale en Python

**En cours** · [Accueil](../README.md) · [Questions à partir de 103](Questions-reponses.md#python)

Le domaine et les trois contrats sont écrits. Les cas d’utilisation, les adaptateurs et la composition restent à programmer. Les schémas montrent aussi ces composants prévus.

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

Le constructeur explicite copie la liste reçue dans `_items` et appelle lui-même `__post_init__()`. La propriété `items` retourne un tuple. On peut consulter ses éléments sans y ajouter directement une ligne. Chaque `OrderItem` utilise aussi `frozen=True` pour empêcher une affectation comme `article.quantity = 50`.

**Limite à revoir.** La validation de l’état intervient à la construction. Une affectation directe à `status` reste possible et le préfixe de `_items` signale un usage interne par convention. Il reste à empêcher les modifications directes d’une commande annulée avant de déclarer le modèle terminé.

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

## 5. Point de reprise — CreateOrder

![Schéma de CreateOrder fourni par Claudia](diagrammes/L5-CreateOrder.webp)

Le contrôleur transmet les données. CreateOrder demande au domaine de créer et valider la commande, puis demande sa sauvegarde. Le paiement est une opération séparée.

**Exercice en cours.** Quel type choisir pour pouvoir changer de stockage sans réécrire ce cas d’utilisation ? Compléter le constructeur dans le futur fichier `src/application/create_order.py`.

```python
class CreateOrder:
    def __init__(self, repository: ______):
        self.repository = repository
```

## 6. Essai local dans PowerShell

Depuis la racine du dépôt, avec Python 3.10 ou plus récent, lancer `python`, puis saisir les lignes suivantes.

```python
from src.domain.order import Order, OrderItem

clavier = OrderItem("P001", "Clavier", 2, 3000)
souris = OrderItem("P002", "Souris", 1, 1500)
ecran = OrderItem("P003", "Écran", 1, 12000)
commande = Order("ORD-EXEMPLE", [clavier, souris, ecran])
print(commande.total())          # 19500
print(commande.can_pay())        # True
commande.cancel()
print(commande.status.value)     # CANCELLED
print(commande.can_pay())        # False
```

Pour vérifier la protection, essayer ensuite `commande.add_item(souris)`. Une exception ValueError est attendue. Terminer avec `exit()`.
