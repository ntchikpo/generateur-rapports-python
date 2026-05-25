"""
Générateur de rapports automatique
Lit un fichier CSV et génère un rapport en .txt et .pdf
"""

import pandas as pd
import sys
import os
from datetime import datetime
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT


def charger_donnees(fichier_csv):
    """Charge les données depuis un fichier CSV."""
    if not os.path.exists(fichier_csv):
        print(f"Erreur : le fichier '{fichier_csv}' est introuvable.")
        sys.exit(1)
    df = pd.read_csv(fichier_csv)
    print(f"Données chargées : {len(df)} lignes, {len(df.columns)} colonnes.")
    return df


def analyser_donnees(df):
    """Analyse les données et retourne un dictionnaire de statistiques."""
    stats = {}

    # Infos générales
    stats["nb_lignes"] = len(df)
    stats["nb_colonnes"] = len(df.columns)
    stats["colonnes"] = list(df.columns)

    # Colonnes numériques
    numeriques = df.select_dtypes(include="number")
    stats["numeriques"] = {}
    for col in numeriques.columns:
        stats["numeriques"][col] = {
            "total": round(numeriques[col].sum(), 2),
            "moyenne": round(numeriques[col].mean(), 2),
            "min": round(numeriques[col].min(), 2),
            "max": round(numeriques[col].max(), 2),
        }

    # Colonnes catégorielles
    categoriques = df.select_dtypes(include="object")
    stats["categoriques"] = {}
    for col in categoriques.columns:
        stats["categoriques"][col] = df[col].value_counts().to_dict()

    # Valeurs manquantes
    stats["valeurs_manquantes"] = df.isnull().sum().to_dict()

    return stats


def generer_rapport_txt(df, stats, fichier_sortie):
    """Génère un rapport au format .txt."""
    date = datetime.now().strftime("%d/%m/%Y à %H:%M")

    with open(fichier_sortie, "w", encoding="utf-8") as f:
        f.write("=" * 60 + "\n")
        f.write("           RAPPORT D'ANALYSE DE DONNÉES\n")
        f.write("=" * 60 + "\n")
        f.write(f"Généré le : {date}\n")
        f.write("-" * 60 + "\n\n")

        # Infos générales
        f.write("1. INFORMATIONS GÉNÉRALES\n")
        f.write("-" * 60 + "\n")
        f.write(f"Nombre de lignes     : {stats['nb_lignes']}\n")
        f.write(f"Nombre de colonnes   : {stats['nb_colonnes']}\n")
        f.write(f"Colonnes             : {', '.join(stats['colonnes'])}\n\n")

        # Statistiques numériques
        if stats["numeriques"]:
            f.write("2. STATISTIQUES NUMÉRIQUES\n")
            f.write("-" * 60 + "\n")
            for col, valeurs in stats["numeriques"].items():
                f.write(f"\nColonne : {col}\n")
                f.write(f"  Total   : {valeurs['total']}\n")
                f.write(f"  Moyenne : {valeurs['moyenne']}\n")
                f.write(f"  Min     : {valeurs['min']}\n")
                f.write(f"  Max     : {valeurs['max']}\n")
            f.write("\n")

        # Statistiques catégorielles
        if stats["categoriques"]:
            f.write("3. STATISTIQUES CATÉGORIELLES\n")
            f.write("-" * 60 + "\n")
            for col, valeurs in stats["categoriques"].items():
                f.write(f"\nColonne : {col}\n")
                for val, count in list(valeurs.items())[:5]:
                    f.write(f"  {val:<20} : {count} occurrence(s)\n")
            f.write("\n")

        # Valeurs manquantes
        f.write("4. VALEURS MANQUANTES\n")
        f.write("-" * 60 + "\n")
        manquantes = {k: v for k, v in stats["valeurs_manquantes"].items() if v > 0}
        if manquantes:
            for col, nb in manquantes.items():
                f.write(f"  {col} : {nb} valeur(s) manquante(s)\n")
        else:
            f.write("  Aucune valeur manquante.\n")

        f.write("\n" + "=" * 60 + "\n")
        f.write("                 FIN DU RAPPORT\n")
        f.write("=" * 60 + "\n")

    print(f"Rapport TXT généré : {fichier_sortie}")


def generer_rapport_pdf(df, stats, fichier_sortie):
    """Génère un rapport au format .pdf."""
    date = datetime.now().strftime("%d/%m/%Y à %H:%M")

    doc = SimpleDocTemplate(
        fichier_sortie,
        pagesize=A4,
        rightMargin=2*cm,
        leftMargin=2*cm,
        topMargin=2*cm,
        bottomMargin=2*cm
    )

    styles = getSampleStyleSheet()
    titre_style = ParagraphStyle('titre', fontSize=16, fontName='Helvetica-Bold',
                                  alignment=TA_CENTER, spaceAfter=6)
    sous_titre_style = ParagraphStyle('sous_titre', fontSize=10, alignment=TA_CENTER,
                                       spaceAfter=20, textColor=colors.grey)
    section_style = ParagraphStyle('section', fontSize=12, fontName='Helvetica-Bold',
                                    spaceBefore=16, spaceAfter=8, textColor=colors.HexColor('#003366'))
    normal_style = styles['Normal']

    story = []

    # Titre
    story.append(Paragraph("RAPPORT D'ANALYSE DE DONNÉES", titre_style))
    story.append(Paragraph(f"Généré le {date}", sous_titre_style))

    # Infos générales
    story.append(Paragraph("1. Informations générales", section_style))
    data_generale = [
        ["Nombre de lignes", str(stats["nb_lignes"])],
        ["Nombre de colonnes", str(stats["nb_colonnes"])],
        ["Colonnes", ", ".join(stats["colonnes"])],
    ]
    table = Table(data_generale, colWidths=[5*cm, 12*cm])
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#003366')),
        ('TEXTCOLOR', (0, 0), (0, -1), colors.white),
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('ROWBACKGROUNDS', (1, 0), (-1, -1), [colors.HexColor('#f0f4f8'), colors.white]),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#cccccc')),
        ('PADDING', (0, 0), (-1, -1), 6),
    ]))
    story.append(table)

    # Statistiques numériques
    if stats["numeriques"]:
        story.append(Paragraph("2. Statistiques numériques", section_style))
        header = ["Colonne", "Total", "Moyenne", "Min", "Max"]
        data_num = [header]
        for col, valeurs in stats["numeriques"].items():
            data_num.append([col, str(valeurs["total"]), str(valeurs["moyenne"]),
                             str(valeurs["min"]), str(valeurs["max"])])
        table_num = Table(data_num, colWidths=[4*cm, 3.5*cm, 3.5*cm, 3.5*cm, 3.5*cm])
        table_num.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#003366')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.HexColor('#f0f4f8'), colors.white]),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#cccccc')),
            ('ALIGN', (1, 0), (-1, -1), 'CENTER'),
            ('PADDING', (0, 0), (-1, -1), 6),
        ]))
        story.append(table_num)

    # Statistiques catégorielles
    if stats["categoriques"]:
        story.append(Paragraph("3. Statistiques catégorielles", section_style))
        for col, valeurs in stats["categoriques"].items():
            story.append(Paragraph(f"Colonne : <b>{col}</b>", normal_style))
            story.append(Spacer(1, 4))
            data_cat = [["Valeur", "Occurrences"]]
            for val, count in list(valeurs.items())[:5]:
                data_cat.append([str(val), str(count)])
            table_cat = Table(data_cat, colWidths=[10*cm, 8*cm])
            table_cat.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#003366')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 10),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.HexColor('#f0f4f8'), colors.white]),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#cccccc')),
                ('PADDING', (0, 0), (-1, -1), 6),
            ]))
            story.append(table_cat)
            story.append(Spacer(1, 8))

    # Valeurs manquantes
    story.append(Paragraph("4. Valeurs manquantes", section_style))
    manquantes = {k: v for k, v in stats["valeurs_manquantes"].items() if v > 0}
    if manquantes:
        for col, nb in manquantes.items():
            story.append(Paragraph(f"{col} : {nb} valeur(s) manquante(s)", normal_style))
    else:
        story.append(Paragraph("Aucune valeur manquante détectée.", normal_style))

    doc.build(story)
    print(f"Rapport PDF généré : {fichier_sortie}")


def main():
    # Fichier CSV en argument ou par défaut
    fichier_csv = sys.argv[1] if len(sys.argv) > 1 else "ventes.csv"
    nom_base = os.path.splitext(fichier_csv)[0]

    print(f"\n--- Générateur de rapports ---")
    print(f"Fichier source : {fichier_csv}\n")

    df = charger_donnees(fichier_csv)
    stats = analyser_donnees(df)

    generer_rapport_txt(df, stats, f"rapport_{nom_base}.txt")
    generer_rapport_pdf(df, stats, f"rapport_{nom_base}.pdf")

    print("\nRapports générés avec succès !")


if __name__ == "__main__":
    main()
