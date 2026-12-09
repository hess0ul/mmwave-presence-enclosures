# Boîtier salle de bain (S2 mini ou XIAO ESP32-S3 + HLK-LD2410C)

[English](../en/bathroom.md) · [Retour à l'accueil](../../README.fr.md)

Un seul boîtier pour le radar, l'ESP et la prise USB-C, qui reste à l'intérieur : seul le câble sort. Il se pose à plat sur un mur, à environ 1 m du sol, le radar regardant droit dans la pièce. Garde-le hors des projections d'eau : le boîtier n'est pas étanche.

## En bref

| Niveau | Montage | Budget indicatif | Savoir-faire |
|---|---|---|---|
| A : intermédiaire · B : avancé | ~1 h 30 (A) à 2 h (B), hors impression | A : 7 à 9 € · B : 17 à 20 €, plus un câble USB-C et un chargeur 5 V | retirer une barrette, souder quatre fils entre deux cartes ; B : clipser une antenne U.FL |

Jamais soudé ? [Bien débuter](basics.md) · Imprimer : [guide d'impression](printing.md) · Flasher et calibrer : [firmware et calibration](esphome.md)

## Choisis ta version maintenant

Même radar, même principe, deux cartes ESP. Choisis avant d'imprimer : le boîtier, certaines pièces et la moitié des étapes changent.

| A · LOLIN S2 mini | B · XIAO ESP32-S3 + antenne externe |
|---|---|
| <img src="../img/bathroom/s2_installed.png" width="360"> | <img src="../img/bathroom/xiao_installed.png" width="360"> |
| barre plate, 64,5 × 29,1 mm, saillie 12,1 mm | petite tour, 27,8 × 56,6 mm, saillie 14,5 mm |
| antenne sur la carte : le plus simple et le moins cher | antenne Airgain N2420 dans le boîtier : meilleur Wi-Fi à travers les murs |
| le câble sort par un bout : tourne le boîtier pour l'envoyer à gauche, à droite, en haut ou en bas | le câble sort par le dessus |
| `stl/s2/` · [`esphome/bathroom-s2.yaml`](../../esphome/bathroom-s2.yaml) | `stl/xiao/` · [`esphome/bathroom-xiao.yaml`](../../esphome/bathroom-xiao.yaml) |

Chaque version ci-dessous est un guide complet, de la liste des pièces jusqu'au mur : va à la tienne et suis-la jusqu'au bout.

- [A · S2 mini](#a--s2-mini)
- [B · XIAO ESP32-S3](#b--xiao-esp32-s3)
- [Modifier le modèle](#modifier-le-modèle) (les deux)

## L'ordre, et pourquoi

On soude tout sur la table d'abord : une fois dans le boîtier, on ne peut plus rien souder. Ensuite les pièces restent reliées. Elles rentrent une par une, dans le seul ordre possible :

1. le radar (son cadre est devant l'ESP) ;
2. en B, l'antenne ;
3. l'ESP avec sa prise.

Chaque image montre le montage tel qu'il est à cette étape.

---

## A · S2 mini

1. [Pièces et outils](#a1-pièces-et-outils)
2. [Impression](#a2-impression)
3. [Préparer le LD2410C](#a3-préparer-le-ld2410c)
4. [Couper les fils](#a4-couper-les-fils)
5. [Souder les fils sur le radar](#a5-souder-les-fils-sur-le-radar)
6. [Souder sur l'ESP](#a6-souder-sur-lesp)
7. [Flasher et tester sur table](#a7-flasher-et-tester-sur-table)
8. [Radar dans son cadre](#a8-radar-dans-son-cadre)
9. [ESP et prise dans le boîtier](#a9-esp-et-prise-dans-le-boîtier)
10. [Fermer et fixer au mur](#a10-fermer-et-fixer-au-mur)
11. [ESPHome](#a11-esphome)
12. [Démonter](#a12-démonter)

### A1. Pièces et outils

<img src="../img/bathroom/s2_parts.png" width="760" alt="Boîtier, couvercle mural, LD2410C, S2 mini, câble USB-C, quatre fils">

| Qté | Pièce | Remarques |
|---|---|---|
| 1 | Boîtier + couvercle mural | `stl/s2/` |
| 1 | LOLIN (WEMOS) S2 mini | ESP32-S2, 34,3 × 25,4 mm, USB-C |
| 1 | HLK-LD2410C | |
| 1 | Câble USB-C, prise **droite** | partie rigide ≤ 25 mm depuis la face du connecteur, ≤ 12,4 × 6,6 mm, câble Ø 4,0 mm |
| ~6 cm | Câble UL2464 4 × 30 AWG | ses quatre fils servent pour le radar |
| | Adhésif double face VHB, ou 2 vis M3 à tête fraisée et chevilles | fixation murale |

Outils : fer à panne fine, étain, tresse à dessouder, pince coupante à ras, pince à dénuder qui descend au 30 AWG, cutter, réglet, brucelles, multimètre, petit tournevis plat ; perceuse (vis).

Mesure ta prise USB-C avant d'imprimer : seule la partie rigide compte. Une prise plus longue rallonge le boîtier, voir [Modifier le modèle](#modifier-le-modèle).

Couleurs : rouge VCC / 5V, noir GND, jaune TX, blanc RX.

### A2. Impression

- **Boîtier** : déjà orienté, radôme à plat sur le plateau : il fait les premières couches, bien lisses. Pas de supports.
- **Couvercle mural** : face mur sur le plateau.
- PETG dans une salle de bain (humide, chaude) ; PLA seulement bien loin de la douche. Ni silk, ni métallisé, ni chargé carbone.
- Couches de 0,2 mm, 3 périmètres. Le radôme de 0,8 mm doit sortir plein.

<img src="../img/bathroom/s2_print.png" width="760" alt="Boîtier radôme en bas, couvercle face mur en bas">

### A3. Préparer le LD2410C

Retire la barrette 5 broches et dégage les trous.

<img src="../img/common/ld2410c_desolder.png" width="760" alt="Barrette retirée de la carte">

<img src="../img/common/ld2410c_pads.png" width="760" alt="Dos du LD2410C : TX, RX, OUT, GND, VCC">

Dos de la carte vers le haut, rangée de pastilles vers toi : **TX** (pastille carrée), **RX**, **OUT**, **GND**, **VCC**. OUT ne sert pas : ESPHome lit tout par TX / RX.

### A4. Couper les fils

Quatre fils pris dans le câble UL2464 (fends la gaine, sors les fils).

<img src="../img/bathroom/s2_wires.png" width="760" alt="Quatre fils de 50 à 52 mm, 2,5 mm dénudés aux deux bouts">

| Fil | Longueur | Bouts dénudés |
|---|---|---|
| rouge VCC | 52 mm | 2,5 mm aux deux bouts |
| noir GND | 52 mm | 2,5 mm aux deux bouts |
| blanc RX | 50 mm | 2,5 mm aux deux bouts |
| jaune TX | 51 mm | 2,5 mm aux deux bouts |

<details>
<summary><b>Pourquoi ces longueurs</b></summary>

La longueur, c'est le chemin entre les deux pastilles (39 à 41 mm, mesuré sur le modèle), plus 6 mm de mou (de quoi souder sur table et rabattre la S2 dans le boîtier), plus les bouts dénudés.

</details>

### A5. Souder les fils sur le radar

<img src="../img/common/ld2410c_through_hole.png" width="760" alt="Fil passé par le dos, soudé côté antennes">

1. Passe chaque fil dans son trou par le dos (côté composants) : jaune dans TX, blanc dans RX, noir dans GND, rouge dans VCC. OUT reste vide.
2. Soude côté antennes.
3. Coupe à ras : pas plus de 1 mm ne doit dépasser.

<details>
<summary><b>Pourquoi couper à ras</b></summary>

Le radôme a un creux de 1,1 mm à cet endroit.

</details>

### A6. Souder sur l'ESP

<img src="../img/bathroom/s2_pins.png" width="760" alt="S2 mini face nue vers le haut : broches 18, 16, GND, VBUS au bout USB de la rangée extérieure">

Les quatre dernières broches d'une rangée extérieure, côté USB : **18, 16, GND, VBUS**.

| LD2410C | S2 mini |
|---|---|
| TX | 18 (GPIO18, RX de l'ESP) |
| RX | 16 (GPIO16, TX de l'ESP) |
| GND | GND |
| VCC | VBUS (5 V de l'USB) |

<img src="../img/common/s2mini_hole.png" width="760" alt="Coupe de la broche VBUS : fil du radar entré par la face nue, soudé côté composants">

Chaque fil entre **par la face nue** et se soude côté composants. Garde des soudures petites.

1. Pose la S2 face nue vers le haut.
2. Pose le radar debout sur sa grande tranche, à environ 2 cm de la rangée de broches, dos vers la S2, rangée de pastilles en haut.
3. Enfile les quatre fils : chacun fait un arc jusqu'à son trou.
4. Tiens la carte sur la tranche et soude-les dessous.
5. Coupe à ras de ce côté.

<img src="../img/bathroom/s2_soldered.png" width="760" alt="Radar debout à côté de la S2, quatre fils en arc jusqu'aux broches 18, 16, GND, VBUS">

<details>
<summary><b>Pourquoi ces broches et ce côté</b></summary>

Les quatre broches sont dans le même ordre que TX, RX, GND, VCC sur le radar : aucun fil n'en croise un autre, ni sur table ni dans le boîtier.

Dans le boîtier, la face nue de la S2 regarde la pièce (et les fils du radar), le côté composants regarde le mur. Les soudures restent petites parce que la carte est à 3,6 mm du couvercle mural.

</details>

Multimètre : pas de court-circuit entre 5V et GND, chaque fil de bout en bout.

### A7. Flasher et tester sur table

1. Passe la S2 en mode téléchargement pour ce premier flash : branche-la en USB, maintiens le bouton **0**, appuie sur **RST**, relâche 0.
2. Flashe [esphome/bathroom-s2.yaml](../../esphome/bathroom-s2.yaml). Le premier flash se fait en USB, les suivants par le Wi-Fi.
3. Bouge : le radar doit signaler une présence. Un radar muet, c'est presque toujours TX et RX inversés.
4. Débranche le câble USB : il revient à l'étape A9.

### A8. Radar dans son cadre

Images prises de derrière, par l'arrière ouvert : **gauche et droite sont inversées** par rapport à la vue de face.

<img src="../img/bathroom/s2_insert_ld.png" width="760" alt="Radar qui entre dans son cadre, S2 qui pend hors de l'arrière ouvert sur ses fils">

1. Laisse la S2 pendre juste hors de l'arrière ouvert, sur ses fils.
2. Présente le radar dans son cadre par l'intérieur : antennes contre le radôme, rangée de pastilles le long de la grande paroi du boîtier, fils partant vers le bout de la S2.
3. Glisse le bord côté câble sous les deux lèvres.
4. Appuie l'autre bout : les nervures le tiennent.

### A9. ESP et prise dans le boîtier

1. Branche le câble USB-C sur la S2.
2. Rabats la S2 dans l'arrière ouvert, côté composants vers toi, face nue vers le radar.
3. Passe le câble dans la fente de la paroi du bout (elle est ouverte vers le mur).

<img src="../img/bathroom/s2_insert_s2.png" width="760" alt="S2 et prise qui entrent par l'arrière ouvert">

Un **peigne** imprimé dans le boîtier guide les fils, une fente par fil. Pas besoin de les y pousser un par un : quand la S2 descend, chaque fil qui monte droit de son trou glisse dans sa fente. Si l'un rate, relève la carte, remets ce fil bien droit au-dessus de son trou et recommence.

<details>
<summary><b>Comment la carte et les fils se placent</b></summary>

La S2 occupe toute la largeur du boîtier : les parois la calent, trois plots venus de l'avant l'arrêtent. Le bouton 0, au bout USB côté VBUS, dépasse de la carte : il descend dans une rainure de cette paroi, il n'est donc pas appuyé en passant.

Les quatre fils quittent le radar le long de la grande paroi, tournent, puis montent sur la face nue de la S2 jusqu'à leurs broches. Le peigne, venu de la paroi avant, les garde écartés et alignés sur leurs trous. Chaque fente est ouverte vers la carte, avec une entrée chanfreinée.

</details>

<img src="../img/bathroom/s2_comb.png" width="760" alt="Gros plan à travers l'avant : les quatre fils dans les fentes du peigne, sous les broches VBUS, GND, 16, 18">

<img src="../img/bathroom/s2_routed.png" width="760" alt="Tout en place, boîtier transparent, vu de la pièce">

Rien ne recouvre l'antenne de la S2 (le bout opposé à l'USB) : ni fil, ni vis, ni prise.

### A10. Fermer et fixer au mur

Deux façons, avec les mêmes pièces.

**Avec de l'adhésif VHB** (sans percer) :

1. Emboîte le couvercle mural jusqu'au clic (nervures sur les deux grands côtés).
2. Colle l'adhésif sur la face mur du couvercle, en évitant les trous de vis.
3. Nettoie le mur à l'alcool isopropylique.
4. Presse 30 s.

<details>
<summary><b>Ce que fait le couvercle</b></summary>

Sa languette ferme la fente du câble et pince le câble. Deux doigts du couvercle tiennent le bout antenne de la S2.

</details>

<img src="../img/bathroom/s2_close.png" width="760" alt="Couvercle mural qui vient sur l'arrière ouvert">

<img src="../img/bathroom/s2_tape.png" width="760" alt="Adhésif VHB sur la face mur du boîtier fermé">

**Avec des vis** : d'abord le couvercle seul, puis le boîtier avec tout dedans.

<img src="../img/bathroom/s2_screws.png" width="760" alt="Couvercle mural vissé au mur">

1. Plaque le couvercle au mur, bout câble du côté où le câble doit partir.
2. Marque les deux trous (16 mm d'écart, sur l'axe), perce, cheville.
3. Visse avec des vis M3 à tête fraisée, têtes à ras.
4. Tiens la S2 contre ses plots, présente le boîtier devant le couvercle et pousse jusqu'au clic.

<img src="../img/bathroom/s2_closing.png" width="760" alt="Boîtier poussé sur le couvercle vissé">

### A11. ESPHome

Fichier prêt à flasher, premier flash, réglages exposés et calibration pas à pas : [firmware et calibration](esphome.md). Pour te faire aider par une IA : [ai-setup.md](ai-setup.md).

Exemple complet : [esphome/bathroom-s2.yaml](../../esphome/bathroom-s2.yaml).

<details>
<summary><b>Ce que règle l'exemple</b></summary>

- `board: lolin_s2_mini`, UART sur GPIO18 (RX) / GPIO16 (TX).
- 256000 bauds, le débit par défaut du LD2410C.

</details>

Calibre les portes du LD2410C pièce vide, puis coupe son Bluetooth. Un ventilateur dans le champ du radar peut passer pour du mouvement : baisse la sensibilité de sa porte plutôt que de déplacer le boîtier.

### A12. Démonter

Repère la fente du bord côté mur, entre le boîtier et le couvercle (sur un grand côté, au bout antenne de la S2). Glisses-y un petit tournevis plat et fais levier pour dégager le boîtier.

---

## B · XIAO ESP32-S3

1. [Pièces et outils](#b1-pièces-et-outils)
2. [Impression](#b2-impression)
3. [Préparer le LD2410C](#b3-préparer-le-ld2410c)
4. [Couper les fils](#b4-couper-les-fils)
5. [Souder les fils sur le radar](#b5-souder-les-fils-sur-le-radar)
6. [Souder sur l'ESP](#b6-souder-sur-lesp)
7. [Clipser l'antenne](#b7-clipser-lantenne)
8. [Flasher et tester sur table](#b8-flasher-et-tester-sur-table)
9. [Radar dans son cadre](#b9-radar-dans-son-cadre)
10. [Antenne dans sa poche](#b10-antenne-dans-sa-poche)
11. [ESP et prise dans le boîtier](#b11-esp-et-prise-dans-le-boîtier)
12. [Fermer et fixer au mur](#b12-fermer-et-fixer-au-mur)
13. [ESPHome](#b13-esphome)
14. [Démonter](#b14-démonter)

### B1. Pièces et outils

<img src="../img/bathroom/xiao_parts.png" width="760" alt="Boîtier, couvercle mural, LD2410C, XIAO, N2420, câble USB-C, quatre fils">

| Qté | Pièce | Remarques |
|---|---|---|
| 1 | Boîtier + couvercle mural | `stl/xiao/` |
| 1 | Seeed XIAO ESP32-S3 | le simple, pas le Sense |
| 1 | HLK-LD2410C | |
| 1 | Antenne Airgain N2420, U.FL | sur sa mousse adhésive de 1,6 mm |
| 1 | Câble USB-C, prise **droite** | partie rigide ≤ 25 mm depuis la face du connecteur, ≤ 12,4 × 6,6 mm, câble Ø 4,0 mm |
| ~4 cm | Câble UL2464 4 × 30 AWG | ses quatre fils servent pour le radar |
| | Adhésif double face VHB, ou 2 vis M3 à tête fraisée et chevilles | fixation murale |

Outils : fer à panne fine, étain, tresse à dessouder, pince coupante à ras, pince à dénuder qui descend au 30 AWG, cutter, réglet, brucelles, multimètre, petit tournevis plat ; perceuse (vis).

Mesure ta prise USB-C avant d'imprimer : seule la partie rigide compte. Jusqu'à ~27,7 mm, elle rentre telle quelle, voir [Modifier le modèle](#modifier-le-modèle).

Couleurs : rouge VCC / 5V, noir GND, jaune TX, blanc RX.

### B2. Impression

- **Boîtier** : déjà orienté, radôme à plat sur le plateau : il fait les premières couches, bien lisses. Pas de supports.
- **Couvercle mural** : face mur sur le plateau.
- PETG dans une salle de bain (humide, chaude) ; PLA seulement bien loin de la douche. Ni silk, ni métallisé, ni chargé carbone.
- Couches de 0,2 mm, 3 périmètres. Le radôme de 0,8 mm et la peau de 1,0 mm devant l'antenne doivent sortir pleins.

<img src="../img/bathroom/xiao_print.png" width="760" alt="Boîtier radôme en bas, couvercle face mur en bas">

### B3. Préparer le LD2410C

Retire la barrette 5 broches et dégage les trous.

<img src="../img/common/ld2410c_desolder.png" width="760" alt="Barrette retirée de la carte">

<img src="../img/common/ld2410c_pads.png" width="760" alt="Dos du LD2410C : TX, RX, OUT, GND, VCC">

Dos de la carte vers le haut, rangée de pastilles vers toi : **TX** (pastille carrée), **RX**, **OUT**, **GND**, **VCC**. OUT ne sert pas : ESPHome lit tout par TX / RX.

### B4. Couper les fils

Quatre fils pris dans le câble UL2464 (fends la gaine, sors les fils).

<img src="../img/bathroom/xiao_wires.png" width="760" alt="Quatre fils de 20 à 31 mm, 2,5 mm dénudés d'un côté, 2 mm de l'autre">

| Fil | Longueur | Bout radar | Bout XIAO |
|---|---|---|---|
| rouge VCC | 31 mm | 2,5 mm dénudés | 2 mm dénudés |
| noir GND | 26 mm | 2,5 mm dénudés | 2 mm dénudés |
| jaune TX | 24 mm | 2,5 mm dénudés | 2 mm dénudés |
| blanc RX | 20 mm | 2,5 mm dénudés | 2 mm dénudés |

<details>
<summary><b>Pourquoi ces longueurs</b></summary>

La longueur, c'est le chemin entre les deux pastilles (10 à 21 mm, mesuré sur le modèle), plus 6 mm de mou (de quoi souder sur table et écarter le XIAO pendant que le radar entre), plus les bouts dénudés.

</details>

### B5. Souder les fils sur le radar

<img src="../img/common/ld2410c_through_hole.png" width="760" alt="Fil passé par le dos, soudé côté antennes">

1. Passe chaque fil dans son trou par le dos (côté composants) : jaune dans TX, blanc dans RX, noir dans GND, rouge dans VCC. OUT reste vide.
2. Soude côté antennes.
3. Coupe à ras : pas plus de 1 mm ne doit dépasser.

<details>
<summary><b>Pourquoi couper à ras</b></summary>

Le radôme a un creux de 1,1 mm à cet endroit.

</details>

### B6. Souder sur l'ESP

Chaque broche du XIAO offre deux endroits où souder : un trou rond, à 1,27 mm du bord, et un demi-trou taillé dans la tranche. Les fils du radar vont **dans les trous ronds** de la colonne de droite (USB en haut).

<img src="../img/common/xiao_hole.png" width="760" alt="Coupe de la broche 5V : fil du radar dans le trou rond côté composants, soudé dessus, coupé à ras dessous">

| LD2410C | XIAO |
|---|---|
| VCC | 5V |
| GND | GND |
| TX | D9 (GPIO8) |
| RX | D10 (GPIO9) |

1. Pose le radar debout sur sa grande tranche à côté du XIAO, à environ 6 mm, dos vers lui et rangée de pastilles en haut.
2. Enfile chaque fil dans son trou rond par le côté composants (le côté du blindage). Chaque fil fait un arc, aucun n'en croise un autre.
3. Soude de ce côté.
4. Coupe à ras dessous.

<img src="../img/bathroom/xiao_soldered.png" width="760" alt="Radar debout à côté du XIAO, quatre fils en arc jusqu'à 5V, GND, D10, D9">

<details>
<summary><b>Pourquoi l'étain peut traverser</b></summary>

Le couvercle mural a un creux de 0,8 mm derrière cette colonne : l'étain qui traverse ne soulève jamais la carte.

</details>

Multimètre : pas de court-circuit entre 5V et GND, chaque fil de bout en bout.

### B7. Clipser l'antenne

Fais-le avant que quoi que ce soit n'entre dans le boîtier : une fois le XIAO en place, son U.FL est inaccessible.

1. Laisse l'antenne sur son film protecteur (rouge) pour l'instant.
2. Appuie bien droit la prise du câble de la N2420 sur l'U.FL (en bas à gauche du XIAO, vu de face) jusqu'au clic. Le connecteur est fragile.

<img src="../img/bathroom/xiao_ufl.png" width="760" alt="Antenne clipsée sur le XIAO">

### B8. Flasher et tester sur table

1. Branche le XIAO en USB.
2. Flashe [esphome/bathroom-xiao.yaml](../../esphome/bathroom-xiao.yaml). Le premier flash se fait en USB, les suivants par le Wi-Fi.
3. Bouge : le radar doit signaler une présence. Un radar muet, c'est presque toujours TX et RX inversés.
4. Débranche le câble USB : il revient à l'étape B11.

### B9. Radar dans son cadre

Images prises de derrière, par l'arrière ouvert : **gauche et droite sont inversées** par rapport à la vue de face.

<img src="../img/bathroom/xiao_insert_ld.png" width="760" alt="Radar qui entre dans son cadre, XIAO ouvert hors de l'arrière, antenne qui pend">

1. Ouvre le XIAO hors de l'arrière comme une porte, charnière sur sa colonne de broches. Les fils courts ne bougent pas et le cadre reste visible.
2. Présente le radar dans son cadre par l'intérieur : antennes contre le radôme, colonne de pastilles contre la paroi latérale, loin de la poche de l'antenne.
3. Glisse le bord du bas sous les deux lèvres.
4. Appuie le haut : les nervures le tiennent.

### B10. Antenne dans sa poche

Le XIAO reste ouvert.

1. Retire le film de l'antenne.
2. Colle-la au fond de la poche de la paroi du bout, adhésif contre le plastique, câble **en haut**.

Elle est à l'avant de cette paroi exprès : garde-la dans la poche, à plus de 5 mm des cartes.

<img src="../img/bathroom/xiao_antenna.png" width="760" alt="Antenne qui entre dans sa poche dans la paroi du bout">

### B11. ESP et prise dans le boîtier

1. Branche le câble USB-C sur le XIAO.
2. Ramène la carte par l'arrière ouvert : à plat, côté composants vers le radar, colonne de broches contre la paroi latérale.
3. Passe le câble dans la fente du dessus (elle est ouverte vers le mur).
4. Range le surplus de câble d'antenne en une boucle lâche : il monte depuis l'antenne, passe sous le dessus devant le câble USB, redescend devant la prise jusqu'à l'U.FL. Rayon de 5 mm au moins ; ne l'enroule jamais autour de l'antenne.

<img src="../img/bathroom/xiao_insert_xiao.png" width="760" alt="XIAO et prise qui entrent contre les plots">

<img src="../img/bathroom/xiao_routed.png" width="760" alt="Tout en place, boîtier transparent, vu de la pièce">

<details>
<summary><b>Comment la carte et les fils se placent</b></summary>

Quatre plots venus de l'avant se posent sur les bords du XIAO, sur des broches sans fil.

Les fils du radar passent dans l'espace entre le dos du radar et le XIAO, à côté de son blindage. La colonne de pastilles du radar et la colonne de broches du XIAO vont dans des ordres opposés : les fils se croisent donc à cet endroit, chacun dans son couloir.

</details>

### B12. Fermer et fixer au mur

Deux façons, avec les mêmes pièces.

**Avec de l'adhésif VHB** (sans percer) :

1. Emboîte le couvercle mural jusqu'au clic (nervures sur les deux grands côtés).
2. Colle l'adhésif sur la face mur du couvercle, en évitant les trous de vis.
3. Nettoie le mur à l'alcool isopropylique.
4. Presse 30 s.

<details>
<summary><b>Ce que fait le couvercle</b></summary>

Sa languette ferme la fente du câble et pince le câble. Le XIAO repose sur les deux taquets du couvercle, son bord côté antenne contre le rebord.

</details>

<img src="../img/bathroom/xiao_close.png" width="760" alt="Couvercle mural qui vient sur l'arrière ouvert">

<img src="../img/bathroom/xiao_tape.png" width="760" alt="Adhésif VHB sur la face mur du boîtier fermé">

**Avec des vis** : d'abord le couvercle seul, puis le boîtier avec tout dedans.

<img src="../img/bathroom/xiao_screws.png" width="760" alt="Couvercle mural vissé au mur">

1. Plaque le couvercle au mur.
2. Marque les deux trous (34,3 mm d'écart, l'un au-dessus de l'autre), perce, cheville.
3. Visse avec des vis M3 à tête fraisée, têtes à ras.
4. Tiens le XIAO contre les plots, présente le boîtier devant le couvercle et pousse jusqu'au clic. La carte se pose sur les taquets du couvercle.

<img src="../img/bathroom/xiao_closing.png" width="760" alt="Boîtier poussé sur le couvercle vissé">

### B13. ESPHome

Fichier prêt à flasher, premier flash, réglages exposés et calibration pas à pas : [firmware et calibration](esphome.md). Pour te faire aider par une IA : [ai-setup.md](ai-setup.md).

Exemple complet : [esphome/bathroom-xiao.yaml](../../esphome/bathroom-xiao.yaml).

<details>
<summary><b>Ce que règle l'exemple</b></summary>

- `board: seeed_xiao_esp32s3`, UART sur GPIO8 (D9, RX) / GPIO9 (D10, TX).
- 256000 bauds, le débit par défaut du LD2410C.

</details>

Calibre les portes du LD2410C pièce vide, puis coupe son Bluetooth. Un ventilateur dans le champ du radar peut passer pour du mouvement : baisse la sensibilité de sa porte plutôt que de déplacer le boîtier.

### B14. Démonter

Repère la fente du bord côté mur, entre le boîtier et le couvercle (en bas, côté antenne). Glisses-y un petit tournevis plat et fais levier pour dégager le boîtier.

---

## Modifier le modèle

Sources dans [`enclosures/bathroom/src`](../../enclosures/bathroom/src) (CadQuery 2.x), paramètres en tête de `gen_s2.py` (A) et `gen_xiao.py` (B) :

<details>
<summary><b>Les paramètres</b></summary>

| Paramètre | Défaut | Rôle |
|---|---|---|
| `plug_l` | 25.0 | partie rigide de la prise USB-C (A : le boîtier s'allonge avec ; B : jusqu'à ~27,7 sans agrandir le boîtier) |
| `plug_w` / `plug_t` | 12.4 / 6.6 | largeur et épaisseur de la prise |
| `usb_cable_d` | 4.0 | diamètre du câble USB |
| `open_window` | False | radar à nu au lieu d'être derrière le radôme de 0,8 mm |
| `guides` | True | A : peigne des quatre fils du radar (False : sans) |
| `comb_slot` / `comb_gap` | 1.0 / 0.45 | A : largeur des fentes du peigne, jeu entre le peigne et la S2 |
| `wire_y` | 0.85 | A : hauteur des fils au-dessus de la face nue de la S2 |
| `screw_dx` | (13.0, 29.0) | A : vis du couvercle, depuis le bout antenne de la S2 |
| `pad_relief` | 0.8 | B : creux du couvercle derrière la colonne de broches du XIAO |
| `keepout` | 5.0 | B : distance antenne / XIAO (minimum Airgain) |
| `snap_gap` / `snap_h` | 0.10 / 0.36 | jeu entre le bord du couvercle et les parois, hauteur de ses bourrelets dans les rainures de 0,4 mm |
| `rim_t` / `rim_w` / `rim_gap` | 0.4 / 0.5 / 0.10 | rebord du couvercle : épaisseur, recouvrement sur le bord du boîtier, jeu dans sa feuillure (le couvercle ne peut pas s'enfoncer) |
| `btn_groove` / `btn_x` / `btn_depth` | True / (-7.8, 0.2) / 1.0 | A : rainure dans la grande paroi côté VBUS pour le bouton 0, qui dépasse de la carte : oui/non, étendue depuis le bout USB de la carte, profondeur |

</details>

<details>
<summary><b>Commandes et contrôles passés</b></summary>

```
python export.py <dossier de sortie>                          # STL (2 versions) + STEP
python check.py <HLK-LD2410C.step> <dossier temporaire>       # contrôles d'ajustement (modèle 3D du radar non fourni)
python ../../../tools/guide/build_bathroom.py <dossier scènes> # scènes du guide + longueurs de fils (wires.json)
```

Contrôles passés sur les deux versions, avec radôme et fenêtre ouverte, radar modélisé sans sa barrette :

- aucune interférence entre boîtier, couvercle, radar, ESP, prise et câble ;
- le rebord du couvercle porte sur le bord du boîtier (enfoncé de 0,05 mm de plus, il le touche déjà), et en le retirant, seuls ses bourrelets frottent (0,26 mm d'interférence avec les parois) ;
- la languette du couvercle pince le câble ;
- l'ESP, sa prise et le câble sortent par l'arrière ouvert ;
- maillages fermés, une seule pièce chacun ;
- aucun surplomb au-delà de 45° sauf des ponts de 1 mm au plus (rainures de clipsage, lèvres du radar, et en B le plafond de la poche d'antenne), et rien qui démarre dans le vide à l'impression ;
- chaque image est vérifiée : aucun objet dessiné dans un autre.

Version A :

- radar à 0,8 mm de la prise ;
- rien de métallique près de l'antenne de la S2 (radar 29,2 mm, prise 21,1 mm, fils 16,2 mm, vis 4,7 mm) ;
- les quatre fils à 1,9 mm l'un de l'autre, 0,18 mm de jeu de chaque côté dans le peigne ;
- le peigne à 0,45 mm de la S2, 2,2 mm de la prise, 5,8 mm du radar et 15,0 mm de l'antenne de la S2 ;
- la S2, la prise, les fils et le bouton qui dépasse de la carte passent le peigne et les parois sans les toucher (rainure du bouton de 1,0 mm, 0,6 mm de paroi derrière) ;
- le peigne n'ajoute ni surplomb ni rien qui démarre dans le vide.

Version B :

- XIAO à 3,9 mm du radar ;
- antenne à 5,05 mm du XIAO (minimum Airgain : 5 mm), 6,4 mm du radar, 7,7 mm de la prise, 19 mm des fils du radar ;
- le rebord du couvercle arrête le XIAO côté antenne.

</details>
