# Livrable 6 — Vérification du comportement et de l’architecture

[Code des tests](../tests/test_boutique.py) · [Diapositives 5 et 6](Livrables-5-8-Claudia-Florez.pdf)

Depuis la racine, exécuter `python -m unittest discover -v`. Résultat observé sur les 22 tests, **OK**. Chaque scénario de TestBoutique reçoit un dépôt et un prestataire neufs. Pour isoler les six tests du domaine, lancer `python -m unittest -v tests.test_boutique.TestDomaine`.

| Tests (préfixe test_ omis) | Observation attendue |
|---|---|
| creation, vide, quantite | Trois articles à 2 500 cents donnent 7 500 cents. Une commande vide, une quantité nulle ou négative sont refusées. |
| etat_inconnu, filtre_inconnu | Le modèle et la recherche refusent un état inconnu. |
| annulee_immuable, transitions_interdites | Le tuple et les lignes gelées protègent le contenu. Les quatre états autres que CREATED refusent paiement et annulation. |
| memoire, doublon, introuvable | Lecture complète, liste vide pour un état valide absent, refus des doublons, 404 pour un identifiant absent. |
| paiement, refus, annulation | PAID après confirmation, annulation refusée après paiement, aucun débit après annulation. |
| double_clic, concurrence | Un appel au prestataire, même réponse à chaque répétition et une seule écriture du paiement. |
| montant_et_cle, indisponible, debit_refuse | Montant erroné ou clé vide bloqués avant débit. Indisponibilité et refus ne produisent aucun paiement confirmé. |
| panne_lecture | 503 avant toute tentative de débit. |
| reprise | 202 après confirmation et panne d’écriture. Annulation et autre clé bloquées. Seule la sauvegarde est reprise. |
| timeout | Le prestataire simule une réponse perdue après débit. La même clé retrouve le reçu existant. |
| dependances | Inspection des imports Python. Le domaine utilise enum et dataclasses. L’application ignore les adaptateurs et la composition. |

Le test de concurrence vise une seule instance en mémoire. Il ne garantit aucune coordination entre serveurs. [Suite • Remplacement](Livrable-7.md)
