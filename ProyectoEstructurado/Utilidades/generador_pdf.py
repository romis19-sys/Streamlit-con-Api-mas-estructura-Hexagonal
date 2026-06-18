from fpdf import FPDF
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
import io
import os
from datetime import datetime
from Dominio.entidades import ResultadoConsulta

class PDF(FPDF):
    def header(self):
        self.set_font("Helvetica", "B", 14)
        self.set_text_color(21, 101, 192)
        self.cell(0, 10, "Nicaragua Health Insights - Reporte de Salud", align="C", new_x="LMARGIN", new_y="NEXT")
        self.ln(5)

    def footer(self):
        self.set_y(-15)
        self.set_font("Helvetica", "I", 8)
        self.set_text_color(128, 128, 128)
        self.cell(0, 10, f"Pagina {self.page_no()}/{{nb}} | Generado: {datetime.now().strftime('%Y-%m-%d %H:%M')}", align="C")

def generar_pdf_diagnostico(resultado: ResultadoConsulta) -> bytes:
    pdf = PDF(orientation="P", unit="mm", format="A4")
    pdf.alias_nb_pages()
    pdf.add_page()
    pdf.set_font("Helvetica", "B", 16)
    pdf.set_text_color(198, 40, 40)
    pdf.cell(0, 10, f"Diagnostico: {resultado.enfermedad}", align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(10)

    if resultado.modo_offline:
        pdf.set_font("Helvetica", "I", 10)
        pdf.set_text_color(255, 140, 0)
        pdf.cell(0, 8, "Modo offline - Datos de cache local", new_x="LMARGIN", new_y="NEXT")
        pdf.ln(5)

    pdf.set_font("Helvetica", "B", 12)
    pdf.set_text_color(0, 0, 0)
    pdf.cell(0, 8, "Resumen de Casos", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 10)

    if resultado.resumen:
        campos = [
            ("Casos Totales", str(resultado.resumen.casos)),
            ("Recuperados", str(resultado.resumen.recuperados)),
            ("Fallecidos", str(resultado.resumen.fallecidos)),
            ("Casos Activos", str(resultado.resumen.activos)),
        ]
        for label, value in campos:
            pdf.cell(90, 7, f"{label}:", border=1)
            pdf.cell(0, 7, value, border=1, new_x="LMARGIN", new_y="NEXT")

    pdf.ln(10)
    pdf.set_font("Helvetica", "B", 12)
    pdf.cell(0, 8, "Recomendacion", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 10)
    pdf.multi_cell(0, 6, resultado.recomendacion_ia)

    pdf.ln(5)
    pdf.set_font("Helvetica", "B", 12)
    pdf.cell(0, 8, "Prevencion", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 10)
    pdf.multi_cell(0, 6, resultado.consejo_prevencion)

    return bytes(pdf.output())

def generar_pdf_estadistico(resultado: ResultadoConsulta) -> bytes:
    pdf = PDF(orientation="P", unit="mm", format="A4")
    pdf.alias_nb_pages()
    pdf.add_page()
    pdf.set_font("Helvetica", "B", 16)
    pdf.set_text_color(21, 101, 192)
    pdf.cell(0, 10, f"Estadisticas: {resultado.enfermedad}", align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(10)

    if resultado.estadisticas:
        est = resultado.estadisticas
        pdf.set_font("Helvetica", "B", 12)
        pdf.cell(0, 8, "Metricas Descriptivas", new_x="LMARGIN", new_y="NEXT")
        pdf.set_font("Helvetica", "", 10)
        metricas = [
            ("Media de Casos", f"{est.get('media_casos', 0):,.0f}"),
            ("Mediana", f"{est.get('mediana_casos', 0):,}"),
            ("Desviacion Estandar", f"{est.get('desviacion_estandar', 0):,.0f}"),
            ("Letalidad (%)", f"{est.get('letalidad', 0):.2f}%"),
            ("Tasa de Recuperacion", f"{est.get('tasa_recuperacion', 0):.2f}%"),
            ("Tasa de Mortalidad", f"{est.get('tasa_mortalidad', 0):.2f}%"),
            ("Tendencia", est.get("tendencia", "N/A")),
        ]
        for label, value in metricas:
            pdf.cell(80, 7, f"{label}:", border=1)
            pdf.cell(0, 7, value, border=1, new_x="LMARGIN", new_y="NEXT")

        if resultado.historial:
            pdf.ln(10)
            pdf.set_font("Helvetica", "B", 12)
            pdf.cell(0, 8, "Grafico de Tendencia", new_x="LMARGIN", new_y="NEXT")
            df = pd.DataFrame([{
                "Fecha": r.fecha, "Casos": r.casos,
                "Recuperados": r.recuperados, "Fallecidos": r.fallecidos
            } for r in resultado.historial[-90:]])
            df["Fecha"] = pd.to_datetime(df["Fecha"], errors="coerce")
            fig, ax = plt.subplots(figsize=(8, 3))
            ax.plot(df["Fecha"], df["Casos"], label="Casos", color="#1565c0", linewidth=1.5)
            ax.plot(df["Fecha"], df["Recuperados"], label="Recuperados", color="#2e7d32", linewidth=1.5)
            ax.plot(df["Fecha"], df["Fallecidos"], label="Fallecidos", color="#c62828", linewidth=1.5)
            ax.set_xlabel("Fecha")
            ax.set_ylabel("Cantidad")
            ax.legend()
            ax.tick_params(axis="x", rotation=45)
            plt.tight_layout()
            buf = io.BytesIO()
            fig.savefig(buf, format="png", dpi=150)
            buf.seek(0)
            plt.close()
            pdf.image(buf, x=20, w=170)

    return bytes(pdf.output())
