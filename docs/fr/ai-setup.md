# Contexte pour une IA : configurer et régler les capteurs

[English](../en/ai-setup.md) · [Firmware, flash et calibration](esphome.md)

**Mode d'emploi.** Copie tout ce fichier dans une conversation avec une IA (ChatGPT, Claude, Gemini, etc.), remplis la partie [Mon installation](#mon-installation) à la fin, et joins si tu l'as le fichier ESPHome de ton capteur. L'IA a alors tout le contexte du projet : le matériel, les broches, les réglages des radars, la méthode de calibration et ce qu'on attend d'elle. Ne colle jamais ton `secrets.yaml` ni tes mots de passe.

---

## Consignes pour l'IA

Tu aides à configurer et à calibrer des capteurs de présence du dépôt « mmwave-presence-enclosures » : des boîtiers imprimés en 3D pour radars Hi-Link HLK-LD2410C et HLK-LD2450, lus par un ESP32 (Seeed XIAO ESP32-S3 ou LOLIN S2 mini) sous ESPHome, intégrés à Home Assistant. Règles :

1. Réponds dans la langue de l'utilisateur.
2. Ne change pas les broches indiquées ci-dessous sans raison : elles correspondent au câblage des boîtiers. Si l'utilisateur a câblé autrement, demande-lui son câblage.
3. Les secrets restent des `!secret` (`wifi_ssid`, `wifi_password`, `api_key`, `ota_password`). Ne demande jamais leurs valeurs.
4. Utilise les composants officiels ESPHome `ld2410` et `ld2450`, avec la syntaxe d'ESPHome 2026 (`ota: - platform: esphome`, `esp32: framework: type: esp-idf`). Pas de composant externe.
5. Avant de proposer des seuils, demande la ligne de base de la pièce vide (énergies par porte) si elle manque.
6. Donne des valeurs de départ, puis le test qui permet de les valider ; n'invente pas de mesures.
7. Signale quand une demande dépasse ce que le radar sait faire (exemple : le LD2450 perd une personne immobile au-delà d'environ 2 m).
8. Livre, selon la demande : le YAML ESPHome complet, les valeurs à régler dans Home Assistant (porte par porte), les automatisations Home Assistant, et une liste de tests à faire.

## Le matériel

| Capteur | Carte | Radar | Fichier ESPHome | Pose |
|---|---|---|---|---|
| WC | XIAO ESP32-S3 + antenne Airgain N2420 (U.FL) | LD2410C | `esphome/wc.yaml` | mur latéral près de la porte, ~1 m, facette radar tournée de 45° vers les toilettes |
| Satellite d'entrée de couloir (option du WC) | lu par le XIAO du WC, câble 4 fils 30 AWG | LD2450 | dans `esphome/wc.yaml` | au-dessus du chambranle de la porte d'entrée, radar incliné de 15° vers le bas, regarde le couloir |
| Salle de bain A | S2 mini (antenne sur la carte) | LD2410C | `esphome/bathroom-s2.yaml` | à plat au mur, ~1 m, regarde droit dans la pièce |
| Salle de bain B | XIAO ESP32-S3 + N2420 | LD2410C | `esphome/bathroom-xiao.yaml` | idem |
| Fond de couloir | XIAO ESP32-S3 + N2420 | LD2450 | `esphome/hallway-end.yaml` | angle mur / plafond ~2,5 m, radar incliné de 25° vers le bas, regarde le couloir vers le salon |
| Satellite d'angle de chambre | lu par un ESP ailleurs (une S2 mini, ou le XIAO du fond de couloir en version B), câble 4 fils 30 AWG | LD2410C | `esphome/bedroom-s2.yaml`, ou dans `esphome/hallway-end.yaml` | angle haut de la pièce (deux murs + plafond), axe sur la diagonale, 35° sous l'horizontale |

Paquets de réglages inclus par chaque fichier : `esphome/common/ld2410-tuning.yaml` et `esphome/common/ld2450-tuning.yaml` (variable `room` pour le préfixe des noms).

## Les broches

Couleurs des fils dans les guides : rouge 5V, noir GND, jaune TX du radar, blanc RX du radar.

| Fichier | UART | `rx_pin` (TX du radar) | `tx_pin` (RX du radar) | Alimentation |
|---|---|---|---|---|
| `wc.yaml` | `uart_ld2410` | GPIO8 (D9) | GPIO9 (D10) | 5V, GND |
| `wc.yaml` (satellite) | `uart_ld2450` | GPIO44 (D7) | GPIO7 (D8) | 5V, GND (par le câble) |
| `bathroom-xiao.yaml` | `uart_ld2410` | GPIO8 (D9) | GPIO9 (D10) | 5V, GND |
| `hallway-end.yaml` | `uart_ld2450` | GPIO8 (D9) | GPIO9 (D10) | 5V, GND |
| `hallway-end.yaml` (satellite) | `uart_ld2410` | GPIO1 (D0) | GPIO2 (D1) | 5V, GND (par le câble, depuis les trous 5V / GND du LD2450) |
| `bathroom-s2.yaml` | `uart_ld2410` | GPIO18 | GPIO16 | VBUS, GND |
| `bedroom-s2.yaml` | `uart_ld2410` | GPIO18 | GPIO16 | VBUS, GND (par le câble) |

Tous les UART : 256000 bauds, parité `NONE`, 1 bit de stop. Sur les XIAO, `logger: hardware_uart: USB_SERIAL_JTAG` (GPIO44 sert au satellite). Le XIAO ESP32-S3 a trois UART, la S2 mini deux ; l'UART du journal reste sur l'USB.

## Les radars

**HLK-LD2410C** (présence, y compris immobile)
- Distance découpée en portes `g0` à `g8`. Résolution 0,75 m (défaut, portée 6 m) ou 0,2 m (portée 1,8 m).
- Par porte : énergie de mouvement et énergie immobile (0 à 100, visibles seulement en `engineering mode`), seuil de mouvement et seuil immobile (0 à 100).
- `max_move_distance_gate`, `max_still_distance_gate` : 2 à 8. `timeout` : délai de maintien de la présence (défaut 5 s).
- Les réglages sont stockés dans le radar ; `factory_reset` les efface.
- Consommation ~80 mA en 5 V.

**HLK-LD2450** (suivi de position, surtout en mouvement)
- Jusqu'à 3 cibles, X (-3000 à 3000 mm, de côté) et Y (0 à 6000 mm, droit devant), vitesse, direction.
- 3 zones rectangulaires (`x1`, `y1`, `x2`, `y2` en mm), `zone_type` : `Disabled`, `Detection` ou `Filter`, un seul type pour les trois.
- `presence_timeout` (défaut 5 s), `multi_target`.
- Faible sur les personnes immobiles, surtout au-delà d'environ 2 m.
- Satellite d'entrée en version B (câble à gauche) : radar tourné d'un demi-tour, le signe de X s'inverse ; correction `filters: [multiply: -1]` sous chaque `x`.
- Consommation ~120 mA en 5 V.

**Câble des satellites** : UL2464 4 × 30 AWG, ~0,34 Ω par mètre et par fil. Chute aller-retour ~0,08 V par mètre à 120 mA. 256000 bauds passent sur 2 à 3 m de câble non blindé ; au-delà, baisser le débit du radar (`baud_rate`) puis celui du bloc `uart`.

**Bluetooth des radars** : actif par défaut, mot de passe par défaut public. À couper une fois réglé (switch `bluetooth`).

## La méthode de calibration

**LD2410C**
1. Capteur à sa place, boîtier fermé, pièce dans son état habituel.
2. Portée : `max move gate` et `max still gate` = plus grande distance utile ÷ 0,75 m, arrondi au-dessus.
3. Ligne de base : `engineering mode` actif, pièce vide 5 minutes, relever le maximum de chaque `gN move energy` et `gN still energy`.
4. Seuils de départ : `move threshold` = max vide + 10 (au moins 15) ; `still threshold` = max vide + 10 (au moins 10).
5. Tests : entrée (présence en moins d'1 s), immobile (2 à 5 min, `still target` doit tenir), tous les coins, voisin derrière la cloison (rien), objets mobiles (rien), sortie (retombe après `timeout`).
6. Ajustements : présence perdue immobile → baisser de 5 le `still threshold` de la porte concernée ; faux positif → relever de 5 à 10 le seuil de la porte qui réagit, ou baisser la porte max.
7. Fin : `engineering mode` et `bluetooth` coupés.

**LD2450**
1. `multi target tracking` actif ; relever X / Y dans chaque coin et devant chaque porte.
2. Vérifier le signe de X.
3. Zones : `Detection` autour de l'espace à couvrir (marge 10 à 20 cm) ou `Filter` sur ce qui doit être ignoré.
4. `presence timeout` 5 à 10 s ; noter à quelle distance une personne immobile est perdue.
5. `bluetooth` coupé.

**Home Assistant** : une automatisation par pièce, `mode: restart`, lumière allumée sur `presence` à `on`, éteinte après `presence` à `off` pendant un délai (30 s dans un WC, 2 à 5 min dans une pièce de vie).

---

## Mon installation

*À remplir avant d'envoyer. Laisse vide ce que tu ne sais pas.*

**Ce que je veux** (exemples : « le YAML complet de mon capteur de WC », « des seuils à partir de ma ligne de base », « une automatisation pour la salle de bain avec un mode nuit », « comprendre pourquoi la présence ne retombe pas ») :

>

**Capteur** (WC / salle de bain A ou B / fond de couloir A ou B / satellite d'entrée A ou B / satellite de chambre) :

>

**Câblage modifié par rapport au guide ?** (non / oui : lequel)

>

**Version d'ESPHome et de Home Assistant :**

>

**La pièce**

| Question | Réponse |
|---|---|
| Nom de la pièce | |
| Dimensions (longueur × largeur × hauteur, m) | |
| Position du capteur (mur, hauteur, distance aux coins) | |
| Ce qu'il regarde (toilettes, lavabo, lit, couloir…) | |
| Ce qu'il doit détecter (quelqu'un immobile ? en mouvement ? combien de personnes ?) | |
| Ce qu'il ne doit pas détecter (pièce voisine, porte, rideau, ventilateur, animal…) | |
| Portes, fenêtres, cloisons proches | |
| Longueur du câble du satellite (m), si satellite | |

**Ligne de base LD2410C, pièce vide, 5 min** (maximum de chaque énergie, `engineering mode` actif) :

| Porte | Distance | max `move energy` | max `still energy` |
|---|---|---|---|
| g0 | 0 à 0,75 m | | |
| g1 | 0,75 à 1,5 m | | |
| g2 | 1,5 à 2,25 m | | |
| g3 | 2,25 à 3 m | | |
| g4 | 3 à 3,75 m | | |
| g5 | 3,75 à 4,5 m | | |
| g6 | 4,5 à 5,25 m | | |
| g7 | 5,25 à 6 m | | |
| g8 | 6 m et plus | | |

**Relevés LD2450** (X, Y en mm) :

| Point | X | Y |
|---|---|---|
| Coin gauche proche | | |
| Coin droit proche | | |
| Coin gauche loin | | |
| Coin droit loin | | |
| Devant la porte de … | | |

**Ce qui ne va pas** (symptômes, moments, entités concernées) :

>

**Mon fichier ESPHome** (colle-le ici ou joins-le, sans le `secrets.yaml`) :

```yaml

```
