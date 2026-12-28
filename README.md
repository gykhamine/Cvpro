# CV Pro

Lancer depuis ce dossier :

    python3 -m cvpro

La page s'ouvre sur http://127.0.0.1:8000/.

Il faut Python 3.10+, reportlab, python-docx, Pillow et PyMuPDF.

Les données sont enregistrées dans `~/.local/share/cvpro/donnees.json`.

| Route | Rôle | Fonction |
|---|---|---|
| GET /api/config | modèles et champs | donnees |
| GET /api/donnees | CV enregistré | donnees.charger |
| POST /api/photo | import de la photo | photo.importer |
| POST /api/apercu | sauvegarde et aperçu | donnees.enregistrer, rendu_pdf.pages_png |
| POST /api/export/pdf | PDF | rendu_pdf.vers_pdf |
| POST /api/export/docx | Word | rendu_word.vers_docx |
| POST /api/export/png | image | rendu_pdf.vers_png |

## Application mobile

Les boutons sont dans `actions/`. « 0_creer_mon_cv » et les boutons 1 à 6 ouvrent le formulaire, sans question ; la page crée le PDF, le Word ou l'image et donne le lien. Les exports arrivent aussi dans l'onglet Canal.
