# Satellite d'entrée de couloir (HLK-LD2450)

[English](../en/hallway-satellite.md) · [Retour à l'accueil](../../README.fr.md)

Un radar HLK-LD2450 seul, au mur au-dessus du chambranle de la porte d'entrée, qui regarde le couloir. Il n'a pas d'ESP : un câble 4 fils de 2,5 mm le relie au [boîtier du WC](wc.md) (version B), dont le XIAO le lit. La face radar est inclinée de 15° vers le bas. Le LD2450 suit jusqu'à trois personnes à la fois (position X / Y), jusqu'à 6 m, sur ±60°.

<img src="../img/hallway-satellite/right_installed.png" width="760" alt="Satellite au mur au-dessus du chambranle, câble qui part à droite">

| Le long du mur | Hauteur | Saillie bas / haut |
|---|---|---|
| 49,5 mm | 22,0 mm | 8,0 / 13,9 mm |

## En bref

| Niveau | Montage | Budget indicatif | Savoir-faire |
|---|---|---|---|
| intermédiaire | ~1 h 30, hors impression | 6 à 10 € de radar, plus le câble 4 fils ; il est lu par le [boîtier du WC](wc.md), version B | retirer une barrette 2 × 4, dénuder et souder du fil 30 AWG, couper à ±1 mm, poser un point de colle chaude |

Jamais soudé ? [Bien débuter](basics.md) · Imprimer : [guide d'impression](printing.md) · Flasher et calibrer : [firmware et calibration](esphome.md)

## Choisis ta version maintenant

Le câble sort du boîtier à droite ou à gauche, vu du couloir, face au boîtier. Prends le côté où il part vers le WC. Choisis avant d'imprimer : le boîtier **et** le couvercle mural changent selon la version.

| A · câble à droite | B · câble à gauche |
|---|---|
| <img src="../img/hallway-satellite/right_installed.png" width="360"> | <img src="../img/hallway-satellite/left_installed.png" width="360"> |
| `stl/right/` | `stl/left/` |

En B, le boîtier est le reflet de A. Une carte ne se retourne pas en miroir : le radar y est donc tourné d'un demi-tour dans son plan, trous toujours du côté du câble. Seul le signe de ses X change (étape [B13](#b13-esphome)).

Chaque version ci-dessous est un guide complet. Va à la tienne et suis-la jusqu'au bout.

- [A · câble à droite](#a--câble-à-droite)
- [B · câble à gauche](#b--câble-à-gauche)
- [Modifier le modèle](#modifier-le-modèle) (les deux)

## L'ordre, et pourquoi

1. Soude d'abord, sur la table. La barrette du radar part, le câble se soude directement dans ses trous.
2. Mets le radar dans son cadre. La gaine pend par le dos.
3. Pose la gaine dans son logement, couche chaque paire de fils dans sa fente du peigne, puis colle la gaine.
4. Fixe le couvercle au mur et clipse le boîtier dessus.

<details>
<summary><b>Pourquoi cet ordre</b></summary>

Les fils sont courts : ils ont juste la marge qu'il faut pour poser la gaine et la coller une fois le radar en place. À la fermeture, les lames du couvercle tiennent chaque paire dans son canal jusqu'au radar.

</details>

Ce bout du câble se fait quand tu veux : son logement est ouvert côté mur, il n'y a rien à enfiler. L'autre bout, au WC, s'enfile dans son presse-câble avant d'être soudé ([guide du WC, étape B6](wc.md#b6-enfiler-le-câble-du-couloir)).

---

## A · câble à droite

1. [Pièces et outils](#a1-pièces-et-outils)
2. [Impression](#a2-impression)
3. [Retirer la barrette](#a3-retirer-la-barrette)
4. [Repérer les pastilles](#a4-repérer-les-pastilles)
5. [Préparer le bout du câble](#a5-préparer-le-bout-du-câble)
6. [Souder les fils](#a6-souder-les-fils)
7. [Préformer les fils](#a7-préformer-les-fils)
8. [Test sur table](#a8-test-sur-table)
9. [Radar dans son cadre](#a9-radar-dans-son-cadre)
10. [Câble dans son logement](#a10-câble-dans-son-logement)
11. [Fixer le couvercle au mur](#a11-fixer-le-couvercle-au-mur)
12. [Fermer](#a12-fermer)
13. [ESPHome](#a13-esphome)
14. [Démonter](#a14-démonter)

### A1. Pièces et outils

<img src="../img/hallway-satellite/parts.png" width="760" alt="Boîtier, couvercle mural, LD2450, câble et deux vis">

| Qté | Pièce | Remarques |
|---|---|---|
| 1 | Boîtier | `stl/right/body.stl` |
| 1 | Couvercle mural | `stl/right/wall-plate.stl` |
| 1 | HLK-LD2450 | 44 × 15 mm, 5 V (~120 mA), UART 256000 bauds |
| 1 | Câble UL2464, 4 × 30 AWG, Ø 2,5 mm | du boîtier du WC jusqu'ici ; fils de 7 brins de 0,10 mm, environ 0,65 mm avec l'isolant |
| 2 | Vis à tête fraisée Ø 3 mm, ~16 mm, et chevilles | ou, sans percer : mousse adhésive double face de 1 mm au plus (type 3M VHB) |
| | Colle chaude | un point dans le boîtier, pour bloquer la gaine |
| | Clips ou points de colle | pour tenir le câble le long du mur |

Outils : fer à panne fine, pistolet à colle chaude (basse température si possible), étain, tresse ou pompe à dessouder, pince coupante à ras, pince à dénuder qui descend jusqu'au 30 AWG, cutter, réglet, brucelles, multimètre, petit tournevis plat, perceuse si tu visses, alcool isopropylique si tu colles.

Mesure ton câble au pied à coulisse : le boîtier est dessiné pour 2,5 mm et pince la gaine de 0,2 mm. Pour un autre diamètre, voir [Modifier le modèle](#modifier-le-modèle).

Couleurs utilisées dans ce guide, les mêmes que dans celui du WC :

| Fil | Pastille du LD2450 | Va sur le XIAO du WC à |
|---|---|---|
| rouge | 5V | 5V (demi-trou) |
| noir | GND | GND (demi-trou) |
| jaune | TX | D7 (GPIO44) |
| blanc | RX | D8 (GPIO7) |

### A2. Impression

<img src="../img/hallway-satellite/print.png" width="760" alt="Boîtier face radar en bas, couvercle face mur en bas">

- **Boîtier** : le STL est déjà orienté, face radar à plat sur le plateau. Pas de supports.
- **Couvercle mural** : face mur sur le plateau (tel qu'exporté).
- **Matière** : PLA ou PETG uni. Ni silk, ni métallisé, ni chargé carbone : ils atténuent le radar.
- **Réglages** : couches de 0,2 mm, 3 périmètres. Le radôme de 0,8 mm devant les antennes doit sortir plein.
- `body_open-window.stl` laisse les antennes à nu. Ne l'utilise que si la détection déçoit avec le boîtier normal.

<details>
<summary><b>Pourquoi cette orientation</b></summary>

Face radar sur le plateau, le radôme fait les premières couches, bien lisses. Le bloc du logement de câble et le peigne de sortie ont leur face avant inclinée exprès : ils s'impriment sans supports. Les trois lames du couvercle s'impriment tout droit.

</details>

### A3. Retirer la barrette

<img src="../img/common/ld2450_desolder.png" width="760" alt="Barrette 2 × 4 retirée de la carte">

La barrette est trop haute pour le boîtier. Le câble se soude directement dans les trous.

1. Retire la barrette 2 × 4 (pas de 2,0 mm) à la tresse ou à la pompe, une rangée à la fois. Ne tire pas une broche avant que son étain soit liquide.
2. Dégage les huit trous. Chacun doit être ouvert : le cuivre de 0,3 mm d'un fil 30 AWG doit passer sans forcer.

### A4. Repérer les pastilles

<img src="../img/common/ld2450_pads.png" width="760" alt="Dos du LD2450 : 5V, 3V3, PA9, GND dans la colonne intérieure, RX, TX, DP, DM dans l'extérieure">

Pose la carte dos vers le haut, trous à droite.

- Colonne intérieure : **5V**, 3V3, PA9, **GND**.
- Colonne extérieure : **RX**, **TX**, DP, DM.

Seules les quatre en gras servent. Vérifie avec la sérigraphie de ta carte.

### A5. Préparer le bout du câble

Coupe chaque fil à la longueur de la ligne **À couper** du tableau. Tout se mesure depuis le bout de la gaine, à ±1 mm.

| | 5V (rouge) | GND (noir) | RX (blanc) | TX (jaune) |
|---|---|---|---|---|
| Longueur juste, du bout de la gaine au dos de la carte | 12 mm | 19 mm | 9,5 mm | 12,2 mm |
| Marge conseillée | +3 mm | +3 mm | +3 mm | +3 mm |
| **À couper**, 2,5 mm dénudés compris | **18 mm** | **25 mm** | **15 mm** | **18 mm** |

Gaine à retirer : **25 mm**.

1. Retire la gaine sur la longueur indiquée.
2. Coupe chaque fil à sa longueur.
3. Dénude 2,5 mm au bout de chaque fil, torsade les 7 brins, étame légèrement.

Le 30 AWG est fragile : un brin entaillé casse au premier pli. Prends le cran 30 AWG de la pince, ou incise l'isolant tout autour au cutter sans appuyer, puis tire.

<img src="../img/hallway-satellite/right_cable.png" width="760" alt="Bout de câble : gaine 25 mm, fils de 15 à 25 mm">

<details>
<summary><b>Pourquoi ces longueurs</b></summary>

Chaque fil a une **longueur juste** : son chemin dans le boîtier, du bout de la gaine jusqu'au dos de la carte, mesuré sur le modèle (9,5 à 19 mm). C'est ce qu'il faudrait pour un montage parfait. La **marge conseillée** s'y ajoute : elle sert à poser la gaine dans son logement une fois le radar en place (étape A10). Les 2,5 mm dénudés viennent en plus.

- Avec moins de +2 mm de marge, la gaine n'atteint plus son logement une fois le radar en place.
- De +2 à +4 mm, la simulation des fils (tiges élastiques, fils couchés dans le peigne, couvercle fermé pas à pas) ne pince aucun fil. Avec la marge poussée vers le haut comme à l'étape A10, les fils ne touchent rien en fermant. La marge de +3 mm est au milieu : coupée à ±1 mm, elle reste dans cette plage.

</details>

### A6. Souder les fils

<img src="../img/common/ld2450_through_hole.png" width="760" alt="Fil passé par le dos, soudé côté antennes, coupé à ras">

1. Passe chaque fil dans son trou **par le dos** (côté composants), jusqu'à ce que l'isolant touche la carte : rouge dans 5V, noir dans GND, jaune dans TX, blanc dans RX.
2. Retourne la carte. Soude côté antennes avec peu d'étain : un petit cône plat.
3. Coupe les queues à ras. Pas plus de 0,8 mm ne doit dépasser : le radôme a un creux de 1,0 mm devant la carte, pas plus.
4. Multimètre : pas de court-circuit entre 5V et GND, et chaque fil passe de sa pastille à l'autre bout du câble.

### A7. Préformer les fils

Plie les fils maintenant, sur la table, dans la forme qu'ils auront dans le boîtier. Reproduis l'image. Plie chaque fil une seule fois, à la brucelle : les brins du 30 AWG cassent si tu les plies dans un sens puis dans l'autre.

<img src="../img/hallway-satellite/right_soldered.png" width="760" alt="Fils qui sortent du dos et rejoignent la gaine en courbe, côté de la rangée 5V / RX">

- Chaque fil sort droit du dos de la carte sur 1 à 2 mm, puis fait une courbe douce jusqu'à la gaine.
- La gaine longe la carte, à environ 5 mm derrière son dos, sous le grand côté le plus proche de la rangée 5V / RX. Elle part au-delà du bout où sont les trous.
- Pas besoin d'être précis : chaque paire se couche ensuite dans sa fente du peigne (étape A10).

### A8. Test sur table

Conseillé avant de fermer quoi que ce soit. À faire si le boîtier du WC est déjà câblé ([son guide](wc.md), version B) :

1. Branche le XIAO du WC en USB.
2. Flashe [esphome/wc.yaml](../../esphome/wc.yaml).
3. Bouge devant le radar : le LD2450 doit voir une cible.

Un radar muet, c'est presque toujours TX et RX inversés.

### A9. Radar dans son cadre

Le radar entre avant la gaine : une fois la gaine dans son logement, les fils sont trop courts pour qu'il passe.

1. Tiens le radar antennes contre le radôme, composants vers toi, **trous du côté du câble**. La gaine pend par le dos ouvert.
2. Amène-le par le dos, droit vers la face radar.
3. Engage d'abord le bout du connecteur blanc sous les deux petites lèvres du cadre.
4. Appuie sur l'autre bout pour l'enfoncer dans son cadre. Les nervures des grands côtés le tiennent.

<img src="../img/hallway-satellite/right_insert.png" width="760" alt="Radar qui entre dans son cadre, gaine qui pend par le dos">

### A10. Câble dans son logement

Tiens le boîtier dos vers toi (le côté mur est ouvert). Le logement du câble est dans le coin du bas, à droite vu de face, donc à gauche quand tu regardes le dos. Tu y trouves, dans l'ordre :

- une gorge ronde, ouverte vers le mur ;
- une butée percée d'une fente ;
- le peigne de sortie, une barrette à deux fentes.

Tout est ouvert côté mur : la gaine et les fils se posent de côté.

1. **La gaine dans sa gorge.** Présente la gaine juste derrière sa gorge, bout de gaine contre la butée. Enfonce-la dans la gorge par le côté mur : elle se clipse. Les quatre fils passent dans la fente de la butée.

<img src="../img/hallway-satellite/right_seat_in.png" width="760" alt="Radar en place, gaine enfoncée dans son logement par le côté mur">

2. **Les fils dans le peigne.** Couche chaque paire dans sa fente, par le côté mur :
   - RX et TX (blanc, jaune) dans la fente côté butée ;
   - 5V et GND (rouge, noir) dans l'autre.

   Chaque fente tient deux fils l'un derrière l'autre : celui de la pastille la plus basse au fond (RX, 5V), l'autre côté mur. Sous la barrette, les fils vont de la butée à leur fente le long du fond.

<img src="../img/hallway-satellite/right_comb.png" width="760" alt="Vu du dos : chaque paire couchée dans sa fente du peigne, par le côté mur">

3. **La marge, au-dessus du peigne.**
   - Tire doucement chaque fil par sa partie au-dessus de la barrette, vers ses trous. Aucun ne doit faire boucle sous la barrette.
   - Pousse la marge vers le haut, dans le canal de sa colonne. Chaque fil fait une boucle douce au-dessus de ses trous, comme sur l'image.
   - Vérifie qu'aucun fil ne dépasse du plan du dos de plus de quelques dixièmes de millimètre : le couvercle les repousse en fermant.

<img src="../img/hallway-satellite/right_routed.png" width="760" alt="Vu du dos : chaque paire dans sa fente, la marge en boucle douce au-dessus des trous">

4. **Point de colle chaude** côté mur, là où la gaine touche la butée, au-dessus et au-dessous de la fente, 2 mm de diamètre en tout.
   - Garde-le dans le plan du dos. Essuie ce qui dépasse : le dos se plaque au mur.
   - Ne pose pas la buse sur le plastique.
   - Laisse refroidir une minute.

<img src="../img/hallway-satellite/right_glue.png" width="760" alt="Points de colle côté mur, là où la gaine touche la butée">

<details>
<summary><b>Pourquoi ces gestes</b></summary>

- La gaine se clipse dans la paroi d'extrémité, qui la pince de 0,2 mm. La fente de la butée ne laisse pas passer la gaine : le bout de gaine est toujours au même endroit, 3 mm après la paroi d'extrémité.
- Une boucle de fil sous la barrette se coincerait contre le mur, derrière les autres fils. La marge reste donc au-dessus, dans le canal de sa colonne. La boucle douce de l'image est la forme calculée.
- Le point de colle lie la gaine au boîtier : si on tire sur le câble, l'effort s'arrête là, jamais aux soudures.

</details>

### A11. Fixer le couvercle au mur

<img src="../img/hallway-satellite/right_plate.png" width="760" alt="Couvercle au mur, encoche en bas à droite">

L'encoche du couvercle va en bas, du côté du câble : le bloc du logement de câble vient s'y loger. Les trois lames sont juste au-dessus.

Pose le couvercle assez haut pour que tout reste au-dessus du chambranle :

- le bas du boîtier descendra 1,7 mm sous le bord bas du couvercle ;
- le câble passe 1,1 mm au-dessus du bas du boîtier.

Fixe-le avec des vis ou avec de l'adhésif. C'est le même couvercle dans les deux cas.

**Avec des vis** (il faut percer ; tient quel que soit le nombre de démontages)

<img src="../img/hallway-satellite/plate_screws.png" width="760" alt="Couvercle vissé au mur">

1. Marque les deux trous à travers le couvercle.
2. Perce et pose les chevilles.
3. Visse avec des vis à tête fraisée Ø 3 mm, têtes à ras du couvercle.

**Avec de l'adhésif double face** (sans percer)

<img src="../img/hallway-satellite/plate_tape.png" width="760" alt="Mousse adhésive sur la face mur du couvercle, protection en cours de retrait">

1. Nettoie le mur à l'alcool isopropylique, laisse sécher. Sur un mur peint, essaie d'abord l'adhésif à un endroit caché : certaines peintures partent avec.
2. Découpe un morceau de mousse adhésive **de 1 mm d'épaisseur au plus** à la forme de la face mur du couvercle, 1 mm en retrait des bords, en évitant l'encoche et les trous de vis.
3. Colle-le sur le couvercle, retire la protection, presse le couvercle au mur pendant 30 s.
4. Attends avant de clipser le boîtier : le VHB atteint environ la moitié de sa tenue après 20 min et 90 % après 24 h.

Un adhésif plus épais décolle le boîtier du mur : la gaine n'y serait plus plaquée.

### A12. Fermer

Présente le boîtier devant le couvercle, dos contre le mur, câble le long du mur. Pousse-le droit vers le mur jusqu'au clic (une nervure en haut, une en bas).

<img src="../img/hallway-satellite/right_closing.png" width="760" alt="Boîtier poussé sur le couvercle">

Pousse droit, sans forcer. Si le boîtier ne va pas jusqu'au clic, un fil est pris : retire le boîtier et refais l'étape A10.3.

<img src="../img/hallway-satellite/right_fins.png" width="760" alt="Fermé, couvercle masqué sauf ses lames : chaque paire dans son canal, de la barrette à ses trous">

<details>
<summary><b>Comment le couvercle guide les fils</b></summary>

Les trois lames du couvercle arrivent derrière les fils : chaque paire monte dans son canal, entre deux lames, le couvercle derrière, le dos du radar devant. Côté câble, la lame est pleine jusqu'au bout du couvercle : aucun fil ne peut partir de ce côté. Les pointes des lames s'arrêtent à 0,9 mm du dos du radar, un peu plus qu'un fil : un fil qui se retrouverait sous une pointe y passe sans être pincé. La fermeture simulée pas à pas ne coince aucun fil.

</details>

Fixe ensuite le câble le long du mur ou du chambranle tous les 20 à 30 cm.

### A13. ESPHome

Fichier prêt à flasher, premier flash, réglages exposés et calibration pas à pas : [firmware et calibration](esphome.md). Pour te faire aider par une IA : [ai-setup.md](ai-setup.md).

Le satellite est lu par le XIAO du boîtier du WC : [esphome/wc.yaml](../../esphome/wc.yaml), lignes marquées `satellite version only`.

```yaml
uart:
  - id: uart_ld2450
    rx_pin: GPIO44     # D7 <- TX du LD2450 (jaune)
    tx_pin: GPIO7      # D8 -> RX du LD2450 (blanc)
    baud_rate: 256000
    parity: NONE
    stop_bits: 1

ld2450:
  uart_id: uart_ld2450

sensor:
  - platform: ld2450
    target_count:
      name: Hallway entrance target count
    target_1:
      x:
        name: Hallway entrance target 1 X
      y:
        name: Hallway entrance target 1 Y
```

- La plateforme `ld2450` donne la présence, le nombre de cibles et le X / Y de chaque cible (en mm, depuis le radar) : c'est ce qu'il faut à une carte de plan dans Home Assistant. L'exemple complet déclare les trois cibles.
- Garde le logger sur l'USB (`hardware_uart: USB_SERIAL_JTAG`) : GPIO44 est le RX du satellite.
- Câble de plus de 3 m : mesure la tension aux bornes du radar en marche. S'il redémarre ou décroche, raccourcis le câble ou prends des fils plus gros.
- 256000 bauds passent sur 2 à 3 m de câble non blindé. Si les cibles décrochent sur une plus grande longueur, baisse le débit du radar (sélecteur `baud_rate` de la plateforme `ld2450`). Règle ensuite le bloc `uart` pour qu'il corresponde, puis réinstalle.
- Coupe le Bluetooth du radar une fois que tout marche (interrupteur dans l'exemple) : son mot de passe par défaut est public.

<details>
<summary><b>Chute de tension et portée</b></summary>

- Le LD2450 consomme environ 120 mA (alimentation de 200 mA au moins demandée). Le 30 AWG fait environ 0,34 Ω par mètre et par fil : la chute, aller et retour, est d'environ 0,08 V par mètre de câble, soit 0,25 V sur 3 m et 0,4 V sur 5 m.
- Sur un chambranle vers 2,1 m, l'axe touche le sol à environ 8 m ; le faisceau (±35° en hauteur) voit le sol à partir de 1,8 m environ, et le LD2450 suit jusqu'à 6 m.

</details>

### A14. Démonter

1. Glisse un petit tournevis plat dans la fente en bas du dos, entre le boîtier et le couvercle, du côté opposé au câble.
2. Fais levier pour dégager le boîtier. Le couvercle reste au mur.

Si le couvercle est collé, tiens-le de l'autre main : le levier tire sur l'adhésif.

---

## B · câble à gauche

1. [Pièces et outils](#b1-pièces-et-outils)
2. [Impression](#b2-impression)
3. [Retirer la barrette](#b3-retirer-la-barrette)
4. [Repérer les pastilles](#b4-repérer-les-pastilles)
5. [Préparer le bout du câble](#b5-préparer-le-bout-du-câble)
6. [Souder les fils](#b6-souder-les-fils)
7. [Préformer les fils](#b7-préformer-les-fils)
8. [Test sur table](#b8-test-sur-table)
9. [Radar dans son cadre](#b9-radar-dans-son-cadre)
10. [Câble dans son logement](#b10-câble-dans-son-logement)
11. [Fixer le couvercle au mur](#b11-fixer-le-couvercle-au-mur)
12. [Fermer](#b12-fermer)
13. [ESPHome](#b13-esphome)
14. [Démonter](#b14-démonter)

### B1. Pièces et outils

<img src="../img/hallway-satellite/parts.png" width="760" alt="Boîtier, couvercle mural, LD2450, câble et deux vis">

| Qté | Pièce | Remarques |
|---|---|---|
| 1 | Boîtier | `stl/left/body.stl` |
| 1 | Couvercle mural | `stl/left/wall-plate.stl` |
| 1 | HLK-LD2450 | 44 × 15 mm, 5 V (~120 mA), UART 256000 bauds |
| 1 | Câble UL2464, 4 × 30 AWG, Ø 2,5 mm | du boîtier du WC jusqu'ici ; fils de 7 brins de 0,10 mm, environ 0,65 mm avec l'isolant |
| 2 | Vis à tête fraisée Ø 3 mm, ~16 mm, et chevilles | ou, sans percer : mousse adhésive double face de 1 mm au plus (type 3M VHB) |
| | Colle chaude | un point dans le boîtier, pour bloquer la gaine |
| | Clips ou points de colle | pour tenir le câble le long du mur |

Outils : fer à panne fine, pistolet à colle chaude (basse température si possible), étain, tresse ou pompe à dessouder, pince coupante à ras, pince à dénuder qui descend jusqu'au 30 AWG, cutter, réglet, brucelles, multimètre, petit tournevis plat, perceuse si tu visses, alcool isopropylique si tu colles.

Mesure ton câble au pied à coulisse : le boîtier est dessiné pour 2,5 mm et pince la gaine de 0,2 mm. Pour un autre diamètre, voir [Modifier le modèle](#modifier-le-modèle).

Couleurs utilisées dans ce guide, les mêmes que dans celui du WC :

| Fil | Pastille du LD2450 | Va sur le XIAO du WC à |
|---|---|---|
| rouge | 5V | 5V (demi-trou) |
| noir | GND | GND (demi-trou) |
| jaune | TX | D7 (GPIO44) |
| blanc | RX | D8 (GPIO7) |

### B2. Impression

<img src="../img/hallway-satellite/print.png" width="760" alt="Boîtier face radar en bas, couvercle face mur en bas (version A ; B en est le reflet)">

L'image montre la version A ; tes pièces en sont le reflet.

- **Boîtier** : le STL est déjà orienté, face radar à plat sur le plateau. Pas de supports.
- **Couvercle mural** : face mur sur le plateau (tel qu'exporté).
- **Matière** : PLA ou PETG uni. Ni silk, ni métallisé, ni chargé carbone : ils atténuent le radar.
- **Réglages** : couches de 0,2 mm, 3 périmètres. Le radôme de 0,8 mm devant les antennes doit sortir plein.
- `body_open-window.stl` laisse les antennes à nu. Ne l'utilise que si la détection déçoit avec le boîtier normal.

<details>
<summary><b>Pourquoi cette orientation</b></summary>

Face radar sur le plateau, le radôme fait les premières couches, bien lisses. Le bloc du logement de câble et le peigne de sortie ont leur face avant inclinée exprès : ils s'impriment sans supports. Les trois lames du couvercle s'impriment tout droit.

</details>

### B3. Retirer la barrette

<img src="../img/common/ld2450_desolder.png" width="760" alt="Barrette 2 × 4 retirée de la carte">

La barrette est trop haute pour le boîtier. Le câble se soude directement dans les trous.

1. Retire la barrette 2 × 4 (pas de 2,0 mm) à la tresse ou à la pompe, une rangée à la fois. Ne tire pas une broche avant que son étain soit liquide.
2. Dégage les huit trous. Chacun doit être ouvert : le cuivre de 0,3 mm d'un fil 30 AWG doit passer sans forcer.

### B4. Repérer les pastilles

<img src="../img/common/ld2450_pads.png" width="760" alt="Dos du LD2450 : 5V, 3V3, PA9, GND dans la colonne intérieure, RX, TX, DP, DM dans l'extérieure">

Pose la carte dos vers le haut, trous à droite.

- Colonne intérieure : **5V**, 3V3, PA9, **GND**.
- Colonne extérieure : **RX**, **TX**, DP, DM.

Seules les quatre en gras servent. Vérifie avec la sérigraphie de ta carte.

### B5. Préparer le bout du câble

Coupe chaque fil à la longueur de la ligne **À couper** du tableau. Tout se mesure depuis le bout de la gaine, à ±1 mm.

| | 5V (rouge) | GND (noir) | RX (blanc) | TX (jaune) |
|---|---|---|---|---|
| Longueur juste, du bout de la gaine au dos de la carte | 20 mm | 13 mm | 17,2 mm | 14,5 mm |
| Marge conseillée | +3 mm | +3 mm | +3 mm | +3 mm |
| **À couper**, 2,5 mm dénudés compris | **26 mm** | **19 mm** | **23 mm** | **20 mm** |

Gaine à retirer : **26 mm**.

1. Retire la gaine sur la longueur indiquée.
2. Coupe chaque fil à sa longueur.
3. Dénude 2,5 mm au bout de chaque fil, torsade les 7 brins, étame légèrement.

Le 30 AWG est fragile : un brin entaillé casse au premier pli. Prends le cran 30 AWG de la pince, ou incise l'isolant tout autour au cutter sans appuyer, puis tire.

<img src="../img/hallway-satellite/left_cable.png" width="760" alt="Bout de câble : gaine 26 mm, fils de 19 à 26 mm">

<details>
<summary><b>Pourquoi ces longueurs</b></summary>

Chaque fil a une **longueur juste** : son chemin dans le boîtier, du bout de la gaine jusqu'au dos de la carte, mesuré sur le modèle (13 à 20 mm). C'est ce qu'il faudrait pour un montage parfait. La **marge conseillée** s'y ajoute : elle sert à poser la gaine dans son logement une fois le radar en place (étape B10). Les 2,5 mm dénudés viennent en plus.

- Avec moins de +1,5 mm de marge, la gaine n'atteint plus son logement une fois le radar en place.
- De +2 à +4 mm, la simulation des fils (tiges élastiques, fils couchés dans le peigne, couvercle fermé pas à pas) ne pince aucun fil. Avec la marge poussée vers le haut comme à l'étape B10, les fils ne touchent rien en fermant. La marge de +3 mm est au milieu : coupée à ±1 mm, elle reste dans cette plage.

</details>

### B6. Souder les fils

<img src="../img/common/ld2450_through_hole.png" width="760" alt="Fil passé par le dos, soudé côté antennes, coupé à ras">

1. Passe chaque fil dans son trou **par le dos** (côté composants), jusqu'à ce que l'isolant touche la carte : rouge dans 5V, noir dans GND, jaune dans TX, blanc dans RX.
2. Retourne la carte. Soude côté antennes avec peu d'étain : un petit cône plat.
3. Coupe les queues à ras. Pas plus de 0,8 mm ne doit dépasser : le radôme a un creux de 1,0 mm devant la carte, pas plus.
4. Multimètre : pas de court-circuit entre 5V et GND, et chaque fil passe de sa pastille à l'autre bout du câble.

### B7. Préformer les fils

Plie les fils maintenant, sur la table, dans la forme qu'ils auront dans le boîtier. Reproduis l'image. Plie chaque fil une seule fois, à la brucelle : les brins du 30 AWG cassent si tu les plies dans un sens puis dans l'autre.

<img src="../img/hallway-satellite/left_soldered.png" width="760" alt="Fils qui sortent du dos et rejoignent la gaine en courbe, côté de GND">

- Chaque fil sort droit du dos de la carte sur 1 à 2 mm, puis fait une courbe douce jusqu'à la gaine.
- La gaine longe la carte, à environ 5 mm derrière son dos, sous le grand côté le plus proche de GND (le côté opposé à celui de la version A). Elle part au-delà du bout où sont les trous.
- Pas besoin d'être précis : chaque paire se couche ensuite dans sa fente du peigne (étape B10).

### B8. Test sur table

Conseillé avant de fermer quoi que ce soit. À faire si le boîtier du WC est déjà câblé ([son guide](wc.md), version B) :

1. Branche le XIAO du WC en USB.
2. Flashe [esphome/wc.yaml](../../esphome/wc.yaml).
3. Bouge devant le radar : le LD2450 doit voir une cible.

Un radar muet, c'est presque toujours TX et RX inversés.

### B9. Radar dans son cadre

Le radar entre avant la gaine : une fois la gaine dans son logement, les fils sont trop courts pour qu'il passe.

1. Tiens le radar antennes contre le radôme, composants vers toi, **trous du côté du câble**. La gaine pend par le dos ouvert.
2. Amène-le par le dos, droit vers la face radar.
3. Engage d'abord le bout du connecteur blanc sous les deux petites lèvres du cadre.
4. Appuie sur l'autre bout pour l'enfoncer dans son cadre. Les nervures des grands côtés le tiennent.

<img src="../img/hallway-satellite/left_insert.png" width="760" alt="Radar qui entre dans son cadre, gaine qui pend par le dos">

### B10. Câble dans son logement

Tiens le boîtier dos vers toi (le côté mur est ouvert). Le logement du câble est dans le coin du bas, à gauche vu de face, donc à droite quand tu regardes le dos. Tu y trouves, dans l'ordre :

- une gorge ronde, ouverte vers le mur ;
- une butée percée d'une fente ;
- le peigne de sortie, une barrette à deux fentes.

Tout est ouvert côté mur : la gaine et les fils se posent de côté.

1. **La gaine dans sa gorge.** Présente la gaine juste derrière sa gorge, bout de gaine contre la butée. Enfonce-la dans la gorge par le côté mur : elle se clipse. Les quatre fils passent dans la fente de la butée.

<img src="../img/hallway-satellite/left_seat_in.png" width="760" alt="Radar en place, gaine enfoncée dans son logement par le côté mur">

2. **Les fils dans le peigne.** Couche chaque paire dans sa fente, par le côté mur :
   - RX et TX (blanc, jaune) dans la fente côté butée ;
   - 5V et GND (rouge, noir) dans l'autre.

   Chaque fente tient deux fils l'un derrière l'autre : celui de la pastille la plus basse au fond (TX, GND), l'autre côté mur. Sous la barrette, les fils vont de la butée à leur fente le long du fond.

<img src="../img/hallway-satellite/left_comb.png" width="760" alt="Vu du dos : chaque paire couchée dans sa fente du peigne, par le côté mur">

3. **La marge, au-dessus du peigne.**
   - Tire doucement chaque fil par sa partie au-dessus de la barrette, vers ses trous. Aucun ne doit faire boucle sous la barrette.
   - Pousse la marge vers le haut, dans le canal de sa colonne. Chaque fil fait une boucle douce au-dessus de ses trous, comme sur l'image.
   - Vérifie qu'aucun fil ne dépasse du plan du dos de plus de quelques dixièmes de millimètre : le couvercle les repousse en fermant.

<img src="../img/hallway-satellite/left_routed.png" width="760" alt="Vu du dos : chaque paire dans sa fente, la marge en boucle douce au-dessus des trous">

4. **Point de colle chaude** côté mur, là où la gaine touche la butée, au-dessus et au-dessous de la fente, 2 mm de diamètre en tout.
   - Garde-le dans le plan du dos. Essuie ce qui dépasse : le dos se plaque au mur.
   - Ne pose pas la buse sur le plastique.
   - Laisse refroidir une minute.

<img src="../img/hallway-satellite/left_glue.png" width="760" alt="Points de colle côté mur, là où la gaine touche la butée">

<details>
<summary><b>Pourquoi ces gestes</b></summary>

- La gaine se clipse dans la paroi d'extrémité, qui la pince de 0,2 mm. La fente de la butée ne laisse pas passer la gaine : le bout de gaine est toujours au même endroit, 3 mm après la paroi d'extrémité.
- Une boucle de fil sous la barrette se coincerait contre le mur, derrière les autres fils. La marge reste donc au-dessus, dans le canal de sa colonne. La boucle douce de l'image est la forme calculée.
- Le point de colle lie la gaine au boîtier : si on tire sur le câble, l'effort s'arrête là, jamais aux soudures.

</details>

### B11. Fixer le couvercle au mur

<img src="../img/hallway-satellite/left_plate.png" width="760" alt="Couvercle au mur, encoche en bas à gauche">

L'encoche du couvercle va en bas, du côté du câble : le bloc du logement de câble vient s'y loger. Les trois lames sont juste au-dessus.

Pose le couvercle assez haut pour que tout reste au-dessus du chambranle :

- le bas du boîtier descendra 1,7 mm sous le bord bas du couvercle ;
- le câble passe 1,1 mm au-dessus du bas du boîtier.

Fixe-le avec des vis ou avec de l'adhésif. C'est le même couvercle dans les deux cas. Les deux images suivantes montrent le couvercle de la version A ; le tien en est le reflet.

**Avec des vis** (il faut percer ; tient quel que soit le nombre de démontages)

<img src="../img/hallway-satellite/plate_screws.png" width="760" alt="Couvercle vissé au mur">

1. Marque les deux trous à travers le couvercle.
2. Perce et pose les chevilles.
3. Visse avec des vis à tête fraisée Ø 3 mm, têtes à ras du couvercle.

**Avec de l'adhésif double face** (sans percer)

<img src="../img/hallway-satellite/plate_tape.png" width="760" alt="Mousse adhésive sur la face mur du couvercle, protection en cours de retrait">

1. Nettoie le mur à l'alcool isopropylique, laisse sécher. Sur un mur peint, essaie d'abord l'adhésif à un endroit caché : certaines peintures partent avec.
2. Découpe un morceau de mousse adhésive **de 1 mm d'épaisseur au plus** à la forme de la face mur du couvercle, 1 mm en retrait des bords, en évitant l'encoche et les trous de vis.
3. Colle-le sur le couvercle, retire la protection, presse le couvercle au mur pendant 30 s.
4. Attends avant de clipser le boîtier : le VHB atteint environ la moitié de sa tenue après 20 min et 90 % après 24 h.

Un adhésif plus épais décolle le boîtier du mur : la gaine n'y serait plus plaquée.

### B12. Fermer

Présente le boîtier devant le couvercle, dos contre le mur, câble le long du mur. Pousse-le droit vers le mur jusqu'au clic (une nervure en haut, une en bas).

<img src="../img/hallway-satellite/left_closing.png" width="760" alt="Boîtier poussé sur le couvercle">

Pousse droit, sans forcer. Si le boîtier ne va pas jusqu'au clic, un fil est pris : retire le boîtier et refais l'étape B10.3.

<img src="../img/hallway-satellite/left_fins.png" width="760" alt="Fermé, couvercle masqué sauf ses lames : chaque paire dans son canal, de la barrette à ses trous">

<details>
<summary><b>Comment le couvercle guide les fils</b></summary>

Les trois lames du couvercle arrivent derrière les fils : chaque paire monte dans son canal, entre deux lames, le couvercle derrière, le dos du radar devant. Côté câble, la lame est pleine jusqu'au bout du couvercle : aucun fil ne peut partir de ce côté. Les pointes des lames s'arrêtent à 0,9 mm du dos du radar, un peu plus qu'un fil : un fil qui se retrouverait sous une pointe y passe sans être pincé. La fermeture simulée pas à pas ne coince aucun fil.

</details>

Fixe ensuite le câble le long du mur ou du chambranle tous les 20 à 30 cm.

### B13. ESPHome

Fichier prêt à flasher, premier flash, réglages exposés et calibration pas à pas : [firmware et calibration](esphome.md). Pour te faire aider par une IA : [ai-setup.md](ai-setup.md).

Le satellite est lu par le XIAO du boîtier du WC : [esphome/wc.yaml](../../esphome/wc.yaml), lignes marquées `satellite version only`.

```yaml
uart:
  - id: uart_ld2450
    rx_pin: GPIO44     # D7 <- TX du LD2450 (jaune)
    tx_pin: GPIO7      # D8 -> RX du LD2450 (blanc)
    baud_rate: 256000
    parity: NONE
    stop_bits: 1

ld2450:
  uart_id: uart_ld2450

sensor:
  - platform: ld2450
    target_count:
      name: Hallway entrance target count
    target_1:
      x:
        name: Hallway entrance target 1 X
      y:
        name: Hallway entrance target 1 Y
```

- **Signe des X.** En B, le radar est tourné d'un demi-tour dans son plan : une même personne donne un X de signe opposé à celui de la version A. Les Y (distance) ne changent pas. Si ta carte de plan dans Home Assistant montre les cibles du mauvais côté, ajoute sous chaque `x` la ligne `filters: [multiply: -1]`.
- La plateforme `ld2450` donne la présence, le nombre de cibles et le X / Y de chaque cible (en mm, depuis le radar) : c'est ce qu'il faut à une carte de plan dans Home Assistant. L'exemple complet déclare les trois cibles.
- Garde le logger sur l'USB (`hardware_uart: USB_SERIAL_JTAG`) : GPIO44 est le RX du satellite.
- Câble de plus de 3 m : mesure la tension aux bornes du radar en marche. S'il redémarre ou décroche, raccourcis le câble ou prends des fils plus gros.
- 256000 bauds passent sur 2 à 3 m de câble non blindé. Si les cibles décrochent sur une plus grande longueur, baisse le débit du radar (sélecteur `baud_rate` de la plateforme `ld2450`). Règle ensuite le bloc `uart` pour qu'il corresponde, puis réinstalle.
- Coupe le Bluetooth du radar une fois que tout marche (interrupteur dans l'exemple) : son mot de passe par défaut est public.

<details>
<summary><b>Chute de tension et portée</b></summary>

- Le LD2450 consomme environ 120 mA (alimentation de 200 mA au moins demandée). Le 30 AWG fait environ 0,34 Ω par mètre et par fil : la chute, aller et retour, est d'environ 0,08 V par mètre de câble, soit 0,25 V sur 3 m et 0,4 V sur 5 m.
- Sur un chambranle vers 2,1 m, l'axe touche le sol à environ 8 m ; le faisceau (±35° en hauteur) voit le sol à partir de 1,8 m environ, et le LD2450 suit jusqu'à 6 m.

</details>

### B14. Démonter

1. Glisse un petit tournevis plat dans la fente en bas du dos, entre le boîtier et le couvercle, du côté opposé au câble.
2. Fais levier pour dégager le boîtier. Le couvercle reste au mur.

Si le couvercle est collé, tiens-le de l'autre main : le levier tire sur l'adhésif.

---

## Modifier le modèle

Les sources sont dans [`enclosures/hallway-satellite/src`](../../enclosures/hallway-satellite/src) (CadQuery 2.x). Les paramètres sont en tête de `gen.py`.

<details>
<summary><b>Paramètres et commandes</b></summary>

| Paramètre | Défaut | Rôle |
|---|---|---|
| `side` | droite | `droite` : câble à droite (A) ; `gauche` : à gauche (B) |
| `tilt` | 15 | inclinaison de la face radar vers le bas, en degrés |
| `open_window` | False | radar à nu au lieu d'être derrière le radôme de 0,8 mm |
| `cable_d` | 2.5 | diamètre du câble (mm) |
| `squeeze` | 0.2 | pincement de la gaine par la paroi d'extrémité |
| `seat_clr` | 0.1 | logement rond autour de la gaine (rayon + 0,1) |
| `jacket_in` | 3.0 | longueur de gaine dans le logement, après la paroi d'extrémité |
| `stop_t` / `core_slot` | 1.0 / 1.9 | butée au fond du logement : épaisseur, fente des fils |
| `seat_floor` / `seat_front` / `seat_top` | 1.0 / 1.1 / 1.0 | plastique sous, devant et sur le logement |
| `core_gap` | 5.0 | encoche du couvercle au-delà de la butée, là où les fils sortent |
| `notch_up` | 0.3 | encoche du couvercle : hauteur au-dessus du bloc du logement (les lames partent de là) |
| `notch_lead` | 1.0 | chanfrein à 45° du bord haut de l'encoche, au-dessus de chaque fente du peigne |
| `guides` | True | peigne de sortie du boîtier et lames du couvercle (False : sans) |
| `comb_z0` / `comb_z1` / `comb_slot` / `comb_y1` | 3.3 / 4.4 / 0.85 / 3.4 | peigne : bas et haut de la barrette, largeur des fentes, fond des fentes depuis le mur |
| `fin_w` / `fin_gap` / `fin_top` | 1.0 / 0.9 / 0.35 | lames : épaisseur, distance de leurs pointes au dos du radar (plus qu'un fil), jeu sous le dessus |
| `fin_end_fill` | True | lame côté câble pleine jusqu'au bout du couvercle : au-delà, aucune place où un fil pourrait se prendre |
| `screws_x` | (-7, 15) | position des vis le long du couvercle (version A) |

```
python export.py <dossier de sortie>                                     # STL + STEP des deux versions
python check.py <HLK-LD2450.step> <dossier temporaire>                   # contrôles d'ajustement (modèle 3D du radar non fourni)
python ../../../tools/guide/build_hallway_satellite.py <dossier scènes>  # scènes du guide + longueurs de fils (wires.json)
python ../../../tools/guide/sim_hallway_satellite.py <dossier> droite seat 0.5 1 2 open  # marge pour poser la gaine (ou gauche)
python ../../../tools/guide/sim_hallway_satellite.py <dossier> droite above 2 3 4        # fermeture, marge au-dessus du peigne
python ../../../tools/guide/pinch_hallway_satellite.py <dossier> droite <dossier>/above_shapes_droite_2_3_4.json  # fils pincés une fois fermé
```

Les longueurs du bout de câble viennent de `wires.json` : si tu modifies le modèle, régénère les scènes et reprends les nouvelles longueurs. La marge des fils est `MARGIN` (3 mm), en tête de `tools/guide/build_hallway_satellite.py`.

</details>

<details>
<summary><b>Contrôles et simulations</b></summary>

Contrôles passés sur les deux versions, avec radôme et fenêtre ouverte, radar modélisé sans sa barrette :

- aucune interférence entre boîtier, couvercle, radar et câble ;
- la paroi d'extrémité pince la gaine, la gaine bute sur la butée et ne frotte pas dans son logement ;
- le radar à 0,55 mm du couvercle ;
- son chemin (droit par le dos, puis dans son cadre) passe à 0,46 mm du bloc du logement, 0,35 mm au-dessus du peigne et 0,33 mm sous le dessus ;
- le peigne à 1,4 mm du radar en place et 0,33 mm du couvercle ;
- les lames à 0,9 mm du dos du radar, 0,6 mm des soudures et 0,35 mm sous le dessus ;
- le point de colle ne touche pas le couvercle et reste dans le plan du dos ;
- maillages fermés, une seule pièce chacun ;
- aucun surplomb au-delà de 45° sauf les rainures de clipsage (0,4 mm), les marches des lèvres du radar et le chanfrein de 0,6 mm le long du bas de la face radar, sur le plateau ;
- rien qui démarre dans le vide, ni sur le boîtier ni sur le couvercle.

Fils simulés comme des tiges élastiques ([`tools/guide/rod.py`](../../tools/guide/rod.py)) : longueur fixe, bouts tenus à la sortie de la butée et dans leur trou, contacts avec le boîtier, le radar, le couvercle, le mur et entre fils.

- Pose de la gaine : radar dans son cadre, gaine présentée 2,6 mm derrière son logement puis enfoncée pas à pas ; il faut au moins +2 mm (A) ou +1,5 mm (B) de marge.
- Fermeture : fils couchés dans le peigne, couvercle et mur qui arrivent par pas de 0,25 mm (un pas où un fil résiste est refait en quatre).
- Marges de +2, +3 et +4 mm, deux versions, 42 fermetures.
- Marge poussée vers le haut, comme au guide : aucun contact (un effleurement de 0,05 mm à +4 mm), pliage le plus serré 0,9 mm de rayon.
- Marge laissée vers le mur ou vers le bas, ou 0,5 mm oublié sous la barrette : le couvercle repousse des fils en passant.
- Toute la marge partie de côté : des fils sortent de leur canal et passent sous une pointe de lame.
- Dans tous les cas, aucun fil pincé une fois fermé : nulle part deux pièces ne lui laissent moins que son diamètre ([`tools/guide/pinch_hallway_satellite.py`](../../tools/guide/pinch_hallway_satellite.py)).

Chaque image est vérifiée : aucun objet dessiné dans un autre. À partir de la pose de la gaine, les fils dessinés sont ceux de la simulation à +3 mm, marge poussée vers le haut.

</details>
