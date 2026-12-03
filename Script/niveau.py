class Niveau:
    """Décrit la composition et le rythme d'apparition d'un niveau."""

    TYPES = ("normal", "rapide", "resistant")

    def __init__(self, numero):
        if not 1 <= numero <= 5:
            raise ValueError("Le numéro du niveau doit être compris entre 1 et 5.")
        self.numero = numero
        self.ennemis = self._creer_vague()
        self.intervalle = max(0.45, 1.15 - numero * 0.1)

    def _creer_vague(self):
        composition = {
            1: ["normal"] * 8 + ["rapide"] * 3,
            2: ["normal"] * 8 + ["rapide"] * 5 + ["resistant"] * 2,
            3: ["normal"] * 9 + ["rapide"] * 7 + ["resistant"] * 4,
            4: ["normal"] * 10 + ["rapide"] * 8 + ["resistant"] * 6,
            5: ["normal"] * 12 + ["rapide"] * 10 + ["resistant"] * 9,
        }
        return composition[self.numero]

