# 9_exporter_image.py — COMPÉTENCE
import sys
sys.path.insert(0, ".")

from commun import exporter
from cvpro.rendu_pdf import vers_png

exporter(vers_png, "png")
