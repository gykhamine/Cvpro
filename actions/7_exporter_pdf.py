# 7_exporter_pdf.py — COMPÉTENCE
import sys
sys.path.insert(0, ".")

from commun import exporter
from cvpro.rendu_pdf import vers_pdf

exporter(vers_pdf, "pdf")
