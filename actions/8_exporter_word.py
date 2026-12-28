# 8_exporter_word.py — COMPÉTENCE
import sys
sys.path.insert(0, ".")

from commun import exporter
from cvpro.rendu_word import vers_docx

exporter(vers_docx, "docx")
