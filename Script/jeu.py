import tkinter as tk
from math import hypot
import time
from pathlib import Path

from ennemi import Ennemi
from ennemi_rapide import EnnemiRapide
from ennemi_resistant import EnnemiResistant
from niveau import Niveau
from tour import Tour


class Jeu:
    LARGEUR = 900
    HAUTEUR = 620
    CHEMIN = [
        (0, 155), (180, 155), (180, 315), (410, 315),
        (410, 155), (650, 155), (650, 455), (900, 455),
    ]
    FABRIQUE_ENNEMIS = {
        "normal": Ennemi,
        "rapide": EnnemiRapide,
        "resistant": EnnemiResistant,
    }

    def __init__(self, fenetre):
        self.fenetre = fenetre
        self.fenetre.title("Défense du royaume - Tower Defense")
        self.fenetre.resizable(False, False)
        self.canvas = tk.Canvas(
            fenetre, width=self.LARGEUR, height=self.HAUTEUR,
            bg="#263b32", highlightthickness=0,
        )
        self.canvas.pack()
        dossier_sprites = Path(__file__).resolve().parent.parent / "Sprit"
        self.sprites = {
            nom: tk.PhotoImage(master=fenetre, file=str(dossier_sprites / fichier))
            for nom, fichier in {
                "normal": "ennemi_normal.png",
                "rapide": "ennemi_rapide.png",
                "resistant": "ennemi_resistant.png",
                "tour": "tour.png",
                "base": "base.png",
            }.items()
        }
        self.canvas.bind("<Button-1>", self._clic)
        self.canvas.bind("<Motion>", self._deplacer_souris)

        self.etat = "menu"
        self.niveau_numero = 1
        self.vies = 20
        self.argent = 150
        self.tours = []
        self.ennemis = []
        self.ennemis_a_creer = []
        self.niveau = None
        self.temps_apparition = 0
        self.temps_transition = 0
        self.temps_precedent = 0
        self.mode_placement = False
        self.souris = (0, 0)
        self.message = ""
        self.message_expiration = 0
        self._dessiner()
        self.fenetre.after(40, self._actualiser)

    def _commencer(self):
        self.etat = "jeu"
        self.niveau_numero = 1
        self.vies = 20
        self.argent = 150
        self.tours = []
        self.ennemis = []
        self.mode_placement = False
        self._commencer_niveau()

    def _commencer_niveau(self):
        self.niveau = Niveau(self.niveau_numero)
        self.ennemis_a_creer = list(self.niveau.ennemis)
        self.temps_apparition = 0.8
        self.temps_transition = 0
        self._annoncer("Niveau {} !".format(self.niveau_numero))

    def _annoncer(self, texte):
        self.message = texte
        self.message_expiration = 2.0

    def _actualiser(self):
        temps = time.monotonic()
        dt = min(temps - self.temps_precedent, 0.1) if self.temps_precedent else 0
        self.temps_precedent = temps

        if self.etat == "jeu":
            self._mettre_a_jour(dt)
        self._dessiner()
        self.fenetre.after(40, self._actualiser)

    def _mettre_a_jour(self, dt):
        if self.message_expiration > 0:
            self.message_expiration -= dt
        if self.ennemis_a_creer:
            self.temps_apparition -= dt
            if self.temps_apparition <= 0:
                type_ennemi = self.ennemis_a_creer.pop(0)
                self.ennemis.append(self.FABRIQUE_ENNEMIS[type_ennemi]())
                self.temps_apparition = self.niveau.intervalle

        restants = []
        for ennemi in self.ennemis:
            if ennemi.avancer(dt, self.CHEMIN):
                self.vies -= 1
                if self.vies <= 0:
                    self.etat = "termine"
                    self._annoncer("La base est tombée !")
                    return
            elif ennemi.vivant:
                restants.append(ennemi)
        self.ennemis = restants

        for tour in self.tours:
            tour.attaquer(self.ennemis, dt)
        vivants = []
        for ennemi in self.ennemis:
            if ennemi.vivant:
                vivants.append(ennemi)
            else:
                self.argent += ennemi.recompense
        self.ennemis = vivants

        if not self.ennemis and not self.ennemis_a_creer:
            self.temps_transition += dt
            if self.temps_transition >= 2:
                if self.niveau_numero == 5:
                    self.etat = "victoire"
                    self._annoncer("Victoire ! Le royaume est sauvé.")
                else:
                    self.niveau_numero += 1
                    self._commencer_niveau()

    def _clic(self, evenement):
        x, y = evenement.x, evenement.y
        if y < 72:
            if 15 <= x <= 165:
                if self.etat in ("menu", "termine", "victoire"):
                    self._commencer()
                elif self.etat == "pause":
                    self.etat = "jeu"
                    self.temps_precedent = time.monotonic()
                elif self.etat == "jeu":
                    self.etat = "pause"
                return
            if 175 <= x <= 325 and self.etat == "jeu":
                self.etat = "menu"
                self.tours = []
                self.ennemis = []
                self.ennemis_a_creer = []
                self.mode_placement = False
                return
            if 335 <= x <= 500 and self.etat == "jeu":
                if self.argent >= Tour.PRIX:
                    self.mode_placement = not self.mode_placement
                    self._annoncer("Cliquez sur le terrain pour placer une tour." if self.mode_placement
                                   else "Placement annulé.")
                else:
                    self._annoncer("Pas assez d'or pour acheter une tour.")
                return

        if self.etat == "jeu" and self.mode_placement:
            self._placer_tour(x, y)

    def _placer_tour(self, x, y):
        if y < 80 or x < 22 or x > self.LARGEUR - 22 or y > self.HAUTEUR - 22:
            return
        if any(
            self._distance_segment(x, y, depart, arrivee) < 35
            for depart, arrivee in zip(self.CHEMIN, self.CHEMIN[1:])
        ):
            self._annoncer("Impossible de construire sur le chemin.")
            return
        if any(hypot(x - tour.x, y - tour.y) < 42 for tour in self.tours):
            self._annoncer("Les tours sont trop proches.")
            return
        self.tours.append(Tour(x, y))
        self.argent -= Tour.PRIX
        self.mode_placement = False

    @staticmethod
    def _distance_segment(x, y, depart, arrivee):
        dx, dy = arrivee[0] - depart[0], arrivee[1] - depart[1]
        longueur_carree = dx * dx + dy * dy
        if longueur_carree == 0:
            return hypot(x - depart[0], y - depart[1])
        proportion = max(0, min(1, ((x - depart[0]) * dx + (y - depart[1]) * dy) / longueur_carree))
        projection_x = depart[0] + proportion * dx
        projection_y = depart[1] + proportion * dy
        return hypot(x - projection_x, y - projection_y)

    def _deplacer_souris(self, evenement):
        self.souris = (evenement.x, evenement.y)

    def _bouton(self, x1, x2, texte, actif=True):
        couleur = "#327a5d" if actif else "#59645e"
        self.canvas.create_rectangle(x1, 13, x2, 58, fill=couleur, outline="")
        self.canvas.create_text((x1 + x2) / 2, 35, text=texte, fill="white",
                                font=("Segoe UI", 11, "bold"))

    def _dessiner(self):
        c = self.canvas
        c.delete("all")
        c.create_rectangle(0, 0, self.LARGEUR, 72, fill="#192721", outline="")

        if self.etat in ("menu", "termine", "victoire"):
            self._bouton(15, 165, "JOUER" if self.etat == "menu" else "REJOUER")
            c.create_text(450, 180, text="DÉFENSE DU ROYAUME",
                          fill="#f3d982", font=("Segoe UI", 30, "bold"))
            c.create_text(450, 245, text="Protégez votre base pendant cinq niveaux !",
                          fill="white", font=("Segoe UI", 15))
            c.create_text(450, 293, text="Normal : équilibré     Rapide : fragile mais vif     Résistant : lent et robuste",
                          fill="#d2e6d9", font=("Segoe UI", 12))
            if self.etat != "menu":
                c.create_text(450, 360, text=self.message, fill="#f3d982",
                              font=("Segoe UI", 20, "bold"))
            c.create_text(450, 510, text="Cliquez sur JOUER pour commencer.",
                          fill="#bdcfc4", font=("Segoe UI", 12))
            return

        self._bouton(15, 165, "REPRENDRE" if self.etat == "pause" else "PAUSE")
        self._bouton(175, 325, "ARRÊTER")
        self._bouton(335, 500, "TOUR - 60 OR", self.etat == "jeu")
        c.create_text(590, 35, text="Niveau : {}/5".format(self.niveau_numero),
                      fill="white", font=("Segoe UI", 13, "bold"))
        c.create_text(715, 35, text="Base : {}".format(self.vies),
                      fill="#ffb5a8", font=("Segoe UI", 13, "bold"))
        c.create_text(825, 35, text="Or : {}".format(self.argent),
                      fill="#f3d982", font=("Segoe UI", 13, "bold"))

        c.create_rectangle(0, 72, self.LARGEUR, self.HAUTEUR, fill="#527b4c", outline="")
        c.create_line(self.CHEMIN, fill="#c4ad78", width=52, capstyle=tk.ROUND, joinstyle=tk.ROUND)
        c.create_line(self.CHEMIN, fill="#d7c594", width=42, capstyle=tk.ROUND, joinstyle=tk.ROUND)
        c.create_image(875, 445, image=self.sprites["base"])
        c.create_text(875, 477, text="BASE", fill="white", font=("Segoe UI", 9, "bold"))

        for tour in self.tours:
            c.create_image(tour.x, tour.y, image=self.sprites["tour"])
        for ennemi in self.ennemis:
            r = ennemi.rayon
            if isinstance(ennemi, EnnemiRapide):
                sprite = self.sprites["rapide"]
            elif isinstance(ennemi, EnnemiResistant):
                sprite = self.sprites["resistant"]
            else:
                sprite = self.sprites["normal"]
            c.create_image(ennemi.x, ennemi.y, image=sprite)
            c.create_rectangle(ennemi.x - 17, ennemi.y - r - 9,
                               ennemi.x + 17, ennemi.y - r - 5, fill="#542d2d", outline="")
            largeur_vie = max(0, 34 * ennemi.vie / ennemi.vie_max)
            c.create_rectangle(ennemi.x - 17, ennemi.y - r - 9,
                               ennemi.x - 17 + largeur_vie, ennemi.y - r - 5,
                               fill="#63d471", outline="")

        if self.mode_placement:
            x, y = self.souris
            c.create_oval(x - 9, y - 9, x + 9, y + 9,
                          fill="#c6d9ff", outline="#334b73", width=2)
        if self.etat == "pause":
            c.create_rectangle(0, 72, self.LARGEUR, self.HAUTEUR, fill="#101820", stipple="gray50")
            c.create_text(450, 290, text="PARTIE EN PAUSE", fill="white",
                          font=("Segoe UI", 26, "bold"))
        if self.message_expiration > 0 and self.etat == "jeu":
            c.create_text(450, 100, text=self.message, fill="white",
                          font=("Segoe UI", 14, "bold"))
