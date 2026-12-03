class Ennemi:
    """Ennemi de base qui suit le chemin du niveau."""

    nom = "Normal"
    sprite = "normal"
    couleur = "#e85d5d"
    vie_max = 50
    vitesse = 70
    recompense = 10
    rayon = 13

    def __init__(self):
        self.vie = self.vie_max
        self.segment = 0
        self.x, self.y = 0, 155

    @property
    def vivant(self):
        return self.vie > 0

    def avancer(self, dt, chemin):
        """Déplace l'ennemi et renvoie True s'il atteint la base."""
        distance_restante = self.vitesse * dt
        while distance_restante > 0 and self.segment < len(chemin) - 1:
            depart = chemin[self.segment]
            arrivee = chemin[self.segment + 1]
            dx, dy = arrivee[0] - self.x, arrivee[1] - self.y
            longueur = (dx * dx + dy * dy) ** 0.5
            if longueur <= distance_restante:
                self.x, self.y = arrivee
                self.segment += 1
                distance_restante -= longueur
            elif longueur:
                self.x += dx / longueur * distance_restante
                self.y += dy / longueur * distance_restante
                distance_restante = 0
        return self.segment >= len(chemin) - 1

