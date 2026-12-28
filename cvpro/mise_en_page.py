"""Mise en page : une seule liste d'objets pour l'aperçu, le PDF et l'image."""
import re
import unicodedata

from reportlab.pdfbase.pdfmetrics import stringWidth

from cvpro.donnees import AREAS, DESIGNS, H, LISTS, W, apparence, contacts, lignes, rangees
from cvpro.photo import cadrer

POLICES = {"sans": "Helvetica", "sansB": "Helvetica-Bold",
           "serif": "Times-Roman", "serifB": "Times-Bold",
           "mono": "Courier", "monoB": "Courier-Bold"}
HORS_JEU = re.compile(r"[^\n\x20-\x7e\xa0-\xff€‘’“”–—•…œŒ]")


def nettoyer(s):
    """Remplace les caractères que les polices PDF standard ne savent pas écrire."""
    def simplifier(m):
        return re.sub(r"[^\x20-\x7e]", "", unicodedata.normalize("NFD", m.group()))
    return HORS_JEU.sub(simplifier, str(s or "").replace("\t", " "))


def rvb(h):
    return tuple(int(h[i:i + 2], 16) / 255 for i in (1, 3, 5))


def sombre(h):
    r, g, b = rvb(h)
    return 0.299 * r + 0.587 * g + 0.114 * b < 0.55


def melange(h, t):
    return "#" + "".join(f"{round((v + (1 - v) * t) * 255):02x}" for v in rvb(h))


class Colonne:
    def __init__(self, x, w, y, encre, titre):
        self.x, self.w, self.y, self.p = x, w, y, 0
        self.encre, self.titre = encre, titre


class MiseEnPage:
    def __init__(self, d):
        self.d = d
        self.design = DESIGNS[d["design"]]
        self.famille, rond = apparence(d, self.design)
        self.photo = cadrer(d, rond)
        self.pages = []

    # ---------- primitives ----------
    def page(self, n):
        while len(self.pages) <= n:
            ops = []
            if self.design.get("fill"):
                x = 0 if self.design["side"] == "left" else W - 190
                ops.append({"t": "rect", "x": x, "y": 0, "w": 190, "h": H, "c": self.d["side"]})
            if self.design.get("timeline"):
                ops.append({"t": "rect", "x": 0, "y": 0, "w": 10, "h": H, "c": self.d["accent"]})
            self.pages.append(ops)
        return self.pages[n]

    def rect(self, p, x, y, w, h, couleur):
        op = {"t": "rect", "x": x, "y": y, "w": w, "h": h, "c": couleur}
        self.page(p).append(op)
        return op

    def place(self, c, h):
        if c.y + h > H - 36:
            c.p += 1
            c.y = 40

    def couper(self, s, police, taille, largeur):
        resultat = []
        for paragraphe in nettoyer(s).split("\n"):
            courant = ""
            for mot in re.split(" +", paragraphe):
                essai = f"{courant} {mot}" if courant else mot
                if stringWidth(essai, police, taille) <= largeur:
                    courant = essai
                    continue
                if courant:
                    resultat.append(courant)
                while stringWidth(mot, police, taille) > largeur and len(mot) > 1:
                    n = len(mot) - 1
                    while n > 1 and stringWidth(mot[:n], police, taille) > largeur:
                        n -= 1
                    resultat.append(mot[:n])
                    mot = mot[n:]
                courant = mot
            resultat.append(courant)
        return resultat

    def texte(self, c, s, taille=10, gras=False, couleur=None, centre=False, marge=0):
        if not s or not str(s).strip():
            return
        taille *= self.d["taille"]
        police = POLICES[self.famille + ("B" if gras else "")]
        for ligne in self.couper(s, police, taille, c.w):
            self.place(c, taille * 1.35)
            largeur = stringWidth(ligne, police, taille)
            x = c.x + (c.w - largeur) / 2 if centre else c.x
            self.page(c.p).append({"t": "text", "s": ligne, "x": x, "y": c.y + taille,
                                   "size": taille, "font": police, "c": couleur or c.encre})
            c.y += taille * 1.35
        c.y += marge

    # ---------- blocs ----------
    def titre(self, c, s):
        self.place(c, 55)
        c.y += 8
        self.texte(c, s.upper(), 11.5, gras=True, couleur=c.titre, centre=self.design.get("center"))
        self.rect(c.p, c.x, c.y + 1, c.w, 1, c.titre)
        c.y += 9

    def portrait(self, c, taille, x=None):
        if not self.photo:
            return
        if x is None:
            x = c.x + (c.w - taille) / 2
        self.page(c.p).append({"t": "img", "x": x, "y": c.y, "w": taille, "h": taille,
                               "src": self.photo})
        c.y += taille + 14

    def entrees(self, c, cle):
        liste = rangees(self.d, cle)
        if not liste:
            return
        nom, accent = LISTS[cle][0], self.d["accent"]
        centre = self.design.get("center")
        if self.design.get("margin"):
            self.place(c, 60)
            c.y += 6
            marge = Colonne(40, 110, c.y, accent, accent)
            marge.p = c.p
            self.texte(marge, nom.upper(), 11, gras=True, couleur=accent)
        else:
            self.titre(c, nom)
        for poste, lieu, periode, description in liste:
            self.place(c, 45)
            p, y, x, w = c.p, c.y, c.x, c.w
            if self.design.get("timeline"):
                c.x += 14
                c.w -= 14
                self.rect(p, x, y + 3, 6, 6, accent)
            self.texte(c, poste, 11, gras=True, centre=centre)
            self.texte(c, "  |  ".join(v for v in (lieu, periode) if v.strip()), 9.5,
                       couleur=accent, centre=centre)
            self.texte(c, description, 10, centre=centre)
            if self.design.get("timeline") and c.p == p:
                self.rect(p, x + 2.5, y + 12, 1, max(0, c.y - y - 9), melange(accent, 0.5))
            c.x, c.w = x, w
            c.y += 8

    def complements(self, c):
        for cle, libelle in AREAS:
            valeurs = lignes(self.d, cle)
            if not valeurs:
                continue
            self.titre(c, libelle.split(" (")[0])
            for v in valeurs:
                self.texte(c, v, 10, centre=self.design.get("center"), marge=2)

    def profil(self, c):
        if self.d["summary"].strip():
            self.titre(c, "Profil")
            self.texte(c, self.d["summary"], 10, centre=self.design.get("center"))

    def identite(self, c, couleur, centre=False):
        self.texte(c, self.d["name"], 24, gras=True, couleur=couleur, centre=centre)
        self.texte(c, self.d["title"], 13, couleur=couleur, centre=centre, marge=6)

    # ---------- dispositions ----------
    def composer(self):
        self.page(0)
        if self.design.get("side"):
            self._deux_colonnes()
        else:
            self._une_colonne()
        return self.pages

    def _deux_colonnes(self):
        d, A = self.d, self.d["accent"]
        gauche = self.design["side"] == "left"
        fond = self.design.get("fill")
        encre = "#ffffff" if fond and sombre(d["side"]) else "#1c232b"
        s = Colonne(24 if gauche else W - 168, 144, 36, encre, encre if fond else A)
        m = Colonne(214 if gauche else 32, 349, 40, "#1c232b", A)
        self.portrait(s, 120)
        if contacts(d):
            self.titre(s, "Contact")
            for v in contacts(d):
                self.texte(s, v, 9.5, marge=3)
        self.complements(s)
        self.identite(m, A)
        self.profil(m)
        self.entrees(m, "exp")
        self.entrees(m, "edu")

    def _une_colonne(self):
        d, A, S = self.d, self.d["accent"], self.d["side"]
        epure = self.design.get("margin")
        ligne_contacts = "  |  ".join(contacts(d))
        m = Colonne(40, W - 80, 36, "#1c232b", A)
        if self.design.get("band"):
            encre = "#ffffff" if sombre(S) else "#1c232b"
            bandeau = self.rect(0, 0, 0, W, 0, S)
            h = Colonne(40, 370 if self.photo else W - 80, 34, encre, encre)
            self.identite(h, encre)
            self.texte(h, ligne_contacts, 9.5)
            self.portrait(Colonne(0, 0, 28, encre, encre), 105, W - 145)
            bandeau["h"] = max(h.y + 18, 160 if self.photo else 0)
            m.y = bandeau["h"] + 10
        elif epure:
            h = Colonne(170, 290 if self.photo else 385, 44, "#1c232b", A)
            self.identite(h, A)
            self.texte(h, ligne_contacts, 9.5)
            self.portrait(Colonne(0, 0, 40, A, A), 85, W - 125)
            m.x, m.w = 170, 385
            m.y = max(h.y, 135 if self.photo else 0) + 14
        else:
            self.portrait(m, 100)
            self.identite(m, A, True)
            self.texte(m, ligne_contacts, 9.5, centre=True)

        if not epure:
            self.profil(m)
        elif d["summary"].strip():
            t = Colonne(40, 110, m.y, A, A)
            self.texte(t, "PROFIL", 11, gras=True)
            self.texte(m, d["summary"], 10, marge=8)
        self.entrees(m, "exp")
        self.entrees(m, "edu")

        if not epure:
            self.complements(m)
            return
        for cle, libelle in AREAS:
            if not lignes(d, cle):
                continue
            self.place(m, 40)
            t = Colonne(40, 110, m.y, A, A)
            t.p = m.p
            self.texte(t, libelle.split(" (")[0].upper(), 9.5, gras=True)
            self.texte(m, ", ".join(lignes(d, cle)), 10)
            m.y = max(m.y, t.y if t.p == m.p else m.y) + 10


def mettre_en_page(d):
    return MiseEnPage(d).composer()
