# Satellite d'angle pour chambre (HLK-LD2410C)

[English](../en/bedroom-corner.md) · [Retour à l'accueil](../../README.fr.md)

Un radar HLK-LD2410C seul, dans un angle haut de la pièce, contre deux murs et le plafond. Un câble 4 fils de 2,5 mm le relie à un ESP placé ailleurs :

- une S2 mini près d'une prise ;
- ou le [boîtier fond de couloir](hallway-end.md#b--avec-un-satellite-de-chambre) (version B), pour une chambre derrière le fond du couloir.

Le boîtier est un petit capuchon d'angle. Le radar vise la diagonale de la pièce, 35° sous l'horizontale. Son cône de ±60° couvre toute la chambre.

<img src="../img/bedroom-corner/left_installed.png" width="760" alt="Satellite dans l'angle du plafond, câble vers la gauche">

| Le long de chaque mur, au plafond | Vers le bas, dans l'angle | Face radar jusqu'à l'angle |
|---|---|---|
| 29,6 mm | 20,2 mm | 25,5 mm |

Les deux arêtes contre le plafond sont arrondies (rayon 3 mm) : le boîtier reste à plat même si la peinture a arrondi l'angle.

## En bref

| Niveau | Montage | Budget indicatif | Savoir-faire |
|---|---|---|---|
| intermédiaire | ~1 h 30, hors impression | 3 à 5 € de radar, plus le câble 4 fils et un ESP près d'une prise (S2 mini, ~4 €) | retirer une barrette, souder du fil 30 AWG dans des trous, poser un point de colle chaude |

Jamais soudé ? [Bien débuter](basics.md) · Imprimer : [guide d'impression](printing.md) · Flasher et calibrer : [firmware et calibration](esphome.md)

## Choisis ta version maintenant

Le câble peut sortir du boîtier dans trois directions. Choisis avant d'imprimer : le boîtier **et** le couvercle de plafond changent selon la version.

| A · câble à gauche | B · câble à droite | C · câble vers le bas |
|---|---|---|
| <img src="../img/bedroom-corner/left_installed.png" width="250"> | <img src="../img/bedroom-corner/right_installed.png" width="250"> | <img src="../img/bedroom-corner/down_installed.png" width="250"> |
| le long de l'arête mur / plafond de gauche | le long de l'arête mur / plafond de droite | le long de l'arête verticale entre les deux murs |
| `stl/left/` | `stl/right/` | `stl/down/` |

Gauche et droite s'entendent vus de la pièce, face à l'angle.

Chaque version est un guide complet : va à la tienne et suis-la jusqu'au bout.

- [A · câble à gauche](#a--câble-à-gauche)
- [B · câble à droite](#b--câble-à-droite)
- [C · câble vers le bas](#c--câble-vers-le-bas)
- [Modifier le modèle](#modifier-le-modèle) (les trois)

---

## A · câble à gauche

1. [Pièces et outils](#a1-pièces-et-outils)
2. [Impression](#a2-impression)
3. [Retirer la barrette](#a3-retirer-la-barrette)
4. [Repérer les pastilles](#a4-repérer-les-pastilles)
5. [Préparer le bout du câble](#a5-préparer-le-bout-du-câble)
6. [Souder les fils](#a6-souder-les-fils)
7. [Préformer les fils](#a7-préformer-les-fils)
8. [Test sur table](#a8-test-sur-table)
9. [Poser le câble et le radar dans le boîtier](#a9-poser-le-câble-et-le-radar-dans-le-boîtier)
10. [Fixer le couvercle au plafond](#a10-fixer-le-couvercle-au-plafond)
11. [Fermer](#a11-fermer)
12. [ESPHome et calibration](#a12-esphome-et-calibration)
13. [Démonter](#a13-démonter)

### A1. Pièces et outils

<img src="../img/bedroom-corner/parts.png" width="760" alt="Boîtier, couvercle, LD2410C, câble et deux vis">

| Qté | Pièce | Remarques |
|---|---|---|
| 1 | Boîtier | `stl/left/body.stl` |
| 1 | Couvercle de plafond | `stl/left/ceiling-plate.stl` |
| 1 | HLK-LD2410C | 22 × 16 mm, 5 V, UART 256000 bauds |
| 1 | Câble UL2464, 4 × 30 AWG, Ø 2,5 mm au total | assez long pour rejoindre l'ESP ; fils de 7 brins étamés de 0,10 mm, environ 0,65 mm avec l'isolant |
| 2 | Vis à tête fraisée Ø 3 mm, ~16 mm, avec des chevilles adaptées à ton plafond | ou, sans percer : mousse adhésive double face de 1 mm au plus (type 3M VHB) |
| | Colle chaude | un point dans le boîtier, pour bloquer la gaine |
| | Clips ou points de colle | pour tenir le câble le long de l'arête |

Outils : fer à souder à panne fine, pistolet à colle chaude (basse température si possible), étain, tresse ou pompe à dessouder, pince coupante à ras, pince à dénuder qui descend jusqu'au 30 AWG, cutter pour la gaine, réglet, pince brucelles, multimètre, petit tournevis plat, perceuse si tu visses le couvercle, alcool isopropylique si tu le colles.

Mesure d'abord ton câble au pied à coulisse : le boîtier est dessiné pour 2,5 mm. Pour un autre diamètre, voir [Modifier le modèle](#modifier-le-modèle).

<details>
<summary><b>Pourquoi le diamètre compte</b></summary>

La gaine entre avec 0,2 mm de jeu. Sa gorge est en retrait de 0,6 mm des faces côté murs : le câble ne dépasse jamais du contour du boîtier.

</details>

Couleurs utilisées dans ce guide :

| Fil | Pastille du LD2410C | Va sur l'ESP à |
|---|---|---|
| rouge | VCC | 5V |
| noir | GND | GND |
| jaune | TX | une broche RX libre |
| blanc | RX | une broche TX libre |

Si ton câble a d'autres couleurs, note ta propre correspondance maintenant et garde-la pour le côté ESP.

### A2. Impression

<img src="../img/bedroom-corner/print.png" width="760" alt="Boîtier face radar en bas, couvercle face plafond en bas">

- **Boîtier** : le STL est déjà orienté, face radar à plat sur le plateau. Les faces côté murs penchent de 35° : pas de support.
- **Couvercle** : face plafond sur le plateau (tel qu'exporté).
- **Matière** : PLA ou PETG uni. Ni silk, ni métallisé, ni chargé carbone : ils atténuent le radar.
- **Réglages** : couches de 0,2 mm, 3 périmètres. Le radôme de 0,8 mm devant les antennes doit sortir plein, sans trou.
- `body_open-window.stl` laisse les antennes à nu. Ne l'utilise que si la détection déçoit avec le boîtier normal.

### A3. Retirer la barrette

<img src="../img/common/ld2410c_desolder.png" width="760" alt="Barrette 5 broches retirée de la carte">

La barrette 5 broches est trop haute pour le boîtier : le câble se soude directement dans les trous.

1. Coupe le support plastique noir à la pince, entre les broches, et retire-le.
2. Chauffe chaque broche et sors-la à la brucelle, une par une.
3. Dégage les cinq trous à la tresse ou à la pompe. Chaque trou doit être ouvert : le cuivre de 0,3 mm d'un fil 30 AWG doit passer sans forcer.

### A4. Repérer les pastilles

<img src="../img/common/ld2410c_pads.png" width="760" alt="Dos du LD2410C : TX, RX, OUT, GND, VCC de gauche à droite">

Dos de la carte (côté composants) vers le haut, rangée de pastilles vers toi : **TX** (pastille carrée), **RX**, **OUT**, **GND**, **VCC**, de gauche à droite. Vérifie avec la sérigraphie de ta carte.

OUT ne sert pas : quatre fils suffisent.

<details>
<summary><b>À quoi sert OUT</b></summary>

C'est une sortie logique qui passe à l'état haut en cas de présence, pour les montages sans liaison série. ESPHome lit la présence, les distances et les réglages par TX / RX.

</details>

### A5. Préparer le bout du câble

Les longueurs se mesurent depuis le bout de la gaine. Tolérance ±1 mm.

1. Retire la gaine sur la longueur du tableau.
2. Coupe chaque fil à sa longueur.
3. Dénude 2,5 mm au bout de chaque fil, torsade les 7 brins, étame légèrement.

Le 30 AWG est fragile : un brin entaillé casse au premier pli. Prends le cran 30 AWG de la pince, ou incise l'isolant tout autour au cutter sans appuyer, puis tire.

<img src="../img/bedroom-corner/left_cable.png" width="760" alt="Bout de câble">

| Gaine à retirer | TX (jaune) | RX (blanc) | GND (noir) | VCC (rouge) |
|---|---|---|---|---|
| 33 mm | 21 mm | 24 mm | 30 mm | 33 mm |

<details>
<summary><b>Pourquoi ces longueurs</b></summary>

Elles viennent du chemin de chaque fil dans le boîtier, plus 3 mm de mou et 2,5 mm dénudés.

</details>

### A6. Souder les fils

<img src="../img/common/ld2410c_through_hole.png" width="760" alt="Fil passé par le dos, soudé côté antennes, coupé à ras">

1. Passe chaque fil dans son trou **par le dos** (côté composants), jusqu'à ce que l'isolant touche la carte. Suis le tableau de l'étape A1 : jaune dans TX, blanc dans RX, noir dans GND, rouge dans VCC, OUT reste vide.
2. Retourne la carte. Soude côté antennes avec peu d'étain : un petit cône plat.
3. Coupe les queues à ras. Rien ne doit dépasser de plus de 1 mm.
4. Multimètre : VCC et GND sont côte à côte, vérifie qu'il n'y a **pas de court-circuit** entre les deux. Vérifie chaque fil de bout en bout, de sa pastille à l'autre extrémité du câble.

<details>
<summary><b>Pourquoi couper à ras</b></summary>

Le radôme a un creux de 1,1 mm devant la rangée de pastilles, pas plus.

</details>

### A7. Préformer les fils

Plie les fils maintenant, sur la table, comme sur l'image :

- droits sur environ 2 mm en sortant du dos de la carte ;
- puis vers la gaine.

Plie chaque fil une seule fois, à la brucelle : les brins du 30 AWG cassent si tu les plies dans un sens puis dans l'autre.

<img src="../img/bedroom-corner/left_soldered.png" width="760" alt="Fils pliés vers le côté TX">

Les fils partent en nappe plate le long de la rangée de pastilles, vers le bout **TX**, où commence la gaine.

### A8. Test sur table

Conseillé avant de fermer quoi que ce soit.

1. Branche l'autre bout du câble sur ton ESP selon le tableau de l'étape A1 : TX du radar sur une broche RX de l'ESP, RX sur une broche TX.
2. Flashe la [configuration ESPHome](#a12-esphome-et-calibration).
3. Bouge devant le radar : il doit signaler une présence.

Un radar muet, c'est presque toujours TX et RX inversés.

### A9. Poser le câble et le radar dans le boîtier

Tiens le boîtier ouverture vers le haut. Les images du boîtier entier sont prises d'au-dessus, côté angle, comme tu le tiens : **gauche et droite sont inversées** par rapport à la vue depuis la pièce.

Quatre gestes, dans cet ordre :

1. **Câble** dans son logement, ouvert côté mur.
   - Garde le radar juste au-dessus de son cadre.
   - Pose la gaine et les fils par ce côté, les quatre fils dans la fente de la butée (première image).
   - Fais glisser la gaine dans son logement jusqu'à la butée (deuxième image).
2. **Point de colle chaude** de 2 mm de diamètre, là où la gaine touche la butée, côté ouvert du logement.
   - Garde-le à l'intérieur des faces arrière du boîtier et essuie ce qui dépasse : elles se plaquent contre les murs.
   - Pistolet basse température si tu en as un. Ne pose pas la buse sur le plastique.
   - Laisse refroidir une minute.
3. **Radar** dans son cadre : antennes contre le radôme, composants vers toi, **rangée de pastilles du côté du câble**.
   - Fais descendre la carte le long de la face radar jusqu'au fond de son cadre (flèches).
   - Un petit côté du cadre a deux petites lèvres : engage d'abord ce bout de la carte dessous, puis appuie sur l'autre bout.
4. **Fils dans le peigne.** Juste après la butée, une barrette sous le bord du haut a quatre fentes.
   - Pousse chaque fil dans la sienne par le dessus, dans l'ordre des pastilles.
   - Le fil de la pastille la plus proche du câble va dans la fente la plus proche de la butée.
   - Chaque fil se pose au fond de sa fente.

<details>
<summary><b>Comment le câble est tenu</b></summary>

Les fils sont déjà soudés au radar : impossible de les enfiler dans un trou fermé. Le logement (une gorge ronde qui épouse la gaine) et la fente de la butée sont donc ouverts côté mur. À cet endroit, le boîtier monte jusqu'au plafond pour tenir le logement.

La gaine glisse librement : c'est le point de colle qui la tient. La fente ne laisse passer que les quatre fils. La gaine s'arrête donc toujours au même endroit, 5 mm après la paroi d'extrémité, et les fils ont 3 mm de place libre après la butée pour se plier.

Le point de colle lie la gaine au boîtier : si on tire sur le câble, l'effort s'arrête là, jamais aux soudures.

Les nervures des grands côtés du cadre tiennent la carte. Le couvercle ferme les fentes du peigne.

</details>

Le logement longe le haut du pan coupé de gauche (vu de la pièce), contre le mur et le plafond. Pose la gaine et les fils par le côté mur, à travers la paroi d'extrémité, et glisse-la jusqu'à la butée. Première image vue du côté mur, les deux suivantes depuis l'angle de la pièce.

<img src="../img/bedroom-corner/left_seat_in.png" width="760" alt="Gaine et fils soudés posés par le côté mur, fils dans la fente de la butée">

<img src="../img/bedroom-corner/left_seat.png" width="760" alt="Gaine qui glisse dans son logement vers la butée">

<img src="../img/bedroom-corner/left_glue.png" width="760" alt="Point de colle là où la gaine touche la butée">

<img src="../img/bedroom-corner/left_insert.png" width="760" alt="Radar qui descend dans son cadre">

Rangée de pastilles en haut du cadre, côté plafond.

<img src="../img/bedroom-corner/left_routed.png" width="760" alt="Fils en place">

<img src="../img/bedroom-corner/left_comb.png" width="760" alt="Chaque fil dans sa fente du peigne, TX côté butée">

Dans le peigne, de la butée vers l'intérieur : TX, RX, GND, VCC. Ensuite chaque fil file droit vers sa pastille, en nappe sous le plan du plafond. Rien ne doit dépasser du bord haut du boîtier.

### A10. Fixer le couvercle au plafond

Plaque le couvercle dans l'angle, contre les deux murs : il se positionne tout seul. Vérifie que sa découpe est du côté du câble.

<img src="../img/bedroom-corner/left_plate.png" width="760" alt="Couvercle dans l'angle, découpe à gauche">

La découpe est dans le coin gauche du couvercle.

<details>
<summary><b>À quoi sert la découpe</b></summary>

La partie du boîtier qui monte au plafond pour tenir le câble vient s'y loger.

</details>

Ensuite, fixe-le avec des vis ou avec de l'adhésif. C'est le même couvercle dans les deux cas.

**Avec des vis** (il faut percer ; tient quel que soit le nombre de démontages)

<img src="../img/bedroom-corner/plate_screws.png" width="760" alt="Couvercle vissé au plafond">

1. Marque les deux trous à travers le couvercle.
2. Perce et cheville.
3. Visse avec des vis à tête fraisée Ø 3 mm, têtes à ras du couvercle.

**Avec de l'adhésif double face** (sans percer)

<img src="../img/bedroom-corner/plate_tape.png" width="760" alt="Mousse adhésive sur la face plafond du couvercle, protection en cours de retrait">

1. Nettoie le plafond et les deux murs de l'angle à l'alcool isopropylique, laisse sécher. Sur un plafond peint, essaie d'abord l'adhésif à un endroit caché : certaines peintures partent avec.
2. Découpe un morceau de mousse adhésive **de 1 mm d'épaisseur au plus** (type 3M VHB, ou bandes de fixation repositionnables) à la forme de la face plafond du couvercle, 1 mm en retrait des bords, en évitant la découpe et les trous de vis.
3. Colle-le sur le couvercle, retire la protection, presse le couvercle dans l'angle pendant 30 s.
4. Attends avant de clipser le boîtier : le VHB atteint environ la moitié de sa tenue après 20 min et 90 % après 24 h.

<details>
<summary><b>Pourquoi un adhésif fin</b></summary>

Un adhésif plus épais fait descendre le couvercle, et le boîtier avec : le câble ne serait plus plaqué dans l'angle.

</details>

### A11. Fermer

1. Présente le boîtier sous le couvercle, ses deux faces arrière contre les murs.
2. Pousse-le droit vers le haut jusqu'au clic sur les deux jupes du couvercle.

Pousse droit, sans forcer. Si le boîtier ne va pas jusqu'au clic, un fil est sous une lame : redescends le boîtier et remets ce fil droit au-dessus de sa pastille.

<details>
<summary><b>Ce qui se passe à la fermeture</b></summary>

Sous le couvercle, cinq lames descendent entre les quatre fils juste au-dessus des pastilles, et le couvercle ferme les fentes du peigne.

</details>

<img src="../img/bedroom-corner/left_closing.png" width="760" alt="Boîtier poussé sur le couvercle">

<img src="../img/bedroom-corner/left_fins.png" width="760" alt="Fermé, couvercle masqué sauf ses lames : les lames entre les fils, au-dessus des pastilles">

En montant, le câble, tenu par le boîtier, se range dans l'angle entre le mur de gauche et le plafond. Fixe-le ensuite le long de cette arête tous les 20 à 30 cm.

### A12. ESPHome et calibration

- Avec une S2 mini : fichier prêt à flasher [`esphome/bedroom-s2.yaml`](../../esphome/bedroom-s2.yaml), radar sur GPIO18 / GPIO16.
- Avec le boîtier fond de couloir à la place : son [`esphome/hallway-end.yaml`](../../esphome/hallway-end.yaml) a déjà les blocs satellite (D0 / D1). Voir le guide [fond de couloir, version B](hallway-end.md#b--avec-un-satellite-de-chambre).
- Premier flash, réglages exposés et calibration pas à pas : [firmware et calibration](esphome.md).
- Pour te faire aider par une IA : [ai-setup.md](ai-setup.md).

Côté ESP, un UART par radar.

```yaml
uart:
  id: uart_chambre
  rx_pin: GPIOXX        # <- TX du LD2410C (jaune)
  tx_pin: GPIOYY        # -> RX du LD2410C (blanc)
  baud_rate: 256000
  parity: NONE
  stop_bits: 1

ld2410:
  uart_id: uart_chambre

binary_sensor:
  - platform: ld2410
    has_target:
      name: Présence chambre
    has_moving_target:
      name: Chambre cible en mouvement
    has_still_target:
      name: Chambre cible immobile

sensor:
  - platform: ld2410
    detection_distance:
      name: Chambre distance de détection

switch:
  - platform: ld2410
    engineering_mode:
      name: Chambre mode ingénieur
    bluetooth:
      name: Chambre bluetooth radar
```

- Si tu as le choix, prends l'angle le plus proche du lit.
- Calibre pièce vide, avant de régler le délai : avec les seuils des portes (`g0` à `g8`, `move_threshold` et `still_threshold`, 0,75 m par porte) ou avec l'appli HLKRadarTool en Bluetooth.
- Une fois calibré, coupe le Bluetooth du radar (interrupteur ci-dessus) : son mot de passe par défaut est public.

<details>
<summary><b>UART, câble long et portée du radar</b></summary>

- Le XIAO ESP32-S3 a trois UART, le S2 mini deux (le logger reste sur l'USB dans les deux cas).
- Le 30 AWG fait environ 0,34 Ω par mètre et par fil. Le LD2410C consomme environ 80 mA : sur 3 m de câble, la chute est d'environ 0,15 V (aller et retour), sans souci en 5 V. Au-delà de 5 m, mesure la tension au radar ou prends un câble plus gros.
- 256000 bauds passent sur 2 à 3 m de câble non blindé. Si le radar décroche sur une plus grande longueur, baisse son débit (sélecteur `baud_rate` de la plateforme `ld2410`), puis le bloc `uart` pour qu'il corresponde, et réinstalle.
- Pour un plafond à 2,5 m, l'axe touche le sol à ~3,5 m de l'angle. Le LD2410C voit un mouvement jusqu'à 6 m, une personne immobile plutôt à moins de 4 m.
- Le cône déborde aussi sur les murs et le plafond tout proches : c'est pour cela qu'on calibre pièce vide.

</details>

### A13. Démonter

1. Glisse un petit tournevis plat dans la fente au milieu du bord haut de la face radar, contre le couvercle.
2. Tire le boîtier vers le bas. Le couvercle reste au plafond.

Si le couvercle est collé, tiens-le de l'autre main pendant que tu tires : le levier tire sur l'adhésif.

---

## B · câble à droite

1. [Pièces et outils](#b1-pièces-et-outils)
2. [Impression](#b2-impression)
3. [Retirer la barrette](#b3-retirer-la-barrette)
4. [Repérer les pastilles](#b4-repérer-les-pastilles)
5. [Préparer le bout du câble](#b5-préparer-le-bout-du-câble)
6. [Souder les fils](#b6-souder-les-fils)
7. [Préformer les fils](#b7-préformer-les-fils)
8. [Test sur table](#b8-test-sur-table)
9. [Poser le câble et le radar dans le boîtier](#b9-poser-le-câble-et-le-radar-dans-le-boîtier)
10. [Fixer le couvercle au plafond](#b10-fixer-le-couvercle-au-plafond)
11. [Fermer](#b11-fermer)
12. [ESPHome et calibration](#b12-esphome-et-calibration)
13. [Démonter](#b13-démonter)

### B1. Pièces et outils

<img src="../img/bedroom-corner/parts.png" width="760" alt="Boîtier, couvercle, LD2410C, câble et deux vis">

| Qté | Pièce | Remarques |
|---|---|---|
| 1 | Boîtier | `stl/right/body.stl` |
| 1 | Couvercle de plafond | `stl/right/ceiling-plate.stl` |
| 1 | HLK-LD2410C | 22 × 16 mm, 5 V, UART 256000 bauds |
| 1 | Câble UL2464, 4 × 30 AWG, Ø 2,5 mm au total | assez long pour rejoindre l'ESP ; fils de 7 brins étamés de 0,10 mm, environ 0,65 mm avec l'isolant |
| 2 | Vis à tête fraisée Ø 3 mm, ~16 mm, avec des chevilles adaptées à ton plafond | ou, sans percer : mousse adhésive double face de 1 mm au plus (type 3M VHB) |
| | Colle chaude | un point dans le boîtier, pour bloquer la gaine |
| | Clips ou points de colle | pour tenir le câble le long de l'arête |

Outils : fer à souder à panne fine, pistolet à colle chaude (basse température si possible), étain, tresse ou pompe à dessouder, pince coupante à ras, pince à dénuder qui descend jusqu'au 30 AWG, cutter pour la gaine, réglet, pince brucelles, multimètre, petit tournevis plat, perceuse si tu visses le couvercle, alcool isopropylique si tu le colles.

Mesure d'abord ton câble au pied à coulisse : le boîtier est dessiné pour 2,5 mm. Pour un autre diamètre, voir [Modifier le modèle](#modifier-le-modèle).

<details>
<summary><b>Pourquoi le diamètre compte</b></summary>

La gaine entre avec 0,2 mm de jeu. Sa gorge est en retrait de 0,6 mm des faces côté murs : le câble ne dépasse jamais du contour du boîtier.

</details>

Couleurs utilisées dans ce guide :

| Fil | Pastille du LD2410C | Va sur l'ESP à |
|---|---|---|
| rouge | VCC | 5V |
| noir | GND | GND |
| jaune | TX | une broche RX libre |
| blanc | RX | une broche TX libre |

Si ton câble a d'autres couleurs, note ta propre correspondance maintenant et garde-la pour le côté ESP.

### B2. Impression

<img src="../img/bedroom-corner/print.png" width="760" alt="Boîtier face radar en bas, couvercle face plafond en bas">

- **Boîtier** : le STL est déjà orienté, face radar à plat sur le plateau. Les faces côté murs penchent de 35° : pas de support.
- **Couvercle** : face plafond sur le plateau (tel qu'exporté).
- **Matière** : PLA ou PETG uni. Ni silk, ni métallisé, ni chargé carbone : ils atténuent le radar.
- **Réglages** : couches de 0,2 mm, 3 périmètres. Le radôme de 0,8 mm devant les antennes doit sortir plein, sans trou.
- `body_open-window.stl` laisse les antennes à nu. Ne l'utilise que si la détection déçoit avec le boîtier normal.

### B3. Retirer la barrette

<img src="../img/common/ld2410c_desolder.png" width="760" alt="Barrette 5 broches retirée de la carte">

La barrette 5 broches est trop haute pour le boîtier : le câble se soude directement dans les trous.

1. Coupe le support plastique noir à la pince, entre les broches, et retire-le.
2. Chauffe chaque broche et sors-la à la brucelle, une par une.
3. Dégage les cinq trous à la tresse ou à la pompe. Chaque trou doit être ouvert : le cuivre de 0,3 mm d'un fil 30 AWG doit passer sans forcer.

### B4. Repérer les pastilles

<img src="../img/common/ld2410c_pads.png" width="760" alt="Dos du LD2410C : TX, RX, OUT, GND, VCC de gauche à droite">

Dos de la carte (côté composants) vers le haut, rangée de pastilles vers toi : **TX** (pastille carrée), **RX**, **OUT**, **GND**, **VCC**, de gauche à droite. Vérifie avec la sérigraphie de ta carte.

OUT ne sert pas : quatre fils suffisent.

<details>
<summary><b>À quoi sert OUT</b></summary>

C'est une sortie logique qui passe à l'état haut en cas de présence, pour les montages sans liaison série. ESPHome lit la présence, les distances et les réglages par TX / RX.

</details>

### B5. Préparer le bout du câble

Les longueurs se mesurent depuis le bout de la gaine. Tolérance ±1 mm.

1. Retire la gaine sur la longueur du tableau.
2. Coupe chaque fil à sa longueur.
3. Dénude 2,5 mm au bout de chaque fil, torsade les 7 brins, étame légèrement.

Le 30 AWG est fragile : un brin entaillé casse au premier pli. Prends le cran 30 AWG de la pince, ou incise l'isolant tout autour au cutter sans appuyer, puis tire.

<img src="../img/bedroom-corner/right_cable.png" width="760" alt="Bout de câble">

| Gaine à retirer | VCC (rouge) | GND (noir) | RX (blanc) | TX (jaune) |
|---|---|---|---|---|
| 33 mm | 21 mm | 24 mm | 30 mm | 33 mm |

<details>
<summary><b>Pourquoi ces longueurs</b></summary>

Elles viennent du chemin de chaque fil dans le boîtier, plus 3 mm de mou et 2,5 mm dénudés.

</details>

### B6. Souder les fils

<img src="../img/common/ld2410c_through_hole.png" width="760" alt="Fil passé par le dos, soudé côté antennes, coupé à ras">

1. Passe chaque fil dans son trou **par le dos** (côté composants), jusqu'à ce que l'isolant touche la carte. Suis le tableau de l'étape B1 : jaune dans TX, blanc dans RX, noir dans GND, rouge dans VCC, OUT reste vide.
2. Retourne la carte. Soude côté antennes avec peu d'étain : un petit cône plat.
3. Coupe les queues à ras. Rien ne doit dépasser de plus de 1 mm.
4. Multimètre : VCC et GND sont côte à côte, vérifie qu'il n'y a **pas de court-circuit** entre les deux. Vérifie chaque fil de bout en bout, de sa pastille à l'autre extrémité du câble.

<details>
<summary><b>Pourquoi couper à ras</b></summary>

Le radôme a un creux de 1,1 mm devant la rangée de pastilles, pas plus.

</details>

### B7. Préformer les fils

Plie les fils maintenant, sur la table, comme sur l'image :

- droits sur environ 2 mm en sortant du dos de la carte ;
- puis vers la gaine.

Plie chaque fil une seule fois, à la brucelle : les brins du 30 AWG cassent si tu les plies dans un sens puis dans l'autre.

<img src="../img/bedroom-corner/right_soldered.png" width="760" alt="Fils pliés vers le côté VCC">

Les fils partent en nappe plate le long de la rangée de pastilles, vers le bout **VCC**, où commence la gaine.

### B8. Test sur table

Conseillé avant de fermer quoi que ce soit.

1. Branche l'autre bout du câble sur ton ESP selon le tableau de l'étape B1 : TX du radar sur une broche RX de l'ESP, RX sur une broche TX.
2. Flashe la [configuration ESPHome](#b12-esphome-et-calibration).
3. Bouge devant le radar : il doit signaler une présence.

Un radar muet, c'est presque toujours TX et RX inversés.

### B9. Poser le câble et le radar dans le boîtier

Tiens le boîtier ouverture vers le haut. Les images du boîtier entier sont prises d'au-dessus, côté angle, comme tu le tiens : **gauche et droite sont inversées** par rapport à la vue depuis la pièce.

Quatre gestes, dans cet ordre :

1. **Câble** dans son logement, ouvert côté mur.
   - Garde le radar juste au-dessus de son cadre.
   - Pose la gaine et les fils par ce côté, les quatre fils dans la fente de la butée (première image).
   - Fais glisser la gaine dans son logement jusqu'à la butée (deuxième image).
2. **Point de colle chaude** de 2 mm de diamètre, là où la gaine touche la butée, côté ouvert du logement.
   - Garde-le à l'intérieur des faces arrière du boîtier et essuie ce qui dépasse : elles se plaquent contre les murs.
   - Pistolet basse température si tu en as un. Ne pose pas la buse sur le plastique.
   - Laisse refroidir une minute.
3. **Radar** dans son cadre : antennes contre le radôme, composants vers toi, **rangée de pastilles du côté du câble**.
   - Fais descendre la carte le long de la face radar jusqu'au fond de son cadre (flèches).
   - Un petit côté du cadre a deux petites lèvres : engage d'abord ce bout de la carte dessous, puis appuie sur l'autre bout.
4. **Fils dans le peigne.** Juste après la butée, une barrette sous le bord du haut a quatre fentes.
   - Pousse chaque fil dans la sienne par le dessus, dans l'ordre des pastilles.
   - Le fil de la pastille la plus proche du câble va dans la fente la plus proche de la butée.
   - Chaque fil se pose au fond de sa fente.

<details>
<summary><b>Comment le câble est tenu</b></summary>

Les fils sont déjà soudés au radar : impossible de les enfiler dans un trou fermé. Le logement (une gorge ronde qui épouse la gaine) et la fente de la butée sont donc ouverts côté mur. À cet endroit, le boîtier monte jusqu'au plafond pour tenir le logement.

La gaine glisse librement : c'est le point de colle qui la tient. La fente ne laisse passer que les quatre fils. La gaine s'arrête donc toujours au même endroit, 5 mm après la paroi d'extrémité, et les fils ont 3 mm de place libre après la butée pour se plier.

Le point de colle lie la gaine au boîtier : si on tire sur le câble, l'effort s'arrête là, jamais aux soudures.

Les nervures des grands côtés du cadre tiennent la carte. Le couvercle ferme les fentes du peigne.

</details>

Le logement longe le haut du pan coupé de droite (vu de la pièce), contre le mur et le plafond. Pose la gaine et les fils par le côté mur, à travers la paroi d'extrémité, et glisse-la jusqu'à la butée. Première image vue du côté mur, les deux suivantes depuis l'angle de la pièce.

<img src="../img/bedroom-corner/right_seat_in.png" width="760" alt="Gaine et fils soudés posés par le côté mur, fils dans la fente de la butée">

<img src="../img/bedroom-corner/right_seat.png" width="760" alt="Gaine qui glisse dans son logement vers la butée">

<img src="../img/bedroom-corner/right_glue.png" width="760" alt="Point de colle là où la gaine touche la butée">

<img src="../img/bedroom-corner/right_insert.png" width="760" alt="Radar qui descend dans son cadre">

Rangée de pastilles en haut du cadre, côté plafond.

<img src="../img/bedroom-corner/right_routed.png" width="760" alt="Fils en place">

<img src="../img/bedroom-corner/right_comb.png" width="760" alt="Chaque fil dans sa fente du peigne, VCC côté butée">

Dans le peigne, de la butée vers l'intérieur : VCC, GND, RX, TX. Ensuite chaque fil file droit vers sa pastille, en nappe sous le plan du plafond. Rien ne doit dépasser du bord haut du boîtier.

### B10. Fixer le couvercle au plafond

Plaque le couvercle dans l'angle, contre les deux murs : il se positionne tout seul. Vérifie que sa découpe est du côté du câble.

<img src="../img/bedroom-corner/right_plate.png" width="760" alt="Couvercle dans l'angle, découpe à droite">

La découpe est dans le coin droit du couvercle.

<details>
<summary><b>À quoi sert la découpe</b></summary>

La partie du boîtier qui monte au plafond pour tenir le câble vient s'y loger.

</details>

Ensuite, fixe-le avec des vis ou avec de l'adhésif. C'est le même couvercle dans les deux cas.

**Avec des vis** (il faut percer ; tient quel que soit le nombre de démontages)

<img src="../img/bedroom-corner/plate_screws.png" width="760" alt="Couvercle vissé au plafond">

1. Marque les deux trous à travers le couvercle.
2. Perce et cheville.
3. Visse avec des vis à tête fraisée Ø 3 mm, têtes à ras du couvercle.

**Avec de l'adhésif double face** (sans percer)

<img src="../img/bedroom-corner/plate_tape.png" width="760" alt="Mousse adhésive sur la face plafond du couvercle, protection en cours de retrait">

1. Nettoie le plafond et les deux murs de l'angle à l'alcool isopropylique, laisse sécher. Sur un plafond peint, essaie d'abord l'adhésif à un endroit caché : certaines peintures partent avec.
2. Découpe un morceau de mousse adhésive **de 1 mm d'épaisseur au plus** (type 3M VHB, ou bandes de fixation repositionnables) à la forme de la face plafond du couvercle, 1 mm en retrait des bords, en évitant la découpe et les trous de vis.
3. Colle-le sur le couvercle, retire la protection, presse le couvercle dans l'angle pendant 30 s.
4. Attends avant de clipser le boîtier : le VHB atteint environ la moitié de sa tenue après 20 min et 90 % après 24 h.

<details>
<summary><b>Pourquoi un adhésif fin</b></summary>

Un adhésif plus épais fait descendre le couvercle, et le boîtier avec : le câble ne serait plus plaqué dans l'angle.

</details>

### B11. Fermer

1. Présente le boîtier sous le couvercle, ses deux faces arrière contre les murs.
2. Pousse-le droit vers le haut jusqu'au clic sur les deux jupes du couvercle.

Pousse droit, sans forcer. Si le boîtier ne va pas jusqu'au clic, un fil est sous une lame : redescends le boîtier et remets ce fil droit au-dessus de sa pastille.

<details>
<summary><b>Ce qui se passe à la fermeture</b></summary>

Sous le couvercle, cinq lames descendent entre les quatre fils juste au-dessus des pastilles, et le couvercle ferme les fentes du peigne.

</details>

<img src="../img/bedroom-corner/right_closing.png" width="760" alt="Boîtier poussé sur le couvercle">

<img src="../img/bedroom-corner/right_fins.png" width="760" alt="Fermé, couvercle masqué sauf ses lames : les lames entre les fils, au-dessus des pastilles">

En montant, le câble, tenu par le boîtier, se range dans l'angle entre le mur de droite et le plafond. Fixe-le ensuite le long de cette arête tous les 20 à 30 cm.

### B12. ESPHome et calibration

- Avec une S2 mini : fichier prêt à flasher [`esphome/bedroom-s2.yaml`](../../esphome/bedroom-s2.yaml), radar sur GPIO18 / GPIO16.
- Avec le boîtier fond de couloir à la place : son [`esphome/hallway-end.yaml`](../../esphome/hallway-end.yaml) a déjà les blocs satellite (D0 / D1). Voir le guide [fond de couloir, version B](hallway-end.md#b--avec-un-satellite-de-chambre).
- Premier flash, réglages exposés et calibration pas à pas : [firmware et calibration](esphome.md).
- Pour te faire aider par une IA : [ai-setup.md](ai-setup.md).

Côté ESP, un UART par radar.

```yaml
uart:
  id: uart_chambre
  rx_pin: GPIOXX        # <- TX du LD2410C (jaune)
  tx_pin: GPIOYY        # -> RX du LD2410C (blanc)
  baud_rate: 256000
  parity: NONE
  stop_bits: 1

ld2410:
  uart_id: uart_chambre

binary_sensor:
  - platform: ld2410
    has_target:
      name: Présence chambre
    has_moving_target:
      name: Chambre cible en mouvement
    has_still_target:
      name: Chambre cible immobile

sensor:
  - platform: ld2410
    detection_distance:
      name: Chambre distance de détection

switch:
  - platform: ld2410
    engineering_mode:
      name: Chambre mode ingénieur
    bluetooth:
      name: Chambre bluetooth radar
```

- Si tu as le choix, prends l'angle le plus proche du lit.
- Calibre pièce vide, avant de régler le délai : avec les seuils des portes (`g0` à `g8`, `move_threshold` et `still_threshold`, 0,75 m par porte) ou avec l'appli HLKRadarTool en Bluetooth.
- Une fois calibré, coupe le Bluetooth du radar (interrupteur ci-dessus) : son mot de passe par défaut est public.

<details>
<summary><b>UART, câble long et portée du radar</b></summary>

- Le XIAO ESP32-S3 a trois UART, le S2 mini deux (le logger reste sur l'USB dans les deux cas).
- Le 30 AWG fait environ 0,34 Ω par mètre et par fil. Le LD2410C consomme environ 80 mA : sur 3 m de câble, la chute est d'environ 0,15 V (aller et retour), sans souci en 5 V. Au-delà de 5 m, mesure la tension au radar ou prends un câble plus gros.
- 256000 bauds passent sur 2 à 3 m de câble non blindé. Si le radar décroche sur une plus grande longueur, baisse son débit (sélecteur `baud_rate` de la plateforme `ld2410`), puis le bloc `uart` pour qu'il corresponde, et réinstalle.
- Pour un plafond à 2,5 m, l'axe touche le sol à ~3,5 m de l'angle. Le LD2410C voit un mouvement jusqu'à 6 m, une personne immobile plutôt à moins de 4 m.
- Le cône déborde aussi sur les murs et le plafond tout proches : c'est pour cela qu'on calibre pièce vide.

</details>

### B13. Démonter

1. Glisse un petit tournevis plat dans la fente au milieu du bord haut de la face radar, contre le couvercle.
2. Tire le boîtier vers le bas. Le couvercle reste au plafond.

Si le couvercle est collé, tiens-le de l'autre main pendant que tu tires : le levier tire sur l'adhésif.

---

## C · câble vers le bas

1. [Pièces et outils](#c1-pièces-et-outils)
2. [Impression](#c2-impression)
3. [Retirer la barrette](#c3-retirer-la-barrette)
4. [Repérer les pastilles](#c4-repérer-les-pastilles)
5. [Préparer le bout du câble](#c5-préparer-le-bout-du-câble)
6. [Souder les fils](#c6-souder-les-fils)
7. [Préformer les fils](#c7-préformer-les-fils)
8. [Test sur table](#c8-test-sur-table)
9. [Poser le câble et le radar dans le boîtier](#c9-poser-le-câble-et-le-radar-dans-le-boîtier)
10. [Fixer le couvercle au plafond](#c10-fixer-le-couvercle-au-plafond)
11. [Fermer](#c11-fermer)
12. [ESPHome et calibration](#c12-esphome-et-calibration)
13. [Démonter](#c13-démonter)

### C1. Pièces et outils

<img src="../img/bedroom-corner/parts.png" width="760" alt="Boîtier, couvercle, LD2410C, câble et deux vis">

| Qté | Pièce | Remarques |
|---|---|---|
| 1 | Boîtier | `stl/down/body.stl` |
| 1 | Couvercle de plafond | `stl/down/ceiling-plate.stl` |
| 1 | HLK-LD2410C | 22 × 16 mm, 5 V, UART 256000 bauds |
| 1 | Câble UL2464, 4 × 30 AWG, Ø 2,5 mm au total | assez long pour rejoindre l'ESP ; fils de 7 brins étamés de 0,10 mm, environ 0,65 mm avec l'isolant |
| 2 | Vis à tête fraisée Ø 3 mm, ~16 mm, avec des chevilles adaptées à ton plafond | ou, sans percer : mousse adhésive double face de 1 mm au plus (type 3M VHB) |
| | Colle chaude | un point dans le boîtier, pour bloquer la gaine |
| | Clips ou points de colle | pour tenir le câble le long de l'arête |

Outils : fer à souder à panne fine, pistolet à colle chaude (basse température si possible), étain, tresse ou pompe à dessouder, pince coupante à ras, pince à dénuder qui descend jusqu'au 30 AWG, cutter pour la gaine, réglet, pince brucelles, multimètre, petit tournevis plat, perceuse si tu visses le couvercle, alcool isopropylique si tu le colles.

Mesure d'abord ton câble au pied à coulisse : le boîtier est dessiné pour 2,5 mm. Pour un autre diamètre, voir [Modifier le modèle](#modifier-le-modèle).

<details>
<summary><b>Pourquoi le diamètre compte</b></summary>

La gaine entre avec 0,2 mm de jeu. Sa gorge est en retrait de 0,6 mm des faces côté murs : le câble ne dépasse jamais du contour du boîtier.

</details>

Couleurs utilisées dans ce guide :

| Fil | Pastille du LD2410C | Va sur l'ESP à |
|---|---|---|
| rouge | VCC | 5V |
| noir | GND | GND |
| jaune | TX | une broche RX libre |
| blanc | RX | une broche TX libre |

Si ton câble a d'autres couleurs, note ta propre correspondance maintenant et garde-la pour le côté ESP.

### C2. Impression

<img src="../img/bedroom-corner/print.png" width="760" alt="Boîtier face radar en bas, couvercle face plafond en bas">

- **Boîtier** : le STL est déjà orienté, face radar à plat sur le plateau. Les faces côté murs penchent de 35° : pas de support.
- **Couvercle** : face plafond sur le plateau (tel qu'exporté).
- **Matière** : PLA ou PETG uni. Ni silk, ni métallisé, ni chargé carbone : ils atténuent le radar.
- **Réglages** : couches de 0,2 mm, 3 périmètres. Le radôme de 0,8 mm devant les antennes doit sortir plein, sans trou.
- `body_open-window.stl` laisse les antennes à nu. Ne l'utilise que si la détection déçoit avec le boîtier normal.

### C3. Retirer la barrette

<img src="../img/common/ld2410c_desolder.png" width="760" alt="Barrette 5 broches retirée de la carte">

La barrette 5 broches est trop haute pour le boîtier : le câble se soude directement dans les trous.

1. Coupe le support plastique noir à la pince, entre les broches, et retire-le.
2. Chauffe chaque broche et sors-la à la brucelle, une par une.
3. Dégage les cinq trous à la tresse ou à la pompe. Chaque trou doit être ouvert : le cuivre de 0,3 mm d'un fil 30 AWG doit passer sans forcer.

### C4. Repérer les pastilles

<img src="../img/common/ld2410c_pads.png" width="760" alt="Dos du LD2410C : TX, RX, OUT, GND, VCC de gauche à droite">

Dos de la carte (côté composants) vers le haut, rangée de pastilles vers toi : **TX** (pastille carrée), **RX**, **OUT**, **GND**, **VCC**, de gauche à droite. Vérifie avec la sérigraphie de ta carte.

OUT ne sert pas : quatre fils suffisent.

<details>
<summary><b>À quoi sert OUT</b></summary>

C'est une sortie logique qui passe à l'état haut en cas de présence, pour les montages sans liaison série. ESPHome lit la présence, les distances et les réglages par TX / RX.

</details>

### C5. Préparer le bout du câble

Les longueurs se mesurent depuis le bout de la gaine. Tolérance ±1 mm.

1. Retire la gaine sur la longueur du tableau.
2. Coupe chaque fil à sa longueur.
3. Dénude 2,5 mm au bout de chaque fil, torsade les 7 brins, étame légèrement.

Le 30 AWG est fragile : un brin entaillé casse au premier pli. Prends le cran 30 AWG de la pince, ou incise l'isolant tout autour au cutter sans appuyer, puis tire.

<img src="../img/bedroom-corner/down_cable.png" width="760" alt="Bout de câble">

| Gaine à retirer | TX (jaune) | RX (blanc) | GND (noir) | VCC (rouge) |
|---|---|---|---|---|
| 27 mm | 25 mm | 27 mm | 24 mm | 27 mm |

<details>
<summary><b>Pourquoi ces longueurs</b></summary>

Elles viennent du chemin de chaque fil dans le boîtier, plus 3 mm de mou et 2,5 mm dénudés.

</details>

### C6. Souder les fils

<img src="../img/common/ld2410c_through_hole.png" width="760" alt="Fil passé par le dos, soudé côté antennes, coupé à ras">

1. Passe chaque fil dans son trou **par le dos** (côté composants), jusqu'à ce que l'isolant touche la carte. Suis le tableau de l'étape C1 : jaune dans TX, blanc dans RX, noir dans GND, rouge dans VCC, OUT reste vide.
2. Retourne la carte. Soude côté antennes avec peu d'étain : un petit cône plat.
3. Coupe les queues à ras. Rien ne doit dépasser de plus de 1 mm.
4. Multimètre : VCC et GND sont côte à côte, vérifie qu'il n'y a **pas de court-circuit** entre les deux. Vérifie chaque fil de bout en bout, de sa pastille à l'autre extrémité du câble.

<details>
<summary><b>Pourquoi couper à ras</b></summary>

Le radôme a un creux de 1,1 mm devant la rangée de pastilles, pas plus.

</details>

### C7. Préformer les fils

Plie les fils maintenant, sur la table, comme sur l'image :

- droits sur environ 2 mm en sortant du dos de la carte ;
- puis vers la gaine.

Plie chaque fil une seule fois, à la brucelle : les brins du 30 AWG cassent si tu les plies dans un sens puis dans l'autre.

<img src="../img/bedroom-corner/down_soldered.png" width="760" alt="Fils qui s'éloignent de la carte">

Les fils montent depuis le dos de la carte et se rejoignent au-dessus du bord côté pastilles, où commence la gaine. La gaine continue au-delà de ce bord.

### C8. Test sur table

Conseillé avant de fermer quoi que ce soit.

1. Branche l'autre bout du câble sur ton ESP selon le tableau de l'étape C1 : TX du radar sur une broche RX de l'ESP, RX sur une broche TX.
2. Flashe la [configuration ESPHome](#c12-esphome-et-calibration).
3. Bouge devant le radar : il doit signaler une présence.

Un radar muet, c'est presque toujours TX et RX inversés.

### C9. Poser le câble et le radar dans le boîtier

Tiens le boîtier ouverture vers le haut. Les images du boîtier entier sont prises d'au-dessus, côté angle, comme tu le tiens : **gauche et droite sont inversées** par rapport à la vue depuis la pièce.

Quatre gestes, dans cet ordre :

1. **Câble** dans son logement, ouvert côté mur.
   - Garde le radar juste au-dessus de son cadre.
   - Pose la gaine et les fils par ce côté, les quatre fils dans la fente de la butée (première image).
   - Fais glisser la gaine dans son logement jusqu'à la butée (deuxième image).
2. **Point de colle chaude** de 2 mm de diamètre, là où la gaine touche la butée, côté ouvert du logement.
   - Garde-le à l'intérieur des faces arrière du boîtier et essuie ce qui dépasse : elles se plaquent contre les murs.
   - Pistolet basse température si tu en as un. Ne pose pas la buse sur le plastique.
   - Laisse refroidir une minute.
3. **Radar** dans son cadre : antennes contre le radôme, composants vers toi, **rangée de pastilles du côté du câble**.
   - Fais descendre la carte le long de la face radar jusqu'au fond de son cadre (flèches).
   - Un petit côté du cadre a deux petites lèvres : engage d'abord ce bout de la carte dessous, puis appuie sur l'autre bout.
4. **Fils dans le peigne.** Un muret sur le bord bas du cadre a une fente en face de chaque pastille. Fais descendre chaque fil dans la sienne.

<details>
<summary><b>Comment le câble est tenu</b></summary>

Les fils sont déjà soudés au radar : impossible de les enfiler dans un trou fermé. Le logement (une gorge ronde qui épouse la gaine) et la fente de la butée sont donc ouverts côté mur.

La gaine glisse librement : c'est le point de colle qui la tient. La fente ne laisse passer que les quatre fils. La gaine s'arrête donc toujours au même endroit, 5 mm après la paroi d'extrémité, et les fils ont 3 mm de place libre après la butée pour se plier.

Le point de colle lie la gaine au boîtier : si on tire sur le câble, l'effort s'arrête là, jamais aux soudures.

Les nervures des grands côtés du cadre tiennent la carte.

</details>

Le logement est dans le pan coupé du bas, le long de l'arête verticale entre les deux faces côté murs, ouvert vers cette arête. Pose la gaine et les fils par l'extérieur de l'arête, les fils dans la fente de la butée, puis fais-la monter jusqu'à la butée. Première image vue d'un côté mur, les deux suivantes depuis l'angle de la pièce.

<img src="../img/bedroom-corner/down_seat_in.png" width="760" alt="Gaine et fils soudés posés par l'extérieur de l'arête, fils dans la fente de la butée">

<img src="../img/bedroom-corner/down_seat.png" width="760" alt="Gaine qui monte dans son logement vers la butée">

<img src="../img/bedroom-corner/down_glue.png" width="760" alt="Point de colle là où la gaine touche la butée">

<img src="../img/bedroom-corner/down_insert.png" width="760" alt="Radar qui descend dans son cadre">

Rangée de pastilles en bas du cadre.

<img src="../img/bedroom-corner/down_routed.png" width="760" alt="Fils en place">

<img src="../img/bedroom-corner/down_comb.png" width="760" alt="Chaque fil dans la fente en face de sa pastille">

Les fils sortent de la gaine vers le haut, redescendent derrière le muret du bord bas du cadre, passent chacun dans la fente en face de sa pastille, puis entrent dans leur trou.

### C10. Fixer le couvercle au plafond

Plaque le couvercle dans l'angle, contre les deux murs : il se positionne tout seul.

<img src="../img/bedroom-corner/down_plate.png" width="760" alt="Couvercle dans l'angle">

Ce couvercle n'a pas de découpe : le câble sort par le bas du boîtier.

Ensuite, fixe-le avec des vis ou avec de l'adhésif. C'est le même couvercle dans les deux cas.

**Avec des vis** (il faut percer ; tient quel que soit le nombre de démontages)

<img src="../img/bedroom-corner/plate_screws.png" width="760" alt="Couvercle vissé au plafond">

1. Marque les deux trous à travers le couvercle.
2. Perce et cheville.
3. Visse avec des vis à tête fraisée Ø 3 mm, têtes à ras du couvercle.

**Avec de l'adhésif double face** (sans percer)

<img src="../img/bedroom-corner/plate_tape.png" width="760" alt="Mousse adhésive sur la face plafond du couvercle, protection en cours de retrait">

1. Nettoie le plafond et les deux murs de l'angle à l'alcool isopropylique, laisse sécher. Sur un plafond peint, essaie d'abord l'adhésif à un endroit caché : certaines peintures partent avec.
2. Découpe un morceau de mousse adhésive **de 1 mm d'épaisseur au plus** (type 3M VHB, ou bandes de fixation repositionnables) à la forme de la face plafond du couvercle, 1 mm en retrait des bords, en évitant les trous de vis.
3. Colle-le sur le couvercle, retire la protection, presse le couvercle dans l'angle pendant 30 s.
4. Attends avant de clipser le boîtier : le VHB atteint environ la moitié de sa tenue après 20 min et 90 % après 24 h.

### C11. Fermer

1. Présente le boîtier sous le couvercle, ses deux faces arrière contre les murs.
2. Pousse-le droit vers le haut jusqu'au clic sur les deux jupes du couvercle.

<img src="../img/bedroom-corner/down_closing.png" width="760" alt="Boîtier poussé sur le couvercle">

Le câble descend droit dans l'angle vertical. Fixe-le le long de cette arête tous les 20 à 30 cm.

### C12. ESPHome et calibration

- Avec une S2 mini : fichier prêt à flasher [`esphome/bedroom-s2.yaml`](../../esphome/bedroom-s2.yaml), radar sur GPIO18 / GPIO16.
- Avec le boîtier fond de couloir à la place : son [`esphome/hallway-end.yaml`](../../esphome/hallway-end.yaml) a déjà les blocs satellite (D0 / D1). Voir le guide [fond de couloir, version B](hallway-end.md#b--avec-un-satellite-de-chambre).
- Premier flash, réglages exposés et calibration pas à pas : [firmware et calibration](esphome.md).
- Pour te faire aider par une IA : [ai-setup.md](ai-setup.md).

Côté ESP, un UART par radar.

```yaml
uart:
  id: uart_chambre
  rx_pin: GPIOXX        # <- TX du LD2410C (jaune)
  tx_pin: GPIOYY        # -> RX du LD2410C (blanc)
  baud_rate: 256000
  parity: NONE
  stop_bits: 1

ld2410:
  uart_id: uart_chambre

binary_sensor:
  - platform: ld2410
    has_target:
      name: Présence chambre
    has_moving_target:
      name: Chambre cible en mouvement
    has_still_target:
      name: Chambre cible immobile

sensor:
  - platform: ld2410
    detection_distance:
      name: Chambre distance de détection

switch:
  - platform: ld2410
    engineering_mode:
      name: Chambre mode ingénieur
    bluetooth:
      name: Chambre bluetooth radar
```

- Si tu as le choix, prends l'angle le plus proche du lit.
- Calibre pièce vide, avant de régler le délai : avec les seuils des portes (`g0` à `g8`, `move_threshold` et `still_threshold`, 0,75 m par porte) ou avec l'appli HLKRadarTool en Bluetooth.
- Une fois calibré, coupe le Bluetooth du radar (interrupteur ci-dessus) : son mot de passe par défaut est public.

<details>
<summary><b>UART, câble long et portée du radar</b></summary>

- Le XIAO ESP32-S3 a trois UART, le S2 mini deux (le logger reste sur l'USB dans les deux cas).
- Le 30 AWG fait environ 0,34 Ω par mètre et par fil. Le LD2410C consomme environ 80 mA : sur 3 m de câble, la chute est d'environ 0,15 V (aller et retour), sans souci en 5 V. Au-delà de 5 m, mesure la tension au radar ou prends un câble plus gros.
- 256000 bauds passent sur 2 à 3 m de câble non blindé. Si le radar décroche sur une plus grande longueur, baisse son débit (sélecteur `baud_rate` de la plateforme `ld2410`), puis le bloc `uart` pour qu'il corresponde, et réinstalle.
- Pour un plafond à 2,5 m, l'axe touche le sol à ~3,5 m de l'angle. Le LD2410C voit un mouvement jusqu'à 6 m, une personne immobile plutôt à moins de 4 m.
- Le cône déborde aussi sur les murs et le plafond tout proches : c'est pour cela qu'on calibre pièce vide.

</details>

### C13. Démonter

1. Glisse un petit tournevis plat dans la fente au milieu du bord haut de la face radar, contre le couvercle.
2. Tire le boîtier vers le bas. Le couvercle reste au plafond.

Si le couvercle est collé, tiens-le de l'autre main pendant que tu tires : le levier tire sur l'adhésif.

---

## Modifier le modèle

Les sources sont dans [`enclosures/bedroom-corner/src`](../../enclosures/bedroom-corner/src) (CadQuery 2.x). Les paramètres sont en tête de `gen_corner.py`.

<details>
<summary><b>Paramètres</b></summary>

| Paramètre | Défaut | Rôle |
|---|---|---|
| `cable_d` | 2.5 | diamètre du câble (mm) |
| `cable_inset` | 0.6 | retrait de la gorge par rapport aux faces côté murs : la gaine reste dans le contour du boîtier |
| `entry_clr` | 0.2 | trou de la paroi d'extrémité (rayon + 0,2) : la gaine entre librement |
| `seat_clr` | 0.15 | logement rond autour de la gaine (rayon + 0,15) |
| `stop_t` | 1.2 | épaisseur de la butée au fond du logement |
| `core_slot` | 1.9 | fente de la butée, pour les fils seulement |
| `jacket_in` | 5.0 | longueur de gaine à l'intérieur, après la paroi d'extrémité |
| `core_relief` | 3.0 | place libre après la butée, où les fils se plient |
| `guides` | True | guides des fils (False : sans) |
| `comb_slot` / `comb_pitch` | 0.75 / 1.55 | peigne de sortie (A, B) : largeur des fentes, pas |
| `comb_y` | 2.7 | place entre la paroi et le peigne, où les fils s'écartent |
| `fin_w` / `fin_gap` | 1.2 / 1.6 | lames du couvercle (A, B) : épaisseur, distance au dos du radar |
| `rail_slot` / `rail_h` | 0.9 / 5.5 | peigne du bord bas du cadre (C) : largeur des fentes, hauteur |
| `tilt` | 35.26 | axe du radar sous l'horizontale (de 25 à 45°, ça s'imprime sans support) |
| `clr_len` | 0.3 | logement du radar, jeu à chaque bout du côté de 22 mm (`clr` 0,15 sur le côté de 16 mm) |
| `ceil_round` / `vert_round` | 3.0 / 0 | rayon des arêtes contre le plafond (avec un méplat à 45° près du plafond, pour l'impression) / de l'arête verticale (0 : vive) |
| `snap_gap` / `snap_h` | 0.10 / 0.36 | jupes du couvercle : jeu avec la paroi, hauteur du bourrelet dans sa rainure de 0,4 mm |
| `screws_xy` | (6, 20), (20, 6) | position des vis dans le couvercle |

</details>

<details>
<summary><b>Commandes et contrôles passés</b></summary>

```
python export.py <dossier de sortie>                          # STL + STEP
python check.py <HLK-LD2410C.step> <dossier temporaire>       # contrôles d'ajustement (modèle 3D du radar non fourni)
python ../../../tools/guide/build_bedroom.py <dossier scènes> # scènes du guide + longueurs de fils (wires.json)
```

Les longueurs du bout de câble viennent de `wires.json` : si tu modifies le modèle, régénère les scènes et reprends les nouvelles longueurs.

Contrôles passés sur cette version, pour les trois sorties de câble :

- aucune interférence entre le boîtier, le couvercle, le radar et ses fils ;
- chaque fil au fond de sa fente dans le peigne (0,05 mm de jeu de chaque côté), ailleurs à distance du boîtier, et jamais dans un autre fil (chaque image est contrôlée : aucun objet dans un autre) ;
- le radar passe à 0,5 mm au moins des peignes en glissant dans son cadre ;
- les lames du couvercle à 1,3 mm du dos du radar ;
- la gaine entre sans toucher la paroi d'extrémité ni son logement, bute sur sa butée et reste à l'intérieur des faces côté murs ;
- le couvercle repose sur le bord du boîtier (enfoncé de 0,05 mm de plus, il le touche déjà), et en retirant le boîtier, seuls les bourrelets des jupes frottent ;
- le point de colle ne touche pas le couvercle et reste à l'intérieur des faces arrière ;
- maillages fermés, une seule pièce chacun ;
- pas de surplomb à plus de 45° hors des petites lèvres et nervures, et les guides n'ajoutent aucun point d'impression qui démarre dans le vide ;
- le radar à 3,5 mm des deux murs.

</details>
