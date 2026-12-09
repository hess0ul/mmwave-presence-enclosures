# Boîtier WC (XIAO ESP32-S3 + HLK-LD2410C + Airgain N2420)

[English](../en/wc.md) · [Retour à l'accueil](../../README.fr.md)

Un seul boîtier pour tout : le radar, l'ESP, son antenne Wi-Fi externe et la prise USB-C, qui reste à l'intérieur. Il se pose sur le mur latéral du WC, à côté de l'encadrement de porte, à environ 1 m du sol.

<img src="../img/wc/installed_plain.png" width="760" alt="Boîtier WC au mur">

| Le long du mur | Hauteur | Saillie |
|---|---|---|
| 37,1 mm | 56,6 mm | 18,2 mm |

<details>
<summary><b>Pourquoi cette forme</b></summary>

Vu de dessus, c'est un trapèze. Une facette à 45° porte le radar et regarde vers les toilettes (à ~25° de l'axe du radar). La porte ouverte reste hors du cône de ±60°.

</details>

## En bref

| Niveau | Montage | Budget indicatif | Savoir-faire |
|---|---|---|---|
| avancé | ~2 h (A) à 2 h 30 (B), hors impression | 17 à 20 €, plus un câble USB-C et un chargeur 5 V | retirer une barrette, souder sur deux cartes (trous ronds du XIAO), clipser une antenne U.FL ; B : passer et coller le câble du satellite |

Jamais soudé ? [Bien débuter](basics.md) · Imprimer : [guide d'impression](printing.md) · Flasher et calibrer : [firmware et calibration](esphome.md)

## Choisis ta version maintenant

**Ajout : satellite du couloir.** Le XIAO peut aussi lire un HLK-LD2450 dans le couloir ([satellite du couloir](hallway-satellite.md), câble 4 fils). Rien ne dépasse du boîtier.

<details>
<summary><b>Ce que cette version ajoute au boîtier</b></summary>

Le XIAO a des UART en réserve. Cette version ajoute un presse-câble à l'intérieur du coin du dessus, côté porte : un trou dans le dessus plat, puis un court alésage sous le dessus qui se termine sur une butée. Le câble s'y enfonce par l'extérieur jusqu'à la butée, qui ne laisse passer que les fils.

</details>

| A · WC seul | B · avec le satellite du couloir |
|---|---|
| <img src="../img/wc/installed_plain.png" width="360"> | <img src="../img/wc/installed_satellite.png" width="360"> |
| `stl/radar-right/` | `stl/radar-right_satellite/` |

Chaque version est un guide complet, de la liste des pièces jusqu'au mur. Va à la tienne et suis-la jusqu'au bout.

- [A · WC seul](#a--wc-seul)
- [B · avec le satellite du couloir](#b--avec-le-satellite-du-couloir)
- [Modifier le modèle](#modifier-le-modèle) (les deux)

**Côté.** Le boîtier existe dans un seul sens : radar à droite vu de face (toilettes à droite du boîtier).

## L'ordre, et pourquoi

1. Soude tout sur la table. Une fois dans le boîtier, on ne peut plus rien souder.
2. Rentre ensuite les pièces une par une. Elles restent reliées, donc un seul ordre est possible : le radar (son cadre est derrière le XIAO), puis l'antenne, puis le XIAO avec sa prise.

Chaque image montre le montage tel qu'il est à cette étape.

---

## A · WC seul

1. [Pièces et outils](#a1-pièces-et-outils)
2. [Impression](#a2-impression)
3. [Préparer le LD2410C](#a3-préparer-le-ld2410c)
4. [Couper les fils](#a4-couper-les-fils)
5. [Souder les fils sur le radar](#a5-souder-les-fils-sur-le-radar)
6. [Souder sur le XIAO](#a6-souder-sur-le-xiao)
7. [Clipser l'antenne](#a7-clipser-lantenne)
8. [Flasher et tester sur table](#a8-flasher-et-tester-sur-table)
9. [Radar dans son cadre](#a9-radar-dans-son-cadre)
10. [Antenne dans sa poche](#a10-antenne-dans-sa-poche)
11. [XIAO et prise dans le boîtier](#a11-xiao-et-prise-dans-le-boîtier)
12. [Fermer et fixer au mur](#a12-fermer-et-fixer-au-mur)
13. [ESPHome](#a13-esphome)
14. [Démonter](#a14-démonter)

### A1. Pièces et outils

<img src="../img/wc/parts.png" width="760" alt="Boîtier, couvercle mural, LD2410C, XIAO, N2420, câble USB-C, câble 4 fils">

| Qté | Pièce | Remarques |
|---|---|---|
| 1 | Boîtier + couvercle mural | `stl/radar-right/` |
| 1 | Seeed XIAO ESP32-S3 | le simple, pas le Sense |
| 1 | HLK-LD2410C | |
| 1 | Antenne Airgain N2420, U.FL | sur sa mousse adhésive de 1,6 mm (la N2420-T10 de 1,0 mm rentre aussi) |
| 1 | Câble USB-C, prise **droite** | partie rigide ≤ 25 mm depuis la face du connecteur, ≤ 12,4 × 6,6 mm, câble Ø 4,0 mm |
| ~3 cm | Câble UL2464 4 × 30 AWG | ses quatre fils servent pour le radar |
| | Adhésif double face VHB, ou 2 vis M3 à tête fraisée et chevilles | fixation murale |

Outils : fer à panne fine, étain, tresse à dessouder, pince coupante à ras, pince à dénuder qui descend au 30 AWG, cutter, réglet, brucelles, multimètre, petit tournevis plat ; perceuse (vis).

Mesure ta prise USB-C avant d'imprimer : seule la partie rigide compte. Jusqu'à ~27,7 mm, elle rentre sans agrandir le boîtier, voir [Modifier le modèle](#modifier-le-modèle).

Couleurs : rouge VCC / 5V, noir GND, jaune TX, blanc RX.

### A2. Impression

<img src="../img/wc/print.png" width="760" alt="Boîtier facette radar en bas, couvercle face mur en bas">

- **Boîtier** : déjà orienté, facette radar à plat sur le plateau. Pas de supports.
- **Couvercle mural** : face mur sur le plateau.
- PLA dans un WC, PETG si la pièce est humide. Ni silk, ni métallisé, ni chargé carbone.
- Couches de 0,2 mm, 3 périmètres. Le radôme de 0,8 mm et la peau de 1,0 mm devant l'antenne doivent sortir pleins.

<details>
<summary><b>Pourquoi cette orientation</b></summary>

Le radôme fait les premières couches, bien lisses. Le pire surplomb est la face avant à 45°.

</details>

### A3. Préparer le LD2410C

Retire la barrette 5 broches et dégage les trous.

<img src="../img/common/ld2410c_desolder.png" width="760" alt="Barrette retirée de la carte">

<img src="../img/common/ld2410c_pads.png" width="760" alt="Dos du LD2410C : TX, RX, OUT, GND, VCC">

Dos de la carte vers le haut, rangée de pastilles vers toi : **TX** (pastille carrée), **RX**, **OUT**, **GND**, **VCC**. OUT ne sert pas.

<details>
<summary><b>Pourquoi OUT ne sert pas</b></summary>

ESPHome lit tout par TX / RX.

</details>

### A4. Couper les fils

Fends la gaine de 3 cm d'UL2464 et sors les fils. Coupe quatre fils de même longueur.

<img src="../img/wc/wires.png" width="760" alt="Quatre fils de 25 mm, 2,5 mm dénudés d'un côté, 2 mm de l'autre">

| Fil | Longueur | Bout radar | Bout XIAO |
|---|---|---|---|
| rouge, noir, jaune, blanc | 25 mm chacun | 2,5 mm dénudés | 2 mm dénudés |

<details>
<summary><b>Pourquoi cette longueur</b></summary>

La longueur, c'est le chemin entre les deux pastilles (15,0 mm, mesuré sur le modèle), plus 6 mm de mou (de quoi souder sur table, écarter le XIAO et poser le radar), plus les bouts dénudés.

</details>

### A5. Souder les fils sur le radar

<img src="../img/common/ld2410c_through_hole.png" width="760" alt="Fil passé par le dos, soudé côté antennes">

1. Passe chaque fil dans son trou par le dos (côté composants).
2. Soude côté antennes.
3. Coupe à ras : pas plus de 1 mm ne doit dépasser.

Jaune dans TX, blanc dans RX, noir dans GND, rouge dans VCC, OUT vide.

<details>
<summary><b>Pourquoi couper à ras</b></summary>

Le radôme a un creux de 1,1 mm à cet endroit.

</details>

<img src="../img/wc/ld_wired.png" width="760" alt="Radar avec ses quatre fils soudés">

### A6. Souder sur le XIAO

Chaque broche du XIAO offre deux endroits où souder : un trou rond, à 1,27 mm du bord, et un demi-trou taillé dans la tranche. Les fils du radar vont **dans les trous ronds** de la colonne de droite (USB en haut).

1. Entre le fil côté composants (le côté du blindage).
2. Soude de ce côté.
3. Coupe à ras dessous.

Garde des soudures petites et coupe chaque bout de fil à ras : le radar est juste à côté de la carte.

<img src="../img/wc/xiao_pins.png" width="760" alt="Broches du XIAO utilisées">

<img src="../img/common/xiao_hole.png" width="760" alt="Coupe de la broche 5V : fil du radar dans le trou rond côté composants, soudé dessus, coupé à ras dessous">

| LD2410C | XIAO |
|---|---|
| VCC | 5V |
| GND | GND |
| TX | D9 (GPIO8) |
| RX | D10 (GPIO9) |

Pose le radar debout sur sa grande tranche à côté du XIAO, à environ 6 mm, dos vers lui et rangée de pastilles en haut. Chaque fil fait un arc droit jusqu'à son trou, aucun n'en croise un autre.

<details>
<summary><b>Pourquoi ça tombe juste</b></summary>

Les pastilles TX, RX, OUT, GND, VCC du radar tombent en face de D9, D10, 3V3, GND, 5V, au même pas.

Le couvercle mural a un creux de 0,8 mm derrière cette colonne : l'étain qui traverse ne soulève jamais la carte.

</details>

<img src="../img/wc/soldered_plain.png" width="760" alt="Radar debout à côté du XIAO, quatre fils en arc jusqu'aux trous ronds">

Multimètre : pas de court-circuit entre 5V et GND, chaque fil de bout en bout.

### A7. Clipser l'antenne

Fais-le avant de remplir le boîtier : une fois le XIAO en place, son U.FL est inaccessible.

1. Laisse l'antenne sur son film protecteur (rouge) pour l'instant.
2. Appuie bien droit la prise du câble de la N2420 sur l'U.FL (en bas à gauche du XIAO, vu de face) jusqu'au clic. Le connecteur est fragile.

<img src="../img/wc/ufl_plain.png" width="760" alt="Antenne clipsée sur le XIAO">

### A8. Flasher et tester sur table

1. Branche le XIAO en USB.
2. Flashe [esphome/wc.yaml](../../esphome/wc.yaml) (premier flash en USB, ensuite par le Wi-Fi).
3. Vérifie que le radar signale une présence quand tu bouges. Un radar muet, c'est presque toujours TX et RX inversés.
4. Débranche le câble USB : il revient à l'étape A11.

### A9. Radar dans son cadre

Images prises de derrière, par l'arrière ouvert : **gauche et droite sont inversées** par rapport à la vue de face.

1. Tiens le XIAO juste hors de l'arrière ouvert, côté porte, sur ses quatre fils courts : le cadre reste visible.
2. Rentre le radar dans son cadre par l'intérieur : antennes contre le radôme, rangée de pastilles du côté opposé au mur.
3. Glisse le bord du bas sous les deux lèvres.
4. Appuie le haut : les nervures le tiennent.

<img src="../img/wc/insert_ld_plain.png" width="760" alt="Radar qui entre dans son cadre, XIAO écarté, antenne qui pend">

### A10. Antenne dans sa poche

1. Écarte le XIAO côté radar (les fils le permettent) pour libérer la poche.
2. Colle l'antenne au fond de la poche de la paroi côté porte, adhésif contre le plastique, câble **en haut**.

Elle est à l'avant de cette paroi exprès : garde-la dans la poche.

<img src="../img/wc/antenna_plain.png" width="760" alt="Antenne qui entre dans sa poche">

### A11. XIAO et prise dans le boîtier

1. Branche le câble USB-C sur le XIAO.
2. Ramène la carte par l'arrière ouvert : à plat, côté composants contre les deux doigts du boîtier, câble dans la fente du dessus (elle est ouverte vers le mur).
3. Range le surplus de câble d'antenne en une boucle lâche devant la prise, côté pièce. Rayon de 5 mm au moins ; ne l'enroule jamais autour de l'antenne.

<img src="../img/wc/insert_xiao_plain.png" width="760" alt="XIAO et prise qui entrent contre les doigts">

<img src="../img/wc/ld_wires_routed.png" width="760" alt="Fils du radar entre le dos du radar et le XIAO">

Les fils du radar passent dans l'espace entre le dos du radar et le XIAO, à côté de son blindage.

<img src="../img/wc/routed_plain.png" width="760" alt="Tout en place, boîtier transparent">

### A12. Fermer et fixer au mur

Deux façons, avec les mêmes pièces.

**Avec de l'adhésif VHB** (sans percer) :

1. Emboîte le couvercle mural jusqu'au clic (nervures en haut et en bas).
2. Colle l'adhésif sur la face mur du couvercle, en évitant les trous de vis.
3. Nettoie le mur à l'alcool isopropylique.
4. Presse 30 s.

<img src="../img/wc/close_plain.png" width="760" alt="Couvercle mural clipsé sur le boîtier">

<img src="../img/wc/mount_tape_plain.png" width="760" alt="Adhésif VHB sur la face mur du boîtier fermé">

**Avec des vis** : d'abord le couvercle seul, puis le boîtier avec tout dedans.

<img src="../img/wc/mount_screws.png" width="760" alt="Couvercle mural vissé au mur">

1. Plaque le couvercle au mur et marque les deux trous : 34,3 mm d'écart en vertical, 10,9 mm en horizontal. Celui du haut est côté toilettes.
2. Perce, cheville, visse avec des vis M3 à tête fraisée, têtes à ras.
3. Tiens le XIAO contre les doigts, présente le boîtier devant le couvercle et pousse jusqu'au clic.

<img src="../img/wc/closing_plain.png" width="760" alt="Boîtier poussé sur le couvercle vissé">

<details>
<summary><b>Comment la carte est tenue</b></summary>

Le XIAO repose sur les deux taquets du couvercle, son bord côté antenne contre le rebord. Avec des vis, la carte se pose sur les taquets du couvercle quand tu pousses le boîtier.

</details>

### A13. ESPHome

Fichier prêt à flasher, premier flash, réglages exposés et calibration pas à pas : [firmware et calibration](esphome.md). Pour te faire aider par une IA : [ai-setup.md](ai-setup.md).

Exemple complet : [esphome/wc.yaml](../../esphome/wc.yaml) : laisse de côté les lignes marquées `satellite version only`.

Calibre les portes du LD2410C pièce vide, puis coupe son Bluetooth.

<details>
<summary><b>Ce que règle le fichier</b></summary>

- `board: seeed_xiao_esp32s3`. Logger sur l'USB (`hardware_uart: USB_SERIAL_JTAG`).
- 256000 bauds, le débit par défaut du LD2410C.

</details>

### A14. Démonter

Glisse un petit tournevis plat dans la fente en bas du côté mur, entre le boîtier et le couvercle. Fais levier pour dégager le boîtier.

---

## B · avec le satellite du couloir

1. [Pièces et outils](#b1-pièces-et-outils)
2. [Impression](#b2-impression)
3. [Préparer le LD2410C](#b3-préparer-le-ld2410c)
4. [Couper les fils](#b4-couper-les-fils)
5. [Souder les fils sur le radar](#b5-souder-les-fils-sur-le-radar)
6. [Enfiler le câble du couloir](#b6-enfiler-le-câble-du-couloir)
7. [Souder sur le XIAO](#b7-souder-sur-le-xiao)
8. [Clipser l'antenne](#b8-clipser-lantenne)
9. [Flasher et tester sur table](#b9-flasher-et-tester-sur-table)
10. [Radar dans son cadre](#b10-radar-dans-son-cadre)
11. [Antenne dans sa poche](#b11-antenne-dans-sa-poche)
12. [XIAO et prise dans le boîtier](#b12-xiao-et-prise-dans-le-boîtier)
13. [Bloquer le câble du couloir](#b13-bloquer-le-câble-du-couloir)
14. [Fermer et fixer au mur](#b14-fermer-et-fixer-au-mur)
15. [ESPHome](#b15-esphome)
16. [Démonter](#b16-démonter)

### B1. Pièces et outils

<img src="../img/wc/parts.png" width="760" alt="Boîtier, couvercle mural, LD2410C, XIAO, N2420, câble USB-C, câble 4 fils">

| Qté | Pièce | Remarques |
|---|---|---|
| 1 | Boîtier + couvercle mural | `stl/radar-right_satellite/` |
| 1 | Seeed XIAO ESP32-S3 | le simple, pas le Sense |
| 1 | HLK-LD2410C | |
| 1 | Antenne Airgain N2420, U.FL | sur sa mousse adhésive de 1,6 mm (la N2420-T10 de 1,0 mm rentre aussi) |
| 1 | Câble USB-C, prise **droite** | partie rigide ≤ 25 mm depuis la face du connecteur, ≤ 12,4 × 6,6 mm, câble Ø 4,0 mm |
| ~3 cm | Câble UL2464 4 × 30 AWG | ses quatre fils servent pour le radar |
| 1 | Câble UL2464 4 × 30 AWG, Ø 2,5 mm | jusqu'au LD2450 du couloir, longueur selon ton trajet |
| | Colle chaude | un point sous la butée du presse-câble |
| | Adhésif double face VHB, ou 2 vis M3 à tête fraisée et chevilles | fixation murale |

Outils : fer à panne fine, étain, tresse à dessouder, pince coupante à ras, pince à dénuder qui descend au 30 AWG, cutter, réglet, brucelles, multimètre, petit tournevis plat ; pistolet à colle chaude ; perceuse (vis).

Mesure ta prise USB-C avant d'imprimer : seule la partie rigide compte. Jusqu'à ~27,7 mm, elle rentre sans agrandir le boîtier, voir [Modifier le modèle](#modifier-le-modèle).

Couleurs : rouge VCC / 5V, noir GND, jaune TX, blanc RX.

### B2. Impression

<img src="../img/wc/print.png" width="760" alt="Boîtier facette radar en bas, couvercle face mur en bas">

- **Boîtier** : déjà orienté, facette radar à plat sur le plateau. Pas de supports.
- **Couvercle mural** : face mur sur le plateau.
- PLA dans un WC, PETG si la pièce est humide. Ni silk, ni métallisé, ni chargé carbone.
- Couches de 0,2 mm, 3 périmètres. Le radôme de 0,8 mm et la peau de 1,0 mm devant l'antenne doivent sortir pleins.

<details>
<summary><b>Pourquoi cette orientation</b></summary>

Le radôme fait les premières couches, bien lisses. Le pire surplomb est la face avant à 45°.

Le presse-câble est à l'intérieur du coin ; son alésage de 2,6 mm s'imprime couché, sans support.

</details>

### B3. Préparer le LD2410C

Retire la barrette 5 broches et dégage les trous.

<img src="../img/common/ld2410c_desolder.png" width="760" alt="Barrette retirée de la carte">

<img src="../img/common/ld2410c_pads.png" width="760" alt="Dos du LD2410C : TX, RX, OUT, GND, VCC">

Dos de la carte vers le haut, rangée de pastilles vers toi : **TX** (pastille carrée), **RX**, **OUT**, **GND**, **VCC**. OUT ne sert pas.

<details>
<summary><b>Pourquoi OUT ne sert pas</b></summary>

ESPHome lit tout par TX / RX.

</details>

### B4. Couper les fils

**Fils du radar** : fends la gaine de 3 cm d'UL2464 et sors les fils. Coupe quatre fils de même longueur.

<img src="../img/wc/wires.png" width="760" alt="Quatre fils de 25 mm, 2,5 mm dénudés d'un côté, 2 mm de l'autre">

| Fil | Longueur | Bout radar | Bout XIAO |
|---|---|---|---|
| rouge, noir, jaune, blanc | 25 mm chacun | 2,5 mm dénudés | 2 mm dénudés |

<details>
<summary><b>Pourquoi cette longueur</b></summary>

La longueur, c'est le chemin entre les deux pastilles (15,0 mm, mesuré sur le modèle), plus 6 mm de mou (de quoi souder sur table, écarter le XIAO et poser le radar), plus les bouts dénudés.

</details>

**Câble du couloir** : prépare le bout du câble 4 fils qui va au LD2450 du couloir.

<img src="../img/wc/sat_cable.png" width="760" alt="Bout du câble du couloir : gaine 82 mm, fils de 65 à 82 mm">

| Gaine à retirer | 5V (rouge) | GND (noir) | RX (blanc) | TX (jaune) |
|---|---|---|---|---|
| 82 mm | 65 mm | 68 mm | 79 mm | 82 mm |

Mesuré depuis le bout de la gaine, 2 mm dénudés au bout de chaque fil.

<details>
<summary><b>Pourquoi ces longueurs</b></summary>

La gaine s'arrête sur la butée du presse-câble, sous le dessus. Les fils sortent sous la butée, longent le couvercle mural et descendent le long du bord du XIAO (5 mm de mou compris).

</details>

### B5. Souder les fils sur le radar

<img src="../img/common/ld2410c_through_hole.png" width="760" alt="Fil passé par le dos, soudé côté antennes">

1. Passe chaque fil dans son trou par le dos (côté composants).
2. Soude côté antennes.
3. Coupe à ras : pas plus de 1 mm ne doit dépasser.

Jaune dans TX, blanc dans RX, noir dans GND, rouge dans VCC, OUT vide.

<details>
<summary><b>Pourquoi couper à ras</b></summary>

Le radôme a un creux de 1,1 mm à cet endroit.

</details>

<img src="../img/wc/ld_wired.png" width="760" alt="Radar avec ses quatre fils soudés">

### B6. Enfiler le câble du couloir

Fais-le **maintenant** : une fois les fils soudés au XIAO, le câble ne peut plus passer dans le presse-câble.

<img src="../img/wc/sat_thread.png" width="760" alt="Coupe du coin du dessus : gaine dans son alésage jusqu'à la butée, fils à travers la butée">

Image : le coin du dessus coupé en deux, vu par l'arrière ouvert.

1. Enfonce les fils dans le trou du dessus du boîtier (coin côté porte), par l'extérieur.
2. Enfonce ensuite la gaine, jusqu'à ce qu'elle bute.
3. Les fils sortent par l'arrière ouvert. Le boîtier pend maintenant au câble pendant que tu soudes.

<details>
<summary><b>Comment marche le presse-câble</b></summary>

Sous le dessus, l'alésage de 2,6 mm se termine sur une butée de 0,6 mm percée à 2,2 mm : seuls les fils passent. Le trou est décalé côté mur (il garde les fils loin de l'antenne).

</details>

### B7. Souder sur le XIAO

Chaque broche du XIAO offre deux endroits où souder : un trou rond, à 1,27 mm du bord, et un demi-trou taillé dans la tranche. Tout se fait sur la colonne de droite (USB en haut).

- **Fils du radar : dans les trous ronds.** Le fil entre côté composants (le côté du blindage), soudé de ce côté, coupé à ras dessous.
- **Fils du couloir : dans les demi-trous** des mêmes broches, posés par la tranche et soudés là. Sur 5V et GND, les deux câbles partagent la broche : fil du radar dans le trou, fil du couloir dans le demi-trou.

Garde des soudures petites et coupe chaque bout de fil à ras : le radar est juste à côté de la carte.

<img src="../img/wc/xiao_pins.png" width="760" alt="Broches du XIAO utilisées">

<img src="../img/common/xiao_hole.png" width="760" alt="Coupe de la broche 5V : fil du radar dans le trou rond côté composants, soudé dessus, coupé à ras dessous">

| LD2410C | XIAO | | LD2450 | XIAO |
|---|---|---|---|---|
| VCC | 5V (trou) | | 5V | 5V (demi-trou) |
| GND | GND (trou) | | GND | GND (demi-trou) |
| TX | D9 (GPIO8) | | TX | D7 (GPIO44) |
| RX | D10 (GPIO9) | | RX | D8 (GPIO7) |

Les fils du couloir d'abord, tant que la place à côté du XIAO est libre. Couche le boîtier sur son flanc côté porte, derrière le XIAO : les fils sortent par son arrière ouvert.

<img src="../img/wc/cores_satellite.png" width="760" alt="Fils du couloir, de l'arrière ouvert du boîtier aux demi-trous 5V, GND, D8, D7">

<img src="../img/common/xiao_hole_edge.png" width="760" alt="Coupe de la broche 5V : fil du radar dans le trou rond, fil du couloir dans le demi-trou de la tranche">

1. Fils du couloir : chaque fil longe le bord du XIAO et tourne dans son demi-trou. 5V d'abord (le plus près du bord), puis GND, D8, D7, pour qu'aucun n'en croise un autre.
2. Ensuite le radar : ses fils vont dans les trous ronds, au-dessus des fils du couloir.
3. Pose le radar debout sur sa grande tranche à côté du XIAO, à environ 6 mm, dos vers lui et rangée de pastilles en haut. Chaque fil fait un arc droit jusqu'à son trou, aucun n'en croise un autre.

<details>
<summary><b>Pourquoi ça tombe juste</b></summary>

Les pastilles TX, RX, OUT, GND, VCC du radar tombent en face de D9, D10, 3V3, GND, 5V, au même pas.

Le couvercle mural a un creux de 0,8 mm derrière cette colonne : l'étain qui traverse ne soulève jamais la carte.

</details>

<img src="../img/wc/soldered_satellite.png" width="760" alt="Radar et câble du couloir câblés au XIAO, boîtier couché derrière">

Multimètre : pas de court-circuit entre 5V et GND, chaque fil de bout en bout.

### B8. Clipser l'antenne

Fais-le avant de remplir le boîtier : une fois le XIAO en place, son U.FL est inaccessible.

1. Laisse l'antenne sur son film protecteur (rouge) pour l'instant.
2. Appuie bien droit la prise du câble de la N2420 sur l'U.FL (en bas à gauche du XIAO, vu de face) jusqu'au clic. Le connecteur est fragile.

<img src="../img/wc/ufl_satellite.png" width="760" alt="Antenne clipsée sur le XIAO, boîtier toujours sur le câble">

### B9. Flasher et tester sur table

1. Branche le XIAO en USB.
2. Flashe [esphome/wc.yaml](../../esphome/wc.yaml) (premier flash en USB, ensuite par le Wi-Fi).
3. Vérifie que le radar signale une présence quand tu bouges (et le LD2450). Un radar muet, c'est presque toujours TX et RX inversés.
4. Débranche le câble USB : il revient à l'étape B12.

### B10. Radar dans son cadre

Images prises de derrière, par l'arrière ouvert : **gauche et droite sont inversées** par rapport à la vue de face.

1. Tiens le XIAO juste hors de l'arrière ouvert, côté porte, sur ses quatre fils courts : le cadre reste visible.
2. Rentre le radar dans son cadre par l'intérieur : antennes contre le radôme, rangée de pastilles du côté opposé au mur.
3. Glisse le bord du bas sous les deux lèvres.
4. Appuie le haut : les nervures le tiennent.

<img src="../img/wc/insert_ld_satellite.png" width="760" alt="Radar qui entre dans son cadre, XIAO écarté, fils du couloir et antenne qui pendent">

### B11. Antenne dans sa poche

1. Écarte le XIAO côté radar (les fils le permettent) pour libérer la poche.
2. Colle l'antenne au fond de la poche de la paroi côté porte, adhésif contre le plastique, câble **en haut**.

Elle est à l'avant de cette paroi exprès : garde-la dans la poche.

<img src="../img/wc/antenna_satellite.png" width="760" alt="Antenne qui entre dans sa poche, fils du couloir">

### B12. XIAO et prise dans le boîtier

1. Branche le câble USB-C sur le XIAO.
2. Ramène la carte par l'arrière ouvert : à plat, côté composants contre les deux doigts du boîtier, câble dans la fente du dessus (elle est ouverte vers le mur).
3. Range le surplus de câble d'antenne en une boucle lâche devant la prise, côté pièce. Rayon de 5 mm au moins ; ne l'enroule jamais autour de l'antenne.

<img src="../img/wc/insert_xiao_satellite.png" width="760" alt="XIAO et prise qui entrent, fils du couloir">

<img src="../img/wc/routed_satellite.png" width="760" alt="Tout en place avec les fils du couloir, boîtier transparent">

Les fils du radar passent dans l'espace entre le dos du radar et le XIAO, à côté de son blindage.

<img src="../img/wc/guides_satellite.png" width="760" alt="Vu de l'arrière ouvert : la nappe des fils du couloir dans les deux crochets sous le dessus, puis les quatre fils dans le couloir le long du bord du XIAO">

Range les fils du couloir en nappe plate. Le boîtier tient leur chemin pour toi. Par l'arrière ouvert :

1. Pousse la nappe dans les **deux crochets** sous le dessus, de part et d'autre de la prise : les quatre fils l'un au-dessus de l'autre, 5V en bas, puis GND, RX, TX contre le dessus.
2. Pousse les quatre fils dans le **couloir** qui descend le long du bord du XIAO côté radar, un à côté de l'autre : 5V contre le XIAO, puis GND, RX, TX côté radar.

Crochets et couloir sont ouverts vers le mur : le couvercle mural les ferme.

<details>
<summary><b>Le chemin des fils du couloir</b></summary>

Les fils du couloir sortent de la butée sous le dessus, tournent à 90°, longent le couvercle mural en nappe plate au-dessus de la prise, puis descendent le long du bord du XIAO côté radar. Ce chemin les garde à plus de 5 mm de l'antenne (le minimum Airgain).

Chaque crochet est une large plaque côté pièce, avec un pied sous la nappe.

</details>

### B13. Bloquer le câble du couloir

<img src="../img/wc/sat_glue.png" width="760" alt="Même coupe : point de colle chaude sous la butée, autour des fils">

1. Pousse le câble par le dessus pour vérifier que la gaine est toujours sur sa butée.
2. Par l'arrière ouvert, mets un petit point de colle chaude sous la butée, là où les fils sortent.
3. Garde-le petit (l'antenne est à 5 mm) et loin du bord du boîtier : le couvercle mural vient là.

<details>
<summary><b>À quoi sert la colle</b></summary>

Elle colle les fils au plastique. Si on tire sur le câble, l'effort s'arrête là, jamais aux soudures.

</details>

### B14. Fermer et fixer au mur

Deux façons, avec les mêmes pièces.

**Avec de l'adhésif VHB** (sans percer) :

1. Emboîte le couvercle mural jusqu'au clic (nervures en haut et en bas).
2. Colle l'adhésif sur la face mur du couvercle, en évitant les trous de vis.
3. Nettoie le mur à l'alcool isopropylique.
4. Presse 30 s.

<img src="../img/wc/close_satellite.png" width="760" alt="Couvercle mural clipsé sur le boîtier">

<img src="../img/wc/mount_tape_satellite.png" width="760" alt="Adhésif VHB sur la face mur du boîtier fermé">

**Avec des vis** : d'abord le couvercle seul, puis le boîtier avec tout dedans.

<img src="../img/wc/mount_screws.png" width="760" alt="Couvercle mural vissé au mur">

1. Plaque le couvercle au mur et marque les deux trous : 34,3 mm d'écart en vertical, 10,9 mm en horizontal. Celui du haut est côté toilettes.
2. Perce, cheville, visse avec des vis M3 à tête fraisée, têtes à ras.
3. Tiens le XIAO contre les doigts, présente le boîtier devant le couvercle et pousse jusqu'au clic.

<img src="../img/wc/closing_satellite.png" width="760" alt="Boîtier poussé sur le couvercle vissé, câble du couloir">

<details>
<summary><b>Comment la carte est tenue</b></summary>

Le XIAO repose sur les deux taquets du couvercle, son bord côté antenne contre le rebord. Avec des vis, la carte se pose sur les taquets du couvercle quand tu pousses le boîtier.

</details>

### B15. ESPHome

Fichier prêt à flasher, premier flash, réglages exposés et calibration pas à pas : [firmware et calibration](esphome.md). Pour te faire aider par une IA : [ai-setup.md](ai-setup.md).

Exemple complet : [esphome/wc.yaml](../../esphome/wc.yaml).

- Calibre les portes du LD2410C pièce vide, puis coupe son Bluetooth.
- 256000 bauds passent sur 2 à 3 m de câble non blindé. Si le LD2450 décroche sur une plus grande longueur, baisse son débit dans ESPHome avant de chercher plus loin.

<details>
<summary><b>Ce que règle le fichier</b></summary>

`board: seeed_xiao_esp32s3`. Garde le logger sur l'USB (`hardware_uart: USB_SERIAL_JTAG`) : GPIO44 est le RX du radar du couloir.

</details>

### B16. Démonter

Glisse un petit tournevis plat dans la fente en bas du côté mur, entre le boîtier et le couvercle. Fais levier pour dégager le boîtier.

---

## Modifier le modèle

Sources dans [`enclosures/wc/src`](../../enclosures/wc/src) (CadQuery 2.x), paramètres en tête de `gen.py`.

<details>
<summary><b>Paramètres et commandes</b></summary>

| Paramètre | Défaut | Rôle |
|---|---|---|
| `yaw` | 45 | angle de la facette par rapport à la normale au mur |
| `plug_l` | 25.0 | partie rigide de la prise USB-C (jusqu'à ~27,7 sans agrandir le boîtier) |
| `usb_cable_d` | 4.0 | diamètre du câble USB |
| `cable_hole` | True | presse-câble du satellite du couloir (trou dans le dessus, alésage et butée à l'intérieur) et encoche du couvercle |
| `bore_d` / `core_hole_d` / `lip` | 2.6 / 2.2 / 0.6 | presse-câble : alésage de la gaine, trou des fils, épaisseur de la butée |
| `core_hole_dy` | -0.4 | décalage du trou des fils côté mur (fils à 5 mm au moins de l'antenne) |
| `boss_wall` / `entry_cs` | 1.0 / 0.5 | plastique autour de l'alésage, chanfrein d'entrée sur le dessus |
| `pad_relief` | 0.8 | creux du couvercle derrière la colonne de broches du XIAO |
| `guides` | True | crochets et couloir des fils du couloir (version satellite ; False : sans) |
| `guide_t` / `guide_gap` | 0.8 / 0.15 | épaisseur des plaques des crochets et des parois du couloir, jeu autour des fils |
| `open_window` | False | radar à nu au lieu d'être derrière le radôme de 0,8 mm |
| `snap_gap` / `snap_h` | 0.10 / 0.36 | jeu entre le bord du couvercle et les parois, hauteur de ses bourrelets dans les rainures de 0,4 mm |
| `rim_t` / `rim_w` / `rim_gap` | 0.4 / 0.5 / 0.10 | rebord du couvercle : épaisseur, recouvrement sur le bord du boîtier, jeu dans sa feuillure (le couvercle ne peut pas s'enfoncer) |

```
python export.py <dossier de sortie>                          # STL (2 versions) + STEP
python check.py <HLK-LD2410C.step> <dossier temporaire>       # contrôles d'ajustement (modèle 3D du radar non fourni)
python ../../../tools/guide/build_wc.py <dossier scènes>      # scènes du guide + longueurs de fils (wires.json)
```

</details>

<details>
<summary><b>Contrôles passés sur le modèle</b></summary>

Contrôles passés sur les deux versions :

- aucune interférence entre boîtier, couvercle, radar, XIAO, prise et câble ;
- le rebord du couvercle porte sur le bord du boîtier (enfoncé de 0,05 mm de plus, il le touche déjà), et en le retirant, seuls ses bourrelets frottent (0,26 mm d'interférence avec les parois) ;
- la gaine repose sur la butée du presse-câble ;
- antenne à 6,6 mm du XIAO, 13,1 mm du radar, 7,7 mm de la prise, 5,0 mm du câble du couloir et de ses fils (minimum Airgain : 5 mm) ;
- chaque fil routé à distance du boîtier et des cartes ;
- crochets et couloir à 0,8 mm du XIAO, 0,2 mm de la prise, 2,8 mm du radar et 6,7 mm de l'antenne, ils ne changent ni les surplombs ni rien qui démarre dans le vide à l'impression ;
- le XIAO et la prise sortent par l'arrière ;
- maillages fermés, une seule pièce chacun.

</details>
