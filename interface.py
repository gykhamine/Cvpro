"""Interface GTK4 reproduisant la maquette de l'application web."""
from pathlib import Path

import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Gdk", "4.0")
from gi.repository import Gdk, Gio, GLib, Gtk  # noqa: E402

from cvpro import photo  # noqa: E402
from cvpro.donnees import AREAS, DESIGNS, FIELDS, LISTS, charger, enregistrer, vide  # noqa: E402
from cvpro.mise_en_page import nettoyer  # noqa: E402
from cvpro.rendu_pdf import pages_png, vers_pdf, vers_png  # noqa: E402
from cvpro.rendu_word import vers_docx  # noqa: E402

CSS = """
window.cvpro { background: #eef1f4; color: #1c232b; font-size: 16px; }
.cvpro label { color: #1c232b; }
.cvpro .section { background: #ffffff; border-radius: 10px; padding: 14px; }
.cvpro .h1 { font-size: 22px; font-weight: bold; }
.cvpro .h2 { font-size: 17px; font-weight: bold; }
.cvpro .champ { font-size: 13px; color: #4a5562; }
.cvpro entry, .cvpro .zone {
  background: #ffffff; color: #1c232b; border: 1px solid #c5ccd4;
  border-radius: 7px; min-height: 40px; }
.cvpro textview, .cvpro textview text { background: #ffffff; color: #1c232b; }
.cvpro button.bouton {
  background-image: none; background-color: #1f3a5f; border: none;
  border-radius: 7px; padding: 11px 12px; box-shadow: none; }
.cvpro button.bouton label { color: #ffffff; }
.cvpro button.bouton.sec, .cvpro button.bouton.design { background-color: #e2e6eb; }
.cvpro button.bouton.sec label, .cvpro button.bouton.design label { color: #1c232b; }
.cvpro button.bouton.design.on { background-color: #1f3a5f; }
.cvpro button.bouton.design.on label { color: #ffffff; }
.cvpro .item { border-left: 3px solid #c5ccd4; padding-left: 10px; }
.cvpro .page { background: #ffffff; box-shadow: 0 1px 6px rgba(0,0,0,0.2); }
.cvpro .barre { background: #ffffff; padding: 10px; box-shadow: 0 -1px 6px rgba(0,0,0,0.13); }
"""


class Borne(Gtk.Widget):
    """Centre son enfant et limite sa largeur (le « max-width » de la maquette)."""

    def __init__(self, enfant, maximum):
        super().__init__(hexpand=True)
        self.enfant = enfant
        self.maximum = maximum
        enfant.set_parent(self)

    def _largeur(self, disponible):
        minimum = self.enfant.measure(Gtk.Orientation.HORIZONTAL, -1)[0]
        return max(minimum, min(disponible, self.maximum))

    def do_get_request_mode(self):
        return Gtk.SizeRequestMode.HEIGHT_FOR_WIDTH

    def do_measure(self, orientation, pour):
        if orientation == Gtk.Orientation.HORIZONTAL:
            minimum = self.enfant.measure(orientation, -1)[0]
            return (minimum, max(minimum, self.maximum), -1, -1)
        if pour >= 0:
            pour = self._largeur(pour)
        minimum, naturel = self.enfant.measure(orientation, pour)[:2]
        return (minimum, naturel, -1, -1)

    def do_size_allocate(self, largeur, hauteur, ligne_de_base):
        zone = Gdk.Rectangle()
        zone.width = self._largeur(largeur)
        zone.height = hauteur
        zone.x = max(0, (largeur - zone.width) // 2)
        zone.y = 0
        self.enfant.size_allocate(zone, ligne_de_base)

    def do_dispose(self):
        if self.enfant is not None:
            self.enfant.unparent()
            self.enfant = None
        Gtk.Widget.do_dispose(self)


def boite(espace=0, horizontale=False, classes=()):
    sens = Gtk.Orientation.HORIZONTAL if horizontale else Gtk.Orientation.VERTICAL
    b = Gtk.Box(orientation=sens, spacing=espace)
    for c in classes:
        b.add_css_class(c)
    return b


def etiquette(texte, classe):
    e = Gtk.Label(label=texte, xalign=0, wrap=True)
    e.add_css_class(classe)
    return e


def bouton(texte, action, classe=None):
    b = Gtk.Button(label=texte)
    b.add_css_class("bouton")
    if classe:
        b.add_css_class(classe)
    b.connect("clicked", lambda _b: action())
    return b


def vider(conteneur):
    while (enfant := conteneur.get_first_child()) is not None:
        conteneur.remove(enfant)


class Fenetre(Gtk.ApplicationWindow):
    def __init__(self, application):
        super().__init__(application=application, title="CV Pro",
                         default_width=680, default_height=860)
        self.add_css_class("cvpro")
        self.d = charger()
        self.attente = 0
        self.chargement = False
        self.glissieres = {}
        self.couleurs = {}
        self.boutons_design = []
        self._construire()
        self.remplir()
        self.connect("close-request", self._fermer)

    # ---------- structure ----------
    def _section(self, parent, titre=None):
        s = boite(4, classes=("section",))
        if titre:
            s.append(etiquette(titre, "h2"))
        parent.append(s)
        return s

    def _construire(self):
        principal = boite(12)
        for poser in (principal.set_margin_top, principal.set_margin_start,
                      principal.set_margin_end, principal.set_margin_bottom):
            poser(12)
        principal.append(etiquette("CV Pro", "h1"))
        self._construire_design(self._section(principal, "Design"))
        self._construire_photo(self._section(principal, "Photo"))
        self.formulaire = self._section(principal)
        section = self._section(principal, "Aperçu")
        self.apercu = boite(10)
        section.append(self.apercu)
        section.append(bouton("Tout effacer", self._confirmer_effacement, "sec"))

        defilement = Gtk.ScrolledWindow(vexpand=True)
        defilement.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
        defilement.set_child(Borne(principal, 640))

        barre = boite(8, horizontale=True)
        barre.set_homogeneous(True)
        for texte, action in (("PDF", lambda: self.exporter(vers_pdf, "pdf")),
                              ("Word", lambda: self.exporter(vers_docx, "docx")),
                              ("Image", lambda: self.exporter(vers_png, "png"))):
            barre.append(bouton(texte, action))
        bas = boite(classes=("barre",))
        bas.append(Borne(barre, 616))

        racine = boite()
        racine.append(defilement)
        racine.append(bas)
        self.set_child(racine)

    def _construire_design(self, section):
        grille = Gtk.Grid(column_spacing=8, row_spacing=8, column_homogeneous=True)
        for n, design in enumerate(DESIGNS):
            b = bouton(design["n"], lambda n=n: self._choisir_design(n), "design")
            grille.attach(b, n % 3, n // 3, 1, 1)
            self.boutons_design.append(b)
        section.append(grille)

        ligne = boite(8, horizontale=True)
        ligne.set_homogeneous(True)
        for cle, libelle in (("accent", "Couleur principale"), ("side", "Couleur du fond coloré")):
            colonne = boite(2)
            colonne.append(etiquette(libelle, "champ"))
            choix = Gtk.ColorDialogButton(dialog=Gtk.ColorDialog(with_alpha=False))
            choix.connect("notify::rgba", self._couleur_changee, cle)
            colonne.append(choix)
            ligne.append(colonne)
            self.couleurs[cle] = choix
        section.append(ligne)

    def _construire_photo(self, section):
        section.append(bouton("Choisir une photo", self._choisir_photo, "sec"))
        for cle, libelle, mini, maxi, pas in (("zoom", "Zoom", 1, 3, 0.05),
                                              ("px", "Cadrage horizontal", 0, 1, 0.02),
                                              ("py", "Cadrage vertical", 0, 1, 0.02)):
            section.append(etiquette(libelle, "champ"))
            ajustement = Gtk.Adjustment(lower=mini, upper=maxi, step_increment=pas,
                                        page_increment=pas * 5)
            glissiere = Gtk.Scale(orientation=Gtk.Orientation.HORIZONTAL,
                                  adjustment=ajustement, draw_value=False)
            glissiere.connect("value-changed", self._glissiere_changee, cle)
            section.append(glissiere)
            self.glissieres[cle] = glissiere
        section.append(bouton("Retirer la photo", self._retirer_photo, "sec"))

    # ---------- formulaire ----------
    def _champ(self, parent, libelle, objet, cle, zone=False):
        parent.append(etiquette(libelle, "champ"))
        valeur = objet[cle] or ""
        if zone:
            vue = Gtk.TextView(wrap_mode=Gtk.WrapMode.WORD_CHAR, accepts_tab=False,
                               top_margin=9, bottom_margin=9, left_margin=9, right_margin=9)
            vue.set_size_request(-1, 80)
            tampon = vue.get_buffer()
            tampon.set_text(valeur)

            def saisie(t):
                objet[cle] = t.get_text(t.get_start_iter(), t.get_end_iter(), False)
                self.rafraichir()

            tampon.connect("changed", saisie)
            cadre = boite(classes=("zone",))
            vue.set_hexpand(True)
            cadre.append(vue)
            parent.append(cadre)
            return

        entree = Gtk.Entry(text=valeur)

        def modifie(e):
            objet[cle] = e.get_text()
            self.rafraichir()

        entree.connect("changed", modifie)
        parent.append(entree)

    def _construire_formulaire(self):
        f = self.formulaire
        vider(f)
        f.append(etiquette("Informations", "h2"))
        for cle, libelle, zone in FIELDS:
            self._champ(f, libelle, self.d, cle, zone)
        for cle, (titre, noms) in LISTS.items():
            entete = etiquette(titre, "h2")
            entete.set_margin_top(18)
            f.append(entete)
            for n, rangee in enumerate(self.d[cle]):
                item = boite(4, classes=("item",))
                item.set_margin_top(12)
                for i, nom in enumerate(noms):
                    self._champ(item, nom, rangee, i, i == 3)
                item.append(bouton("Supprimer", lambda c=cle, n=n: self._supprimer(c, n), "sec"))
                f.append(item)
            f.append(bouton("Ajouter", lambda c=cle: self._ajouter(c), "sec"))
        for cle, libelle in AREAS:
            self._champ(f, libelle, self.d, cle, True)

    def remplir(self):
        """Recopie les données dans tous les contrôles."""
        self.chargement = True
        for cle, glissiere in self.glissieres.items():
            glissiere.set_value(self.d[cle])
        for cle, choix in self.couleurs.items():
            couleur = Gdk.RGBA()
            couleur.parse(self.d[cle])
            choix.set_rgba(couleur)
        for n, b in enumerate(self.boutons_design):
            if n == self.d["design"]:
                b.add_css_class("on")
            else:
                b.remove_css_class("on")
        self._construire_formulaire()
        self.chargement = False
        self.rafraichir()

    # ---------- actions ----------
    def _choisir_design(self, n):
        self.d["design"] = n
        self.remplir()

    def _couleur_changee(self, choix, _param, cle):
        if self.chargement:
            return
        c = choix.get_rgba()
        self.d[cle] = "#" + "".join(f"{round(v * 255):02x}" for v in (c.red, c.green, c.blue))
        self.rafraichir()

    def _glissiere_changee(self, glissiere, cle):
        if not self.chargement:
            self.d[cle] = glissiere.get_value()
            self.rafraichir()

    def _ajouter(self, cle):
        self.d[cle].append(["", "", "", ""])
        self._construire_formulaire()
        self.rafraichir()

    def _supprimer(self, cle, n):
        del self.d[cle][n]
        # Reconstruction différée : le bouton cliqué fait partie du formulaire.
        GLib.idle_add(self._reconstruire)

    def _reconstruire(self):
        self._construire_formulaire()
        self.rafraichir()
        return GLib.SOURCE_REMOVE

    def _choisir_photo(self):
        filtre = Gtk.FileFilter(name="Images")
        filtre.add_pixbuf_formats()
        filtres = Gio.ListStore.new(Gtk.FileFilter)
        filtres.append(filtre)
        dialogue = Gtk.FileDialog(title="Choisir une photo", filters=filtres)
        dialogue.open(self, None, self._photo_choisie)

    def _photo_choisie(self, dialogue, resultat):
        try:
            fichier = dialogue.open_finish(resultat)
        except GLib.Error:
            return  # sélection annulée
        try:
            self.d["photo"] = photo.importer(fichier.get_path())
        except Exception as erreur:
            print(f"CV Pro : {erreur}")
            self.alerte("Image illisible. Choisissez une photo JPG ou PNG.")
            return
        self.rafraichir()

    def _retirer_photo(self):
        self.d["photo"] = ""
        self.rafraichir()

    def _confirmer_effacement(self):
        dialogue = Gtk.AlertDialog(message="Effacer toutes les informations ?",
                                   buttons=["Annuler", "Effacer"],
                                   cancel_button=0, default_button=0)
        dialogue.choose(self, None, self._effacement_repondu)

    def _effacement_repondu(self, dialogue, resultat):
        try:
            reponse = dialogue.choose_finish(resultat)
        except GLib.Error:
            return
        if reponse == 1:
            self.d = vide()
            self.remplir()

    def alerte(self, message):
        Gtk.AlertDialog(message=message).show(self)

    # ---------- aperçu et fichiers ----------
    def rafraichir(self):
        if self.chargement:
            return
        if self.attente:
            GLib.source_remove(self.attente)
        self.attente = GLib.timeout_add(250, self._dessiner)

    def _dessiner(self):
        self.attente = 0
        enregistrer(self.d)
        try:
            textures = [Gdk.Texture.new_from_bytes(GLib.Bytes.new(p))
                        for p in pages_png(self.d, 2)]
        except Exception as erreur:
            vider(self.apercu)
            self.apercu.append(etiquette(f"Aperçu impossible : {erreur}", "champ"))
            return GLib.SOURCE_REMOVE
        vider(self.apercu)
        for texture in textures:
            image = Gtk.Picture(paintable=texture, can_shrink=True,
                                content_fit=Gtk.ContentFit.CONTAIN)
            image.add_css_class("page")
            self.apercu.append(image)
        return GLib.SOURCE_REMOVE

    def exporter(self, produire, extension):
        """Enregistre dans Téléchargements, comme le faisait le navigateur."""
        nom = "".join(c for c in nettoyer(self.d["name"]) if c.isalnum() or c in " _.-").strip()
        base = f"CV {nom or 'sans nom'}"
        dossier = Path(GLib.get_user_special_dir(GLib.UserDirectory.DIRECTORY_DOWNLOAD)
                       or Path.home())
        try:
            contenu = produire(self.d)
            dossier.mkdir(parents=True, exist_ok=True)
            chemin = dossier / f"{base}.{extension}"
            numero = 1
            while chemin.exists():
                chemin = dossier / f"{base} ({numero}).{extension}"
                numero += 1
            chemin.write_bytes(contenu)
        except Exception as erreur:
            self.alerte(f"La création du fichier a échoué : {erreur}")
            return
        self.alerte(f"Fichier enregistré : {chemin}")

    def _fermer(self, _fenetre):
        if self.attente:
            GLib.source_remove(self.attente)
            self.attente = 0
        enregistrer(self.d)
        return False


class Application(Gtk.Application):
    def __init__(self):
        super().__init__(application_id="org.gykhamine.CvPro")

    def do_startup(self):
        Gtk.Application.do_startup(self)
        Gtk.Settings.get_default().set_property("gtk-application-prefer-dark-theme", False)
        style = Gtk.CssProvider()
        if hasattr(style, "load_from_string"):
            style.load_from_string(CSS)
        else:
            style.load_from_data(CSS.encode())
        Gtk.StyleContext.add_provider_for_display(
            Gdk.Display.get_default(), style, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)

    def do_activate(self):
        (self.get_active_window() or Fenetre(self)).present()


def main():
    return Application().run(None)
