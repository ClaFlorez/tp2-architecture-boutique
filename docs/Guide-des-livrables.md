# Gestion des commandes • Guide des livrables 1 à 8

Claudia Florez · [Retour au projet](../README.md)

## 1. Carte des responsabilités

[Consulter la carte en couleurs](Livrable-1-Claudia-Florez.pdf)

| Repère | Rôle dans la boutique | Limite de responsabilité |
|---|---|---|
| 🔵 Domaine | `Order` protège les états et les transitions. | Il ignore HTTP, le stockage et le fournisseur de paiement. |
| 🟣 Cas d’utilisation | `PayOrder` coordonne la lecture, la vérification, le débit et la sauvegarde. | Il ne choisit pas les technologies. |
| 🟠 Port | `OrderRepository` et `PaymentGateway` décrivent les opérations attendues. | Le contrat ne contient ni SQL ni appel à Stripe. |
| 🟡 Adaptateur | `HttpController` traduit la requête entrante. Les adaptateurs de sortie exécutent les opérations techniques. | Ils ne décident pas si une commande peut être payée. |
| ⚫ Composition | Au démarrage, `bootstrap.py` choisit les adaptateurs et les fournit aux cas d’utilisation. | La composition ne traite pas chaque paiement. |

### Les cinq actions et leurs règles

| Action | Règle ou résultat |
|---|---|
| Créer | Au moins un article, avec une quantité strictement positive par ligne. État initial `CREATED`. |
| Consulter par identifiant | Retourner la commande complète ou signaler qu’elle est introuvable. |
| Lister par état | Refuser un état inconnu. Pour un état valide sans résultat, retourner une liste vide. |
| Payer | Seule une commande `CREATED` peut faire l’objet d’un nouveau paiement. Après confirmation, elle passe à `PAID`. Un paiement confirmé ne doit jamais être enregistré deux fois. |
| Annuler | Une commande `CREATED` passe à `CANCELLED`. Refuser l’annulation aux états `PAID`, `SHIPPED` et `DELIVERED`. Une commande annulée ne peut plus être modifiée ni payée. |

Consulter et lister ne changent pas l’état. L’expédition et la livraison sont des états reconnus dans le périmètre du TP. Le module ne propose pas d’action d’expédition ou de livraison.

## 2. Architecture et dépendances

[Ouvrir les quatre diagrammes](Livrable-2-Claudia-Florez.pdf) · [Télécharger la présentation](Livrable-2-Claudia-Florez.pptx)

**Lecture du diagramme.** Les flèches indiquent les dépendances du code. Les traits pointillés relient les adaptateurs aux contrats qu’ils implémentent. La position verticale des cases ne décrit pas l’ordre des appels.

```mermaid
flowchart TD
    H[HttpController] --> P[PayOrder]
    subgraph Coeur["Cœur de l’application"]
    P --> D[Order]
    P --> R[OrderRepository]
    P --> G[PaymentGateway]
    end
    M[MemoryOrderRepository] -.-> R
    F[FakePaymentGateway] -.-> G
    classDef domaine fill:#BAD6FF,stroke:#3175DB,color:#111
    classDef usage fill:#E1DCFF,stroke:#605DC8,color:#111
    classDef port fill:#FFD6D1,stroke:#D84839,color:#111
    classDef adapt fill:#FFF4CD,stroke:#F4D94C,color:#111
    class D domaine
    class P usage
    class R,G port
    class H,M,F adapt
```

**Pendant l’exécution**, lorsque `PayOrder` demande une sauvegarde, l’objet fourni par la composition exécute `save()`. Dans la configuration de test, cet objet est un `MemoryOrderRepository`. Le port décrit l’opération sans intervenir comme une étape de traitement supplémentaire.

**Dans le code**, le cas d’utilisation et l’adaptateur de persistance dépendent du même contrat. Le choix de l’adaptateur appartient à la composition.

| Opération | Exemple de test | Exemple avec un service réel |
|---|---|---|
| Lire et sauvegarder la commande | `MemoryOrderRepository` | `PostgresOrderRepository` |
| Demander le débit | `FakePaymentGateway` simule le résultat sans mouvement d’argent. | `StripePaymentGateway` contacte Stripe. |

## 3. Parcours de la commande ORD-1042

[Consulter le scénario illustré](Livrable-3-Claudia-Florez.pdf) · [Télécharger la présentation](Livrable-3-Claudia-Florez.pptx)

Un client demande à payer **89,90 $**. Le scénario décrit le comportement attendu.

1. **Réception.** L’interface envoie la requête HTTP à `HttpController`.
2. **Transformation.** Le contrôleur extrait du JSON l’identifiant et le montant, puis construit une instruction interne. La commande commerciale existe déjà.
3. **Coordination.** Le contrôleur appelle `PayOrder`, qui coordonne le traitement.
4. **Ports.** `OrderRepository.get("ORD-1042")` récupère la commande. Le service de paiement est accessible par `PaymentGateway`.
5. **Autorisation.** Avant tout nouveau débit, `Order` vérifie que son état est `CREATED`. Si la commande est annulée, le traitement s’arrête sans appel au fournisseur.
6. **Débit et sauvegarde.** `PayOrder` demande le paiement via `charge()` avec une clé d’idempotence. Dans l’exemple réel, `StripePaymentGateway` contacte le fournisseur. Après confirmation, la commande passe à `PAID`. L’appel à `OrderRepository.save()` confie alors la sauvegarde à l’adaptateur choisi.
7. **Réponse.** Après la sauvegarde, le contrôleur renvoie le résultat à l’interface. Le client voit « Votre paiement de 89,90 $ pour la commande ORD-1042 a été confirmé. État de la commande : PAID. »
8. **Erreurs.** La réponse dépend de la dernière opération confirmée.

| Situation | Traitement | Message au client |
|---|---|---|
| Dépôt indisponible pendant la lecture | Arrêter avant le débit. | Impossible de consulter votre commande. Aucun paiement n’a été demandé. |
| Service de paiement indisponible, absence de débit confirmée | Conserver `CREATED` et permettre une nouvelle tentative. | Aucun montant n’a été débité. Veuillez réessayer plus tard. |
| Résultat du débit incertain | Vérifier le statut chez le fournisseur avant de conclure. | Nous vérifions le statut de votre paiement. Ne payez pas de nouveau. |
| Débit confirmé, échec de `save()` | Conserver la référence du paiement et reprendre la sauvegarde sans nouveau débit. | Paiement confirmé. La mise à jour de votre commande a échoué. Ne payez pas de nouveau. |

**Pourquoi réutiliser la clé d’idempotence ?** Après un débit confirmé, le dépôt peut encore indiquer `CREATED`. Une simple lecture ne suffit donc pas à exclure un deuxième débit. Si la même demande doit être retransmise, la même clé permet au fournisseur qui prend en charge l’idempotence de reconnaître l’opération initiale. Lorsque le débit est déjà confirmé, seule la sauvegarde doit être reprise.

## 4. Contrats et dépendances

[Étudier les trois contrats et les diagrammes](Livrable-4.md) · [Réviser les questions 70 à 102](Questions-reponses.md#contrats)

Le livrable 4 précise le diagramme du livrable 2 en introduisant le port d’entrée proposé `PayOrderUseCase`. Le contrôleur appelle le cas d’utilisation à travers cette interface. Les deux ports de sortie restent inchangés.


## 5. Implémentation minimale

[Revoir les schémas et essayer le domaine en Python](Livrable-5.md) · [Questions 103 à 134](Questions-reponses.md#python)

## 6 à 8. Vérifier et présenter

1. [Reproduire les tests](Livrable-6.md) et repérer la différence entre un refus métier et une panne.
2. [Changer les adaptateurs](Livrable-7.md) en conservant les contrats.
3. [Répéter le parcours oral](Livrable-8.md) avec [les huit diapositives](Livrables-5-8-Claudia-Florez.pdf).
