# Livrable 8 — Présentation orale de Claudia Florez

[Diapositives](Livrables-5-8-Claudia-Florez.pdf) · [Version modifiable](Livrables-5-8-Claudia-Florez.pptx)

Préparer PowerShell dans le dossier contenant demo.py et ouvrir [order.py](../src/domain/order.py), [pay_order.py](../src/application/pay_order.py) et [bootstrap.py](../src/composition/bootstrap.py). Compter environ six minutes avec les manipulations.

### 0:00 à 0:50 • Architecture, page 1

Bonjour, je vais vous montrer comment ma boutique traite une commande, depuis sa création jusqu’au paiement. J’ai choisi une architecture hexagonale pour pouvoir changer le stockage ou le fournisseur tout en conservant les règles métier. En bleu, vous voyez le domaine. En violet, le cas d’utilisation coordonne les actions. En orange, les ports définissent les contrats. En jaune, les adaptateurs communiquent avec l’extérieur. Le bloc gris assemble ces objets au démarrage.

### 0:50 à 1:35 • Création, page 2

Prenons la commande ORD-1042. Le contrôleur reçoit deux lignes. Deux livres coûtent ensemble soixante dollars. Le carnet coûte vingt-neuf dollars et quatre-vingt-dix cents. Dans le code, j’utilise des cents entiers. Chaque ligne calcule son sous-total et la commande fait la somme. Je montre ici les méthodes de validation dans order.py. Si la quantité vaut zéro, la création échoue avant la sauvegarde. La même règle s’appliquerait avec une autre interface.

### 1:35 à 2:25 • Paiement, page 3

Je suis maintenant le parcours d’une demande. Le contrôleur construit PayOrderCommand avec l’identifiant, le montant et la clé K1. PayOrder charge la commande par get et compare le montant reçu au total. Le domaine confirme que l’état permet le paiement. Le cas d’utilisation demande alors le débit par charge. Une fois le débit confirmé, il obtient une commande PAID, la sauvegarde et renvoie la référence de transaction. Dans cette démonstration, le prestataire est simulé.

### 2:25 à 3:10 • Décisions métier, page 4

Je montre can_pay et can_cancel. Ces deux méthodes exigent CREATED. Si j’essaie d’annuler une commande payée, le domaine refuse la transition. Une annulation autorisée produit une nouvelle commande CANCELLED. Ses lignes sont conservées dans un tuple et chaque ligne est immuable. Je ne peux donc pas contourner la règle en ajoutant un article directement à la liste.

### 3:10 à 4:05 • Pannes, page 5

Que se passe-t-il si je clique deux fois ? La deuxième demande avec la même clé retrouve le reçu. Si le paiement est confirmé mais que la sauvegarde échoue, le journal garde la confirmation. La reprise refait uniquement la sauvegarde. Si la réponse du prestataire se perd, le résultat est incertain. Je garde la même clé pour retrouver la transaction. Ici le journal vit en mémoire. En production, je devrais le rendre durable et partagé entre les serveurs.

### 4:05 à 4:45 • Tests et dépendances, pages 6 et 7

Parmi les vingt-deux tests, certains vérifient les règles et un autre inspecte les imports. Sur le schéma, les flèches pointent vers le contrat. PayOrder connaît OrderRepository et le dépôt mémoire implémente ce même port. Pour passer à PostgreSQL, j’ajouterais un adaptateur et je changerais son injection dans bootstrap.py. Je conserverais les tests métier et je vérifierais en plus les transactions et les accès concurrents sur une base de test.

### 4:45 à 6:00 • Démonstration, page 8

Exécuter chaque ligne séparément.

```powershell
python demo.py
python -m unittest -v tests.test_boutique.TestBoutique.test_paiement
python -m unittest -v tests.test_boutique.TestBoutique.test_refus
```

Je vous montre les deux clics. La référence est identique et le compteur affiche un seul débit. Plus bas, la réponse 202 signale une sauvegarde en attente. Après la reprise, deux commandes ont été payées au total. Le premier test vérifie un paiement accepté. Le deuxième tente une annulation interdite. Il affiche lui aussi OK parce que le refus est précisément le comportement attendu. Pour conclure, je peux remplacer les composants techniques et vérifier que les mêmes règles continuent de protéger la commande.

**Aide-mémoire** • Le domaine décide. Le cas d’utilisation coordonne. Le port décrit. L’adaptateur réalise. La composition choisit.
