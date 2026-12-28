"""API HTTP : relie la page web aux fonctions Python du projet."""
import base64
import io
import json
import os
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from cvpro import photo
from cvpro.donnees import AREAS, DESIGNS, FIELDS, LISTS, charger, enregistrer, vide
from cvpro.rendu_pdf import pages_png, vers_pdf, vers_png
from cvpro.rendu_word import vers_docx

HOTE, PORT = "127.0.0.1", 8000
WEB = Path(__file__).parent / "web"
STATIQUES = {"/": ("index.html", "text/html; charset=utf-8"),
             "/app.js": ("app.js", "text/javascript; charset=utf-8")}
EXPORTS = {
    "/api/export/pdf": (vers_pdf, "application/pdf"),
    "/api/export/docx": (vers_docx, "application/vnd.openxmlformats-officedocument"
                                    ".wordprocessingml.document"),
    "/api/export/png": (vers_png, "image/png"),
}
# Les rendus et la sauvegarde passent un par un.
VERROU = threading.Lock()


def _base64(octets):
    return base64.b64encode(octets).decode("ascii")


def _conserver(d, contenu, extension):
    """Sous Serena : garde la fiche client et copie l'export dans l'onglet Canal."""
    if not os.environ.get("SERENA_CANAL"):
        return
    from clients import dossier, garder
    from commun import SORTIES, envoyer_au_canal
    if d["name"].strip():
        garder(d)
    SORTIES.mkdir(exist_ok=True)
    chemin = SORTIES / f"CV_{dossier(d['name'])}.{extension}"
    chemin.write_bytes(contenu)
    envoyer_au_canal(chemin)


class Requetes(BaseHTTPRequestHandler):
    def _repondre(self, contenu, type_mime="application/json", code=200):
        if not isinstance(contenu, bytes):
            contenu = json.dumps(contenu, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", type_mime)
        self.send_header("Content-Length", str(len(contenu)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(contenu)

    def _local(self):
        """Refuse les requêtes adressées à un autre nom que ce serveur."""
        port = self.server.server_address[1]
        if self.headers.get("Host") in (f"{HOTE}:{port}", f"localhost:{port}"):
            return True
        self._repondre({"erreur": "hôte refusé"}, code=403)
        return False

    def _corps(self):
        return self.rfile.read(int(self.headers.get("Content-Length") or 0))

    def do_GET(self):
        if not self._local():
            return
        if self.path in STATIQUES:
            nom, type_mime = STATIQUES[self.path]
            self._repondre((WEB / nom).read_bytes(), type_mime)
        elif self.path == "/api/config":
            self._repondre({"designs": DESIGNS, "fields": FIELDS, "lists": LISTS,
                            "areas": AREAS, "vide": vide()})
        elif self.path == "/api/donnees":
            self._repondre(charger())
        else:
            self._repondre({"erreur": "introuvable"}, code=404)

    def do_POST(self):
        if not self._local():
            return
        corps = self._corps()
        try:
            if self.path == "/api/photo":
                if self.headers.get("Content-Type") != "application/octet-stream":
                    return self._repondre({"erreur": "type refusé"}, code=415)
                return self._repondre({"photo": photo.importer(io.BytesIO(corps))})
            if self.headers.get("Content-Type") != "application/json":
                return self._repondre({"erreur": "type refusé"}, code=415)
            d = vide()
            d.update({k: v for k, v in json.loads(corps).items() if k in d})
            with VERROU:
                if self.path == "/api/apercu":
                    enregistrer(d)
                    return self._repondre({"pages": [_base64(p) for p in pages_png(d, 2)]})
                if self.path in EXPORTS:
                    produire, type_mime = EXPORTS[self.path]
                    contenu = produire(d)
                    _conserver(d, contenu, self.path.rsplit("/", 1)[1])
                    return self._repondre(contenu, type_mime)
            self._repondre({"erreur": "introuvable"}, code=404)
        except Exception as erreur:
            self._repondre({"erreur": str(erreur)}, code=400)

    def log_message(self, *arguments):
        pass


def main():
    serveur = ThreadingHTTPServer((HOTE, PORT), Requetes)
    adresse = f"http://{HOTE}:{PORT}/"
    print(f"CV Pro : {adresse} (Ctrl+C pour arrêter)")
    threading.Timer(0.5, webbrowser.open, (adresse,)).start()
    try:
        serveur.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        serveur.server_close()
