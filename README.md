# Architecture applicative d’une boutique en ligne

**Claudia Florez** · Travaux pratiques en architecture hexagonale

## Objectif

Concevoir un module de gestion des commandes dont les règles métier restent indépendantes de l’interface, du stockage et du fournisseur de paiement.

Le module devra permettre de créer une commande, de la consulter par identifiant, de lister les commandes par état, de payer une commande et de l’annuler lorsque son état le permet.

## Dossier de conception

**[Réviser les livrables 1 à 3 • 69 questions et réponses](docs/Questions-reponses.md)**

Cliquez sur une question pour afficher sa réponse. Les cinq sections couvrent les règles métier, les responsabilités, les diagrammes, le paiement et les pannes.

[Lire le guide détaillé des trois livrables](docs/Guide-des-livrables.md)

| Livrable | Document | Version modifiable |
|---|---|---|
| 1. Carte des responsabilités | [PDF](docs/Livrable-1-Claudia-Florez.pdf) | — |
| 2. Diagramme d’architecture | [PDF](docs/Livrable-2-Claudia-Florez.pdf) | [PowerPoint](docs/Livrable-2-Claudia-Florez.pptx) |
| 3. Parcours d’une commande | [PDF](docs/Livrable-3-Claudia-Florez.pdf) | [PowerPoint](docs/Livrable-3-Claudia-Florez.pptx) |

Les trois premiers livrables décrivent la conception. L’implémentation et les tests restent à réaliser.

### 1. Carte des responsabilités

La carte distingue le domaine, les cas d’utilisation, les ports, les adaptateurs et la composition. Pour chaque élément, elle précise sa responsabilité, ce qu’il connaît et ce qui doit rester en dehors de son rôle.

Par exemple, le domaine détermine si une commande peut être payée. Le cas d’utilisation `PayOrder` coordonne le paiement et la sauvegarde en passant par les ports prévus à cet effet.

### 2. Diagramme d’architecture

Les quatre planches présentent les couches de la boutique, le parcours du paiement, la direction des dépendances et la conduite à tenir en cas d’échec de la sauvegarde.

### 3. Parcours d’une commande

Le scénario suit le paiement de **89,90 $** pour la commande **ORD-1042**, de la requête HTTP à la réponse au client. Il distingue une panne avant le débit d’un échec de sauvegarde après confirmation.

## Avancement

- [x] 1. Carte des responsabilités
- [x] 2. Diagramme d’architecture
- [x] 3. Parcours d’une commande
- [ ] 4. Contrats et dépendances
- [ ] 5. Implémentation minimale
- [ ] 6. Tests d’architecture et de comportement
- [ ] 7. Remplacement d’un adaptateur
- [ ] 8. Présentation
