# Architecture applicative d’une boutique en ligne

**Claudia Florez** · Travaux pratiques en architecture hexagonale

## Démonstration locale

Extraire le ZIP et ouvrir PowerShell dans le dossier contenant `demo.py`. Utiliser Python 3.10 ou plus récent. Aucune dépendance à installer.

```powershell
python demo.py
python -m unittest discover -v
```

Sous Windows, si la commande Python s’appelle `py`, remplacer `python` par `py`. Chaque lancement recrée un dépôt vide. Les paiements sont simulés.

**[Présentation des livrables 5 à 8 en PDF](docs/Livrables-5-8-Claudia-Florez.pdf)** · [PowerPoint](docs/Livrables-5-8-Claudia-Florez.pptx) · [Texte pour l’oral](docs/Livrable-8.md)

| Livrable | Contenu |
|---|---|
| [5. Implémentation](docs/Livrable-5.md) | Cinq opérations, ports, adaptateurs et composition |
| [6. Vérification](docs/Livrable-6.md) | 22 tests automatisés |
| [7. Remplacement](docs/Livrable-7.md) | Migration proposée vers PostgreSQL et un prestataire de paiement |
| [8. Présentation](docs/Livrable-8.md) | Démonstration guidée en six minutes |

## Objectif

Concevoir un module de gestion des commandes dont les règles métier restent indépendantes de l’interface, du stockage et du fournisseur de paiement.

Le module permet de créer une commande, de la consulter par identifiant, de lister les commandes par état, de payer une commande et de l’annuler lorsque son état le permet.

## Dossier de conception

**[Réviser les livrables 1 à 8 • 150 questions et réponses](docs/Questions-reponses.md)**

Cliquez sur une question pour afficher sa réponse. Les sections couvrent les règles métier, les responsabilités, les diagrammes, le paiement, les pannes, les contrats et les classes Python, les tests et la démonstration.

[Lire le guide détaillé des livrables](docs/Guide-des-livrables.md)

| Livrable | Document | Version modifiable |
|---|---|---|
| 1. Carte des responsabilités | [PDF](docs/Livrable-1-Claudia-Florez.pdf) | — |
| 2. Diagramme d’architecture | [PDF](docs/Livrable-2-Claudia-Florez.pdf) | [PowerPoint](docs/Livrable-2-Claudia-Florez.pptx) |
| 3. Parcours d’une commande | [PDF](docs/Livrable-3-Claudia-Florez.pdf) | [PowerPoint](docs/Livrable-3-Claudia-Florez.pptx) |
| 4. Contrats et dépendances | [PDF](docs/Livrable-4-Claudia-Florez.pdf) | [PowerPoint](docs/Livrable-4-Claudia-Florez.pptx) |

Les quatre premiers livrables décrivent la conception. Le livrable 5 est en cours.

### 1. Carte des responsabilités

La carte distingue le domaine, les cas d’utilisation, les ports, les adaptateurs et la composition. Pour chaque élément, elle précise sa responsabilité, ce qu’il connaît et ce qui doit rester en dehors de son rôle.

Par exemple, le domaine détermine si une commande peut être payée. Le cas d’utilisation `PayOrder` coordonne le paiement et la sauvegarde en passant par les ports prévus à cet effet.

### 2. Diagramme d’architecture

Les quatre planches présentent les couches de la boutique, le parcours du paiement, la direction des dépendances et la conduite à tenir en cas d’échec de la sauvegarde.

### 3. Parcours d’une commande

Le scénario suit le paiement de **89,90 $** pour la commande **ORD-1042**, de la requête HTTP à la réponse au client. Il distingue une panne avant le débit d’un échec de sauvegarde après confirmation.

### 4. Contrats et dépendances

[Voir les six planches et les explications](docs/Livrable-4.md) · [Questions 70 à 102](docs/Questions-reponses.md#contrats)

![Les trois contrats et leurs dépendances](docs/diagrammes/L4-1.png)

### 5. Implémentation minimale

[Revoir les cinq schémas et le code](docs/Livrable-5.md) · [Révision Python](docs/Questions-reponses.md#python)

[Code du domaine](src/domain/order.py) · [Ports et objets échangés](src/application/ports.py)

## Avancement

- [x] 1. Carte des responsabilités
- [x] 2. Diagramme d’architecture
- [x] 3. Parcours d’une commande
- [x] 4. Contrats et dépendances
- [x] 5. Implémentation minimale
- [x] 6. Tests d’architecture et de comportement
- [x] 7. Remplacement d’un adaptateur
- [x] 8. Présentation
