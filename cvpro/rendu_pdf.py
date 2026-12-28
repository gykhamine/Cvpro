"""Rendus PDF (reportlab) puis images (PyMuPDF) à partir de ce même PDF."""
import io

from PIL import Image
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen.canvas import Canvas

from cvpro.donnees import H, W
from cvpro.mise_en_page import mettre_en_page, rvb


def vers_pdf(d):
    tampon = io.BytesIO()
    toile = Canvas(tampon, pagesize=(W, H))
    toile.setTitle("CV " + d["name"])
    for ops in mettre_en_page(d):
        for o in ops:
            if o["t"] == "img":
                toile.drawImage(ImageReader(io.BytesIO(o["src"])), o["x"], H - o["y"] - o["h"],
                                width=o["w"], height=o["h"], mask="auto")
            elif o["t"] == "rect":
                toile.setFillColorRGB(*rvb(o["c"]))
                toile.rect(o["x"], H - o["y"] - o["h"], o["w"], o["h"], stroke=0, fill=1)
            else:
                toile.setFillColorRGB(*rvb(o["c"]))
                toile.setFont(o["font"], o["size"])
                toile.drawString(o["x"], H - o["y"], o["s"])
        toile.showPage()
    toile.save()
    return tampon.getvalue()


def pages_png(d, echelle):
    """Une image PNG (octets) par page."""
    import pymupdf  # requis seulement pour les images
    with pymupdf.open(stream=vers_pdf(d), filetype="pdf") as doc:
        matrice = pymupdf.Matrix(echelle, echelle)
        return [page.get_pixmap(matrix=matrice, alpha=False).tobytes("png") for page in doc]


def vers_png(d):
    """Toutes les pages empilées dans une seule image."""
    pages = [Image.open(io.BytesIO(p)) for p in pages_png(d, 3)]
    image = Image.new("RGB", (pages[0].width, sum(p.height for p in pages)), "white")
    y = 0
    for page in pages:
        image.paste(page, (0, y))
        y += page.height
    tampon = io.BytesIO()
    image.save(tampon, "PNG")
    return tampon.getvalue()
