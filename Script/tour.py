from math import hypot


class Tour:
    PRIX = 60
    sprite = "tour"

    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.portee = 135
        self.degats = 24
        self.delai_tir = 0.65
        self.rechargement = 0

    def attaquer(self, ennemis, dt):
        self.rechargement = max(0, self.rechargement - dt)
        if self.rechargement:
            return None

        cibles = [
            ennemi for ennemi in ennemis
            if ennemi.vivant and hypot(ennemi.x - self.x, ennemi.y - self.y) <= self.portee
        ]
        if not cibles:
            return None

        cible = max(cibles, key=lambda ennemi: ennemi.segment * 10000 + ennemi.x + ennemi.y)
        cible.vie -= self.degats
        self.rechargement = self.delai_tir
        return cible

