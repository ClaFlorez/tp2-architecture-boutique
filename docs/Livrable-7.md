# Livrable 7 — Remplacer les deux adaptateurs de sortie

[Schéma, page 7](Livrables-5-8-Claudia-Florez.pdf) · [Contrats](../src/application/ports.py) · [Composition](../src/composition/bootstrap.py)

La démonstration utilise la mémoire et un faux paiement. Les deux migrations suivantes sont proposées à titre de conception.

## Passer à PostgreSQL

Créer `src/adapters/postgres_order_repository.py`. PostgresOrderRepository conserve les signatures de OrderRepository. La méthode get reconstruit la commande avec ses lignes ou lève OrderNotFound. La méthode list applique le filtre éventuel et renvoie une liste vide en l’absence de résultat. La méthode save écrit commande, lignes et reçu dans une transaction. Une panne technique devient PersistenceError.

Prévoir une clé primaire sur la commande, une clé étrangère pour les lignes et une unicité sur les références de paiement. Pour éviter deux créations concurrentes, distinguer insertion initiale et mise à jour conditionnelle. Vérifier la version ou l’état avant une transition. Configurer la connexion hors du code et injecter le dépôt dans build().

Conserver les tests du domaine et des cas d’utilisation. Rejouer le contrat get/save/list sur une base de test. Ajouter la relecture après reconnexion, les accès concurrents, le filtre SQL, une panne entre deux écritures et la vérification du rollback.

## Passer à un prestataire de paiement

Créer `src/adapters/stripe_payment_gateway.py` et le sélectionner dans bootstrap.py. Le contrat PaymentGateway.charge reçoit toujours identifiant, cents et clé. L’adaptateur traduit la réponse en PaymentResult, distingue un refus, une indisponibilité certaine et un résultat incertain. Utiliser des secrets de configuration et le mode test du fournisseur.

Conserver les tests rapides avec FakePaymentGateway. Ajouter des tests d’intégration en environnement de test pour la devise et les cents, les refus, les délais dépassés, la répétition de la même clé, les notifications signées et les événements reçus deux fois.

## Empêcher un double débit après redémarrage

1. Enregistrer durablement la tentative et sa clé avant le débit. Réserver la commande pour une seule tentative active, avec contraintes d’unicité et contrôle de concurrence.
2. Transmettre la même clé au prestataire. Refuser sa réutilisation avec une autre commande ou un autre montant.
3. Si la réponse se perd, rapprocher la tentative du résultat du fournisseur avant toute nouvelle demande. Bloquer l’annulation pendant ce délai.
4. Si le débit est confirmé, enregistrer le reçu et PAID ensemble. En cas de panne, récupérer le reçu et reprendre uniquement l’écriture. Tester un arrêt du processus à chaque étape.

Order conserve ses règles car aucune décision métier ne dépend du SQL ou du protocole du fournisseur. Le remplacement simple conserve les deux ports. La reprise durable nécessite en plus de remplacer le journal local par un stockage persistant partagé et de l’injecter dans la composition.

[Suite • Présentation](Livrable-8.md)
