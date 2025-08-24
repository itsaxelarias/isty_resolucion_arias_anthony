import os, json, random, datetime as dt
from pathlib import Path
import pandas as pd
import numpy as np

from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.metrics import classification_report, confusion_matrix, accuracy_score
import joblib

from reportlab.lib.pagesizes import LETTER
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors

from utils import (
    TYPES, gen_considerandos, gen_resolutivos,
    extract_entities, generar_borrador
)

BASE = Path(__file__).resolve().parent
DATA_DIR = BASE / "data"
MODELS_DIR = BASE / "models"
OUT_DIR = BASE / "outputs"
for d in [DATA_DIR, MODELS_DIR, OUT_DIR]:
    d.mkdir(parents=True, exist_ok=True)

CARGOS = [
    "Coordinador de Carrera",
    "Docente Titular",
    "Analista Académico",
    "Director de Tecnología",
    "Rector",
    "Vicerrector Académico",
    "Secretario General",
]

PROYECTOS = [
    "Fortalecimiento de Laboratorios de TI",
    "Programa de Innovación Docente",
    "Modernización de Bibliotecas",
    "Vinculación con la Comunidad 2025",
    "Acreditación Institucional",
]

ARTICULOS = [
    "Art. 10 de la LOES", "Art. 25 de la LOES", "Art. 42 del Estatuto Interno",
    "Art. 7 del Reglamento de Régimen Académico"
]

NOMBRES = [
    "Juan Pérez", "María González", "Carlos Molina", "Ana Torres", "Luis Sánchez",
    "Elena Ríos", "Pedro Ramírez", "Sofía Herrera", "Gabriela Cedeño", "Miguel Ortiz"
]

FECHAS_REFERENCIA = [dt.date(2024, 1, 15) + dt.timedelta(days=i) for i in range(0, 600, 7)]

def random_money():
    value = random.randint(5, 500) * 100
    return f"${value:,}".replace(",", ".")

def generate_dataset(n=120, seed=2025):
    random.seed(seed)
    rows = []
    base_num = 1000
    for i in range(n):
        tipo = random.choice(TYPES)
        nombre = random.choice(NOMBRES)
        cargo = random.choice(CARGOS)
        proyecto = random.choice(PROYECTOS)
        fecha = random.choice(FECHAS_REFERENCIA).strftime("%Y-%m-%d")
        monto = random_money()
        articulo = random.choice(ARTICULOS) if random.random() < 0.75 else ""

        numero = f"OCS-{base_num+i:05d}-{random.randint(2023,2025)}"
        considerandos = gen_considerandos(tipo, nombre, cargo, proyecto, fecha, monto, articulo or "Art. 10 de la LOES")
        resolutivos = gen_resolutivos(tipo, nombre, cargo, proyecto, fecha, monto, articulo or "Art. 10 de la LOES")

        rows.append({
            "numero_resolucion": numero,
            "fecha": fecha,
            "tipo": tipo,
            "considerandos": considerandos,
            "resolutivos": resolutivos,
            "articulo_referencia": articulo
        })
    df = pd.DataFrame(rows)
    return df

# 1) Dataset
df = generate_dataset()
csv_path = DATA_DIR / "resoluciones_sinteticas.csv"
df.to_csv(csv_path, index=False)

# 2) Clasificador
texts = (df["considerandos"] + " " + df["resolutivos"]).values
y = df["tipo"].values
X_train, X_test, y_train, y_test = train_test_split(texts, y, test_size=0.25, random_state=1337, stratify=y)

pipe = Pipeline([
    ("tfidf", TfidfVectorizer(ngram_range=(1,2), min_df=1)),
    ("clf", LogisticRegression(max_iter=200))
])
pipe.fit(X_train, y_train)

preds = pipe.predict(X_test)
acc = accuracy_score(y_test, preds)
report = classification_report(y_test, preds, output_dict=True)
cm = confusion_matrix(y_test, preds, labels=TYPES)

model_path = MODELS_DIR / "classifier.joblib"
joblib.dump(pipe, model_path)

# 3) Extracción de ejemplo
sample_text = df.iloc[0]["considerandos"] + " " + df.iloc[0]["resolutivos"]
sample_entities = extract_entities(sample_text)
(OUT_DIR / "sample_extraction.json").write_text(json.dumps(sample_entities, ensure_ascii=False, indent=2), encoding="utf-8")

# 4) Borrador de ejemplo
draft_payload = generar_borrador(
    tipo="Nombramiento",
    persona="Juan Pérez",
    cargo="Coordinador de Carrera",
    proyecto="Tecnología de la Información",
    fecha=dt.date.today().strftime("%Y-%m-%d"),
    monto="$0",
    articulo="Art. 25 de la LOES"
)
(OUT_DIR / "draft_example.json").write_text(json.dumps(draft_payload, ensure_ascii=False, indent=2), encoding="utf-8")

# 5) PDF Report
def build_pdf_report(path_pdf, acc, cm, labels, ntr, nts, sample_entities, draft_example):
    doc = SimpleDocTemplate(str(path_pdf), pagesize=LETTER,
                            rightMargin=36, leftMargin=36, topMargin=36, bottomMargin=36)
    styles = getSampleStyleSheet()
    Story = []

    def p(txt, style="BodyText"):
        Story.append(Paragraph(txt, styles[style]))

    Story.append(Paragraph("<b>Evaluación IA Resoluciones – ISTY</b>", styles["Title"]))
    p("Fecha: " + dt.date.today().strftime("%Y-%m-%d"))
    Story.append(Spacer(1, 12))

    p("<b>Resumen Técnico</b>", "Heading2")
    p(f"Clasificador TF-IDF + LogisticRegression para predecir el tipo de resolución.")
    p(f"Accuracy en test: <b>{acc:.2%}</b> (train: {ntr}, test: {nts}).")

    data = [[""] + labels]
    for i, row in enumerate(cm):
        data.append([labels[i]] + list(row))
    table = Table(data, hAlign='LEFT')
    table.setStyle(TableStyle([
        ('GRID', (0,0), (-1,-1), 0.5, colors.grey),
        ('BACKGROUND', (0,0), (-1,0), colors.lightgrey),
        ('BACKGROUND', (0,0), (0,-1), colors.lightgrey),
    ]))
    Story.append(Spacer(1, 6))
    Story.append(table)
    Story.append(Spacer(1, 12))

    p("<b>Ejemplo de Extracción de Entidades</b>", "Heading2")
    p(f"<b>Personas:</b> {', '.join(sample_entities.get('personas', [])) or '—'}")
    p(f"<b>Cargos:</b> {', '.join(sample_entities.get('cargos', [])) or '—'}")
    p(f"<b>Fechas:</b> {', '.join(sample_entities.get('fechas', [])) or '—'}")
    p(f"<b>Montos:</b> {', '.join(sample_entities.get('montos', [])) or '—'}")
    p(f"<b>Artículos:</b> " + ", ".join([str(a.get('articulo_numero')) for a in sample_entities.get('articulos', [])]) if sample_entities.get('articulos') else "—")
    p(f"<b>Proyectos:</b> {', '.join(sample_entities.get('proyectos', [])) or '—'}")
    Story.append(Spacer(1, 12))

    p("<b>Generación de Borradores (Ejemplo)</b>", "Heading2")
    p(f"Tipo: {draft_example['tipo']} – Número: {draft_example['numero_resolucion']} – Fecha: {draft_example['fecha']}")
    p(f"<b>Considerandos:</b> {draft_example['considerandos']}")
    p(f"<b>Resolutivos:</b> {draft_example['resolutivos']}")
    Story.append(Spacer(1, 12))

    p("<b>Cuestionario Ético y Operativo</b>", "Heading2")
    p("<b>Ética y Seguridad:</b> Datos sintéticos; cifrado en reposo y tránsito; control de acceso por roles; minimización; auditoría; sesgos; retención limitada.")
    p("<b>Trabajo con No-Expertos:</b> Ejemplos, prototipos, reportes simples, validación conjunta, glosario y capacitaciones breves.")
    p("<b>Control del Generativo:</b> Validación humana obligatoria; listas de chequeo; límites de temperatura/plantillas; versionado; bloqueo sin aprobación.")
    p("<b>Plan Primer Mes (MVP):</b> S1 dataset y baseline; S2 extractor y ajuste; S3 interfaz demo + validaciones; S4 despliegue interno y métricas.")

    doc.build(Story)

labels = list(TYPES)
pdf_path = OUT_DIR / "reporte_isty.pdf"
build_pdf_report(pdf_path, acc, cm, labels, len(X_train), len(X_test), sample_entities, draft_payload)

print("OK. Dataset, modelo, ejemplos y reporte PDF generados.")
print("Dataset:", csv_path)
print("Modelo:", model_path)
print("PDF:", pdf_path)
