# Bien débuter

[English](../en/basics.md) · [Retour à l'accueil](../../README.fr.md)

Les gestes qui reviennent dans tous les guides, expliqués une fois. Tu n'as jamais soudé ? Entraîne-toi d'abord sur un bout de câble et une vieille carte : dix minutes suffisent pour prendre le coup de main.

## Sommaire

1. [Les outils](#les-outils)
2. [Lire un guide](#lire-un-guide)
3. [Souder un fil dans un trou](#souder-un-fil-dans-un-trou)
4. [Retirer une barrette de broches](#retirer-une-barrette-de-broches)
5. [Dénuder et étamer du fil fin](#dénuder-et-étamer-du-fil-fin)
6. [Vérifier au multimètre](#vérifier-au-multimètre)
7. [Clipser une antenne U.FL](#clipser-une-antenne-ufl)
8. [Poser un point de colle chaude](#poser-un-point-de-colle-chaude)
9. [Sécurité](#sécurité)

## Les outils

| Outil | À quoi il sert ici | Conseil |
|---|---|---|
| Fer à souder à température réglable, panne fine (conique ou biseau de 1 mm) | Toutes les soudures | 330 à 350 °C en étain sans plomb, 300 à 320 °C avec plomb |
| Étain fin avec flux (0,5 à 0,8 mm) | Les soudures | Le flux intégré suffit ; un stylo de flux aide pour dessouder |
| Tresse à dessouder et/ou pompe | Retirer les barrettes des radars | La tresse est plus douce pour les pastilles |
| Pince à dénuder qui descend au 30 AWG | Dénuder les fils fins | Sinon, un cutter (voir plus bas) |
| Pince coupante à ras | Couper les queues de fil au ras de la carte | |
| Brucelles (pince fine) | Tenir et plier les fils | Pointes droites ou coudées |
| Multimètre | Continuité, courts-circuits | Le mode « continuité » qui bipe suffit |
| Pistolet à colle chaude | Bloquer les câbles des satellites | Basse température si possible |
| Cutter, réglet, pied à coulisse | Mesurer et couper les fils, contrôler les pièces | |
| Petit tournevis plat | Déclipser un boîtier de son couvercle | |
| Ruban adhésif de masquage, pâte à fixe | Tenir les pièces pendant qu'on soude | Indispensable, on n'a jamais assez de mains |

## Lire un guide

- **Choisis ta version au début** (côté du câble, carte ESP) : le guide déroule ensuite une seule version, du début à la fin.
- **Suis l'ordre des étapes.** Il est imposé par le montage. On soude tout sur table, puis les pièces entrent dans le boîtier une par une, dans le seul ordre possible.
- **Les images sont tirées du modèle 3D.** Les longueurs de fils, les positions et les passages sont ceux du boîtier réel. Si ton montage ne ressemble pas à l'image, arrête-toi et compare.
- **Les longueurs se mesurent au réglet**, à ±1 mm, depuis le bout de la gaine ou depuis le bord indiqué.

## Souder un fil dans un trou

C'est le geste principal. Les radars et les ESP n'ont pas de connecteur : chaque fil passe dans un trou de la carte et y est soudé.

1. **Étame la panne** : fais fondre un peu d'étain dessus, essuie sur l'éponge ou la laine de laiton. Elle doit briller.
2. **Prépare le fil** : dénudé et étamé (voir plus bas).
3. **Passe le fil dans le trou** par le côté indiqué dans le guide, jusqu'à ce que l'isolant touche la carte. Tiens-le avec du ruban de masquage ou une pâte à fixe.
4. **Chauffe la pastille et le fil ensemble** avec la panne, 1 à 2 secondes.
5. **Apporte l'étain** de l'autre côté de la pastille (pas sur la panne) : il fond, coule dans le trou et forme un petit cône brillant.
6. **Retire l'étain, puis la panne.** Ne bouge pas le fil pendant 2 ou 3 secondes.
7. **Coupe la queue** au ras du cône, à la pince coupante à ras.

Une bonne soudure est un petit cône lisse et brillant, qui épouse la pastille. Une boule grise et mate qui ne touche pas la pastille est une soudure froide : réchauffe-la avec un peu de flux.

## Retirer une barrette de broches

Les radars arrivent avec une barrette de broches soudée, trop haute pour les boîtiers. Deux méthodes :

**À la tresse ou à la pompe** (la carte reste intacte, la barrette aussi)
1. Ajoute un peu d'étain frais sur chaque soudure : l'étain neuf aide l'ancien à fondre.
2. Retire l'étain :
   - tresse : pose-la sur la soudure et appuie avec la panne. L'étain monte dans la tresse ;
   - pompe : arme-la, chauffe la soudure, approche la buse et déclenche.
3. Une rangée à la fois. Ne tire jamais une broche tant que son étain n'est pas liquide : la pastille partirait avec.

**En coupant la barrette** (plus facile quand on débute)
1. Coupe le plastique noir de la barrette à la pince coupante, puis chaque broche au ras du plastique.
2. Chauffe chaque morceau de broche et tire-le aux brucelles, un par un.
3. Dégage chaque trou à la pompe ou à la tresse.

À la fin, chaque trou doit être ouvert : le cuivre d'un fil 30 AWG doit passer sans forcer.

## Dénuder et étamer du fil fin

Les satellites utilisent du 30 AWG : 7 brins de 0,1 mm. Un brin entaillé casse au premier pli.

- **À la pince** : prends le cran 30 AWG (ou le plus petit), serre, tire. Sans ce cran, ne force pas avec le cran 28 : passe au cutter.
- **Au cutter** : pose le fil sur la table, roule-le sous la lame en appuyant à peine, juste assez pour couper l'isolant tout autour. Tire l'isolant avec les ongles.
- **Torsade** les brins entre deux doigts, dans un sens.
- **Étame** : touche le cuivre avec la panne chargée d'un peu d'étain, une seconde. Les brins doivent se figer ensemble, sans grosse goutte au bout.

Les longueurs à couper et à dénuder sont données dans chaque guide.

## Vérifier au multimètre

En mode continuité (le symbole qui bipe) :
- **Court-circuit** : une pointe sur le 5V, l'autre sur le GND. Ça ne doit pas biper. Un bip : un pont d'étain entre deux pastilles, à retirer à la tresse.
- **Continuité** : une pointe sur une pastille, l'autre au bout du fil (ou sur la broche de l'ESP). Ça doit biper. Pour chaque fil.

Fais-le avant de mettre le courant, à chaque fois.

## Clipser une antenne U.FL

Les boîtiers XIAO utilisent une antenne Wi-Fi externe sur une prise U.FL, minuscule et fragile.

- **Clipser** : aligne le connecteur bien droit au-dessus de la prise, puis appuie verticalement avec le plat d'un ongle ou d'un petit tournevis. Un petit clic.
- **Déclipser** : glisse une pointe sous le bord du connecteur et soulève verticalement. Ne tire jamais sur le câble.
- Une prise U.FL supporte peu de cycles : ne la clipse qu'au moment indiqué par le guide.

## Poser un point de colle chaude

Les satellites ont leur gaine de câble bloquée par un point de colle. Si on tire sur le câble, l'effort s'arrête là, jamais aux soudures.

- Laisse chauffer le pistolet complètement.
- Pose la colle là où le guide l'indique, en petite quantité. Ne pose pas la buse sur le plastique imprimé : elle peut le marquer.
- Garde la colle dans le plan du dos du boîtier (le dos se plaque au mur ou au plafond). Essuie ce qui dépasse tant que c'est chaud, ou recoupe au cutter une fois froid.
- Laisse refroidir une minute avant de manipuler.

## Sécurité

- Soude dans une pièce aérée ; les fumées de flux irritent.
- Porte des lunettes pour couper les queues de fil : les bouts de cuivre partent loin.
- Repose toujours le fer sur son support.
- Lave-toi les mains après avoir manipulé de l'étain au plomb.
- Ne travaille jamais sur un montage sous tension : débranche l'USB avant de souder.
