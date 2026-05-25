import pandas as pd
from datetime import datetime
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

def analyser(df):
    stats = {}
    stats["nb_lignes"] = len(df)
    stats["colonnes"] = list(df.columns)
    stats["numeriques"] = {}
    for col in df.select_dtypes(include="number").columns:
        stats["numeriques"][col] = {
            "total": round(df[col].sum(), 2),
            "moyenne": round(df[col].mean(), 2),
            "min": round(df[col].min(), 2),
            "max": round(df[col].max(), 2),
        }
    return stats

def rapport_txt(df, stats):
    date = datetime.now().strftime("%d/%m/%Y %H:%M")
    with open("rapport.txt", "w", encoding="utf-8") as f:
        f.write("     RAPPORT D'ANALYSE CSV\n")
        f.write(f"Généré le: {date}\n\n")
        f.write(f"Nombre de lignes: {stats['nb_lignes']}\n")
        f.write(f"Colonnes: {', '.join(stats['colonnes'])}\n\n")
        if stats["numeriques"]:
            f.write("Statistiques numériques\n")
            for col, v in stats["numeriques"].items():
                f.write(f"\n{col} :\n")
                f.write(f"  Total   : {v['total']}\n")
                f.write(f"  Moyenne : {v['moyenne']}\n")
                f.write(f"  Min     : {v['min']}\n")
                f.write(f"  Max     : {v['max']}\n")
    print("Rapport TXT généré : rapport.txt")

def rapport_pdf(df, stats):
    date = datetime.now().strftime("%d/%m/%Y %H:%M")
    c = canvas.Canvas("rapport.pdf", pagesize=A4)
    width, height = A4
    y = height - 50

    c.setFont("Helvetica-Bold", 16)
    c.drawCentredString(width / 2, y, "RAPPORT D'ANALYSE CSV")
    y -= 30

    c.setFont("Helvetica", 11)
    c.drawString(50, y, f"Généré le : {date}")
    y -= 20
    c.drawString(50, y, f"Nombre de lignes : {stats['nb_lignes']}")
    y -= 20
    c.drawString(50, y, f"Colonnes : {', '.join(stats['colonnes'])}")
    y -= 30

    if stats["numeriques"]:
        c.setFont("Helvetica-Bold", 12)
        c.drawString(50, y, "Statistiques numériques :")
        y -= 20
        c.setFont("Helvetica", 11)
        for col, v in stats["numeriques"].items():
            c.drawString(60, y, f"{col} — Total: {v['total']}  |  Moyenne: {v['moyenne']}  |  Min: {v['min']}  |  Max: {v['max']}")
            y -= 20
            if y < 50:
                c.showPage()
                y = height - 50

    c.save()
    print("Rapport PDF généré : rapport.pdf")

# --- Main ---
fichier = input("Nom du fichier CSV : ")
df = pd.read_csv(fichier)
stats = analyser(df)
rapport_txt(df, stats)
rapport_pdf(df, stats)
print("Terminé !")