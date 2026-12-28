"""Mise en page : une seule liste d'objets pour l'aperçu, le PDF et l'image."""
import re
import unicodedata

from reportlab.pdfbase.pdfmetrics import stringWidth

from cvpro.donnees import AREAS, DESIGNS, H, LISTS, W, apparence, contacts, lignes, rangees, sans_marque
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
            if self.design.get("bar"):
                ops.append({"t": "rect", "x": 0, "y": 0, "w": W, "h": 12, "c": self.d["accent"]})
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
        if self.design.get("bar"):
            # Barre teintée sur toute la largeur.
            self.rect(c.p, c.x, c.y, c.w, 20, melange(self.d["accent"], 0.85))
            t = Colonne(c.x + 8, c.w - 16, c.y + 2, "#1c232b", "#1c232b")
            t.p = c.p
            self.texte(t, s.upper(), 11.5, gras=True)
            c.y = max(t.y + 2, c.y + 20) + 8
        elif self.design.get("head"):
            # Repère vertical devant le titre.
            self.rect(c.p, c.x, c.y + 1, 4, 14, self.d["accent"])
            t = Colonne(c.x + 11, c.w - 11, c.y, "#1c232b", "#1c232b")
            t.p = c.p
            self.texte(t, s, 13, gras=True)
            c.y = t.y + 7
        else:
            self.texte(c, s.upper(), 11.5, gras=True, couleur=c.titre)
            self.rect(c.p, c.x, c.y + 1, c.w, 1, c.titre)
            c.y += 9

    def puce(self, c, s, signe="•", taille=10, gras=False, marge=0):
        """Marqueur à gauche, texte en retrait."""
        if not s or not str(s).strip():
            return
        corps = taille * self.d["taille"]
        self.place(c, corps * 1.35)
        self.page(c.p).append({"t": "text", "s": signe, "x": c.x + 1, "y": c.y + corps,
                               "size": corps, "font": POLICES[self.famille + ("B" if gras else "")],
                               "c": c.encre})
        x, w = c.x, c.w
        c.x, c.w = x + 11, w - 11
        self.texte(c, s, taille, gras=gras, marge=marge)
        c.x, c.w = x, w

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
        self.titre(c, nom)
        for poste, lieu, periode, description in liste:
            self.place(c, 45)
            p, y, x, w = c.p, c.y, c.x, c.w
            frise = self.design.get("timeline")
            retrait = 14 if frise else 11
            if frise:
                self.rect(p, x, y + 3, 6, 6, accent)
                c.x, c.w = x + retrait, w - retrait
                self.texte(c, poste, 11, gras=True)
            else:
                self.puce(c, poste, taille=11, gras=True)
                c.x, c.w = x + retrait, w - retrait
            self.texte(c, "  |  ".join(v for v in (lieu, periode) if v.strip()), 9.5,
                       couleur=accent)
            for ligne in description.split("\n"):
                self.puce(c, sans_marque(ligne), "–")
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
                self.puce(c, sans_marque(v), marge=2)

    def profil(self, c):
        if self.d["summary"].strip():
            self.titre(c, "Profil")
            self.texte(c, self.d["summary"], 10)

    def identite(self, c, couleur):
        self.texte(c, self.d["name"], 24, gras=True, couleur=couleur)
        self.texte(c, self.d["title"], 13, couleur=couleur, marge=6)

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
        ligne_contacts = "  |  ".join(contacts(d))
        m = Colonne(40, W - 80, 36, "#1c232b", A)
        large = W - 180 if self.photo else W - 80
        if self.design.get("band") or self.design.get("head"):
            bande = self.design.get("band")
            fond = S if bande else melange(A, 0.9)
            encre = "#ffffff" if sombre(fond) else "#1c232b"
            entete = self.rect(0, 0, 0, W, 0, fond)
            h = Colonne(150 if self.photo and not bande else 40, large, 34, encre, encre)
            self.identite(h, encre)
            self.texte(h, ligne_contacts, 9.5)
            self.portrait(Colonne(0, 0, 28, encre, encre), 105 if bande else 92,
                          W - 145 if bande else 40)
            entete["h"] = max(h.y + 18, (160 if bande else 146) if self.photo else 0)
            m.y = entete["h"] + 10
        else:  # Classique : identité à gauche, photo à droite, filet
            h = Colonne(40, large, 40, "#1c232b", A)
            self.identite(h, "#1c232b")
            self.texte(h, ligne_contacts, 9.5)
            self.portrait(Colonne(0, 0, 34, A, A), 90, W - 130)
            y = max(h.y, 128 if self.photo else 0) + 8
            self.rect(0, 40, y, W - 80, 2, A)
            m.y = y + 8

        self.profil(m)
        self.entrees(m, "exp")
        self.entrees(m, "edu")
        self.complements(m)


def mettre_en_page(d):
    return MiseEnPage(d).composer()
