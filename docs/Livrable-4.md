# Livrable 4 — Contrats et dépendances

**Claudia Florez** · [Accueil](../README.md) · [PDF](Livrable-4-Claudia-Florez.pdf) · [Présentation modifiable](Livrable-4-Claudia-Florez.pptx) · [Questions de révision](Questions-reponses.md#contrats)

## 1. Les trois contrats

![Les trois contrats](diagrammes/L4-1.png)

Les flèches décrivent les dépendances du code. Le contrôleur utilise le port d’entrée que PayOrder implémente. Le même PayOrder utilise ensuite deux ports de sortie.

## 2. OrderRepository

![OrderRepository](diagrammes/L4-2.png)

Le contrat distingue la commande introuvable, la liste vide et la panne du dépôt. Le filtre facultatif est validé avant la lecture.

## 3. Les cinq cas d’utilisation

![Les cinq cas d’utilisation](diagrammes/L4-3.png)

Exercice oral : expliquer pourquoi une annulation refusée nécessite une lecture mais aucune sauvegarde.

## 4. PaymentGateway

![PaymentGateway](diagrammes/L4-4.png)

La clé d’idempotence sert à reconnaître une demande répétée. La référence de transaction permet de retrouver le débit confirmé.

## 5. PayOrderUseCase

![PayOrderUseCase](diagrammes/L4-5.png)

Le port d’entrée définit le service que le cœur propose. Le contrôleur se charge de la conversion entre HTTP et les données internes.

## 6. Justification des dépendances

![Justification des dépendances](diagrammes/L4-6.png)

Le choix des technologies appartient à la composition. Un changement de fournisseur ou de stockage exige un adaptateur compatible avec le contrat concerné.

