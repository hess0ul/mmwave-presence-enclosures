# Retour d'expérience

[English](../en/field-notes.md) · [Retour à l'accueil](../../README.fr.md)

Ce que les capteurs donnent une fois au mur, dans un vrai appartement : ce qui marche, ce qui coince, et les réglages retenus. Relevés de décembre 2026, sur trois capteurs en service : WC, salle de bain, entrée du couloir.

## En deux mots

- Le couloir (LD2450) marche bien une fois sa zone dessinée.
- Le WC et la salle de bain (LD2410C) détectent bien leur pièce, mais **aussi la pièce voisine** à travers la cloison. C'est le défaut principal, et aucun réglage ne le corrige vraiment.

## Le problème des pièces voisines (LD2410C)

Le LD2410C donne une distance, pas une position. Depuis la salle de bain, une personne assise dans le WC est vue entre 1,5 et 2,2 m, avec une énergie de 90 à 100 % : exactement la même tranche que la baignoire. Le radar ne peut pas faire la différence.

Ce qui a été essayé :

| Essai | Résultat |
|---|---|
| Monter les seuils de la tranche | la baignoire n'est plus vue non plus |
| Passer en résolution 0,2 m | même tranche, même problème |
| Baisser la portée (porte max 2) | la baignoire sort du champ, la lumière clignote sous la douche |

Pistes pour la suite :

- déplacer le capteur sur la cloison commune, pour qu'il tourne le dos à la pièce voisine ;
- remplacer le LD2410C par un radar qui donne une position (X, Y), ce qui permet de dessiner une zone.

## Réglages retenus

**WC (LD2410C).** Résolution 0,2 m : 9 portes de 20 cm, portée 1,8 m, bien adaptée à une petite pièce. Seuils des portes 2 à 8 calculés sur 8 minutes pièce vide (maximum + 10). Délai radar 2 s.

**Salle de bain (LD2410C).** Résolution 0,75 m, porte max 3 (3 m), seuils d'usine, délai radar 2 s. À la portée d'usine (6 m), le radar voyait des cibles à 5 m, à travers le mur.

**Couloir (LD2450).** Zone 1 en `Detection`, limitée à 3,5 m devant le radar. Sans zone, il voyait dans une chambre par la porte ouverte et la lumière du couloir s'allumait 6 à 9 fois par heure. Délai de présence 2 s.

Dans les trois cas, le délai est réglé dans le radar et Home Assistant n'ajoute aucune temporisation.

## Pièges rencontrés

- **Zone du LD2450 qui ne s'enregistre pas.** Règle d'abord le type de zone, puis écris les quatre bornes une par une, avec environ 3 s entre chaque. Envoyées d'un coup, deux bornes revenaient à 0.
- **Réglages « Inconnu » au démarrage (LD2410C).** L'ESP interroge parfois le radar trop tôt. Les fichiers ESPHome relisent les réglages 15 s après le démarrage.
- **Le mode ingénieur remplit l'historique.** Environ 18 valeurs par seconde. Coupe-le après le calibrage, et exclus les énergies par porte de l'historique de Home Assistant.
- **Trace fantôme en sortant (LD2410C).** Le radar garde environ 8 s une cible immobile après la sortie. Une automatisation qui dépend de la distance doit attendre plus longtemps que ça avant de se déclencher (15 s ici).
- **Le LD2450 voit quelqu'un entrer dans le WC** pendant une vingtaine de secondes. Accepté tel quel.

## Tests

| Test | WC | Salle de bain | Couloir |
|---|---|---|---|
| Entrée | OK | OK | OK |
| Immobile | OK (65 s) | OK | non testé |
| Sortie | OK | OK | OK |
| Pièce voisine | non testé | **échec** (WC vu à travers la cloison) | corrigé par la zone |

Pas encore posés : le fond de couloir et les deux chambres.
