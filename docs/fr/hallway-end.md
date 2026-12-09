# Boîtier fond de couloir (XIAO ESP32-S3 + HLK-LD2450 + Airgain N2420)

[English](../en/hallway-end.md) · [Retour à l'accueil](../../README.fr.md)

Un seul boîtier pour le radar, l'ESP, son antenne Wi-Fi externe et la prise USB-C. La prise reste à l'intérieur : seul le câble sort.

Il se pose dans l'angle mur / plafond au fond du couloir, vers 2,5 m. Sa face radar est inclinée de 25° vers le bas : elle regarde le couloir en direction du salon.

Le LD2450 suit jusqu'à trois personnes à la fois, en position et en vitesse. Home Assistant peut les afficher sur un plan.

<img src="../img/hallway-end/installed.png" width="760" alt="Boîtier dans l'angle mur / plafond, câble qui descend à droite">

| Le long du mur | Hauteur | Saillie bas / haut |
|---|---|---|
| 57,2 mm | 27,8 mm | 13,6 / 26,6 mm |

## En bref

| Niveau | Montage | Budget indicatif | Savoir-faire |
|---|---|---|---|
| avancé | ~2 h (A) à 2 h 30 (B), hors impression | 20 à 24 €, plus un câble USB-C et un chargeur 5 V | retirer une barrette 2 × 4, souder dans les trous ronds du XIAO, clipser une antenne U.FL ; B : deux fils dans un même trou, poser un câble dans sa fente |

Jamais soudé ? [Bien débuter](basics.md) · Imprimer : [guide d'impression](printing.md) · Flasher et calibrer : [firmware et calibration](esphome.md)

## Choisis ta version maintenant

**Ajout : satellite de chambre.** Ce boîtier peut aussi lire le LD2410C d'un [satellite d'angle pour chambre](bedroom-corner.md) dans la pièce derrière le mur, par son câble 4 fils.

<details>
<summary><b>Comment le câble du satellite entre dans le boîtier</b></summary>

Le XIAO a des UART en réserve, d'où cet ajout. Le câble arrive le long de l'angle mur / plafond. Il entre dans la paroi du bout par son coin du haut, au-dessus du câble USB, par une fente ouverte vers le mur. La gaine se pose par l'arrière une fois tout soudé. Un berceau la tient jusqu'à une butée qui ne laisse passer que les fils, et une languette du couvercle mural la pince.

</details>

| A · seul | B · avec un satellite de chambre |
|---|---|
| <img src="../img/hallway-end/installed.png" width="360"> | <img src="../img/hallway-end/sat_installed.png" width="360"> |
| `stl/` | `stl/satellite/` |
| câble USB fin : `stl/thin-cable/` | câble USB fin : `stl/satellite_thin-cable/` |

**Câble USB.** Le boîtier est dessiné pour un câble USB-C de Ø 4,0 mm. Pour un câble fin, comme le câble tressé USB-C 60 W d'Apple (Ø 3,2 à 3,3 mm), imprime le dossier `thin-cable` de ta version : seules la fente du câble et la languette du couvercle changent. Une prise plus courte passe dans les deux cas, elle laisse juste plus de place à l'intérieur.

Chaque version ci-dessous est un guide complet, de la liste des pièces jusqu'au mur : va à la tienne et suis-la jusqu'au bout.

- [A · seul](#a--seul)
- [B · avec un satellite de chambre](#b--avec-un-satellite-de-chambre)
- [Modifier le modèle](#modifier-le-modèle) (les deux)

**Côté.** Le câble USB (et en B le câble du satellite) sort à droite vu du couloir. Le dessus du boîtier se plaque contre le plafond.

## L'ordre, et pourquoi

Tu soudes tout sur la table d'abord : une fois dans le boîtier, on ne peut plus rien souder. Ensuite les pièces restent reliées. Elles rentrent une par une, dans le seul ordre possible :

1. le radar (son cadre est devant tout le reste) ;
2. l'antenne, au fond ;
3. le XIAO avec sa prise ;
4. en B, le câble du satellite, en dernier.

Chaque image montre le montage tel qu'il est à cette étape.

---

## A · seul

1. [Pièces et outils](#a1-pièces-et-outils)
2. [Impression](#a2-impression)
3. [Préparer le LD2450](#a3-préparer-le-ld2450)
4. [Couper les fils](#a4-couper-les-fils)
5. [Souder les fils sur le radar](#a5-souder-les-fils-sur-le-radar)
6. [Souder sur le XIAO](#a6-souder-sur-le-xiao)
7. [Clipser l'antenne](#a7-clipser-lantenne)
8. [Flasher et tester sur table](#a8-flasher-et-tester-sur-table)
9. [Radar dans son cadre](#a9-radar-dans-son-cadre)
10. [Antenne au fond](#a10-antenne-au-fond)
11. [XIAO et prise dans le boîtier](#a11-xiao-et-prise-dans-le-boîtier)
12. [Fermer et fixer dans l'angle](#a12-fermer-et-fixer-dans-langle)
13. [ESPHome](#a13-esphome)
14. [Démonter](#a14-démonter)

### A1. Pièces et outils

<img src="../img/hallway-end/parts.png" width="760" alt="Boîtier, couvercle mural, LD2450, XIAO, N2420, câble USB-C, quatre fils">

| Qté | Pièce | Remarques |
|---|---|---|
| 1 | Boîtier + couvercle mural | `stl/` (câble USB fin : `stl/thin-cable/`) |
| 1 | Seeed XIAO ESP32-S3 | le simple, pas le Sense |
| 1 | HLK-LD2450 | |
| 1 | Antenne Airgain N2420, U.FL | sur sa mousse adhésive de 1,6 mm |
| 1 | Câble USB-C, prise **droite** | partie rigide ≤ 25 mm depuis la face du connecteur, ≤ 12,4 × 6,6 mm, câble Ø 4,0 mm (Ø 3,3 mm avec les fichiers `thin-cable`) |
| ~6 cm | Câble UL2464 4 × 30 AWG | ses quatre fils servent pour le radar |
| | Adhésif double face VHB, ou 2 vis M3 à tête fraisée et chevilles | fixation |

Outils : fer à panne fine, étain, tresse ou pompe à dessouder, pince coupante à ras, pince à dénuder qui descend au 30 AWG, cutter, réglet, brucelles, multimètre, petit tournevis plat ; perceuse (vis).

Mesure ta prise USB-C avant d'imprimer : seule la partie rigide compte. Jusqu'à ~28 mm, elle rentre telle quelle, voir [Modifier le modèle](#modifier-le-modèle).

Couleurs : rouge 5V, noir GND, jaune TX, blanc RX.

### A2. Impression

<img src="../img/hallway-end/print.png" width="760" alt="Boîtier face radar en bas, couvercle face mur en bas">

- **Boîtier** : déjà orienté, face radar à plat sur le plateau. Pas de supports.
- **Couvercle mural** : face mur sur le plateau.
- PLA ou PETG. Ni silk, ni métallisé, ni chargé carbone.
- Couches de 0,2 mm, 3 périmètres. Le radôme de 0,8 mm et la peau de 1,0 mm sous l'antenne doivent sortir pleins.

<details>
<summary><b>Pourquoi cette orientation</b></summary>

Le radôme fait les premières couches, bien lisses. Les deux nervures qui arrêtent le XIAO vont de la face radar au dessus : elles partent donc du plateau. L'étagère sur la face intérieure du couvercle s'imprime tout droit.

</details>

### A3. Préparer le LD2450

Retire la barrette 2 × 4 (pas de 2,0 mm) et dégage les huit trous.

- Travaille à la tresse ou à la pompe, une rangée à la fois.
- Ne tire pas une broche avant que son étain soit liquide.

<img src="../img/common/ld2450_desolder.png" width="760" alt="Barrette retirée de la carte">

<img src="../img/common/ld2450_pads.png" width="760" alt="Dos du LD2450 : 5V, 3V3, PA9, GND dans la colonne intérieure, RX, TX, DP, DM dans l'extérieure">

Dos de la carte vers le haut, trous à droite :

- colonne intérieure : **5V**, 3V3, PA9, **GND** ;
- colonne extérieure : **RX**, **TX**, DP, DM.

Seules les quatre en gras servent.

### A4. Couper les fils

Fends la gaine du câble UL2464 et sors ses quatre fils. Coupe-les et dénude-les comme dans le tableau.

<img src="../img/hallway-end/wires.png" width="760" alt="Quatre fils de 40 à 55 mm, 2,5 mm dénudés d'un côté, 2 mm de l'autre">

| Fil | Longueur | Bout radar | Bout XIAO |
|---|---|---|---|
| rouge 5V | 40 mm | 2,5 mm dénudés | 2 mm dénudés |
| noir GND | 48 mm | 2,5 mm dénudés | 2 mm dénudés |
| blanc RX | 51 mm | 2,5 mm dénudés | 2 mm dénudés |
| jaune TX | 55 mm | 2,5 mm dénudés | 2 mm dénudés |

<details>
<summary><b>Pourquoi ces longueurs</b></summary>

La longueur, c'est le chemin entre les deux pastilles (30 à 45 mm, mesuré sur le modèle), plus 6 mm de mou, plus les bouts dénudés. Le mou sert à souder sur table, puis à tenir le XIAO hors du boîtier pendant que le radar et l'antenne entrent.

</details>

### A5. Souder les fils sur le radar

<img src="../img/common/ld2450_through_hole.png" width="760" alt="Fil passé par le dos, soudé côté antennes, coupé à ras">

1. Passe chaque fil dans son trou par le dos (côté composants) : rouge dans 5V, noir dans GND, jaune dans TX, blanc dans RX.
2. Soude côté antennes.
3. Coupe à ras : pas plus de 0,8 mm ne doit dépasser, car le radôme n'a qu'un creux de 1,0 mm devant la carte.

### A6. Souder sur le XIAO

Chaque broche du XIAO offre deux endroits où souder : un trou rond, à 1,27 mm du bord, et un demi-trou taillé dans la tranche. Les fils du radar vont **dans les trous ronds** de la colonne de droite (USB en haut).

- Entre le fil côté composants (le côté du blindage).
- Soude de ce côté.
- Coupe à ras dessous.

<details>
<summary><b>Pourquoi l'étain qui traverse ne gêne pas</b></summary>

Le couvercle mural a un creux de 0,8 mm derrière cette colonne : l'étain qui traverse ne soulève jamais la carte.

</details>

<img src="../img/hallway-end/xiao_hole.png" width="760" alt="Coupe de la broche 5V : fil du radar dans le trou rond côté composants, soudé dessus, coupé à ras dessous">

| LD2450 | XIAO |
|---|---|
| 5V | 5V |
| GND | GND |
| TX | D9 (GPIO8) |
| RX | D10 (GPIO9) |

Pose le radar sur sa face antennes à côté du XIAO, côté barrette contre la colonne de broches, un peu tourné comme sur l'image. Ses quatre pastilles tombent alors dans le même ordre que les quatre broches : chaque fil fait un arc jusqu'à son trou sans en croiser un autre.

<img src="../img/hallway-end/soldered.png" width="760" alt="Radar couché à côté du XIAO, quatre fils en arc jusqu'à 5V, GND, D10, D9">

Au multimètre, vérifie :

- pas de court-circuit entre 5V et GND ;
- chaque fil de bout en bout.

### A7. Clipser l'antenne

Fais-le avant que quoi que ce soit n'entre dans le boîtier : une fois le XIAO en place, son U.FL est inaccessible.

1. Laisse l'antenne sur son film protecteur (rouge) pour l'instant.
2. Appuie bien droit la prise du câble de la N2420 sur l'U.FL (en bas à gauche du XIAO, vu de face) jusqu'au clic.

Le connecteur est fragile.

<img src="../img/hallway-end/ufl.png" width="760" alt="Antenne clipsée sur le XIAO">

### A8. Flasher et tester sur table

1. Branche le XIAO en USB.
2. Flashe [esphome/hallway-end.yaml](../../esphome/hallway-end.yaml) sans ses blocs satellite. Le premier flash se fait en USB, les suivants par le Wi-Fi.
3. Bouge devant le radar : il doit signaler une cible. Un radar muet, c'est presque toujours TX et RX inversés.
4. Débranche le câble USB : il revient à l'étape A11.

### A9. Radar dans son cadre

Images prises de derrière, par l'arrière ouvert : **gauche et droite sont inversées** par rapport à la vue du couloir.

<img src="../img/hallway-end/insert_ld.png" width="760" alt="Radar qui entre dans son cadre, XIAO tenu derrière l'arrière ouvert, antenne qui pend">

1. Tiens le XIAO derrière l'arrière ouvert, côté câble : les fils sont assez longs.
2. Entre le radar par le bas, antennes vers le radôme, côté barrette du côté du câble.
3. Remonte-le le long de l'intérieur de la face radar, à environ 3 mm d'elle (juste au-dessus du cadre), sous les deux nervures qui descendent du dessus.
4. Glisse le bout du connecteur blanc sous les deux lèvres du cadre.
5. Appuie le bout barrette : les nervures du cadre le tiennent.

### A10. Antenne au fond

Le XIAO reste dehors.

1. Retire le film de l'antenne.
2. Pose-la dans la cuvette peu profonde du fond, adhésif en dessous, câble au bout opposé au câble USB.
3. Appuie-la bien à plat.

<img src="../img/hallway-end/antenna.png" width="760" alt="Antenne qui vient au fond du boîtier, XIAO tenu dehors">

### A11. XIAO et prise dans le boîtier

1. Branche le câble USB-C sur le XIAO.
2. Ramène la carte par l'arrière ouvert, à plat :
   - côté composants vers le radar ;
   - la colonne de broches câblée en bas ;
   - l'USB côté sortie du câble.
3. Avance-la jusqu'à ce qu'elle s'arrête contre les deux nervures (elles s'appuient sur son blindage).
4. Range la prise derrière les fils, et le câble dans la fente de la paroi du bout (elle est ouverte vers le mur).
5. Range le surplus de câble d'antenne en une boucle lâche qui remonte le long de la paroi du fond jusqu'à l'U.FL. Rayon de 5 mm au moins. Ne l'enroule jamais autour de l'antenne.

<img src="../img/hallway-end/insert_xiao.png" width="760" alt="XIAO et prise qui entrent par l'arrière ouvert">

<img src="../img/hallway-end/routed.png" width="760" alt="Par l'arrière ouvert, XIAO et prise transparents : les quatre fils de la barrette du radar aux broches du XIAO">

<details>
<summary><b>Où passent les quatre fils</b></summary>

Les quatre fils quittent la barrette du radar et descendent derrière le radar. Ils longent le boîtier en pile verticale devant la prise : 5V en bas, puis GND, RX, TX en haut. Chacun plonge dans sa broche au bord bas du XIAO. Dans cet ordre, aucun n'en croise un autre, d'un bout comme de l'autre.

</details>

### A12. Fermer et fixer dans l'angle

Le couvercle mural porte le guide des fils : une **étagère** qui glisse sous la pile de fils quand le couvercle se met en place, entre la prise et l'antenne.

Si le couvercle ne va pas jusqu'au clic, un fil est coincé sous l'étagère : retire le couvercle et relève ce fil.

<details>
<summary><b>À quoi sert l'étagère</b></summary>

Elle tient les fils à plus de 5 mm au-dessus de l'antenne (le minimum Airgain). Son bord avant est chanfreiné : un fil qui pend remonte dessus.

</details>

<img src="../img/hallway-end/close.png" width="760" alt="Couvercle mural qui vient sur l'arrière ouvert">

<img src="../img/hallway-end/shelf.png" width="760" alt="Coupe à travers la pile : quatre fils sur l'étagère du couvercle, devant la prise, antenne en dessous">

Deux façons de le fixer, avec les mêmes pièces.

**Avec de l'adhésif VHB** (sans percer) :

1. Emboîte le couvercle mural jusqu'au clic (nervures en haut et en bas). Sa languette ferme la fente du câble et pince le câble.
2. Colle l'adhésif sur la face mur du couvercle, en évitant les trous de vis.
3. Nettoie le mur à l'alcool isopropylique.
4. Presse le boîtier dans l'angle, dessus contre le plafond, pendant 30 s.

<img src="../img/hallway-end/tape.png" width="760" alt="Adhésif VHB sur la face mur du boîtier fermé">

**Avec des vis** : d'abord le couvercle seul, puis le boîtier avec tout dedans.

<img src="../img/hallway-end/screws.png" width="760" alt="Couvercle mural vissé au mur sous le plafond">

1. Plaque le couvercle au mur, bord du haut à 1,7 mm sous le plafond. Une chute de filament de 1,75 mm fait une bonne cale.
2. Marque les deux trous (13,1 mm d'écart, côte à côte), perce et cheville.
3. Visse avec des vis M3 à tête fraisée, têtes à ras.
4. Tiens le XIAO contre les nervures, présente le boîtier devant le couvercle, dessus contre le plafond, et pousse jusqu'au clic.

<img src="../img/hallway-end/closing.png" width="760" alt="Boîtier poussé sur le couvercle vissé">

### A13. ESPHome

Fichier prêt à flasher, premier flash, réglages exposés et calibration pas à pas : [firmware et calibration](esphome.md). Pour te faire aider par une IA : [ai-setup.md](ai-setup.md).

Exemple complet : [esphome/hallway-end.yaml](../../esphome/hallway-end.yaml) (supprime les blocs marqués `satellite version only`).

<details>
<summary><b>Détails de la configuration</b></summary>

- `board: seeed_xiao_esp32s3`, UART sur GPIO8 (D9, RX) / GPIO9 (D10, TX), 256000 bauds.
- La plateforme `ld2450` donne la présence, le nombre de cibles et le X / Y de chaque cible (en mm, depuis le radar). Ce sont ces coordonnées qu'il faut à une carte de plan dans Home Assistant.
- Avec le boîtier sous un plafond à 2,5 m, l'axe du radar touche le sol à environ 5,3 m ; le LD2450 couvre ±60° autour, jusqu'à environ 6 m.

</details>

- Coupe le Bluetooth du radar une fois que tout marche (interrupteur dans l'exemple) : son mot de passe par défaut est public.

### A14. Démonter

Glisse un petit tournevis plat dans la fente en bas du côté mur, entre le boîtier et le couvercle (côté câble), et fais levier pour dégager le boîtier.

---

## B · avec un satellite de chambre

1. [Pièces et outils](#b1-pièces-et-outils)
2. [Impression](#b2-impression)
3. [Préparer le LD2450](#b3-préparer-le-ld2450)
4. [Couper les fils du radar](#b4-couper-les-fils-du-radar)
5. [Préparer le câble du satellite](#b5-préparer-le-câble-du-satellite)
6. [Souder sur le radar](#b6-souder-sur-le-radar)
7. [Souder sur le XIAO](#b7-souder-sur-le-xiao)
8. [Clipser l'antenne](#b8-clipser-lantenne)
9. [Flasher et tester sur table](#b9-flasher-et-tester-sur-table)
10. [Radar dans son cadre](#b10-radar-dans-son-cadre)
11. [Antenne au fond](#b11-antenne-au-fond)
12. [XIAO et prise dans le boîtier](#b12-xiao-et-prise-dans-le-boîtier)
13. [Poser le câble du satellite](#b13-poser-le-câble-du-satellite)
14. [Fermer et fixer dans l'angle](#b14-fermer-et-fixer-dans-langle)
15. [ESPHome](#b15-esphome)
16. [Démonter](#b16-démonter)

### B1. Pièces et outils

<img src="../img/hallway-end/sat_parts.png" width="760" alt="Boîtier, couvercle mural, LD2450, XIAO, N2420, câble USB-C, quatre fils, câble du satellite">

| Qté | Pièce | Remarques |
|---|---|---|
| 1 | Boîtier + couvercle mural | `stl/satellite/` (câble USB fin : `stl/satellite_thin-cable/`) |
| 1 | Seeed XIAO ESP32-S3 | le simple, pas le Sense |
| 1 | HLK-LD2450 | |
| 1 | Antenne Airgain N2420, U.FL | sur sa mousse adhésive de 1,6 mm |
| 1 | Câble USB-C, prise **droite** | partie rigide ≤ 25 mm depuis la face du connecteur, ≤ 12,4 × 6,6 mm, câble Ø 4,0 mm (Ø 3,3 mm avec les fichiers `thin-cable`) |
| ~6 cm | Câble UL2464 4 × 30 AWG | ses quatre fils servent pour le radar |
| 1 | satellite d'angle pour chambre, monté, avec son câble | [satellite d'angle pour chambre](bedroom-corner.md) : UL2464 4 × 30 AWG, Ø 2,5 mm, assez long pour arriver jusqu'ici |
| | Adhésif double face VHB, ou 2 vis M3 à tête fraisée et chevilles | fixation |
| | Colle chaude (option) | un point sur la gaine dans son berceau |

Outils : fer à panne fine, étain, tresse ou pompe à dessouder, pince coupante à ras, pince à dénuder qui descend au 30 AWG, cutter, réglet, brucelles, multimètre, petit tournevis plat ; perceuse (vis, et le trou dans le mur pour le câble du satellite).

Couleurs, pour les deux câbles : rouge 5V, noir GND, jaune TX, blanc RX.

### B2. Impression

<img src="../img/hallway-end/sat_print.png" width="760" alt="Boîtier face radar en bas, couvercle face mur en bas, version B">

- **Boîtier** : déjà orienté, face radar à plat sur le plateau. Pas de supports.
- **Couvercle mural** : face mur sur le plateau.
- PLA ou PETG. Ni silk, ni métallisé, ni chargé carbone.
- Couches de 0,2 mm, 3 périmètres. Le radôme de 0,8 mm et la peau de 1,0 mm sous l'antenne doivent sortir pleins.

<details>
<summary><b>Pourquoi cette orientation</b></summary>

Les deux nervures qui arrêtent le XIAO partent du plateau. Le berceau et la butée du satellite, au bout côté câble, penchent de 30° et partent de la paroi du bout. L'étagère (fils du radar) et le rebord (fils de données du satellite) s'impriment tout droit.

</details>

### B3. Préparer le LD2450

Retire la barrette 2 × 4 (pas de 2,0 mm) et dégage les huit trous.

- Travaille à la tresse ou à la pompe, une rangée à la fois.
- Ne tire pas une broche avant que son étain soit liquide.

<img src="../img/common/ld2450_desolder.png" width="760" alt="Barrette retirée de la carte">

<img src="../img/common/ld2450_pads.png" width="760" alt="Dos du LD2450 : 5V, 3V3, PA9, GND dans la colonne intérieure, RX, TX, DP, DM dans l'extérieure">

Dos de la carte vers le haut, trous à droite :

- colonne intérieure : **5V**, 3V3, PA9, **GND** ;
- colonne extérieure : **RX**, **TX**, DP, DM.

Seules les quatre en gras servent. Dégage bien 5V et GND : chacun prend deux fils.

### B4. Couper les fils du radar

Comme en version A : quatre fils pris dans le petit bout d'UL2464.

<img src="../img/hallway-end/wires.png" width="760" alt="Quatre fils de 40 à 55 mm, 2,5 mm dénudés d'un côté, 2 mm de l'autre">

| Fil | Longueur | Bout radar | Bout XIAO |
|---|---|---|---|
| rouge 5V | 40 mm | 2,5 mm dénudés | 2 mm dénudés |
| noir GND | 48 mm | 2,5 mm dénudés | 2 mm dénudés |
| blanc RX | 51 mm | 2,5 mm dénudés | 2 mm dénudés |
| jaune TX | 55 mm | 2,5 mm dénudés | 2 mm dénudés |

### B5. Préparer le câble du satellite

Passe d'abord le câble à travers le mur, puis prépare son bout. Le trou se fait près du plafond, dans l'angle, au plus près du boîtier : voir le [plan](../../README.fr.md#-les-capteurs).

<img src="../img/hallway-end/sat_cable.png" width="760" alt="Bout du câble du satellite : gaine retirée, quatre fils coupés de 31 à 39 mm">

1. Retire 40 mm de gaine : entaille-la au cutter sans toucher les fils, puis tire-la.
2. Coupe chaque fil à sa longueur, mesurée depuis le bout de la gaine, et dénude son bout :

| Fil | Depuis le bout de la gaine | Va sur | Bout dénudé |
|---|---|---|---|
| jaune TX | 36 mm | XIAO D0 | 2 mm |
| blanc RX | 39 mm | XIAO D1 | 2 mm |
| noir GND | 31 mm | GND du LD2450, avec le fil noir du radar | 2,5 mm |
| rouge 5V | 32 mm | 5V du LD2450, avec le fil rouge du radar | 2,5 mm |

<details>
<summary><b>Pourquoi ces longueurs</b></summary>

Les longueurs : le chemin sur le modèle (22 à 31 mm, depuis le bout de la gaine posé sur sa butée), plus 6 mm de mou, plus le bout dénudé. Le mou laisse la gaine à quelques mm derrière le boîtier pendant que tu la poses, à l'étape B13.

</details>

### B6. Souder sur le radar

<img src="../img/common/ld2450_through_hole.png" width="760" alt="Fil passé par le dos, soudé côté antennes, coupé à ras">

1. Passe chaque fil dans son trou par le dos (côté composants) : jaune dans TX, blanc dans RX.
2. **5V et GND prennent deux fils chacun** : torsade le bout dénudé du fil rouge du radar avec le fil rouge du satellite, puis passe les deux ensemble dans le trou 5V. Fais pareil avec les deux noirs dans GND.
3. Soude côté antennes.
4. Coupe à ras : pas plus de 0,8 mm ne doit dépasser, car le radôme n'a qu'un creux de 1,0 mm devant la carte.

<details>
<summary><b>Pourquoi deux fils dans un même trou</b></summary>

Le satellite est alimenté par ces trous, et de là par les fils du radar jusqu'au XIAO. Les pastilles 5V et GND du XIAO sont sur son bord bas, à 5 mm de l'antenne : pas de place pour un deuxième fil à cet endroit.

</details>

### B7. Souder sur le XIAO

Chaque broche du XIAO offre deux endroits où souder : un trou rond, à 1,27 mm du bord, et un demi-trou taillé dans la tranche. Tout va **dans les trous ronds**.

- Entre le fil côté composants (le côté du blindage).
- Soude de ce côté.
- Coupe à ras dessous.

Quel fil dans quelle colonne :

- **Fils du radar** : colonne de droite (USB en haut), comme en version A.
- **Fils de données du satellite** : colonne de gauche, les deux premières broches à côté de l'USB : jaune TX dans **D0**, blanc RX dans **D1**.

<details>
<summary><b>Pourquoi l'étain qui traverse ne gêne pas</b></summary>

Le couvercle mural a un creux de 0,8 mm derrière les deux colonnes de broches.

</details>

| LD2450 | XIAO | | LD2410C du satellite | XIAO |
|---|---|---|---|---|
| 5V | 5V | | VCC | (trou 5V du LD2450) |
| GND | GND | | GND | (trou GND du LD2450) |
| TX | D9 (GPIO8) | | TX | D0 (GPIO1) |
| RX | D10 (GPIO9) | | RX | D1 (GPIO2) |

<img src="../img/hallway-end/sat_soldered.png" width="760" alt="Sur table : radar et XIAO comme en version A, câble du satellite au-delà du bout USB, TX et RX dans D0 et D1, 5V et GND dans les trous du radar">

Au multimètre, vérifie :

- pas de court-circuit entre 5V et GND ;
- chaque fil de bout en bout ;
- côté satellite du câble, ses pastilles VCC et GND doivent sonner avec le 5V et le GND du radar.

### B8. Clipser l'antenne

Fais-le avant que quoi que ce soit n'entre dans le boîtier : une fois le XIAO en place, son U.FL est inaccessible.

1. Laisse l'antenne sur son film protecteur (rouge) pour l'instant.
2. Appuie bien droit la prise du câble de la N2420 sur l'U.FL (en bas à gauche du XIAO, vu de face) jusqu'au clic.

Le connecteur est fragile.

<img src="../img/hallway-end/ufl.png" width="760" alt="Antenne clipsée sur le XIAO">

### B9. Flasher et tester sur table

1. Branche le XIAO en USB.
2. Flashe [esphome/hallway-end.yaml](../../esphome/hallway-end.yaml) tel quel (avec ses blocs satellite).
3. Bouge devant les deux radars : chacun doit signaler une cible. Un radar muet, c'est presque toujours son TX et son RX inversés.
4. Débranche le câble USB : il revient à l'étape B12.

### B10. Radar dans son cadre

Images prises de derrière, par l'arrière ouvert : **gauche et droite sont inversées** par rapport à la vue du couloir.

<img src="../img/hallway-end/sat_insert_ld.png" width="760" alt="Radar qui entre dans son cadre, XIAO tenu derrière l'arrière ouvert avec le câble du satellite">

1. Tiens le XIAO derrière l'arrière ouvert, côté câble, avec le câble du satellite : les fils sont assez longs.
2. Entre le radar par le bas, antennes vers le radôme, côté barrette du côté du câble.
3. Remonte-le le long de l'intérieur de la face radar, à environ 3 mm d'elle (juste au-dessus du cadre), sous les deux nervures qui descendent du dessus.
4. Glisse le bout du connecteur blanc sous les deux lèvres du cadre.
5. Appuie le bout barrette.

### B11. Antenne au fond

Le XIAO reste dehors.

1. Retire le film de l'antenne.
2. Pose-la dans la cuvette peu profonde du fond, adhésif en dessous, câble au bout opposé aux câbles.
3. Appuie-la bien à plat.

<img src="../img/hallway-end/antenna.png" width="760" alt="Antenne qui vient au fond du boîtier, XIAO tenu dehors">

### B12. XIAO et prise dans le boîtier

1. Branche le câble USB-C sur le XIAO.
2. Ramène la carte par l'arrière ouvert, à plat :
   - côté composants vers le radar ;
   - la colonne de broches du radar en bas ;
   - l'USB côté sortie du câble.
3. Avance-la jusqu'à ce qu'elle s'arrête contre les deux nervures.
4. Range la prise derrière les fils du radar, et son câble dans la fente du bas de la paroi du bout.
5. Range le surplus de câble d'antenne en une boucle lâche qui remonte le long de la paroi du fond jusqu'à l'U.FL. Rayon de 5 mm au moins. Ne l'enroule jamais autour de l'antenne.

Le câble du satellite reste derrière le boîtier pour l'instant.

<img src="../img/hallway-end/sat_insert_xiao.png" width="760" alt="XIAO et prise qui entrent, le câble du satellite encore derrière le boîtier">

### B13. Poser le câble du satellite

<img src="../img/hallway-end/sat_seat.png" width="760" alt="La gaine poussée dans la fente du haut de la paroi du bout, par l'arrière">

1. Pousse la gaine dans la **fente du haut** de la paroi du bout, par l'arrière, au-dessus de la prise. La fente est ouverte vers le mur.
2. Fais-la glisser jusqu'à ce que son bout touche la **butée**, 4 mm à l'intérieur de la paroi.

Une lèvre devant elle et le dessus au-dessus la tiennent dans son berceau. Les fils passent par la fente de la butée.

<img src="../img/hallway-end/sat_routed.png" width="760" alt="Tout en place, XIAO et prise transparents">

- Les fils jaune et blanc filent sous le dessus, au-dessus de la prise, jusqu'à D0 et D1.
- Les fils rouge et noir passent devant, par-dessus la prise, et descendent derrière le radar jusqu'à ses trous 5V et GND.

En option : un petit point de colle chaude sur la gaine dans son berceau, loin du bord arrière, la garde en place pour de bon. Le couvercle la pince de toute façon.

### B14. Fermer et fixer dans l'angle

Le couvercle mural porte trois guides. Si le couvercle ne va pas jusqu'au clic, un fil est coincé : retire le couvercle et relève-le.

<details>
<summary><b>À quoi servent les trois guides</b></summary>

- l'**étagère** qui glisse sous les fils du radar, entre la prise et l'antenne, comme en version A ;
- un **rebord** au-dessus de la prise qui glisse sous les deux fils de données du satellite et les garde sous le dessus ;
- une **languette** qui ferme la fente du haut et pince la gaine du satellite (comme celle du bas pince le câble USB).

Leurs bords avant sont chanfreinés : un fil qui pend remonte dessus.

</details>

<img src="../img/hallway-end/sat_close.png" width="760" alt="Couvercle mural qui vient sur l'arrière ouvert">

<img src="../img/hallway-end/sat_ledge.png" width="760" alt="Coupe : les deux fils de données du satellite sur le rebord au-dessus de la prise, les fils du radar sur l'étagère en dessous, antenne au fond">

**Avec de l'adhésif VHB** (sans percer) :

1. Emboîte le couvercle mural jusqu'au clic.
2. Colle l'adhésif sur la face mur du couvercle, en évitant les trous de vis.
3. Nettoie le mur à l'alcool isopropylique.
4. Presse le boîtier dans l'angle, dessus contre le plafond, pendant 30 s.

<img src="../img/hallway-end/tape.png" width="760" alt="Adhésif VHB sur la face mur du boîtier fermé">

**Avec des vis** : d'abord le couvercle seul, puis le boîtier avec tout dedans.

<img src="../img/hallway-end/screws.png" width="760" alt="Couvercle mural vissé au mur sous le plafond">

1. Plaque le couvercle au mur, bord du haut à 1,7 mm sous le plafond. Une chute de filament de 1,75 mm fait une bonne cale.
2. Marque les deux trous (13,1 mm d'écart, côte à côte), perce et cheville.
3. Visse avec des vis M3 à tête fraisée, têtes à ras.
4. Tiens le XIAO contre les nervures, présente le boîtier devant le couvercle, dessus contre le plafond, et pousse jusqu'au clic. En sortant, le câble du satellite se range dans l'angle mur / plafond.

<img src="../img/hallway-end/sat_closing.png" width="760" alt="Boîtier poussé sur le couvercle vissé, les deux câbles au bout">

### B15. ESPHome

Fichier prêt à flasher, premier flash, réglages exposés et calibration pas à pas : [firmware et calibration](esphome.md). Pour te faire aider par une IA : [ai-setup.md](ai-setup.md).

Exemple complet : [esphome/hallway-end.yaml](../../esphome/hallway-end.yaml), tel quel.

<details>
<summary><b>Détails de la configuration</b></summary>

- `board: seeed_xiao_esp32s3`. Deux UART : le LD2450 sur GPIO8 (D9, RX) / GPIO9 (D10, TX), le LD2410C de la chambre sur GPIO1 (D0, RX) / GPIO2 (D1, TX), tous deux à 256000 bauds. Le logger reste sur l'USB (`hardware_uart: USB_SERIAL_JTAG`).
- 256000 bauds passent sur 2 à 3 m de câble non blindé. Si le LD2410C décroche sur une plus grande longueur, baisse son débit avant de chercher plus loin.

</details>

- Le radar de la chambre apparaît avec ses propres entités (préfixe `Bedroom 1`) et tous ses réglages de portes : calibre-le depuis la chambre, comme dans [firmware et calibration](esphome.md#calibrer-un-ld2410c-wc-salle-de-bain-chambre).
- Coupe le Bluetooth des deux radars une fois que tout marche.

### B16. Démonter

Glisse un petit tournevis plat dans la fente en bas du côté mur, entre le boîtier et le couvercle (côté câble), et fais levier pour dégager le boîtier.

---

## Modifier le modèle

Les sources sont dans [`enclosures/hallway-end/src`](../../enclosures/hallway-end/src) (CadQuery 2.x). Les paramètres sont en tête de `gen.py`.

<details>
<summary><b>Paramètres</b></summary>

| Paramètre | Défaut | Rôle |
|---|---|---|
| `tilt` | 25 | inclinaison de la face radar vers le bas, en degrés |
| `plug_l` | 25.0 | partie rigide de la prise USB-C (jusqu'à ~28 sans agrandir le boîtier) |
| `usb_cable_d` | 4.0 | diamètre du câble USB (`THIN_CABLE` : 3.3, pour les fichiers `thin-cable`) |
| `open_window` | False | radar à nu au lieu d'être derrière le radôme de 0,8 mm |
| `run_y` / `lane_dz` | 9.3 / 0.7 | pile de fils du radar : distance au mur, pas |
| `guides` | True | étagère (et en B, rebord) du couvercle sous les fils (False : sans) |
| `shelf_t` / `shelf_y1` | 1.0 / 10.4 | épaisseur de l'étagère, bord avant depuis le mur |
| `pad_relief` | 0.8 | creux du couvercle derrière les colonnes de broches du XIAO |
| `keepout` | 5.0 | distance antenne / XIAO (minimum Airgain) |
| `post_rib_slope` | 0.33 | dessous des nervures qui arrêtent le XIAO, qui monte vers la face radar (s'imprime sans support) |
| `satellite` | False | version B : fente, berceau, butée, languette et rebord du satellite |
| `sat_d` / `sat_clr` / `sat_squeeze` | 2.5 / 0.1 / 0.3 | diamètre de la gaine du satellite, jeu dans la fente, pincement de la languette |
| `sat_in` / `sat_stop` | 4.0 / 0.8 | longueur de gaine dans la paroi jusqu'à la butée, épaisseur de la butée |
| `sat_lane_z` / `sat_lane_y` | 25.4 / (4.8, 5.55) | fils de données du satellite sous le dessus |
| `ledge_x` / `ledge_y1` / `ledge_gap` | (-19.5, -0.6) / 6.4 / 0.3 | rebord du couvercle : étendue, bord avant, jeu avec la prise |
| `snap_gap` / `snap_h` | 0.10 / 0.36 | jeu entre le bord du couvercle et les parois, hauteur de ses bourrelets dans les rainures de 0,4 mm |
| `rim_t` / `rim_w` / `rim_gap` | 0.4 / 0.5 / 0.10 | rebord du couvercle : épaisseur, recouvrement sur le bord du boîtier, jeu dans sa feuillure (le couvercle ne peut pas s'enfoncer) |
| `usb_slot_clr` | 0.05 | fente du câble USB dans la paroi d'extrémité : rayon = rayon du câble + 0,05 |

</details>

<details>
<summary><b>Commandes et contrôles</b></summary>

```
python export.py <dossier de sortie>                               # STL (A et B) + STEP
python check.py <HLK-LD2450.step> <dossier temporaire>             # contrôles d'ajustement (modèle 3D du radar non fourni)
python ../../../tools/guide/build_hallway_end.py <dossier scènes>  # scènes du guide + longueurs de fils (wires.json)
```

Contrôles passés sur les deux versions, avec radôme et fenêtre ouverte, radar modélisé sans sa barrette :

- aucune interférence entre boîtier, couvercle, radar, XIAO, prise et câble ;
- le rebord du couvercle porte sur le bord du boîtier (enfoncé de 0,05 mm de plus, il le touche déjà), et en le retirant, seuls ses bourrelets frottent (0,26 mm d'interférence avec les parois) ;
- la fente USB fait 4,1 mm de large pour un câble de 4,0 mm et la languette du couvercle pince le câble ;
- antenne à 5,05 mm du XIAO, 5,08 mm du radar, 5,7 mm des soudures sur le XIAO, 6,0 mm des fils du radar, 7,7 mm de la prise (minimum Airgain : 5 mm) ;
- radar à 4,9 mm du XIAO et 6,3 mm de la prise ;
- chaque fil du radar à distance du boîtier, des cartes et de la prise (0,63 mm), jamais dans un autre ;
- l'étagère à 0,1 mm sous le fil du bas, 0,64 mm de la prise, 0,41 mm du XIAO, et le couvercle se met en place sans toucher les fils ;
- le chemin du radar (par le bas, le long de la face radar à 3,2 mm d'elle, dans son cadre) passe les nervures à 0,53 mm ;
- le XIAO et sa prise ressortent par l'arrière.

Version B :

- la gaine du satellite tient dans son berceau à 0,29 mm au-dessus de la prise et la languette la pince ;
- les quatre fils du satellite à distance du boîtier, du couvercle et de la prise (0,2 mm ou plus), à 8,7 mm ou plus de l'antenne ;
- le rebord à 0,3 mm au-dessus de la prise et 0,2 mm sous les fils de données, et le couvercle se met en place sans toucher un fil.

Les deux :

- maillages fermés, une seule pièce chacun ;
- aucun surplomb au-delà de 45° sauf des marches de 1 mm au plus (rainures de clipsage, bord de la cuvette d'antenne, lèvres du radar) et le chanfrein de 0,6 mm le long du bas de la face radar, sur le plateau ;
- rien qui démarre dans le vide (chaque tranche d'impression vérifiée contre celle du dessous).

Les fichiers `thin-cable` passent les mêmes contrôles avec un câble de 3,3 mm (fente de 3,4 mm, la languette le pince).

Chaque image est vérifiée : aucun objet dessiné dans un autre.

</details>
