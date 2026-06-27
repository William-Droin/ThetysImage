Voici l’analyse uniquement sur les questions échouées :

• Q8
Flux incorrect :
Le modèle interprète “dernier contrats” via `contrats` + `salaries.lastContratId`, répète le même lookup, puis retombe sur un comptage de contrats CDI.

Pourquoi c’est faux :
Mauvaise source. Comme on en avait discuté, `lastContratId` n’est probablement pas la bonne source, mais le nom porte à confusion. L’état courant / dernier devrait probablement venir d’un snapshot paie récent.

• Q9
Flux incorrect :
Même logique que Q8, mais filtrée sur LBAC. Il essaye `lastContratId`, `contratTermine:false`, le groupement par dernier contrat, et même `typeContrat: "2"` en string.

Pourquoi c’est faux :
Même racine : il s’accroche aux documents `contrats` ou à un champ UI/helper au lieu d’utiliser l’état métier courant.

• Q17
Flux incorrect :
Le modèle résout LBAC, filtre `contrats.typeContrat: 1`, puis somme `contrats.totalBrut`.

Pourquoi c’est faux :
Mauvaise source de brut. Dans ces questions, je pense que “cumul brut” doit venir de `paieresults`, pas des montants stockés sur les contrats. Il obtient `138722.02` au lieu de `22545`.

• Q19
Flux incorrect :
Il résout le numéro d’objet SKIP, puis retourne plusieurs fois les contrats correspondants avant de tenter ou rater un groupement.

Pourquoi c’est faux :
Mauvais comportement “one-shot”. Il devrait résoudre l’objet une fois puis faire directement une agrégation scalaire avec somme et filtre de période. À la place, il matérialise des lignes, boucle, puis timeout. Sûrement lié à l’intelligence / robustesse du modèle.

• Q26
Flux incorrect :
Il cherche la société 3090.1, teste `trancheresults`, puis retombe sur `paieresults.plafondsComputed` et choisit des valeurs globales/max comme `4005` ou `4500`.

Pourquoi c’est faux / à vérifier :
La bonne source calculée semble masquée par le comportement UUID du gateway sur `trancheresults` / `chiffrereglementaires`. Quand cette source paraît vide, le modèle devine depuis des champs moins précis.

Question ouverte :
Est-ce que `trancheresults` / `chiffrereglementaires` est vraiment la bonne source ? Et si non, qu’est-ce qui pourrait pousser le modèle à chercher la réponse dans ce champ ?

• Q29
Flux incorrect :
Il cherche les rubriques `AutorisationExploitation`, garde seulement les deux rubriques évidentes “Autorisation d’exploiter…”, puis somme ces IDs.

Pourquoi c’est faux :
Résolution parametrage trop étroite. Il trouve un sous-ensemble plausible mais manque une autre rubrique/classification nécessaire pour atteindre `6750`.

Question ouverte :
Est-ce qu’il n’utilise pas assez le parametrage ? Si oui, comment le guider sans overfitter la question ?

• Q30
Flux incorrect :
Il trouve HCR + REPAS Un Bon, somme `paieresults.brut`, puis soustrait les `revenues` de types `[2,3,4,5,6]`, ou inspecte les paies ligne par ligne.

Pourquoi c’est faux / flou :
Mauvaise définition métier de “hors avantages en nature”. J’ai l’impression que le modèle invente ou suppose une règle d’exclusion par types de revenus et arrive à `36617.21`. Je ne sais pas encore exactement ce qui se passe ici.

• Q32
Flux incorrect :
Il cherche professions/catpros avec “non cadre”, “artiste”, “cadre”, copie beaucoup d’IDs, puis tente des groupements larges sur `paieresults`.

Pourquoi c’est faux :
Explosion de classification. Il ne transforme pas proprement le régime retraite en filtre précis, donc il manipule trop d’IDs. Sûrement un problème lié à l’intelligence / robustesse du modèle.

• Q33
Flux incorrect :
Il cherche les rubriques “réduction salariale heures supplémentaires”, puis vérifie les paies en 2026 et conclut qu’il n’y en a pas / montant zéro.

Pourquoi c’est faux :
Confusion source/date. Il ne retrouve pas correctement la source calculée de la réduction et n’utilise pas de façon fiable le champ cumulatif.

• Q34
Flux incorrect :
Il commence par `retenueresults`, reçoit des résultats qui semblent vides, puis boucle sur paies, IDs de paies, IDs de retenues, counts et rubriques fallback.

Pourquoi c’est faux / à vérifier :
Il me semble que `retenueresults` contient bien les lignes attendues, mais le filtrage UUID les rend invisibles. Je pense aussi que le problème vient peut-être du filtre date : il utilise `dateFin.year = 2026` pour les retenues, alors que ce filtre n’est probablement pas le bon. Il faudrait vérifier si cela concerne plutôt les retenues associées à des paies dont la date de fin est en 2026.

À voir avec le modèle MongoAudit.