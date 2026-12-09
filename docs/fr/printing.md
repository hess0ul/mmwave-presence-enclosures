# Imprimer les boîtiers

[English](../en/printing.md) · [Retour à l'accueil](../../README.fr.md)

Tout ce qu'il faut pour sortir des pièces justes du premier coup, même si tu n'as jamais imprimé de boîtier. Dans l'ordre : la matière, la teinte, l'orientation, les réglages du trancheur, puis les contrôles avant le montage.

Les réglages valent pour tous les boîtiers. Les différences sont dans le tableau [Pièce par pièce](#pièce-par-pièce).

## Sommaire

1. [En bref](#en-bref)
2. [Quelle matière](#quelle-matière)
3. [Quelle teinte](#quelle-teinte)
4. [Quels fichiers imprimer](#quels-fichiers-imprimer)
5. [Réglages du trancheur](#réglages-du-trancheur)
6. [Pas à pas, depuis zéro](#pas-à-pas-depuis-zéro)
7. [Pièce par pièce](#pièce-par-pièce)
8. [Contrôles après impression](#contrôles-après-impression)
9. [Pourquoi ces choix](#pourquoi-ces-choix)
10. [Variantes](#variantes)
11. [Problèmes fréquents](#problèmes-fréquents)

## En bref

| Réglage | Valeur | Pourquoi |
|---|---|---|
| Matière | PLA uni ; PETG uni en salle de bain ou près d'une source de chaleur | Transparentes au 24 GHz du radar et au 2,4 GHz du Wi-Fi |
| À éviter | silk, métallisé, pailleté, chargé carbone, bois, marbre, phosphorescent | Charges métalliques, conductrices ou hétérogènes devant le radar et l'antenne |
| Buse | 0,4 mm | Fentes de 0,85 mm et lames de 1,0 mm dans certains boîtiers |
| Couches | 0,2 mm (0,16 mm si tu veux des nervures de clipsage plus nettes) | Le radôme fait 0,8 mm, soit 4 couches pleines |
| Périmètres | 3 | Les parois de 1,6 à 2 mm sont presque entièrement faites de périmètres |
| Couches pleines dessous / dessus | 4 / 4 | Le radôme est imprimé en premier : il doit sortir plein |
| Remplissage | 15 à 25 %, gyroïde ou grille | Il ne sert presque pas : les pièces sont des parois fines |
| Supports | aucun | Tout est dessiné sans surplomb au-delà de 45° |
| Bordure (brim) | non | Pièces petites, base large |
| Compensation de patte d'éléphant | 0,1 à 0,15 mm | Les nervures du couvercle sont dans ses premières couches |
| Couture | arrière ou alignée | Pour la garder hors des faces visibles |
| Orientation | celle du fichier, ne tourne rien | Les STL sont déjà posés sur leur bonne face |

Masse par capteur, boîtier et couvercle : de 5 à 13 g de PLA. Un rouleau de 1 kg en fait plus de 70.

## Quelle matière

| Pièce de la maison | Matière | Pourquoi |
|---|---|---|
| Chambre, couloir, WC | PLA | Le plus simple à imprimer, rigide, net |
| Salle de bain, WC humide | PETG | Ne craint ni l'humidité ni la chaleur d'une douche |
| Près d'un radiateur, d'une fenêtre plein sud, d'un spot | PETG (ou ASA) | Le PLA ramollit vers 55 à 60 °C, le PETG vers 80 °C, l'ASA vers 95 °C |

Le boîtier et son couvercle se clipsent l'un sur l'autre. Imprime les deux dans la même matière, sinon le jeu du clipsage change.

Reste sur une couleur unie standard.

<details>
<summary><b>Pourquoi « uni »</b></summary>

Le radar émet à 24 GHz à travers 0,8 mm de plastique. L'antenne Wi-Fi des boîtiers XIAO travaille à travers 1,0 mm. Un PLA ou un PETG standard laisse passer les deux presque sans perte.

- Les filaments « silk » et métallisés contiennent des paillettes.
- Les filaments carbone contiennent des fibres conductrices.
- Ces deux familles absorbent ou réfléchissent l'onde.
- Les filaments bois, marbre ou phosphorescents ne sont pas forcément mauvais. Mais leurs charges rendent l'épaisseur et le comportement du radôme irréguliers, donc imprévisibles.

Une mesure publiée sur sept couleurs de PLA à 70-110 GHz trouve une permittivité de 2,45 à 2,75 selon la couleur. Le PLA argenté est le plus haut et le plus absorbant ([arXiv 2607.16937](https://arxiv.org/pdf/2607.16937)).

</details>

## Quelle teinte

- **Le boîtier** se voit : prends la couleur du mur. Un PLA blanc, ivoire ou gris clair standard passe très bien sur un mur peint.
- **Le couvercle mural** est caché derrière le boîtier. Imprime-le dans n'importe quelle chute de PLA.
- **Évite le noir pour le boîtier** si tu as le choix. Un gris foncé uni fait le même effet visuel.
- **Évite le translucide** : la LED de charge du XIAO se verrait à travers.
- **Peindre le boîtier** pour l'accorder au mur : acrylique mate, une couche fine. Jamais de peinture métallisée ni de laque « effet métal » sur la face radar.
- Au soleil direct, une teinte foncée chauffe : prends du PETG.

<details>
<summary><b>Pourquoi éviter le noir</b></summary>

Beaucoup de filaments noirs sont teintés au noir de carbone. C'est le seul pigment courant qui soit légèrement conducteur. En faible dose, l'effet sur 0,8 mm est en général négligeable.

</details>

## Quels fichiers imprimer

Chaque boîtier a son dossier `stl/`, et souvent un sous-dossier par version. Imprime **le boîtier et le couvercle du même dossier** : ils vont ensemble.

| Boîtier | Version | Dossier | À imprimer |
|---|---|---|---|
| [Satellite d'angle de chambre](../../enclosures/bedroom-corner) | câble à gauche / à droite / vers le bas | `stl/left/`, `stl/right/`, `stl/down/` | `body.stl` + `ceiling-plate.stl` |
| [WC](../../enclosures/wc) | seul / avec le satellite du couloir | `stl/radar-right/`, `stl/radar-right_satellite/` | `body.stl` + `wall-plate.stl` |
| [Salle de bain](../../enclosures/bathroom) | S2 mini / XIAO | `stl/s2/`, `stl/xiao/` | `body.stl` + `wall-plate.stl` |
| [Fond de couloir](../../enclosures/hallway-end) | seul / avec un satellite de chambre ; câble USB fin | `stl/`, `stl/satellite/` ; `stl/thin-cable/`, `stl/satellite_thin-cable/` | `body.stl` + `wall-plate.stl` |
| [Entrée de couloir (satellite)](../../enclosures/hallway-satellite) | câble à droite / à gauche | `stl/right/`, `stl/left/` | `body.stl` + `wall-plate.stl` |

`body_open-window.stl` est la variante sans radôme (voir [Variantes](#variantes)) : n'imprime-la que si la version normale détecte mal.

**Télécharger depuis GitHub.**
- Un seul fichier : ouvre le fichier `.stl` sur GitHub, puis clique sur le bouton de téléchargement (« Download raw file »).
- Tout d'un coup : bouton vert « Code », puis « Download ZIP ».

## Réglages du trancheur

Les noms changent un peu d'un logiciel à l'autre (PrusaSlicer, OrcaSlicer, Bambu Studio, Cura). La valeur, elle, ne change pas.

**Qualité**
- Hauteur de couche : 0,2 mm.
- Première couche : 0,2 mm aussi.
- Largeur de ligne : 0,4 à 0,45 mm.

**Parois**
- Périmètres : 3. Un 4e ne gêne pas.
- Couches pleines dessous : 4 au moins (épaisseur 0,8 mm au moins). C'est ce qui garantit un radôme plein.
- Couches pleines dessus : 4.
- Remplissage : 15 à 25 %, gyroïde ou grille.
- Remplissage des petits espaces (gap fill) : activé.

**Supports et adhérence**
- Supports : désactivés. Aucun bloqueur de support à poser.
- Bordure / radeau : non.
- Compensation de patte d'éléphant : 0,1 à 0,15 mm.
- Compensation XY (taille des trous / contours) : 0, sauf si ton imprimante est connue pour sortir des pièces trop grosses ou trop petites.

**Températures et vitesses**
- Celles du fabricant de ton filament. Ne cherche pas la vitesse.
- PETG : ventilation réduite (30 à 50 %) et temps minimal par couche d'au moins 8 s, sinon les petites pièces fondent sur elles-mêmes.

**Plateau**
- PEI lisse ou verre : le radôme sort brillant et parfaitement plat.
- PEI texturé : la face radar prend la texture. Sans effet sur la détection.
- PETG sur PEI lisse : passe un peu de colle en bâton, comme agent de décollement. Sinon le PETG arrache le revêtement.

<details>
<summary><b>Pourquoi ces valeurs</b></summary>

- Première couche : si elle est plus épaisse, le radôme garde ses 0,8 mm mais sa première couche s'écrase davantage.
- Vitesse : les pièces font 2 à 10 g chacune, elles sortent vite de toute façon.

</details>

## Pas à pas, depuis zéro

1. **Choisis ton boîtier et sa version** dans son guide (chaque guide commence par « Choisis ta version maintenant »).
2. **Télécharge** `body.stl` et le couvercle du même dossier.
3. **Ouvre-les dans ton trancheur.** Ils arrivent déjà posés sur la bonne face : ne les tourne pas, ne les mets pas à l'échelle.
4. **Règle** comme dans [Réglages du trancheur](#réglages-du-trancheur).
5. **Tranche, puis vérifie l'aperçu couche par couche** :
   - les 4 premières couches du boîtier, sous la fenêtre du radar, sont pleines (aucun trou, aucun remplissage clairsemé) ;
   - aucun support n'a été ajouté ;
   - les guides-fils (peignes, lames, crochets) apparaissent bien, en lignes continues.
6. **Imprime le couvercle en premier** : il est petit et rapide, et tu verras tout de suite si ton réglage d'adhérence et de patte d'éléphant est bon.
7. **Imprime le boîtier.**
8. **Fais les [contrôles](#contrôles-après-impression)** avant de souder quoi que ce soit.

## Pièce par pièce

Orientation telle qu'exportée. Masses en PLA, pièce pleine (le remplissage ne change presque rien ici).

| Boîtier | Pièce | Face sur le plateau | Encombrement plateau × hauteur | Masse | À surveiller |
|---|---|---|---|---|---|
| Chambre | boîtier | face radar | 41,9 × 32 mm × 24,2 mm | 4,0 g | Faces côté murs inclinées de 35° : pas de support. Peigne à quatre fentes sous le bord du haut : fentes dégagées |
| Chambre | couvercle de plafond | face plafond | 29,5 × 29,5 mm × 5 mm | 1,7 à 1,9 g | Cinq lames guides-fils et deux jupes de clipsage fines : patte d'éléphant compensée |
| WC | boîtier | facette radar | 38,2 × 56,6 mm × 25,8 mm | 8,5 à 8,7 g | Face avant à 45° : pire surplomb, sans support. Peau de 1,0 mm devant l'antenne : pleine. Crochets et couloir guides-fils, ouverts vers le mur |
| WC | couvercle mural | face mur | 33,4 × 55,2 mm × 3,3 mm | 3,9 g | Il ferme les crochets du boîtier : face intérieure bien plane |
| Salle de bain S2 | boîtier | radôme | 64,4 × 29,1 mm × 12,1 mm | 7,9 g | Radôme plein, peigne guide-fils dégagé |
| Salle de bain S2 | couvercle mural | face mur | 63,0 × 26,7 mm × 5,3 mm | 3,2 g | Langue qui pince le câble USB |
| Salle de bain XIAO | boîtier | radôme | 27,8 × 56,6 mm × 14,5 mm | 7,3 g | Peau de 1,0 mm devant l'antenne |
| Salle de bain XIAO | couvercle mural | face mur | 25,0 × 55,2 mm × 3,3 mm | 3,0 g | |
| Fond de couloir | boîtier | face radar | 57,2 × 35,9 mm × 23,8 mm | 9,4 g | Deux nervures de la face radar au dessus : elles partent du plateau. Peau de 1,0 mm sous l'antenne. B : berceau et butée du satellite penchés à 30° |
| Fond de couloir | couvercle mural | face mur | 55,8 × 25,0 mm × 10,4 mm | 3,2 à 3,3 g | Étagère guide-fils (et en B le rebord) : imprimés tout droit |
| Entrée (satellite) | boîtier | face radar | 49,5 × 24,5 mm × 13,3 mm | 4,5 g | Bloc du logement de câble et peigne : faces avant inclinées exprès |
| Entrée (satellite) | couvercle mural | face mur | 46,1 × 19,1 mm × 9,3 mm | 2,6 g | Trois lames guides-fils : imprimées tout droit, pointes nettes |

Chaque guide montre aussi les pièces sur le plateau, à l'étape « Impression ».

## Contrôles après impression

1. **Radôme.** Regarde la face radar à contre-jour : pas de trou, pas de ligne manquante. Un radôme troué marche encore, mais laisse entrer la poussière et l'humidité.
2. **Ébavurage.** Retire les fils (stringing) et les bourrelets, surtout dans le cadre du radar, les rainures de clipsage et les fentes des guides-fils. Un cutter, sans forcer.
3. **Essai de clipsage, à vide.** Présente le couvercle dans le boîtier et clipse-le. Il doit entrer d'un clic franc, sans forcer, puis tenir. Déclipse-le comme dans l'étape « Démonter » du guide.
   - trop dur : patte d'éléphant ou surextrusion. Ponce légèrement les nervures du couvercle (papier 400), ou réimprime avec une compensation de patte d'éléphant plus forte ;
   - trop lâche : sous-extrusion. Vérifie le débit et réimprime.
4. **Essai du radar dans son cadre**, sans souder. Il doit entrer en poussant du doigt et tenir seul. S'il force, ébavure le cadre. Ne lime pas les nervures qui le tiennent.

## Pourquoi ces choix

**Le radôme de 0,8 mm.** Une paroi aussi fine ne réfléchit presque rien. Elle s'imprime en 4 couches et tolère les écarts de permittivité d'un filament à l'autre.

<details>
<summary><b>Le calcul et les sources</b></summary>

Les fabricants de radars 24 GHz donnent deux règles pour la paroi devant les antennes ([guide de radôme Waveshare HMMD](https://files.waveshare.com/wiki/HMMD-mmWave-Sensor/HMMD-mmWave-Sensor%20Radome%20Design%20Guide%20.pdf), [manuel HLK-LD2410C](https://www.sudo.is/docs/esphome/components/ld2410/HLK-LD2410C_manual_v1.00.pdf)) :

- soit une demi-longueur d'onde dans la matière, environ 3,8 mm pour un PLA ;
- soit une paroi très fine, d'un huitième de longueur d'onde ou moins.

Pour un PLA (permittivité 2,5 à 2,8), un huitième de longueur d'onde fait 0,9 à 0,95 mm : 0,8 mm reste en dessous. Une paroi demi-onde de 3,8 mm serait plus encombrante. Elle ne marcherait bien qu'avec la permittivité exacte de ton filament.

</details>

**Le radar contre son radôme.** Le choix ici est la compacité. La variante `body_open-window.stl` existe pour comparer si un doute subsiste.

<details>
<summary><b>Ce que conseille le manuel</b></summary>

Le manuel conseille aussi un écart d'une à une fois et demie la longueur d'onde (12 à 19 mm) entre l'antenne et la paroi, quand la place le permet. Ce serait 1 à 2 cm de saillie en plus sur chaque boîtier. Avec une paroi aussi fine, la réflexion est faible quelle que soit la distance.

</details>

**Face radar sur le plateau.** C'est la face la plus plate et la plus lisse possible. L'épaisseur du radôme y est la plus précise (première couche). C'est aussi la face qu'on voit.

**Un couvercle séparé.** Le couvercle se fixe au mur (vis ou adhésif), le boîtier se clipse dessus. Tu peux ouvrir, réparer ou réimprimer le boîtier sans toucher au mur. Imprimé face mur sur le plateau, le couvercle est parfaitement plan contre le mur.

**Aucun support.** Toutes les faces qui surplombent sont inclinées à 45° au plus (chanfreins, faces avant penchées, coins sous les plots). Rien à retirer, rien qui laisse des marques dans les guides-fils.

**Les guides-fils imprimés.** Peignes, crochets, étagères et lames font partie des pièces. Chaque fil a sa place, contrôlée sur le modèle et, pour le satellite d'entrée, simulée à la fermeture.

## Variantes

| Variante | Quand la prendre |
|---|---|
| `body_open-window.stl` | Le radar est à nu, sans radôme. Seulement si la détection déçoit avec le boîtier normal, pour comparer. La poussière entre. |
| PETG au lieu de PLA | Salle de bain, pièce humide, source de chaleur, soleil direct. |
| Couvercle vissé ou collé | Même pièce imprimée : vis à tête fraisée Ø 3 mm et chevilles, ou adhésif double face de 1 mm au plus. Voir l'étape de pose de chaque guide. |
| Modèle modifié | Diamètre de câble, inclinaison du radar, épaisseurs : les paramètres sont en tête des fichiers `src/gen*.py`, voir la section « Modifier le modèle » de chaque guide. Il faut CadQuery 2.x, puis `python export.py ..` dans le dossier `src` pour régénérer les STL. |

## Problèmes fréquents

| Symptôme | Cause probable | Remède |
|---|---|---|
| Le radôme a des trous | Moins de 4 couches pleines dessous, ou sous-extrusion | 4 couches pleines dessous au moins, vérifier le débit |
| Le couvercle ne se clipse pas | Patte d'éléphant, surextrusion | Compensation 0,15 mm, ponçage léger des nervures |
| Le boîtier se décolle en cours d'impression | Plateau gras ou trop froid | Nettoyer à l'alcool isopropylique, température du plateau du fabricant |
| Les fentes des peignes sont bouchées | Surextrusion, buse de 0,6 mm | Buse de 0,4 mm, débit vérifié ; dégager au cutter |
| Le PETG file partout | Rétraction trop faible, filament humide | Sécher le filament, augmenter un peu la rétraction |
| Le boîtier a gondolé près d'un radiateur | PLA trop chaud | Réimprimer en PETG |
