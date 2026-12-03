"""Génère les sprites pixel art du jeu sans dépendance externe."""

import struct
import zlib
from pathlib import Path


TAILLE = 48
TRANSPARENT = (0, 0, 0, 0)


class Sprite:
    def __init__(self):
        self.pixels = [[TRANSPARENT for _ in range(TAILLE)] for _ in range(TAILLE)]

    def point(self, x, y, couleur):
        if 0 <= x < TAILLE and 0 <= y < TAILLE:
            if isinstance(couleur, str):
                couleur = tuple(bytes.fromhex(couleur[1:])) + (255,)
            self.pixels[y][x] = couleur

    def rectangle(self, x1, y1, x2, y2, couleur):
        for y in range(max(0, y1), min(TAILLE, y2)):
            for x in range(max(0, x1), min(TAILLE, x2)):
                self.point(x, y, couleur)

    def ellipse(self, x1, y1, x2, y2, couleur):
        centre_x, centre_y = (x1 + x2) / 2, (y1 + y2) / 2
        rayon_x, rayon_y = (x2 - x1) / 2, (y2 - y1) / 2
        for y in range(max(0, y1), min(TAILLE, y2 + 1)):
            for x in range(max(0, x1), min(TAILLE, x2 + 1)):
                if ((x - centre_x) / rayon_x) ** 2 + ((y - centre_y) / rayon_y) ** 2 <= 1:
                    self.point(x, y, couleur)

    def ligne(self, x1, y1, x2, y2, couleur, epaisseur=1):
        dx, dy = abs(x2 - x1), abs(y2 - y1)
        pas_x = 1 if x1 < x2 else -1
        pas_y = 1 if y1 < y2 else -1
        erreur = dx - dy
        while True:
            rayon = epaisseur // 2
            self.rectangle(x1 - rayon, y1 - rayon, x1 + rayon + 1, y1 + rayon + 1, couleur)
            if x1 == x2 and y1 == y2:
                break
            double_erreur = erreur * 2
            if double_erreur > -dy:
                erreur -= dy
                x1 += pas_x
            if double_erreur < dx:
                erreur += dx
                y1 += pas_y

    def polygone(self, points, couleur, contour=None):
        minimum_y = max(0, min(point[1] for point in points))
        maximum_y = min(TAILLE - 1, max(point[1] for point in points))
        for y in range(minimum_y, maximum_y + 1):
            intersections = []
            for index, (x1, y1) in enumerate(points):
                x2, y2 = points[(index + 1) % len(points)]
                if y1 <= y < y2 or y2 <= y < y1:
                    intersections.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
            intersections.sort()
            for index in range(0, len(intersections) - 1, 2):
                debut = max(0, int(intersections[index]))
                fin = min(TAILLE - 1, int(intersections[index + 1]))
                for x in range(debut, fin + 1):
                    self.point(x, y, couleur)
        if contour:
            for index, point in enumerate(points):
                suivante = points[(index + 1) % len(points)]
                self.ligne(point[0], point[1], suivante[0], suivante[1], contour)

    def enregistrer(self, chemin):
        scanlines = b"".join(
            b"\x00" + bytes(component for pixel in ligne for component in pixel)
            for ligne in self.pixels
        )
        donnees = b"\x89PNG\r\n\x1a\n"
        donnees += self._bloc(b"IHDR", struct.pack(">IIBBBBB", TAILLE, TAILLE, 8, 6, 0, 0, 0))
        donnees += self._bloc(b"IDAT", zlib.compress(scanlines, 9))
        donnees += self._bloc(b"IEND", b"")
        chemin.write_bytes(donnees)

    @staticmethod
    def _bloc(nom, contenu):
        donnees = nom + contenu
        return struct.pack(">I", len(contenu)) + donnees + struct.pack(">I", zlib.crc32(donnees) & 0xFFFFFFFF)


def ennemi_normal():
    s = Sprite()
    s.polygone([(7, 17), (2, 10), (11, 13), (16, 8), (31, 8), (37, 14), (45, 10), (41, 20)], "#315b36", "#172b20")
    s.ellipse(7, 9, 41, 42, "#4e9b55")
    s.rectangle(10, 14, 38, 35, "#4e9b55")
    s.rectangle(12, 12, 36, 16, "#68b968")
    s.rectangle(12, 34, 18, 42, "#315b36")
    s.rectangle(30, 34, 36, 42, "#315b36")
    s.rectangle(15, 20, 20, 26, "#fff1bd")
    s.rectangle(28, 20, 33, 26, "#fff1bd")
    s.point(18, 22, "#1c281a")
    s.point(31, 22, "#1c281a")
    s.rectangle(21, 29, 28, 31, "#743d38")
    s.rectangle(19, 28, 21, 30, "#f5d477")
    s.rectangle(28, 28, 30, 30, "#f5d477")
    s.rectangle(4, 22, 8, 31, "#7b4e34")
    return s


def ennemi_rapide():
    s = Sprite()
    s.polygone([(7, 13), (13, 5), (34, 5), (42, 13), (38, 35), (32, 42), (16, 42), (9, 35)],
               "#593b43", "#241c2a")
    s.polygone([(12, 15), (16, 8), (32, 8), (37, 15), (34, 31), (29, 37), (19, 37), (14, 31)],
               "#a84d4d", "#452b36")
    s.rectangle(16, 17, 22, 21, "#ffe88a")
    s.rectangle(27, 17, 33, 21, "#ffe88a")
    s.rectangle(18, 18, 20, 20, "#fffdf2")
    s.rectangle(29, 18, 31, 20, "#fffdf2")
    s.polygone([(17, 26), (31, 26), (27, 32), (21, 32)], "#291e27")
    s.rectangle(21, 27, 27, 29, "#eebd8a")
    s.polygone([(8, 15), (2, 9), (5, 23), (12, 28)], "#ba5b54", "#452b36")
    s.polygone([(38, 15), (46, 9), (43, 24), (36, 28)], "#ba5b54", "#452b36")
    s.ligne(14, 39, 8, 46, "#d5a45f", 3)
    s.ligne(33, 39, 40, 46, "#d5a45f", 3)
    return s


def ennemi_resistant():
    s = Sprite()
    s.ellipse(7, 8, 41, 43, "#293340")
    s.rectangle(9, 14, 39, 36, "#45596c")
    s.polygone([(13, 16), (18, 9), (31, 9), (36, 16), (34, 30), (29, 36), (19, 36), (14, 30)],
               "#9ba9ad", "#35434d")
    s.rectangle(13, 17, 35, 21, "#c7d0c8")
    s.polygone([(12, 20), (22, 23), (19, 30), (12, 31), (9, 26)], "#617b8a", "#35434d")
    s.rectangle(17, 23, 21, 26, "#ffda78")
    s.rectangle(27, 23, 31, 26, "#ffda78")
    s.rectangle(21, 28, 27, 30, "#35434d")
    s.polygone([(8, 29), (18, 31), (17, 41), (7, 39)], "#9e493e", "#55332f")
    s.polygone([(20, 32), (28, 32), (31, 41), (18, 41)], "#667c8b", "#35434d")
    s.rectangle(18, 41, 23, 45, "#9ba9ad")
    s.rectangle(28, 41, 34, 45, "#9ba9ad")
    s.polygone([(3, 17), (9, 14), (13, 21), (11, 36), (5, 38), (2, 32)], "#566b7a", "#293340")
    s.rectangle(4, 21, 9, 31, "#bdc5bb")
    return s


def tour():
    s = Sprite()
    s.ellipse(5, 34, 43, 46, "#27372d")
    s.rectangle(10, 29, 38, 42, "#626f72")
    s.rectangle(8, 35, 40, 43, "#899291")
    s.rectangle(12, 40, 36, 44, "#46535a")
    s.rectangle(16, 16, 32, 37, "#73533d")
    s.rectangle(14, 13, 34, 31, "#98704a")
    s.rectangle(12, 10, 36, 17, "#c1a06a")
    s.rectangle(10, 7, 15, 14, "#d8c493")
    s.rectangle(20, 7, 25, 14, "#d8c493")
    s.rectangle(30, 7, 35, 14, "#d8c493")
    s.rectangle(18, 16, 30, 18, "#d8c493")
    s.rectangle(21, 19, 27, 27, "#283d43")
    s.rectangle(22, 20, 26, 26, "#82c5cf")
    s.rectangle(23, 21, 25, 24, "#d9f4da")
    s.rectangle(19, 31, 22, 37, "#d1b878")
    s.rectangle(26, 31, 29, 37, "#d1b878")
    s.rectangle(13, 37, 35, 39, "#a9b0a7")
    return s


def base():
    s = Sprite()
    s.ellipse(3, 36, 45, 47, "#29392f")
    s.rectangle(7, 19, 41, 41, "#53646b")
    s.rectangle(10, 16, 38, 38, "#78888a")
    s.rectangle(5, 13, 13, 23, "#a3a99a")
    s.rectangle(18, 10, 26, 21, "#a3a99a")
    s.rectangle(35, 13, 43, 23, "#a3a99a")
    s.rectangle(7, 11, 15, 15, "#d2c49b")
    s.rectangle(20, 8, 28, 12, "#d2c49b")
    s.rectangle(37, 11, 45, 15, "#d2c49b")
    s.rectangle(13, 23, 18, 30, "#35464d")
    s.rectangle(30, 23, 35, 30, "#35464d")
    s.rectangle(20, 27, 28, 41, "#493b35")
    s.rectangle(22, 31, 26, 41, "#c49b55")
    s.rectangle(23, 18, 25, 24, "#573c32")
    s.polygone([(25, 18), (37, 21), (25, 24)], "#d9a83f", "#81552c")
    s.rectangle(8, 38, 40, 42, "#9da49a")
    return s


def generer_sprites(dossier=None):
    if dossier is None:
        dossier = Path(__file__).resolve().parent.parent / "Sprit"
    else:
        dossier = Path(dossier)
    dossier.mkdir(parents=True, exist_ok=True)
    sprites = {
        "ennemi_normal.png": ennemi_normal(),
        "ennemi_rapide.png": ennemi_rapide(),
        "ennemi_resistant.png": ennemi_resistant(),
        "tour.png": tour(),
        "base.png": base(),
    }
    for nom, image in sprites.items():
        image.enregistrer(dossier / nom)
    print("{} sprites générés dans {}".format(len(sprites), dossier))


def main():
    generer_sprites()


if __name__ == "__main__":
    main()
