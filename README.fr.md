<div align="center">

# 📡 Boîtiers pour capteurs de présence mmWave

**Des lumières qui te suivent pièce par pièce, même quand tu ne bouges pas.**

![ESPHome](https://img.shields.io/badge/ESPHome-000000?style=for-the-badge&logo=esphome&logoColor=white)
![Home Assistant](https://img.shields.io/badge/Home_Assistant-18BCF2?style=for-the-badge&logo=homeassistant&logoColor=white)
![Espressif](https://img.shields.io/badge/ESP32--S2_%7C_S3-E7352C?style=for-the-badge&logo=espressif&logoColor=white)
![Impression 3D](https://img.shields.io/badge/Impression_3D-PLA_%7C_PETG-F28C28?style=for-the-badge)

[English](README.md) · **Français**

<img src="docs/img/home/overview.png" width="880" alt="Un appartement vu de dessus, les capteurs numérotés de 1 à 8, chaque pièce teintée de la couleur de sa zone Home Assistant">

</div>

Cinq petits boîtiers à imprimer en 3D, chacun dessiné pour un endroit précis de la maison. Dedans : un radar à quelques euros et une carte ESP32. Le tout remonte dans Home Assistant, qui allume et éteint les lumières.

Tu trouveras ici les fichiers à imprimer, un guide de montage illustré pour chaque boîtier et les configurations ESPHome prêtes à flasher.

**Nouveau dans le sujet ?** Commence par [Bien débuter](docs/fr/basics.md).

## 🏠 Les capteurs

<table>
<tr>
<td><img src="docs/img/home/entrance.png" width="380" alt="Satellite d'entrée au-dessus du chambranle de la porte d'entrée"></td>
<td><img src="docs/img/home/wc.png" width="380" alt="Boîtier du WC sur le mur à côté de la porte"></td>
</tr>
<tr>
<td><b>1 · Entrée du couloir</b><br>Au-dessus de la porte d'entrée, il regarde le couloir.</td>
<td><b>2 · WC</b><br>À côté de la porte, tourné vers les toilettes.</td>
</tr>
<tr>
<td><img src="docs/img/home/bathroom.png" width="380" alt="Boîtier de la salle de bain au mur à côté de la porte"></td>
<td><img src="docs/img/home/hallway_end.png" width="380" alt="Boîtier de fond de couloir dans l'angle du mur et du plafond"></td>
</tr>
<tr>
<td><b>3 · Salle de bain</b><br>À côté de la porte, il regarde le lavabo et la douche.</td>
<td><b>4 · Fond de couloir</b><br>Dans l'angle du plafond, il regarde vers le salon.</td>
</tr>
<tr>
<td><img src="docs/img/home/bedroom.png" width="380" alt="Satellite de chambre dans l'angle haut au-dessus de la porte"></td>
<td><b>5 et 6 · Chambres</b><br>Dans un angle du plafond, il couvre toute la pièce.<br><br><b>7 et 8 · Salon et cuisine</b><br>Deux Aqara FP2 du commerce, flashés en ESPHome : voir <a href="https://github.com/hess0ul/aqara-fp2-esphome">aqara-fp2-esphome</a>.</td>
</tr>
</table>

## 🛠️ Les guides

Chaque guide couvre tout pour un capteur : le matériel, l'impression, puis le montage étape par étape, avec une image à chaque fois.

| | Capteur | Électronique | Coût* | Niveau | Temps | |
|---|---|---|---|---|---|---|
| 1 | Entrée du couloir | radar LD2450 | 6 à 10 € | intermédiaire | 1 h 30 | [guide](docs/fr/hallway-satellite.md) |
| 2 | WC | XIAO ESP32-S3, radar LD2410C, antenne | 17 à 20 € | avancé | 2 h | [guide](docs/fr/wc.md) |
| 3 | Salle de bain | S2 mini, radar LD2410C | 7 à 9 € | intermédiaire | 1 h 30 | [guide](docs/fr/bathroom.md) |
| 4 | Fond de couloir | XIAO ESP32-S3, radar LD2450, antenne | 20 à 24 € | avancé | 2 h à 2 h 30 | [guide](docs/fr/hallway-end.md) |
| 5, 6 | Chambre | radar LD2410C | 3 à 5 € | intermédiaire | 1 h 30 | [guide](docs/fr/bedroom-corner.md) |

\* Prix constatés en 2026, hors livraison, câble USB et chargeur. La liste complète est au début de chaque guide.

Les capteurs 1, 5 et 6 sont des **satellites** : un radar seul au bout d'un câble, lu par l'ESP d'un boîtier voisin. Pratique là où il n'y a pas de prise.

## 🚀 Par où commencer

1. **Choisis** un capteur dans le tableau.
2. **Imprime** le boîtier : [guide d'impression](docs/fr/printing.md). PLA ou PETG uni, sans supports.
3. **Monte-le** en suivant son guide.
4. **Flashe et règle** le radar : [guide ESPHome](docs/fr/esphome.md).
5. **Fixe-le au mur** et crée ton automatisation de lumières.

## 🧭 Quel radar pour quelle pièce

| | LD2410C | LD2450 |
|---|---|---|
| Il donne | présence et distance, sans direction | la position (X, Y) de 3 personnes au plus |
| Personne immobile | détectée | perdue au-delà de 2 m environ |
| Pour | WC, salle de bain, chambre | couloirs, entrées |

Le LD2410C tient mieux une personne immobile, mais il ne sait pas **où** elle est : il donne une distance, pas une position. Il ne peut donc pas distinguer sa pièce de celle d'à côté (voir les [limites](#️-limites-connues)).

## 📍 Où en est le projet

| Capteur | Imprimé | Monté | En service |
|---|---|---|---|
| Entrée du couloir | ✅ | ✅ | ✅ |
| WC | ✅ | ✅ | ✅ |
| Salle de bain (S2 mini) | ✅ | ✅ | ✅ |
| Fond de couloir | ✅ | à venir | |
| Chambres | ✅ | à venir | |

Ce que ça donne en vrai, réglages et tests compris : [retour d'expérience](docs/fr/field-notes.md).

## ⚠️ Limites connues

- **Le LD2410C ne donne qu'une distance.** Impossible de lui dessiner une zone : s'il voit à travers une cloison, il ne sait pas que la personne est dans la pièce voisine. Chez moi, le WC et la salle de bain sont côte à côte et leurs deux capteurs se déclenchent l'un l'autre. C'est aujourd'hui le défaut principal du projet : le détail est dans le [retour d'expérience](docs/fr/field-notes.md).
- **Le LD2450 perd une personne immobile** au-delà de 2 m environ. Dans un couloir ce n'est pas gênant, dans une pièce de vie oui.
- **Un radar voit à travers les cloisons fines.** Il faut régler les portes et les zones pour limiter ce qu'il voit à côté : compte 30 à 45 minutes par pièce, et ça ne suffit pas toujours.
- **Les boîtiers sont faits pour ces cartes précises.** Un autre ESP ou un autre radar ne rentrera pas sans modifier le modèle.
- **Il faut souder**, avec du fil fin. Les guides expliquent tout, mais ce n'est pas un kit à clipser.
- **Le Wi-Fi de la S2 mini est faible** dans un boîtier fermé loin de la box. Les versions XIAO ont une antenne externe pour ça.
- **Le LD2410C répond parfois trop tard au démarrage** : ses réglages s'affichent alors « Inconnu ». Les fichiers ESPHome les relisent tout seuls.

### Si c'était à refaire

- **Des ESP32-S3 partout**, plus de S2 mini.
- **Le LD2410C seulement** pour une petite pièce, sans pièce voisine à confondre, et quand le prix compte avant tout.
- **Ailleurs, un radar qui donne une position** : un modèle Hi-Link plus récent, ou un radar millimétrique d'une autre marque. C'est ce qui réglerait les confusions entre pièces.

Tu veux adapter un boîtier à une autre carte ou à un autre radar ? Donne [ce fichier](docs/fr/ai-design.md) à une IA : il contient les cotes, les règles de conception et les erreurs déjà commises ici.

Un souci ? Le tableau de dépannage est à la fin du [guide ESPHome](docs/fr/esphome.md#problèmes-fréquents).

## ❓ FAQ

<details>
<summary><b>Pourquoi pas des détecteurs de mouvement classiques (PIR) ?</b></summary>

Un PIR ne voit que le mouvement : si tu lis aux toilettes, la lumière s'éteint. Un radar détecte aussi la respiration, donc une personne immobile reste détectée.
</details>

<details>
<summary><b>Le plastique devant le radar le gêne-t-il ?</b></summary>

Très peu avec un PLA ou un PETG uni. Évite les filaments silk, métallisés ou chargés carbone. Détails dans le [guide d'impression](docs/fr/printing.md#pourquoi-ces-choix).
</details>

<details>
<summary><b>Puis-je utiliser une autre carte ou un autre radar ?</b></summary>

Pas dans ces boîtiers tels quels. Les modèles sont paramétriques : voir « Modifier le modèle » à la fin de chaque guide, ou le [fichier de conception pour une IA](docs/fr/ai-design.md).
</details>

<details>
<summary><b>Quelle longueur de câble pour un satellite ?</b></summary>

2 à 3 m sans rien changer. Au-delà, voir le guide du satellite.
</details>

<details>
<summary><b>Le Bluetooth du radar pose-t-il problème ?</b></summary>

Il est actif en sortie d'usine, avec un mot de passe par défaut public. Un interrupteur dans Home Assistant permet de le couper : fais-le une fois le réglage fini.
</details>

<details>
<summary><b>Une IA peut-elle m'aider à régler mes capteurs ?</b></summary>

Oui : donne-lui [ce fichier](docs/fr/ai-setup.md), il contient tout le contexte du projet et un formulaire à remplir.
</details>

## 🔬 Pour aller plus loin

<details>
<summary><b>Comment ça marche</b></summary>

```mermaid
flowchart LR
  R["Radar 24 GHz<br/>LD2410C / LD2450"] -- "4 fils (UART)" --> E["ESP32"]
  S["Radar satellite"] -. "câble 4 fils" .-> E
  E -- "Wi-Fi (ESPHome)" --> HA["Home Assistant"]
  HA --> L["💡 Lumières"]
```

Le radar parle à l'ESP par une liaison série. L'ESP tourne sous [ESPHome](https://esphome.io) avec ses composants officiels [`ld2410`](https://esphome.io/components/sensor/ld2410/) et [`ld2450`](https://esphome.io/components/sensor/ld2450/) : pas de firmware maison. Chaque réglage du radar est une entité dans Home Assistant, donc on calibre sans reflasher.
</details>

<details>
<summary><b>Ce qui a été soigné dans les boîtiers</b></summary>

- Chaque forme suit son mur, son plafond et son angle de vue.
- Les fils sont soudés directement sur le radar, coupés à une longueur calculée et tenus par des guides imprimés.
- Paroi de 0,8 mm devant le radar ; antenne Wi-Fi externe à 5 mm au moins du métal dans les boîtiers XIAO.
- Un couvercle se fixe au mur (vis ou adhésif), le boîtier se clipse dessus : aucune vis visible.
- Les ajustements sont vérifiés par calcul avec les modèles 3D des fabricants avant impression.
</details>

<details>
<summary><b>Règles de placement</b></summary>

- Le radar regarde là où l'on reste (toilettes, lavabo, lit), pas la porte.
- La pièce voisine et les objets qui bougent (rideaux, ventilateurs) restent hors de son champ quand c'est possible.
- Boîtiers muraux vers 1 m, près d'une prise ; boîtiers d'angle en hauteur, inclinés vers le bas.
</details>

<details>
<summary><b>Organisation du dépôt</b></summary>

```
enclosures/<nom>/stl/    fichiers à imprimer, déjà orientés
enclosures/<nom>/step/   assemblages, pour ton logiciel de CAO
enclosures/<nom>/src/    générateur CadQuery et contrôles
docs/fr, docs/en         guides
esphome/                 configurations ESPHome
tools/                   rendu des images des guides
```
</details>

## 🧩 Le projet complet

Ce dépôt fait partie d'un ensemble décrit dans **[home](https://github.com/hess0ul/home/blob/main/README.fr.md)** :

- [aqara-fp2-esphome](https://github.com/hess0ul/aqara-fp2-esphome/blob/main/README.fr.md) : les deux Aqara FP2 du salon et de la cuisine ;
- [home-assistant-config](https://github.com/hess0ul/home-assistant-config/blob/main/README.fr.md) : carte du plan et automatisations.

## 📄 Licence et crédits

- Modèles, images et guides : [CC BY-SA 4.0](LICENSE-CC-BY-SA-4.0.md).
- Code et fichiers ESPHome : [MIT](LICENSE).
- Merci aux projets [ESPHome](https://esphome.io) et [Home Assistant](https://www.home-assistant.io).

Les retours et les issues sont bienvenus.
