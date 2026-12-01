"""
Utilitaires de génération de documents PDF pour SmartPreschool.
"""
from datetime import date
from io import BytesIO

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
from reportlab.pdfgen import canvas


def _draw_attestation_page(c: canvas.Canvas, inscription) -> None:
    """Dessine une attestation d'inscription sur la page courante du canvas."""
    width, height = A4
    eleve = inscription.eleve
    classe = inscription.classe
    annee = classe.annee_scolaire

    # Bordure décorative de page
    c.setStrokeColor(colors.HexColor("#1f4e79"))
    c.setLineWidth(2)
    c.rect(1.5 * cm, 1.5 * cm, width - 3 * cm, height - 3 * cm)
    c.setLineWidth(0.5)
    c.rect(1.7 * cm, 1.7 * cm, width - 3.4 * cm, height - 3.4 * cm)

    # En-tête de l'établissement
    c.setFillColor(colors.HexColor("#1f4e79"))
    c.setFont("Helvetica-Bold", 18)
    c.drawCentredString(width / 2, height - 3.2 * cm, "ÉTABLISSEMENT SCOLAIRE SMARTPRESCHOOL")

    c.setFillColor(colors.HexColor("#555555"))
    c.setFont("Helvetica", 11)
    c.drawCentredString(width / 2, height - 3.9 * cm, "École Maternelle & Préscolaire — Excellence et Épanouissement")

    c.setStrokeColor(colors.HexColor("#1f4e79"))
    c.setLineWidth(1.2)
    c.line(3 * cm, height - 4.4 * cm, width - 3 * cm, height - 4.4 * cm)

    # Titre du document
    c.setFillColor(colors.HexColor("#eef4fa"))
    c.setStrokeColor(colors.HexColor("#1f4e79"))
    c.rect(4 * cm, height - 6.3 * cm, width - 8 * cm, 1.2 * cm, fill=1, stroke=1)
    c.setFillColor(colors.HexColor("#1f4e79"))
    c.setFont("Helvetica-Bold", 16)
    c.drawCentredString(width / 2, height - 5.9 * cm, "ATTESTATION D'INSCRIPTION")

    # Corps du texte
    c.setFillColor(colors.black)
    c.setFont("Helvetica", 12)
    y = height - 8.0 * cm
    c.drawString(2.8 * cm, y, "Le Directeur de l'établissement SmartPreschool, soussigné, atteste que l'élève :")

    # Encadré informations élève
    y -= 0.8 * cm
    box_top = y
    box_height = 5.2 * cm
    c.setFillColor(colors.HexColor("#f9fbfd"))
    c.setStrokeColor(colors.HexColor("#cccccc"))
    c.rect(2.8 * cm, box_top - box_height, width - 5.6 * cm, box_height, fill=1, stroke=1)

    c.setFillColor(colors.black)
    info_y = box_top - 0.9 * cm
    fields = [
        ("Nom et Prénom(s) :", f"{eleve.nom.upper()} {eleve.prenom}"),
        ("Matricule :", eleve.matricule),
        ("Date de naissance :", eleve.date_naissance.strftime("%d/%m/%Y")),
        ("Sexe :", eleve.sexe),
        ("Classe :", f"{classe.nom} (Niveau {classe.niveau})"),
        ("Année scolaire :", annee.libelle),
        ("Date d'inscription :", f"{inscription.date_inscription.strftime('%d/%m/%Y')}  —  Statut : {inscription.statut}"),
    ]

    for label, value in fields:
        c.setFont("Helvetica-Bold", 11)
        c.drawString(3.3 * cm, info_y, label)
        c.setFont("Helvetica", 11)
        c.drawString(7.8 * cm, info_y, str(value))
        info_y -= 0.65 * cm

    # Texte de conclusion
    y = box_top - box_height - 1.4 * cm
    c.setFont("Helvetica", 12)
    c.drawString(
        2.8 * cm,
        y,
        "Est régulièrement inscrit(e) dans notre établissement pour l'année scolaire en cours.",
    )
    y -= 0.8 * cm
    c.drawString(
        2.8 * cm,
        y,
        "En foi de quoi, la présente attestation lui est délivrée pour servir et valoir ce que de droit.",
    )

    # Pied de page : Date & Signature
    today_str = date.today().strftime("%d/%m/%Y")
    c.setFont("Helvetica", 11)
    c.drawRightString(width - 2.8 * cm, 6.2 * cm, f"Fait le {today_str}")
    c.setFont("Helvetica-Bold", 11)
    c.drawRightString(width - 2.8 * cm, 5.4 * cm, "Le Directeur")
    c.setFont("Helvetica-Oblique", 10)
    c.setFillColor(colors.HexColor("#666666"))
    c.drawRightString(width - 2.8 * cm, 3.6 * cm, "(Signature et cachet de l'établissement)")


def generate_attestations_pdf(inscriptions) -> bytes:
    """
    Génère un fichier PDF contenant une attestation d'inscription par page
    pour la liste/queryset d'inscriptions fourni.
    """
    buffer = BytesIO()
    c = canvas.Canvas(buffer, pagesize=A4)
    c.setTitle("Attestation d'inscription - SmartPreschool")

    for inscription in inscriptions:
        _draw_attestation_page(c, inscription)
        c.showPage()

    c.save()
    buffer.seek(0)
    return buffer.getvalue()
