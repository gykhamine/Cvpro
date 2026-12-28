"""Rendu Word (python-docx)."""
import io

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml.parser import OxmlElement
from docx.shared import Emu, Pt, RGBColor, Twips

from cvpro.donnees import AREAS, DESIGNS, LISTS, apparence, contacts, lignes, rangees, sans_marque
from cvpro.mise_en_page import melange, sombre
from cvpro.photo import cadrer

# Éléments de w:pPr qui doivent suivre w:shd (ordre imposé par le schéma OOXML).
APRES_SHD = ("w:tabs", "w:suppressAutoHyphens", "w:kinsoku", "w:wordWrap",
             "w:overflowPunct", "w:topLinePunct", "w:autoSpaceDE", "w:autoSpaceDN",
             "w:bidi", "w:adjustRightInd", "w:snapToGrid", "w:spacing", "w:ind",
             "w:contextualSpacing", "w:mirrorIndents", "w:suppressOverlap", "w:jc",
             "w:textDirection", "w:textAlignment", "w:textboxTightWrap",
             "w:outlineLvl", "w:divId", "w:cnfStyle", "w:rPr", "w:sectPr", "w:pPrChange")


def _element(nom, **attributs):
    e = OxmlElement(nom)
    for cle, valeur in attributs.items():
        e.set(qn("w:" + cle), str(valeur))
    return e


def _trame(couleur):
    return _element("w:shd", val="clear", color="auto", fill=couleur[1:])


class RenduWord:
    def __init__(self, d):
        self.d = d
        self.design = DESIGNS[d["design"]]
        famille, rond = apparence(d, self.design)
        self.police = {"sans": "Arial", "serif": "Times New Roman", "mono": "Courier New"}[famille]
        self.photo = cadrer(d, rond)

    def para(self, cible, s, taille=10, gras=False, couleur="#1c232b", centre=False,
             apres=60, trame=None, filet=None):
        p = cible.add_paragraph()
        p.paragraph_format.space_after = Twips(apres)
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER if centre else WD_ALIGN_PARAGRAPH.LEFT
        pPr = p._p.get_or_add_pPr()
        if filet:
            bordure = _element("w:pBdr")
            bordure.append(_element("w:bottom", val="single", sz=6, space=1, color=filet[1:]))
            pPr.insert_element_before(bordure, "w:shd", *APRES_SHD)
        if trame:
            pPr.insert_element_before(_trame(trame), *APRES_SHD)
        for i, morceau in enumerate(str(s).split("\n")):
            run = p.add_run()
            if i:
                run.add_break()
            run.add_text(morceau)
            run.bold = gras
            run.font.size = Pt(taille * self.d["taille"])
            run.font.name = self.police
            run.font.color.rgb = RGBColor.from_string(couleur[1:].upper())
        return p

    def puce(self, cible, s, signe="•", **options):
        if not s.strip():
            return
        p = self.para(cible, signe + "\t" + s.strip(), **options)
        p.paragraph_format.left_indent = Twips(240)
        p.paragraph_format.first_line_indent = Twips(-240)
        p.paragraph_format.tab_stops.add_tab_stop(Twips(240))

    def titre(self, cible, s, couleur):
        if self.design.get("bar"):
            self.para(cible, s.upper(), taille=11.5, gras=True,
                      trame=melange(self.d["accent"], 0.85), apres=100)
        elif self.design.get("head"):
            p = self.para(cible, s, taille=13, gras=True, apres=100)
            bordure = _element("w:pBdr")
            bordure.append(_element("w:left", val="single", sz=36, space=6,
                                    color=self.d["accent"][1:]))
            p._p.get_or_add_pPr().insert_element_before(bordure, "w:shd", *APRES_SHD)
        else:
            self.para(cible, s.upper(), taille=11.5, gras=True, couleur=couleur,
                      filet=couleur, apres=100)

    def portrait(self, cible):
        if not self.photo:
            return
        p = cible.add_paragraph()
        p.alignment = (WD_ALIGN_PARAGRAPH.RIGHT if self.design.get("bar")
                       else WD_ALIGN_PARAGRAPH.LEFT if self.design.get("head")
                       else WD_ALIGN_PARAGRAPH.CENTER)
        cote = Emu(130 * 9525)
        p.add_run().add_picture(io.BytesIO(self.photo), width=cote, height=cote)

    def identite(self, cible, **options):
        self.para(cible, self.d["name"] or " ", taille=24, gras=True, **options)
        self.para(cible, self.d["title"] or " ", taille=13, apres=160, **options)

    def complements(self, cible, encre, couleur_titre):
        for cle, libelle in AREAS:
            valeurs = lignes(self.d, cle)
            if valeurs:
                self.titre(cible, libelle.split(" (")[0], couleur_titre)
                for v in valeurs:
                    self.puce(cible, sans_marque(v), couleur=encre)

    def corps(self, cible):
        accent = self.d["accent"]
        if self.d["summary"].strip():
            self.titre(cible, "Profil", accent)
            self.para(cible, self.d["summary"])
        for cle in ("exp", "edu"):
            liste = rangees(self.d, cle)
            if not liste:
                continue
            self.titre(cible, LISTS[cle][0], accent)
            for poste, lieu, periode, description in liste:
                self.puce(cible, poste, taille=11, gras=True, apres=0)
                p = self.para(cible, "  |  ".join(v for v in (lieu, periode) if v.strip()),
                              couleur=accent, apres=20)
                p.paragraph_format.left_indent = Twips(240)
                for ligne in description.split("\n"):
                    self.puce(cible, sans_marque(ligne), "–", apres=20)
                p.paragraph_format.space_after = Twips(80)

    def cellule(self, cellule, largeur, fond):
        cellule.width = Twips(largeur)
        tcPr = cellule._tc.get_or_add_tcPr()
        if fond:
            tcPr.append(_trame(fond))
        marges = _element("w:tcMar")
        for cote, valeur in (("top", 120), ("left", 180), ("right", 180)):
            marges.append(_element("w:" + cote, w=valeur, type="dxa"))
        tcPr.append(marges)
        # Retire le paragraphe vide créé avec la cellule.
        cellule._tc.remove(cellule.paragraphs[0]._p)

    def deux_colonnes(self, doc):
        d, gauche = self.d, self.design["side"] == "left"
        fond = self.design.get("fill")
        encre = "#ffffff" if fond and sombre(d["side"]) else "#1c232b"
        couleur_titre = encre if fond else d["accent"]
        largeurs = (3400, 7000) if gauche else (7000, 3400)
        table = doc.add_table(rows=1, cols=2)
        table.autofit = False
        for colonne, largeur in zip(table.columns, largeurs):
            colonne.width = Twips(largeur)
        cellules = table.rows[0].cells
        cote, principale = (cellules[0], cellules[1]) if gauche else (cellules[1], cellules[0])
        self.cellule(cote, 3400, d["side"] if fond else None)
        self.cellule(principale, 7000, None)

        self.portrait(cote)
        if contacts(d):
            self.titre(cote, "Contact", couleur_titre)
            for v in contacts(d):
                self.para(cote, v, couleur=encre)
        self.complements(cote, encre, couleur_titre)
        # Une cellule Word doit contenir au moins un paragraphe.
        if not cote.paragraphs:
            self.para(cote, "")
        self.identite(principale, couleur=d["accent"])
        self.corps(principale)

    def une_colonne(self, doc):
        d, style, apres = self.d, {}, 160
        if self.design.get("band") or self.design.get("head"):
            fond = d["side"] if self.design.get("band") else melange(d["accent"], 0.9)
            style = {"couleur": "#ffffff" if sombre(fond) else "#1c232b", "trame": fond}
            apres = 200
        self.portrait(doc)
        self.identite(doc, **style)
        filet = d["accent"] if self.design.get("bar") else None
        self.para(doc, "  |  ".join(contacts(d)), apres=apres, filet=filet, **style)
        self.corps(doc)
        self.complements(doc, "#1c232b", d["accent"])

    def produire(self):
        doc = Document()
        section = doc.sections[0]
        section.page_width, section.page_height = Twips(11906), Twips(16838)
        section.top_margin = section.bottom_margin = Twips(700)
        section.left_margin = section.right_margin = Twips(700)
        if self.design.get("side"):
            self.deux_colonnes(doc)
        else:
            self.une_colonne(doc)
        tampon = io.BytesIO()
        doc.save(tampon)
        return tampon.getvalue()


def vers_docx(d):
    return RenduWord(d).produire()
