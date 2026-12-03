import tkinter as tk

from jeu import Jeu


def main():
    fenetre = tk.Tk()
    Jeu(fenetre)
    fenetre.mainloop()


if __name__ == "__main__":
    main()
