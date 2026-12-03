# Défense du royaume

Jeu de tower defense en Python, réalisé avec Tkinter (inclus avec la plupart des
installations Python). Il comporte cinq niveaux et trois ennemis : normal,
rapide et résistant.

## Lancer le jeu

Depuis le dossier `Script`, exécutez :

```powershell
python main.py
```

Les sprites PNG sont dans `Sprit` et sont recréés automatiquement s'il en
manque. Pour les régénérer, lancez `python generer_sprites.py` depuis le
dossier `Script`.

## Commandes

- **JOUER** : commencer une partie ; les ennemis apparaissent automatiquement.
- **TOUR - 60 OR** puis clic sur le terrain : acheter et placer une tour.
- **PAUSE / REPRENDRE** : suspendre ou reprendre la partie.
- **ARRÊTER** : interrompre la partie et revenir à l'écran d'accueil.
- Après une victoire ou une défaite, **REJOUER** démarre une nouvelle partie.
