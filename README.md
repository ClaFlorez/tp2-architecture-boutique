# Architecture applicative d’une boutique en ligne

**Claudia Florez** · Travaux pratiques en architecture hexagonale

## Objectif

Concevoir un module de gestion des commandes dont les règles métier restent indépendantes de l’interface, du stockage et du fournisseur de paiement.

Le module devra permettre de créer une commande, de la consulter par identifiant, de lister les commandes par état, de payer une commande et de l’annuler lorsque son état le permet.

## Livrable 1 — Carte des responsabilités

[Consulter la carte des responsabilités (PDF)](docs/Livrable-1-Claudia-Florez.pdf)

La carte distingue le domaine, les cas d’utilisation, les ports, les adaptateurs et la composition. Pour chaque élément, elle précise sa responsabilité, ce qu’il connaît et ce qui doit rester en dehors de son rôle.

Par exemple, le domaine détermine si une commande peut être payée. Le cas d’utilisation `PayOrder` coordonne le paiement et la sauvegarde en passant par les ports prévus à cet effet.

## Avancement

- [x] 1. Carte des responsabilités
- [ ] 2. Diagramme d’architecture
- [ ] 3. Parcours d’une commande
- [ ] 4. Contrats et dépendances
- [ ] 5. Implémentation minimale
- [ ] 6. Tests d’architecture et de comportement
- [ ] 7. Remplacement d’un adaptateur
- [ ] 8. Présentation
