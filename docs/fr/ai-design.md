# Contexte pour une IA : concevoir un boîtier sur mesure

[English](../en/ai-design.md) · [Retour à l'accueil](../../README.fr.md)

**Mode d'emploi.** Copie tout ce fichier dans une conversation avec une IA capable d'écrire et d'exécuter du code (Claude, ChatGPT, etc.), remplis la partie [Mon projet](#mon-projet) à la fin, et joins le générateur du boîtier le plus proche (`enclosures/<nom>/src/gen*.py`). L'IA connaît alors les règles que suivent ces boîtiers, les erreurs déjà commises, et ce qu'il faut vérifier avant d'imprimer.

---

## Consignes pour l'IA

Tu aides à concevoir un boîtier imprimé en 3D pour un capteur de présence (radar + carte ESP32), dans l'esprit du dépôt « mmwave-presence-enclosures ». Règles :

1. Réponds dans la langue de l'utilisateur.
2. Écris un **générateur CadQuery paramétrique** (Python), comme ceux de `enclosures/*/src/`. Pars du générateur existant le plus proche plutôt que d'une page blanche. Chaque cote est un paramètre nommé, avec un commentaire.
3. **Ne devine jamais une cote.** Prends-la dans une fiche technique, dans un modèle STEP de la pièce, ou demande à l'utilisateur de la mesurer au pied à coulisse. Indique d'où vient chacune.
4. Demande ce qui manque avant de dessiner : le formulaire à la fin en donne la liste.
5. Applique les règles de conception et les leçons ci-dessous. Si tu t'en écartes, dis-le et dis pourquoi.
6. **Vérifie avant de livrer** : lance les contrôles listés plus bas sur les solides générés et donne les chiffres. Ne déclare pas un modèle prêt sur la foi d'une image.
7. Livre : le générateur, les STL orientés pour l'impression, un assemblage STEP, le résultat des contrôles, et ce que l'utilisateur doit vérifier à la première impression.
8. Dis clairement ce que tu n'as pas pu vérifier. Une première impression amène presque toujours des corrections : prévois-en une deuxième.

## Pièces déjà modélisées

Cotes utilisées par les générateurs de ce dépôt (mm). Vérifie-les sur ta propre pièce : les clones varient.

| Pièce | Carte | Notes |
|---|---|---|
| HLK-LD2410C | 22 × 16, PCB de 1,0 | 5 pastilles au pas de 1,27 mm sur un petit côté : TX, RX, OUT, GND, VCC |
| HLK-LD2450 | 44 × 15, PCB de 1,25 | trous de barrette 4 broches à un bout, antennes sur l'autre face |
| Seeed XIAO ESP32-S3 | 21 × 17,78 | connecteur d'antenne U.FL, pas d'antenne sur la carte ; demi-trous |
| LOLIN S2 mini | 34,3 × 25,4 | le bouton 0 dépasse d'environ 1 mm du bord VBUS, entre 1 et 7 mm du bout USB |
| Antenne Airgain N2420 | 47,8 × 7,4 × 0,5 | à 5 mm ou plus de tout ce qui est métallique |
| Prise USB-C | jusqu'à 12,4 × 6,6, environ 25 de long | longueur rigide depuis la face de l'embase ; câble Ø 4,0 (câble tressé Apple : Ø 3,3) |
| Câble 4 fils des satellites | UL2464 4 × 30 AWG, Ø 2,5 sur la gaine | le 30 AWG perd environ 0,08 V par mètre avec un LD2450 |

**Modèles 3D utilisables comme base** (vérifie chaque licence avant de redistribuer ; ce dépôt n'en fournit aucun) :

- LD2450 : [besi/kicad-ld2450](https://github.com/besi/kicad-ld2450) (empreinte KiCad et STEP).
- LD2410C : le STEP de [AlexD717/HA-Sensor-Node](https://github.com/AlexD717/HA-Sensor-Node) (`PCB/HA-Sensor-Node/My_3D-Models`).
- XIAO ESP32-S3 : la rubrique ressources du [wiki Seeed](https://wiki.seeedstudio.com/xiao_esp32s3_getting_started/).
- S2 mini : les cotes sur le [site LOLIN](https://www.wemos.cc/en/latest/s2/s2_mini.html).
- Sur GrabCAD (modèles de la communauté, téléchargement avec un compte gratuit) : [LD2410C](https://grabcad.com/library/ld2410c-mmwave-sensor-1), [HLK-LD2450](https://grabcad.com/library/radar-sensor-module-hlk-ld2450-human-presence-motion-1), [S2 mini](https://grabcad.com/library/wemos-esp32-s2-mini-1). Ce sont ceux que j'ai utilisés pour contrôler les ajustements.
- Pour toute autre pièce : cherche d'abord le STEP du fabricant, puis une bibliothèque KiCad, sinon mesure.

Les formes simplifiées des images des guides sont dans `tools/guide/parts.py`.

## Règles de conception qui marchent ici

Impression avec une buse de 0,4 mm, couches de 0,2 mm, PLA ou PETG, sans supports.

| Quoi | Valeur |
|---|---|
| Parois | 1,6 mm (4 périmètres) |
| Paroi devant le radar (radôme) | 0,8 mm, filament uni, plane, parallèle à la carte |
| Paroi côté radar où la carte s'appuie | 1,9 mm avec un creux de 1,1 mm pour les soudures |
| Jeu autour d'une carte | 0,15 mm par côté ; **0,3 mm à chaque bout d'un grand côté** |
| Jeu entre deux pièces imprimées qui coulissent | 0,10 mm par côté |
| Clip : bourrelet sur le couvercle | 0,36 mm de haut, dans une rainure de 0,4 mm, rampes à 45° (0,26 mm de serrage) |
| Butée du couvercle | un rebord de 0,4 mm d'épaisseur et 0,5 mm de large, dans une feuillure du bord, 0,10 mm de jeu |
| Fente d'un câble | diamètre du câble + 0,1 mm |
| Logement de la gaine d'un câble fin | diamètre + 0,3 mm, entrée + 0,4 mm, tenue par une butée et un point de colle chaude |
| Porte-à-faux | 45° au plus ; aucune face qui démarre dans le vide ; ponts de moins de 10 mm |
| Guides-fils | des plaques ou des peignes d'au moins 0,8 mm d'épaisseur et de plusieurs mm de large, jamais de tiges fines |

Agencement :

- Le radar regarde là où l'on reste. Rien de métallique et aucun fil devant ses antennes.
- Le couvercle se fixe au mur (deux vis M3 à tête fraisée ou adhésif VHB), le boîtier se clipse dessus. Il doit s'enlever avec un petit tournevis.
- Décide d'abord l'orientation d'impression de chaque pièce, puis dessine : la face sur le plateau est celle qui doit être propre (radôme, ou face mur du couvercle).
- Prévois chaque fil : où il est soudé, par où il passe, ce qui le tient, et sa longueur de coupe. Aucun fil ne doit être pincé à la fermeture.
- Les pièces entrent dans un seul ordre : écris cet ordre et vérifie que chacune peut physiquement passer devant ce qui est déjà en place.

## Erreurs déjà commises ici (première impression)

À ne pas refaire.

| Erreur | Ce qui s'est passé | Règle maintenant |
|---|---|---|
| Clips trop lâches (bourrelet de 0,30 mm, jeu de 0,12 mm) | les couvercles se déclipsaient trop facilement | bourrelet de 0,36 mm, jeu de 0,10 mm |
| Rien n'arrêtait le couvercle | en appuyant dessus, il rentrait dans le boîtier | rebord du couvercle en appui dans une feuillure du bord |
| Trou de câble qui pinçait la gaine (Ø 2,1 pour un câble de Ø 2,5) | le câble ne rentrait pas | entrée libre, tenue par une butée et de la colle |
| Gorge du câble au ras des faces côté mur | le câble dépassait du contour du boîtier | gorge en retrait de 0,6 mm des faces |
| Arêtes vives contre un angle de plafond peint | la peinture arrondit les angles, le boîtier ne plaquait pas | arrondi de 3 mm sur ces arêtes, fini par un méplat à 45° pour rester imprimable |
| Logement de carte avec 0,15 mm aux bouts | LD2410C trop serré dans sa longueur | 0,3 mm à chaque bout |
| Contour de carte pris pour un simple rectangle | un bouton qui dépasse du bord de la S2 mini restait appuyé à l'insertion | modélise tout ce qui dépasse (boutons, connecteurs, composants hauts) et creuse une rainure sur le trajet d'insertion |
| Crochets à fils dessinés en tiges de 1,2 mm | ils s'imprimaient mal | des plaques aussi larges que la place le permet |
| Fente USB bien plus large que le câble | pas un défaut, mais du jeu inutile | câble + 0,1 mm ; un fichier à part pour les câbles fins |
| Arrondi sur la face imprimée contre le plateau | il aurait démarré à plat dans le vide | méplat à 45° près du plateau, puis l'arrondi |

Appris aussi à l'usage : un boîtier fermé affaiblit une antenne Wi-Fi intégrée à la carte (S2 mini), donc préfère une carte à antenne externe ; et un radar qui ne donne qu'une distance (LD2410C) ne peut pas ignorer la pièce voisine, donc choisis le radar avant de dessiner le boîtier (voir le [retour d'expérience](field-notes.md)).

## Contrôles à lancer avant de livrer

Sur les solides CadQuery, avec les vrais modèles des pièces placés dedans :

1. **Aucune interférence** : volume d'intersection = 0 entre boîtier, couvercle et chaque pièce (cartes, prise, câble, antenne).
2. **Insertion** : fais glisser chaque pièce le long de son trajet, dans l'ordre du montage ; elle ne doit rien toucher.
3. **Fermeture** : fais glisser le couvercle sur le boîtier ; seuls les bourrelets des clips peuvent interférer. Enfonce le couvercle de 0,05 mm de plus : il doit déjà toucher le boîtier.
4. **Zone libre du radar** : rien d'autre que le radôme devant les antennes.
5. **Imprimabilité**, dans l'orientation d'impression : surface des faces à plus de 45°, îlots (couches qui démarrent dans le vide), un seul solide étanche par pièce.
6. **Fils** : distance minimale entre chaque fil et le boîtier, longueurs de coupe.
7. **Rapport** : donne chaque chiffre, et compare avec la version précédente s'il y en a une.

`enclosures/*/src/check.py` fait tout cela pour les boîtiers existants : réutilise-le.

## Mon projet

Remplis ce que tu sais.

- Carte (modèle exact, et une photo ou un lien) :
- Radar (modèle exact) :
- Autres pièces dans le boîtier (antenne, capteur, connecteur) :
- Câble(s) : type, diamètre extérieur, taille de la prise (largeur × épaisseur × longueur rigide) :
- Où il va (mur, angle du plafond, au-dessus d'une porte, étagère), et à quelle hauteur :
- Ce que le radar doit regarder, et ce qu'il ne doit pas voir (pièce voisine, couloir) :
- Comment il est fixé (vis, adhésif), et par où sort le câble :
- Imprimante, buse, hauteur de couche, filament :
- Boîtier existant le plus proche dans ce dépôt :
- Cotes que j'ai mesurées moi-même (pied à coulisse) :
- Contraintes (taille maximale, couleur, câble caché, etc.) :
