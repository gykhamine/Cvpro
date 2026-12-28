"""Import et cadrage de la photo (Pillow)."""
import base64
import io

from PIL import Image, ImageDraw, ImageOps


def importer(chemin):
    """Lit une image, la réduit à 1200 px et la rend en JPEG base64."""
    with Image.open(chemin) as source:
        # Le navigateur appliquait l'orientation EXIF tout seul.
        image = ImageOps.exif_transpose(source).convert("RGBA")
    fond = Image.new("RGB", image.size, "white")
    fond.paste(image, mask=image.getchannel("A"))
    fond.thumbnail((1200, 1200), Image.Resampling.LANCZOS)
    tampon = io.BytesIO()
    fond.save(tampon, "JPEG", quality=90)
    return base64.b64encode(tampon.getvalue()).decode("ascii")


def cadrer(d, rond):
    """Carré 500x500 en PNG (octets), rond si demandé ; None sans photo."""
    if not d["photo"]:
        return None
    image = Image.open(io.BytesIO(base64.b64decode(d["photo"]))).convert("RGBA")
    cote = min(image.size) / d["zoom"]
    x = (image.width - cote) * d["px"]
    y = (image.height - cote) * d["py"]
    carre = image.resize((500, 500), Image.Resampling.LANCZOS, box=(x, y, x + cote, y + cote))
    if rond:
        masque = Image.new("L", (2000, 2000), 0)
        ImageDraw.Draw(masque).ellipse((0, 0, 1999, 1999), fill=255)
        carre.putalpha(masque.resize((500, 500), Image.Resampling.LANCZOS))
    tampon = io.BytesIO()
    carre.save(tampon, "PNG")
    return tampon.getvalue()
