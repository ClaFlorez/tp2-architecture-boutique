# Cahier de révision • Questions et réponses

[Accueil](../README.md) · [Guide détaillé](Guide-des-livrables.md)

Réponds à voix haute en français, puis ouvre la réponse. Les questions reprennent les échanges de travail des livrables 1 à 8. Les formulations sont corrigées et regroupées par thème.

🔵 Domaine · 🟣 Cas d’utilisation · 🟠 Port · 🟡 Adaptateur · ⚫ Composition

[1. Règles métier](#metier) · [2. Responsabilités](#roles) · [3. Diagrammes](#diagrammes) · [4. Paiement](#paiement) · [5. Pannes](#pannes) · [6. Contrats et dépendances](#contrats) · [7. Python](#python)

<a id="metier"></a>

## 1. Livrable 1 — Commandes et règles métier

*Pista · Distingue lo que haces de cómo queda el pedido.*

<details>
<summary>1. Quel est l’élément central du module ?</summary>

La commande (Order). Elle regroupe les articles, les quantités et son état. Le client demande des actions sur cette commande.

</details>

<details>
<summary>2. Quand le panier devient-il une commande ?</summary>

Dans notre exemple, au moment où le client confirme son panier et où le système crée la commande. Elle existe avant le paiement. La gestion du panier reste hors du périmètre obligatoire.

</details>

<details>
<summary>3. Retirer un article du panier, est-ce annuler la commande ?</summary>

Non. Retirer un article change la sélection. Annuler une commande existante change son état et conserve son identifiant.

</details>

<details>
<summary>4. Faut-il gérer le mot de passe, trois essais, le blocage de 15 minutes et le stock ?</summary>

Ces fonctions figuraient dans le croquis initial. Le TP se concentre sur la gestion des commandes et ne les exige pas.

</details>

<details>
<summary>5. Quelle différence entre une action, un état et une règle ?</summary>

Payer est une action. PAID est le résultat d’un paiement confirmé. Exiger CREATED avant un nouveau paiement est une règle métier.

</details>

<details>
<summary>6. Quelles sont les cinq fonctionnalités obligatoires ?</summary>

Créer une commande, consulter une commande par son identifiant, lister les commandes par état, payer et annuler une commande.

</details>

<details>
<summary>7. Quels sont les cinq états autorisés ?</summary>

CREATED (créée), PAID (payée), SHIPPED (expédiée), DELIVERED (livrée), CANCELLED (annulée). Refuser tout autre état.

</details>

<details>
<summary>8. Pourquoi ne pas compter expédier et livrer parmi les cinq fonctionnalités ?</summary>

Le TP reconnaît les états SHIPPED et DELIVERED. Les actions demandées incluent consulter et lister, qui ne modifient aucun état.

</details>

<details>
<summary>9. Quelles sont les deux conditions de création ?</summary>

Au moins un article et une quantité strictement positive pour chaque ligne. Un ordinateur en quantité 0 ou une souris en quantité −2 rend la commande invalide.

</details>

<details>
<summary>10. La règle « être créée avant d’être payée » concerne-t-elle la création ?</summary>

Elle s’applique au paiement. Elle indique à quel moment une commande existante peut être débitée.

</details>

<details>
<summary>11. Quelle différence entre consulter et lister ?</summary>

Consulter vise une commande précise par son identifiant. Lister renvoie les commandes qui correspondent à un état.

</details>

<details>
<summary>12. Que se passe-t-il si ORD-1042 est introuvable ?</summary>

Signaler que la commande est introuvable. Le processus de paiement s’arrête avant le débit.

</details>

<details>
<summary>13. Un filtre inconnu et une liste vide donnent-ils la même réponse ?</summary>

Non. INVENTED est un état invalide. DELIVERED est valide même si aucune commande n’a été livrée. Le résultat est alors une liste vide [].

</details>

<details>
<summary>14. Une commande payée est-elle déjà expédiée ?</summary>

Non. Après confirmation du paiement, CREATED devient PAID. Le produit peut encore se trouver dans l’entrepôt.

</details>

<details>
<summary>15. Peut-on annuler une commande payée si elle n’est pas expédiée ?</summary>

Non, selon les règles de cette boutique. PAID, SHIPPED et DELIVERED interdisent tous l’annulation.

</details>

<details>
<summary>16. Dans quel état peut-on annuler ? Quel est le résultat ?</summary>

CREATED permet l’annulation. La commande passe à CANCELLED. Elle ne revient pas à CREATED et ne disparaît pas.

</details>

<details>
<summary>17. Peut-on payer, modifier ou annuler à nouveau une commande annulée ?</summary>

Elle ne peut être ni payée ni modifiée. Une nouvelle demande d’annulation ne produit aucune nouvelle transition. Le TP ne précise pas le message à retourner pour cette répétition.

</details>


<a id="roles"></a>

## 2. Livrable 1 — Carte des responsabilités

*Pista · Pregúntate quién decide, quién coordina, quién define, quién ejecuta y quién conecta.*

<details>
<summary>18. Que connaît le domaine ?</summary>

🔵 Les commandes, les lignes de commande, les quantités, les états et les transitions autorisées. Il protège par exemple la règle qui interdit le paiement après annulation.

</details>

<details>
<summary>19. Le domaine doit-il connaître PostgreSQL, Stripe, HTTP ou l’interface graphique ?</summary>

Non. Les règles doivent pouvoir être testées indépendamment de ces technologies. Changer le stockage ne change pas les conditions de paiement.

</details>

<details>
<summary>20. Créer une commande est-il un exemple de règle métier ?</summary>

Créer est un cas d’utilisation. Exiger au moins un produit est une règle du domaine.

</details>

<details>
<summary>21. Quelle est la responsabilité de PayOrder ?</summary>

🟣 Coordonner les étapes du paiement. Il demande la lecture, consulte le domaine, sollicite le débit et demande la sauvegarde après confirmation.

</details>

<details>
<summary>22. Que connaît le cas d’utilisation ?</summary>

Le domaine et les contrats nécessaires. Il peut demander un paiement sans connaître l’API de Stripe ni les requêtes SQL.

</details>

<details>
<summary>23. Que définit un port ?</summary>

🟠 Un contrat qui précise les opérations, leurs entrées, leurs résultats et les erreurs possibles. Il laisse le choix de la technologie à l’extérieur du cœur.

</details>

<details>
<summary>24. Quelle différence entre une requête et un port ?</summary>

Une requête est une demande particulière. Le port décrit les opérations disponibles pour traiter des demandes de ce type.

</details>

<details>
<summary>25. Comment reconnaître un port d’entrée et un port de sortie ?</summary>

Depuis le cœur, une entrée expose une action que l’extérieur peut demander. Une sortie décrit un service dont l’application a besoin.

</details>

<details>
<summary>26. Pourquoi une lecture utilise-t-elle un port de sortie alors que les données reviennent dans l’application ?</summary>

C’est le cœur qui demande le service de lecture. La réponse revient ensuite vers lui. La direction des données retournées ne change pas le rôle du port.

</details>

<details>
<summary>27. Quels sont les deux ports de sortie utilisés pour payer ?</summary>

OrderRepository pour récupérer et sauvegarder la commande. PaymentGateway pour demander le paiement.

</details>

<details>
<summary>28. Que reçoit et retourne get() ?</summary>

L’identifiant en entrée, par exemple ORD-1042. En cas de succès, la commande complète en sortie. La seule liste des produits ne permettrait pas de vérifier l’état.

</details>

<details>
<summary>29. Que reçoit et retourne save() ?</summary>

La commande complète à enregistrer. Le contrat Python proposé ne retourne aucune valeur utile (None). Un échec peut être signalé par une erreur.

</details>

<details>
<summary>30. Que reçoit et retourne list() ?</summary>

Pour filtrer, on fournit un état. On reçoit une liste de commandes, éventuellement vide. L’exemple de contrat du TP rend le filtre facultatif.

</details>

<details>
<summary>31. Qui écrit les instructions SQL ?</summary>

🟡 L’adaptateur PostgreSQL met en œuvre les opérations du dépôt. Le port reste indépendant des requêtes SQL.

</details>

<details>
<summary>32. Un adaptateur décide-t-il si une commande peut être annulée ?</summary>

Non. Il peut détecter une erreur technique. La décision métier appartient au domaine dans notre conception.

</details>

<details>
<summary>33. Quels fichiers correspondent aux adaptateurs ?</summary>

http_controller.py reçoit les demandes. memory_order_repository.py stocke les commandes en mémoire. fake_payment_gateway.py simule les paiements.

</details>

<details>
<summary>34. L’API est-elle la composition ?</summary>

Non. L’API expose les opérations. Le contrôleur HTTP est un adaptateur d’entrée. La composition choisit et assemble les composants au démarrage.

</details>

<details>
<summary>35. Qui choisit entre mémoire et PostgreSQL, ou entre faux paiement et Stripe ?</summary>

⚫ La composition choisit les implémentations et les fournit aux cas d’utilisation. Elle connaît les composants à assembler sans définir les règles métier.

</details>

<details>
<summary>36. Faut-il créer bootstrap.py, main.py et factory.py ?</summary>

Non. Ce sont des emplacements possibles pour la composition. Dans notre exemple, bootstrap.py remplit ce rôle.

</details>

<details>
<summary>37. Quelle différence entre connecter et coordonner ?</summary>

⚫ La composition connecte les outils au démarrage. 🟣 CancelOrder coordonne les étapes chaque fois qu’un client demande une annulation.

</details>

<details>
<summary>38. Que signifie injecter une dépendance ?</summary>

Fournir à PayOrder une instance du dépôt et du service de paiement au moment de sa construction. PayOrder les utilise via leurs contrats.

</details>


<a id="diagrammes"></a>

## 3. Livrable 2 — Lire les diagrammes

*Pista · Sigue las flechas según la leyenda de cada diagrama.*

<details>
<summary>39. Que montre le premier dessin du client et de son panier ?</summary>

Le flux fonctionnel montre les choix du client. Le diagramme d’architecture montre aussi les composants, leurs responsabilités, les dépendances et le traitement des erreurs.

</details>

<details>
<summary>40. Pourquoi certaines cases sont-elles au même niveau ?</summary>

La hauteur d’une case ne suffit pas à identifier sa couche. Lire les regroupements, les couleurs et les flèches. La composition peut configurer à la fois PayOrder et un adaptateur.

</details>

<details>
<summary>41. Pourquoi ne pas placer bootstrap.py entre le client et le contrôleur ?</summary>

La composition prépare les connexions au démarrage. Une requête ordinaire arrive au contrôleur sans repasser par la configuration.

</details>

<details>
<summary>42. Quelle différence entre flux d’exécution et dépendance ?</summary>

Le flux montre l’ordre des opérations. Une flèche de dépendance va du composant qui utilise un autre élément vers celui dont il dépend.

</details>

<details>
<summary>43. Qui dépend de qui entre PayOrder et Order ?</summary>

PayOrder dépend de Order pour appliquer les règles. Order peut les appliquer sans connaître PayOrder.

</details>

<details>
<summary>44. Qui dépend de qui entre MemoryOrderRepository et OrderRepository ?</summary>

L’adaptateur implémente le contrat. La flèche de dépendance va de MemoryOrderRepository vers OrderRepository.

</details>

<details>
<summary>45. PayOrder dépend-il directement de MemoryOrderRepository ?</summary>

Non. PayOrder utilise OrderRepository. L’adaptateur concret est choisi au démarrage. Cela permet de remplacer la mémoire par PostgreSQL sans réécrire PayOrder.

</details>

<details>
<summary>46. Le port appelle-t-il lui-même l’adaptateur ?</summary>

Le port décrit une opération. À l’exécution, PayOrder appelle la méthode de l’objet injecté à travers ce contrat. Cet objet réalise la recherche ou la sauvegarde.

</details>

<details>
<summary>47. Que signifie ici l’inversion des dépendances ?</summary>

Le cas d’utilisation et l’adaptateur dépendent tous deux de l’abstraction définie pour le cœur. Le cœur n’importe pas l’implémentation technique.

</details>

<details>
<summary>48. Exercice : qui fait quoi pour annuler une commande PAID ?</summary>

🟣 CancelOrder coordonne. 🟠 OrderRepository définit get(). 🟡 MemoryOrderRepository retrouve la commande. 🔵 Order refuse l’annulation. Aucun changement d’état n’est sauvegardé.

</details>


<a id="paiement"></a>

## 4. Livrable 3 — Paiement de 89,90 $

*Pista · Explica en voz alta el recorrido de ORD-1042 desde el clic hasta la confirmación.*

<details>
<summary>49. Qui reçoit la requête HTTP ?</summary>

🟡 HttpController, dans http_controller.py. C’est l’adaptateur d’entrée, distinct du port de paiement.

</details>

<details>
<summary>50. Quelle différence entre HTTP, JSON, Python et Java ?</summary>

HTTP est un protocole de communication. JSON est un format de données. Python et Java sont des langages de programmation. Le TP prend ici Python comme exemple.

</details>

<details>
<summary>51. Comment les données sont-elles transformées ?</summary>

Le contrôleur extrait ORD-1042 et le montant du JSON. Il construit une instruction interne destinée à PayOrder. PayOrderCommand est un nom possible pour cette structure.

</details>

<details>
<summary>52. Quelle différence entre la commande du client et une commande interne ?</summary>

Order représente le bon de commande existant. L’instruction interne exprime une action à réaliser sur ce bon, ici le payer.

</details>

<details>
<summary>53. Que fait PayOrder en premier ?</summary>

Il demande OrderRepository.get("ORD-1042") pour retrouver la commande et connaître son état avant tout débit.

</details>

<details>
<summary>54. Où et quand vérifie-t-on que le paiement est autorisé ?</summary>

🔵 Dans Order, à la demande de PayOrder, avant charge(). Pour un nouveau paiement, l’état doit être CREATED. Si la commande est CANCELLED, le paiement est refusé.

</details>

<details>
<summary>55. Quel port et quelle opération demandent le débit ?</summary>

🟠 PaymentGateway définit charge(). 🟣 PayOrder appelle cette opération avec l’identifiant, le montant et la clé d’idempotence.

</details>

<details>
<summary>56. Quelle différence entre PaymentGateway, FakePaymentGateway et StripePaymentGateway ?</summary>

Le premier est le contrat. Le deuxième simule un paiement pendant les tests. Le troisième est un exemple d’adaptateur qui contacte Stripe pour effectuer un débit réel.

</details>

<details>
<summary>57. Qui sauvegarde après confirmation ?</summary>

Order passe à PAID. PayOrder demande OrderRepository.save(). MemoryOrderRepository exécute la sauvegarde en mémoire ou PostgresOrderRepository dans PostgreSQL, selon la configuration.

</details>

<details>
<summary>58. Quelle réponse revient à l’interface après la sauvegarde ?</summary>

« Votre paiement de 89,90 $ pour la commande ORD-1042 a été confirmé. Votre commande est maintenant à l’état PAID. »

</details>


<a id="pannes"></a>

## 5. Livrables 2 et 3 — Erreurs et idempotence

*Pista · Antes de responder, identifica si el cobro está confirmado, descartado o pendiente de verificación.*

<details>
<summary>59. Si la lecture échoue, peut-on débiter le client ?</summary>

Non. L’état de la commande ne peut pas être vérifié. Interrompre le traitement et signaler que la consultation est momentanément impossible.

</details>

<details>
<summary>60. Que faire si le service de paiement est indisponible et qu’aucun débit n’a eu lieu ?</summary>

La commande reste CREATED. « Le service de paiement est temporairement indisponible. Aucun montant n’a été débité. Veuillez réessayer plus tard. »

</details>

<details>
<summary>61. Une absence de réponse prouve-t-elle que le client n’a pas payé ?</summary>

Non. Le fournisseur a pu traiter le débit avant la coupure. Vérifier le statut du paiement et éviter toute nouvelle demande indépendante pendant cette vérification.

</details>

<details>
<summary>62. Que se passe-t-il si le paiement réussit mais que save() échoue ?</summary>

Le client a été débité. L’objet en cours peut être PAID alors que l’état enregistré est encore CREATED. Une nouvelle demande indépendante pourrait entraîner un double débit.

</details>

<details>
<summary>63. Quel serait le total de deux débits de 89,90 $ ?</summary>

179,80 $. Le montant attendu pour cette commande reste 89,90 $.

</details>

<details>
<summary>64. Faut-il relancer save() ou charge() après un débit confirmé ?</summary>

Reprendre save() avec l’état PAID. Conserver une référence durable du paiement pour pouvoir retrouver la confirmation en cas de panne. Ne pas demander de nouveau débit.

</details>

<details>
<summary>65. Quel message afficher en cas de sauvegarde impossible après le débit ?</summary>

« Votre paiement est confirmé. Un problème technique empêche la mise à jour de votre commande. Veuillez ne pas effectuer un nouveau paiement. » Éviter d’exposer un message SQL.

</details>

<details>
<summary>66. Désactiver le bouton suffit-il à éviter deux débits ?</summary>

Non. Une seconde demande peut venir d’un téléphone, d’un autre onglet ou d’une relance réseau. L’interface facilite l’usage. L’application doit aussi protéger le paiement.

</details>

<details>
<summary>67. Que signifie idempotence ?</summary>

Répéter la même opération ne doit pas produire d’effet supplémentaire. Exemple : trois tentatives du même paiement avec PAY-1042-01 doivent aboutir à un seul débit de 89,90 $.

</details>

<details>
<summary>68. Faut-il changer de clé à chaque tentative ?</summary>

Non. Réutiliser la même clé pour la même opération. Le fournisseur doit prendre en charge cette protection et l’application doit éviter d’enregistrer deux fois la confirmation.

</details>

<details>
<summary>69. Quelle différence entre répéter une opération et demander un nouveau paiement ?</summary>

Une répétition reconnue reprend le résultat déjà obtenu. Une nouvelle demande sur une commande PAID doit être refusée. La seule vérification de l’état ne suffit pas face à deux demandes simultanées.

</details>


<a id="contrats"></a>

## 6. Livrable 4 — Contrats et dépendances

[Revoir les diagrammes](Livrable-4.md) · [PDF](Livrable-4-Claudia-Florez.pdf)

*Pista · Para cada puerto, identifica quién solicita la operación, quién la implementa y qué datos intercambian.*

### OrderRepository

<details>
<summary>70. Pourquoi OrderRepository est-il un port ?</summary>

Il décrit le service de persistance attendu, sans imposer de base de données. Le contrat indique les opérations, les entrées, les sorties et les erreurs possibles.

</details>

<details>
<summary>71. Les cinq cas d’utilisation utilisent-ils le même dépôt ?</summary>

Oui, dans notre conception. Chaque cas choisit seulement les opérations dont il a besoin.

</details>

<details>
<summary>72. Pourquoi CreateOrder utilise-t-il save() ?</summary>

Il vient de construire une commande valide. Il doit l’enregistrer pour qu’elle soit consultable ensuite.

</details>

<details>
<summary>73. GetOrder ou ListOrders pour rechercher ORD-1042 ?</summary>

GetOrder appelle get("ORD-1042"). ListOrders convient à une recherche par état.

</details>

<details>
<summary>74. Faut-il appeler get() pour chaque résultat de list() ?</summary>

Non. Notre contrat renvoie directement les commandes complètes. Une requête par identifiant serait superflue.

</details>

<details>
<summary>75. Quand PayOrder et CancelOrder appellent-ils save() ?</summary>

Les deux commencent par get(). PayOrder sauvegarde après confirmation du paiement. CancelOrder sauvegarde après une annulation autorisée. Une opération refusée ne modifie pas la commande.

</details>

<details>
<summary>76. Qui implémente le port de persistance ?</summary>

MemoryOrderRepository conserve les commandes en mémoire. PostgresOrderRepository est l’exemple d’adaptateur pour PostgreSQL.

</details>

<details>
<summary>77. Pourquoi get() ne renvoie-t-il pas seulement l’état ?</summary>

La commande complète permet aussi de consulter les articles et les quantités, puis de vérifier le montant à payer.

</details>

<details>
<summary>78. Que faire si get("ORD-5555") ne trouve rien ?</summary>

Dans notre contrat, signaler une commande introuvable (OrderNotFound). On cherche une seule commande précise.

</details>

<details>
<summary>79. Pourquoi save() reçoit-il la commande complète ?</summary>

L’identifiant indique quelle commande modifier. L’objet mis à jour indique quelles données enregistrer, par exemple le nouvel état PAID.

</details>

<details>
<summary>80. Si save() renvoie None, est-ce un échec ?</summary>

Non. Aucune valeur de retour n’est prévue en cas de succès. Une erreur de persistance signale un échec de lecture ou d’écriture.

</details>

<details>
<summary>81. Que vaut list("CREATED") si aucune commande ne correspond ?</summary>

Une liste vide []. C’est un résultat valide, distinct de None.

</details>

<details>
<summary>82. Que faire avec list("INVENTED") ?</summary>

Refuser l’état inconnu. Dans notre conception, le cas d’utilisation valide le filtre avant d’appeler le dépôt.

</details>

<details>
<summary>83. Si save() échoue après un débit, est-ce une erreur de paiement ?</summary>

Non. Le débit a réussi. C’est la persistance qui a échoué. Il faut reprendre la sauvegarde sans débiter à nouveau.

</details>

### PaymentGateway

<details>
<summary>84. Pourquoi PayOrder est-il le seul utilisateur de PaymentGateway ici ?</summary>

Le module demande un débit uniquement pour le paiement. L’annulation d’une commande payée est interdite. Aucun remboursement n’est prévu.

</details>

<details>
<summary>85. Quel adaptateur utiliser pendant les tests ?</summary>

FakePaymentGateway simule le paiement. StripePaymentGateway illustre la communication avec un prestataire réel. Tous deux respectent PaymentGateway.

</details>

<details>
<summary>86. Quels paramètres charge() reçoit-il en dehors de self ?</summary>

order_id identifie la commande, amount indique le montant et idempotency_key identifie une même opération lors de ses tentatives successives.

</details>

<details>
<summary>87. Comment représenter 89,90 $ avec un entier ?</summary>

Nous choisissons les cents comme unité. Le montant est donc 8990. L’unité doit être connue des deux côtés du contrat.

</details>

<details>
<summary>88. Que retourne charge() en cas de succès ?</summary>

Une confirmation avec une référence de transaction. Il s’agit du résultat du débit. L’enregistrement de la commande reste à effectuer.

</details>

<details>
<summary>89. Quelle différence entre PAY-1042-01 et TXN-789456 ?</summary>

La première valeur est une clé d’idempotence envoyée au prestataire. La seconde est une référence de transaction reçue en retour pour retrouver le paiement.

</details>

<details>
<summary>90. Comment distinguer fonds insuffisants, service déconnecté et réponse trop lente ?</summary>

Fonds insuffisants : paiement refusé. Service déconnecté : service indisponible. Délai dépassé : résultat potentiellement inconnu.

</details>

<details>
<summary>91. Que faire après un délai d’attente dépassé ?</summary>

Vérifier le statut auprès du fournisseur. Si la même demande est répétée, réutiliser sa clé d’idempotence. Un délai dépassé ne prouve pas l’absence de débit.

</details>

### PayOrderUseCase et direction des dépendances

<details>
<summary>92. Que définit un port d’entrée ?</summary>

Une action offerte par l’application à ses utilisateurs externes. PayOrderUseCase est le nom proposé pour le contrat de paiement entrant.

</details>

<details>
<summary>93. Qui utilise et qui implémente PayOrderUseCase ?</summary>

HttpController utilise le contrat. PayOrder implémente l’opération demandée. Le contrôleur traduit les données HTTP avant l’appel.

</details>

<details>
<summary>94. Pourquoi PayOrder utilise-t-il aussi des ports de sortie ?</summary>

Il offre l’opération de paiement au contrôleur et demande deux services pour l’exécuter : la persistance et le débit.

</details>

<details>
<summary>95. Que contient PayOrderCommand ?</summary>

L’identifiant, le montant et la clé d’idempotence. Les identifiants de connexion à la base et le nom du fournisseur restent hors de cette instruction.

</details>

<details>
<summary>96. Pourquoi vérifier le montant reçu ?</summary>

Pour que le montant demandé corresponde au total de la commande enregistrée. En cas d’écart, interrompre le traitement avant le débit.

</details>

<details>
<summary>97. Que reçoit HttpController après un paiement réussi ?</summary>

L’identifiant ORD-1042, l’état PAID, le montant de 89,90 $ et la référence de transaction. Les instructions SQL ne font pas partie de la réponse.

</details>

<details>
<summary>98. Comment distinguer une commande introuvable d’une commande annulée ?</summary>

Une commande introuvable ne peut pas être récupérée. Une commande CANCELLED existe, mais son état interdit le paiement.

</details>

<details>
<summary>99. Quelles erreurs PayOrderUseCase doit-il communiquer ?</summary>

Commande introuvable, état incompatible, montant incorrect, paiement refusé, indisponibilité du prestataire, délai dépassé ou panne du dépôt. Distinguer une panne avant le débit d’un échec de sauvegarde après le débit.

</details>

<details>
<summary>100. Pourquoi PayOrder dépend-il de PaymentGateway ?</summary>

Le contrat définit le service de paiement attendu. La composition peut fournir un autre adaptateur compatible sans modifier la coordination du paiement.

</details>

<details>
<summary>101. Pourquoi PayOrder dépend-il d’OrderRepository ?</summary>

Le contrat de persistance reste stable lorsque le stockage change. La composition remplace l’adaptateur en mémoire par celui de PostgreSQL. Le domaine reste indépendant du stockage.

</details>

<details>
<summary>102. Comment lire les flèches courbes ?</summary>

Elles pointent vers le contrat. Le verbe « utilise » indique qui demande le service. Le verbe « implémente » indique qui réalise l’opération. Elles ne donnent pas l’ordre chronologique des appels.

</details>



<a id="python"></a>

## 7. Livrable 5 — Premiers pas en Python

[Diagrammes et implémentation](Livrable-5.md)

*Pista · Predice el resultado antes de abrir cada respuesta.*

<details>
<summary>103. Quelle différence entre Order et OrderItem ?</summary>

Order représente la commande complète. OrderItem représente une ligne, éventuellement de plusieurs unités.

</details>

<details>
<summary>104. Quel type choisir pour les quatre champs d’un article ?</summary>

product_id et name sont des str. quantity et unit_price sont des int. Le prix est en cents.

</details>

<details>
<summary>105. À quoi sert @dataclass ?</summary>

Il génère notamment un constructeur par défaut à partir des champs déclarés. Avec init=False, on écrit le constructeur soi-même.

</details>

<details>
<summary>106. Pourquoi utiliser self.quantity ?</summary>

self désigne l’instance courante. La formule réutilise les valeurs de chaque objet.

</details>

<details>
<summary>107. Quelle condition rejette −2 et 0 ?</summary>

self.quantity <= 0. Le test strictement inférieur à zéro laisserait passer 0.

</details>

<details>
<summary>108. Que fait raise ValueError ?</summary>

Il interrompt le traitement normal et transmet une exception au code appelant. Le message pourra être présenté par l’interface.

</details>

<details>
<summary>109. Pourquoi vérifier les quantités dans le domaine ?</summary>

La règle s’applique aussi lorsque la commande est créée sans interface graphique.

</details>

<details>
<summary>110. Que vaut le sous-total de trois articles à 2500 cents ?</summary>

7500 cents, soit 75,00 $. Le calcul est self.quantity * self.unit_price.

</details>

<details>
<summary>111. Comment calculer le total sans répéter la multiplication ?</summary>

Utiliser sum(item.subtotal() for item in self.items). Le résultat de notre exemple est 19500 cents.

</details>

<details>
<summary>112. Que signifie if not self.items ?</summary>

La collection est vide. La création doit être refusée.

</details>

<details>
<summary>113. Pourquoi utiliser OrderStatus.CREATED ?</summary>

Il s’agit du membre de l’énumération choisi par défaut. Le texte "CREATED" doit être converti avant d’être fourni au constructeur actuel.

</details>

<details>
<summary>114. Une annotation de type suffit-elle à refuser un état inconnu ?</summary>

Non. La validation du constructeur utilise isinstance. Elle ne protège pas automatiquement les affectations ultérieures.

</details>

<details>
<summary>115. Quelle différence entre == et = ?</summary>

Le premier compare deux valeurs. Le second affecte une valeur.

</details>

<details>
<summary>116. Que fait if not self.can_pay() ?</summary>

Le bloc de refus est exécuté si la commande ne peut pas être payée.

</details>

<details>
<summary>117. Quel est l’état avant et après cancel() ?</summary>

La transition autorisée va de CREATED à CANCELLED, avec deux L.

</details>

<details>
<summary>118. Pourquoi renvoyer un tuple plutôt que la liste interne ?</summary>

Le tuple ne possède pas de méthode append(). Les ajouts passent par add_item() dans l’interface publique.

</details>

<details>
<summary>119. Un tuple protège-t-il les attributs de chaque article ?</summary>

Non. La structure du tuple est immuable. Les objets qu’il contient pourraient rester modifiables.

</details>

<details>
<summary>120. Que fait frozen=True sur OrderItem ?</summary>

Une affectation directe à quantity lève FrozenInstanceError. Pour changer la quantité, il faudrait créer une nouvelle ligne et autoriser son remplacement dans Order.

</details>

<details>
<summary>121. Peut-on remplacer une ligne après annulation ?</summary>

Non. Même avec un nouvel objet, remplacer une ligne modifierait la commande annulée.

</details>

<details>
<summary>122. Pourquoi copier la liste reçue par le constructeur ?</summary>

Pour qu’une modification ultérieure de la liste d’origine ne change pas les lignes conservées dans la commande.

</details>

<details>
<summary>123. Quel est le rôle de Protocol et des trois points ?</summary>

Protocol décrit les opérations attendues. Les trois points laissent le corps de la méthode à écrire dans l’implémentation.

</details>

<details>
<summary>124. Pourquoi get() retourne-t-il Order et non OrderStatus ?</summary>

Le cas d’utilisation a besoin de la commande complète, notamment de ses articles, de son état et de son total.

</details>

<details>
<summary>125. Que signifie save(self, order: Order) -> None ?</summary>

order est le paramètre, Order son type et None indique qu’aucune valeur utile n’est renvoyée. Les majuscules comptent.

</details>

<details>
<summary>126. Que retourne list() sans argument ?</summary>

Toutes les commandes. Un filtre PAID ou CANCELLED limite le résultat à cet état.

</details>

<details>
<summary>127. Quels types attend charge() ?</summary>

str pour l’identifiant, int pour le montant en cents et str pour la clé d’idempotence.

</details>

<details>
<summary>128. Pourquoi écrire confirmed: bool plutôt que confirmed: True ?</summary>

bool désigne le type. True est une valeur possible lors de la construction de l’objet.

</details>

<details>
<summary>129. Quelle différence entre immuabilité et idempotence ?</summary>

L’immuabilité limite la modification d’un objet. L’idempotence évite un effet supplémentaire lors de la répétition d’une même opération.

</details>

<details>
<summary>130. Qui construit PayOrderCommand ?</summary>

HttpController transforme les données reçues en une instruction contenant order_id, amount et idempotency_key.

</details>

<details>
<summary>131. Que renvoie le fournisseur à travers charge() ?</summary>

PaymentResult avec confirmed et transaction_id. La référence est une chaîne comme TXN-789456.

</details>

<details>
<summary>132. Que reçoit et retourne execute() ?</summary>

PayOrderCommand en entrée, PayOrderResponse en sortie. La réponse contient order_id, status, amount et transaction_id.

</details>

<details>
<summary>133. Pourquoi PayOrderResponse contient-il OrderStatus et str ?</summary>

Le champ status utilise l’énumération OrderStatus. transaction_id est un texte, comme order_id.

</details>

<details>
<summary>134. Quelles sont les responsabilités de CreateOrder ?</summary>

Recevoir les données, demander au domaine de créer et valider la commande puis demander sa sauvegarde. Aucun débit n’est demandé à cette étape.

</details>

## Démonstration et révision finale

<details>
<summary>135. Pourquoi CreateOrder appelle-t-il get avant save ?</summary>

Pour éviter de remplacer une commande qui possède déjà cet identifiant.

</details>

<details>
<summary>136. Qui crée le dépôt mémoire ?</summary>

La fonction build dans bootstrap.py. Elle partage le même dépôt entre les cas d’utilisation.

</details>

<details>
<summary>137. Pourquoi conserver le résultat de cancel() ?</summary>

La commande est gelée. La méthode retourne une nouvelle version.

</details>

<details>
<summary>138. Comment consulter le détail des articles ?</summary>

L’action get renvoie les lignes. L’action list renvoie des résumés.

</details>

<details>
<summary>139. Pourquoi comparer le montant reçu au total ?</summary>

Le montant envoyé peut être erroné. La commande fournit le total de référence.

</details>

<details>
<summary>140. Que prouve le compteur après deux clics ?</summary>

Deux demandes avec K1 ont donné un seul débit simulé.

</details>

<details>
<summary>141. Que signifie 202 ici ?</summary>

Une vérification ou une sauvegarde reste à effectuer. Il faut conserver la clé.

</details>

<details>
<summary>142. Que signifie 503 en lecture ?</summary>

Le dépôt est indisponible. Le prestataire de paiement n’a pas été appelé.

</details>

<details>
<summary>143. Pourquoi bloquer une annulation pendant une vérification ?</summary>

Le débit peut déjà avoir eu lieu même si le dépôt affiche encore CREATED.

</details>

<details>
<summary>144. Comment tester une réponse perdue ?</summary>

Le mode timeout mémorise le reçu puis lève une exception. La même clé retrouve le reçu.

</details>

<details>
<summary>145. Que protège le verrou ?</summary>

Les paiements et annulations qui partagent le journal dans cette instance.

</details>

<details>
<summary>146. Que perd-on en quittant la démonstration ?</summary>

Les commandes, le journal et les reçus simulés.

</details>

<details>
<summary>147. Pourquoi le test de refus affiche-t-il OK ?</summary>

Il vérifie que l’annulation échoue et que la commande reste PAID.

</details>

<details>
<summary>148. Quel test protège la direction des dépendances ?</summary>

test_dependances inspecte les imports du domaine et de l’application.

</details>

<details>
<summary>149. Que faut-il vérifier avec PostgreSQL ?</summary>

La relecture durable, les transactions, les contraintes et les écritures concurrentes.

</details>

<details>
<summary>150. Comment reprendre après un arrêt en production ?</summary>

Retrouver la tentative durable et vérifier le reçu chez le fournisseur avant de finaliser la commande.

</details>

