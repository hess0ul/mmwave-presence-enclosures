# Firmware, flash et calibration

[English](../en/esphome.md) · [Retour à l'accueil](../../README.fr.md)

Les capteurs tournent sous [ESPHome](https://esphome.io) et remontent dans [Home Assistant](https://www.home-assistant.io). Pas de firmware maison : les deux radars ont un composant officiel dans ESPHome, [`ld2410`](https://esphome.io/components/sensor/ld2410/) et [`ld2450`](https://esphome.io/components/sensor/ld2450/).

Ce dépôt fournit les configurations prêtes à flasher. Tous les réglages des radars apparaissent dans Home Assistant : tu calibres sans reflasher.

Tu veux te faire aider par une IA (ChatGPT, Claude, etc.) ? Donne-lui [ai-setup.md](ai-setup.md) : il contient tout le contexte du projet et un formulaire à remplir.

## Sommaire

1. [Ce qu'il faut](#ce-quil-faut)
2. [Les fichiers](#les-fichiers)
3. [Les secrets](#les-secrets)
4. [Premier flash, par USB](#premier-flash-par-usb)
5. [Dans Home Assistant](#dans-home-assistant)
6. [Les réglages exposés](#les-réglages-exposés)
7. [Calibrer un LD2410C (WC, salle de bain, chambre)](#calibrer-un-ld2410c-wc-salle-de-bain-chambre)
8. [Régler un LD2450 (couloir)](#régler-un-ld2450-couloir)
9. [Allumer les lumières](#allumer-les-lumières)
10. [Carte du plan (option)](#carte-du-plan-option)
11. [Problèmes fréquents](#problèmes-fréquents)
12. [Références](#références)

## Ce qu'il faut

- Home Assistant avec l'intégration ESPHome, ou ESPHome en ligne de commande sur ton PC (`pip install esphome`).
- Pour le premier flash : un câble USB-C **de données** (pas un câble de charge seule). Chrome ou Edge si tu flashes depuis le navigateur.
- Le capteur monté et testé sur table (chaque guide a son étape « Test sur table »).

Les configurations ont été validées avec ESPHome 2026.11 (`esphome config`). Elles tournent sur les capteurs de la salle de bain, du WC et de l'entrée.

## Les fichiers

Tout est dans [`esphome/`](../../esphome) :

| Fichier | Capteur | Carte | Radar(s) |
|---|---|---|---|
| [`wc.yaml`](../../esphome/wc.yaml) | [WC](wc.md), et option satellite d'entrée du couloir | XIAO ESP32-S3 | LD2410C (+ LD2450 du [satellite](hallway-satellite.md)) |
| [`bathroom-s2.yaml`](../../esphome/bathroom-s2.yaml) | [Salle de bain](bathroom.md), version A | S2 mini | LD2410C |
| [`bathroom-xiao.yaml`](../../esphome/bathroom-xiao.yaml) | [Salle de bain](bathroom.md), version B | XIAO ESP32-S3 | LD2410C |
| [`hallway-end.yaml`](../../esphome/hallway-end.yaml) | [Fond de couloir](hallway-end.md), et l'option satellite de chambre | XIAO ESP32-S3 | LD2450 (+ le LD2410C du [satellite de chambre](bedroom-corner.md)) |
| [`bedroom-s2.yaml`](../../esphome/bedroom-s2.yaml) | [Satellite de chambre](bedroom-corner.md), lu par une S2 mini placée où il y a du courant (ou par le boîtier fond de couloir, version B) | S2 mini | LD2410C |
| [`common/ld2410-tuning.yaml`](../../esphome/common/ld2410-tuning.yaml) | réglages d'un LD2410C, inclus par les fichiers ci-dessus | | |
| [`common/ld2450-tuning.yaml`](../../esphome/common/ld2450-tuning.yaml) | réglages d'un LD2450, inclus par les fichiers ci-dessus | | |
| [`secrets.example.yaml`](../../esphome/secrets.example.yaml) | modèle du fichier de secrets | | |

Les broches de chaque fichier correspondent au câblage des guides. Ne les change que si tu as câblé autrement.

<details>
<summary><b>Tu n'as pas de satellite ?</b></summary>

Retire du fichier ce qui concerne le satellite :

- **Le WC sans satellite** : dans `wc.yaml`, supprime les blocs marqués `satellite version only` (le second UART, `ld2450`, ses capteurs et la ligne `hallway_entrance_tuning` des `packages`).
- **Le fond de couloir sans satellite** : dans `hallway-end.yaml`, pareil (le second UART, `ld2410`, ses capteurs et la ligne `bedroom_tuning` des `packages`).

</details>

## Les secrets

Les mots de passe ne sont jamais dans les fichiers de configuration. Ils sont seulement dans `esphome/secrets.yaml`, que `.gitignore` tient hors du dépôt.

1. Copie `secrets.example.yaml` en `secrets.yaml`, dans le même dossier.
2. Remplis le nom et le mot de passe de ton Wi-Fi. Prends le réseau 2,4 GHz : les ESP32 ne voient pas le 5 GHz.
3. `api_key` : 32 octets aléatoires en base64.
   - Sous Linux ou macOS : `openssl rand -base64 32`.
   - Avec le Device Builder de Home Assistant : crée d'abord un appareil vide. Il génère une clé, que tu recopies.
4. `ota_password` : un mot de passe de ton choix, pour les mises à jour par Wi-Fi.

<details>
<summary><b>Une clé pour tous les capteurs, ou une par capteur ?</b></summary>

Une seule clé `api_key` pour tous les capteurs fonctionne. Une clé par capteur est plus propre : mets-la alors directement dans le fichier de l'appareil avec `!secret wc_api_key`, etc.

</details>

## Premier flash, par USB

Le premier flash se fait par USB. Ensuite, tout passe par le Wi-Fi (OTA), boîtier fermé au mur.

**Avec Home Assistant (ESPHome Device Builder)**
1. Ouvre Paramètres > Apps (« Modules complémentaires » avant Home Assistant 2026.2).
2. Installe « ESPHome Device Builder » depuis la boutique et ouvre-le.
3. Copie le dossier `common/` et ton `secrets.yaml` dans le dossier de configuration d'ESPHome (`/config/esphome/`).
4. Crée un appareil et colle le contenu du fichier de ton capteur.
5. Clique sur « Install » :
   - le capteur est branché sur le PC où tu navigues : flashe par USB depuis le navigateur (Web Serial, dans Chrome ou Edge) ;
   - sinon : télécharge le binaire (`.bin`) et flashe-le depuis [web.esphome.io](https://web.esphome.io).

**En ligne de commande**
```
cd esphome
esphome run wc.yaml          # compile, puis demande le port USB
esphome logs wc.yaml         # journaux en direct
```
La première compilation télécharge la chaîne de compilation ESP-IDF : compte plusieurs minutes.

**Si la carte n'est pas reconnue** (aucun port proposé, ou l'envoi échoue) :
- **XIAO ESP32-S3** : débranche, maintiens le bouton BOOT (B), rebranche, relâche. Flashe, puis appuie sur RESET (R).
- **S2 mini** : maintiens le bouton 0, appuie puis relâche RST, relâche 0. Après le flash, appuie sur RST.
- Essaie un autre câble : beaucoup de câbles USB-C ne transportent que le courant.

## Dans Home Assistant

1. Le capteur apparaît tout seul dans Paramètres > Appareils et services (« Découvert »). Sinon : Ajouter une intégration > ESPHome > adresse IP du capteur.
2. Entre la clé `api_key`.
3. Range l'appareil dans sa pièce.

Les entités s'appellent comme dans le fichier. Par exemple, `WC presence` devient en général `binary_sensor.wc_presence_wc_presence` (nom de l'appareil + nom de l'entité). Vérifie les tiennes dans la page de l'appareil.

## Les réglages exposés

Chaque fichier inclut le paquet de réglages de son radar (`common/ld2410-tuning.yaml` ou `common/ld2450-tuning.yaml`). Tu retrouves ces réglages dans la page de l'appareil. Ouvre la liste de ton radar :

<details>
<summary><b>LD2410C : toutes les entités</b></summary>

| Entité | Rôle |
|---|---|
| `presence`, `moving target`, `still target` | présence, et sa nature : en mouvement, immobile |
| `detection distance`, `moving distance`, `still distance` | distance de la cible (cm) |
| `moving energy`, `still energy` | force du signal (0 à 100) |
| `engineering mode` | active les énergies porte par porte (`g0` à `g8`) ; à couper après la calibration |
| `g0 move energy` … `g8 still energy` | énergie mesurée dans chaque porte de distance |
| `g0 move threshold` … `g8 still threshold` | seuil de chaque porte : au-dessus, il y a quelqu'un |
| `max move gate`, `max still gate` | dernière porte prise en compte (portée) |
| `radar timeout` | durée pendant laquelle la présence reste vraie après la dernière détection (s) |
| `distance resolution` | profondeur des portes : 0,75 m (défaut, jusqu'à 6 m) ou 0,2 m (jusqu'à 1,8 m) |
| `bluetooth` | Bluetooth du radar ; à couper une fois réglé (mot de passe par défaut public) |
| `radar restart`, `radar read settings`, `radar factory reset` | redémarrer, relire les réglages, revenir aux réglages d'usine |

</details>

Une **porte** (gate) est une tranche de distance. Avec la résolution par défaut, la porte 0 va de 0 à 0,75 m, la porte 1 de 0,75 à 1,5 m, et ainsi de suite jusqu'à la porte 8 (6 m).

Les réglages sont écrits dans le radar lui-même. Ils restent après un redémarrage ou un reflash. Seul un retour aux réglages d'usine les efface.

<details>
<summary><b>LD2450 : toutes les entités</b></summary>

| Entité | Rôle |
|---|---|
| `presence`, `moving target`, `still target` | présence globale |
| `target count`, `moving target count`, `still target count` | nombre de personnes suivies (3 au plus) |
| `target 1 X` / `Y` … `target 3 X` / `Y` | position de chaque personne, en mm depuis le radar |
| `target 1 direction` | s'approche, s'éloigne, immobile |
| `presence timeout` | délai avant que la présence retombe (s) |
| `zone 1 x1` … `zone 3 y2` | trois rectangles (deux coins chacun), en mm |
| `zone type` | `Disabled`, `Detection` (ne compter que dans les zones) ou `Filter` (ignorer les zones) |
| `zone 1 target count` … | personnes dans chaque zone |
| `multi target tracking` | suivre jusqu'à 3 personnes (sinon une seule) |
| `bluetooth`, `radar restart`, `radar factory reset` | comme pour le LD2410C |

</details>

<details>
<summary><b>La liste est trop longue ?</b></summary>

Une fois le radar réglé, deux solutions :

- désactive les entités inutiles dans Home Assistant ;
- ou retire la ligne `packages:` du fichier et reflashe : les réglages restent dans le radar.

</details>

## Calibrer un LD2410C (WC, salle de bain, chambre)

Le but : le radar voit une personne immobile partout dans la pièce, et rien d'autre (ni la pièce voisine, ni un rideau, ni un ventilateur). Compte 30 à 45 minutes par pièce.

**1. Préparer.**
- Mets le capteur à sa place définitive, boîtier fermé.
- Laisse la pièce comme d'habitude : porte dans sa position normale, VMC, chauffage, ventilateur en marche.

**2. Portée.**
- Mesure la plus grande distance utile depuis le capteur : le coin le plus loin de la pièce.
- Trouve la porte qui la contient : distance ÷ 0,75, arrondi au-dessus.
- Règle `max move gate` et `max still gate` sur cette porte.

| Pièce | Plus loin utile | Porte max |
|---|---|---|
| WC de 1,5 m | ~1,6 m | 2 |
| Salle de bain de 2,2 × 2 m, capteur au mur | ~2,6 m | 3 ou 4 |
| Chambre de 11 m², capteur dans l'angle haut | ~4,7 m (diagonale) | 6 |

**3. Ligne de base, pièce vide.**
- Active `engineering mode`.
- Sors et ferme la porte comme d'habitude.
- Attends 3 minutes, puis laisse tourner 5 minutes sans personne.
- Dans Home Assistant, ouvre l'historique des `gN move energy` et `gN still energy`.
- Relève le maximum atteint pour chaque porte et note-le. Le formulaire de [ai-setup.md](ai-setup.md) a un tableau prêt.

<details>
<summary><b>Autre méthode : l'appli HLKRadarTool</b></summary>

Alternative à l'étape 3 : l'appli **HLKRadarTool** de Hi-Link (Android, iOS) se connecte au radar en Bluetooth et montre les énergies en direct. Coupe le Bluetooth ensuite.

</details>

**4. Seuils de départ.** Pour chaque porte jusqu'à la porte max :
- `gN move threshold` = maximum vide + 10, et au moins 15 ;
- `gN still threshold` = maximum vide + 10, et au moins 10.

Ce sont des valeurs de départ : tu les ajustes au point 5.

**5. Tests avec quelqu'un.** Garde l'historique ouvert sur ton téléphone.

| Test | Ce que tu fais | Ce qui doit se passer |
|---|---|---|
| Entrée | Entre normalement | `presence` passe à `on` en moins d'une seconde |
| Immobile | WC : assis 3 min, téléphone en main. Salle de bain : 2 min devant le lavabo. Chambre : allongé 5 min, sans bouger | `still target` reste à `on` tout du long. Sinon, baisse de 5 le `still threshold` de la porte où tu es, et recommence |
| Partout | Va dans chaque coin, accroupis-toi, assieds-toi par terre | `presence` reste à `on` |
| Voisinage | Quelqu'un passe et reste derrière la cloison, dans la pièce d'à côté | `presence` reste à `off`. Sinon, relève de 5 à 10 le seuil de la porte qui réagit, ou baisse la porte max |
| Objets | Porte qui bouge, rideau, ventilateur, animal | Rien. Sinon, même remède |
| Sortie | Sors et ferme la porte | `presence` retombe après `radar timeout` |

**6. Délai.** Règle `radar timeout` à 5 ou 10 s. Le délai avant d'éteindre la lumière se règle plutôt dans l'automatisation (voir plus bas).

**7. Fermer.** Coupe `engineering mode` et `bluetooth` : le mot de passe Bluetooth par défaut du radar est public.

<details>
<summary><b>Pourquoi ces précautions</b></summary>

- Boîtier fermé pendant la calibration : le radôme change un peu les énergies.
- Le délai d'extinction dans l'automatisation : il y est facile à changer.
- Le mode ingénieur coupé à la fin : il charge l'ESP inutilement.

</details>

## Régler un LD2450 (couloir)

Le LD2450 suit jusqu'à trois personnes et donne leur position (X, Y). Mais il décroche sur une personne immobile, surtout au-delà de 2 m.

<details>
<summary><b>Pourquoi ce radar dans le couloir</b></summary>

Dans un couloir, on ne fait que passer : ce défaut ne gêne pas. Les pièces où l'on reste immobile ont un LD2410C.

</details>

**1. Repère.**
- Y est la distance droit devant le radar (0 à 6000 mm).
- X est l'écart sur le côté (-3000 à 3000 mm).
- Active `multi target tracking`.
- Marche le long des murs du couloir. Note X et Y dans chaque coin et devant chaque porte.

**2. Signe de X.** Va à droite du radar (vu de dos, en regardant comme lui) et regarde le signe de X.
- Satellite d'entrée en version B (câble à gauche) : le radar est monté tourné d'un demi-tour. X change de signe par rapport à la version A.
- Ta carte affiche les cibles en miroir ? Ajoute sous chaque `x` du fichier : `filters: [multiply: -1]`.

**3. Zones.** Tu as jusqu'à trois rectangles. Chacun est donné par deux coins, (`x1`, `y1`) et (`x2`, `y2`). Deux façons de s'en servir (`zone type`) :
- `Detection` : seules les personnes dans les zones comptent. Ce qui est vu à travers les cloisons, dans le WC ou la salle de bain, ne compte plus.
- `Filter` : les personnes dans les zones sont ignorées (un passage devant une porte, un radiateur, un rideau).

Exemple du premier cas, pour le couloir d'entrée (1,5 m de large, 5 m de long, radar au milieu de la largeur) : zone 1 de (-700, 200) à (700, 5000).

Un seul type pour les trois zones. Garde une petite marge (10 à 20 cm) autour de ce que tu veux couvrir.

**4. Délai.** Règle `presence timeout` à 5 ou 10 s.

**5. Tester.**
- Passe, reviens, croise quelqu'un : le nombre de cibles et leurs positions doivent suivre.
- Reste immobile à 1 m, puis à 3 m. Note à partir de quelle distance la présence retombe.
- Règle le délai de l'automatisation en conséquence.

**6. Fermer.** Coupe `bluetooth`.

## Allumer les lumières

Une automatisation simple par pièce. Remplace les `entity_id` par les tiens.

```yaml
alias: WC, lumière automatique
mode: restart
triggers:
  - trigger: state
    entity_id: binary_sensor.wc_presence_wc_presence
    to: "on"
actions:
  - action: light.turn_on
    target:
      entity_id: light.wc
  - wait_for_trigger:
      - trigger: state
        entity_id: binary_sensor.wc_presence_wc_presence
        to: "off"
        for:
          seconds: 30
  - action: light.turn_off
    target:
      entity_id: light.wc
```

- `mode: restart` : si quelqu'un revient pendant l'attente, tout repart de zéro.
- 30 s après la dernière présence, c'est confortable dans un WC ; mets 2 à 5 min dans un salon.
- Pour la nuit, ajoute une condition d'heure et allume à faible intensité (`brightness_pct: 10`).

## Carte du plan (option)

Les positions X / Y du LD2450 peuvent s'afficher sur un graphique. Il faut la carte communautaire [Plotly Graph Card](https://github.com/dbuezas/lovelace-plotly-graph-card), à installer depuis HACS. Voici un exemple minimal pour une cible. Adapte le nom des entités et le sens des axes :

```yaml
type: custom:plotly-graph
title: Couloir
refresh_interval: 1
hours_to_show: current_day
layout:
  height: 300
  xaxis:
    range: [3000, -3000]
    fixedrange: true
  yaxis:
    range: [6000, 0]
    scaleanchor: x
    fixedrange: true
entities:
  - entity: ""
    name: Cible 1
    marker:
      size: 12
    x:
      - $ex hass.states["sensor.hallway_end_presence_hallway_target_1_x"].state
    y:
      - $ex hass.states["sensor.hallway_end_presence_hallway_target_1_y"].state
```

Duplique le bloc pour les cibles 2 et 3. Si la cible part à gauche quand tu vas à droite, inverse la plage de `xaxis`.

## Problèmes fréquents

| Symptôme | Cause probable | Remède |
|---|---|---|
| Aucune donnée du radar, tout le reste marche | TX et RX inversés | Inverse les deux broches dans le bloc `uart`, ou les fils |
| Distances et présence se mettent à jour, mais `radar firmware`, portes, seuils et délai restent à `Inconnu` | Le radar n'était pas prêt quand ESPHome l'a interrogé au démarrage (vu sur le LD2410C) | Appuie sur `radar read settings`. Les fichiers le font tout seuls 15 s après le démarrage. Ne change jamais un seuil tant que les réglages sont à `Inconnu` |
| Pareil, et `radar read settings` et `radar restart` n'y changent rien | Le radar parle mais n'entend pas : le fil vers sa pastille RX (blanc) est coupé ou sur la mauvaise broche | Continuité entre la pastille RX du radar et la broche de l'ESP ; refais les deux soudures. Une inversion TX / RX ne donnerait aucune donnée |
| Le capteur n'est pas découvert par Home Assistant | Le mDNS ne traverse pas les VLAN, ou la carte est restée en mode bootloader | Appuie sur RST (R sur le XIAO) après le premier flash ; ajoute-le à la main : Ajouter une intégration > ESPHome, son adresse IP, port 6053 |
| Aucun port série proposé dans le navigateur (Linux) | Pas de droits sur `/dev/ttyACM0`, ou navigateur en Snap / Flatpak | `sudo usermod -aG dialout $USER` puis reconnecte ta session (`uucp` sur Arch) ; Chrome ou Chromium en paquet natif |
| Données qui décrochent par moments (satellite) | Câble long à 256000 bauds | Baisse le débit du radar (`baud_rate`, sélecteur), puis celui du bloc `uart`, et reflashe |
| Le XIAO redémarre quand le satellite est branché | Chute de tension sur un câble long | Mesure la tension au radar ; câble plus court ou fils plus gros |
| Journaux USB muets sur le XIAO du WC | Normal si le logger est sur l'UART | Le fichier garde `hardware_uart: USB_SERIAL_JTAG` : GPIO44 sert au satellite |
| Présence qui ne retombe jamais | Seuil trop bas dans une porte, objet qui bouge (rideau, ventilateur) | Ligne de base à refaire, seuil de cette porte relevé ou porte max baissée |
| Personne immobile perdue | Seuil `still` trop haut, ou LD2450 trop loin | Baisser le `still threshold` de la porte ; pour le LD2450, c'est sa limite |
| Wi-Fi faible (S2 mini) | Antenne sur la carte | Version XIAO avec antenne N2420 |

## Références

- Composant ESPHome [`ld2410`](https://esphome.io/components/sensor/ld2410/) : toutes les options, les seuils par défaut, le mode ingénieur.
- Composant ESPHome [`ld2450`](https://esphome.io/components/sensor/ld2450/) : cibles, zones, délais.
- [Manuel HLK-LD2410C](https://www.sudo.is/docs/esphome/components/ld2410/HLK-LD2410C_manual_v1.00.pdf) : portes, montage, radôme.
- [Zones LD2450 dans Home Assistant](https://esp32.co.uk/ld2450-zones-home-assistant-coordinates-exclusion-zones/) : méthode de relevé des coordonnées.
- [Plotly Graph Card](https://github.com/dbuezas/lovelace-plotly-graph-card) pour la carte du plan.
