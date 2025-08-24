# 📌 Evaluación IA Resoluciones – Instituto Superior Tecnológico Yaruquí

Este repositorio contiene el prototipo desarrollado como parte de la **evaluación práctica** para el Centro de Producción de IA del Instituto Superior Tecnológico Yaruquí.  
El proyecto simula un asistente para la gestión de resoluciones del **Órgano Colegiado Superior (OCS)**.

---

## 🎯 Objetivos del prototipo
- **Clasificación automática** de resoluciones en categorías (Nombramiento, Aprobación Académica, Modificación Presupuestaria, Convenio, Reglamento).
- **Extracción de entidades clave** desde los considerandos:  
  - Personas  
  - Cargos  
  - Fechas  
  - Montos  
  - Proyectos  
  - Artículos normativos de la LOES  
- **Generación de borradores asistida**: construcción de considerandos y resolutivos a partir de palabras clave.
- **Entrega documentada** con reporte en PDF y cuestionario de ética y personalidad respondido.

---

## 🗂️ Estructura del repositorio
```
isty-resoluciones/
│
├── data/                  # Dataset sintético de resoluciones
│   └── resoluciones_sinteticas.csv
│
├── docs/                  # Documentos de apoyo
│   └── loes_index.json    # Índice de artículos de la LOES
│
├── models/                # Modelos entrenados
│   └── classifier.joblib
│
├── outputs/               # Resultados de prueba y PDF del reporte
│   └── reporte_isty_resoluciones.pdf
│
├── generate_data_and_train.py   # Genera dataset, entrena modelo y crea reporte PDF
├── loes_indexer.py              # Indexa artículos de LOES desde PDF
├── utils.py                     # Funciones auxiliares (extracción y generación)
├── main.py                      # CLI principal
├── requirements.txt             # Dependencias
└── README.md                    # Este documento
```

---

## ⚙️ Instalación
Requisitos: **Python 3.9+**  

```bash
# Crear entorno virtual
python -m venv .venv

# Activar (Windows PowerShell)
.\.venv\Scripts\Activate.ps1

# Activar (Linux/Mac)
source .venv/bin/activate

# Instalar dependencias
pip install -r requirements.txt
```

---
# Generar dataset, entrenar modelo y crear reporte PDF

python generate_data_and_train.py


## 🚀 Uso de la CLI
El sistema se ejecuta desde `main.py` con tres comandos principales:

### 1️⃣ Clasificación de resoluciones
```bash
python main.py classify --text "Que, conforme al Art. 25 de la LOES, se designa..."
```

Ejemplo de salida:
```json
{
  "categoria": "Nombramiento",
  "probabilidades": {
    "Nombramiento": 0.91,
    "Aprobación Académica": 0.04,
    "Convenio": 0.03,
    "Reglamento": 0.01,
    "Modificación Presupuestaria": 0.01
  }
}
```

---

### 2️⃣ Extracción de entidades
```bash
python main.py extract --text "Que Juan Pérez, Secretario General, conforme al Art. 25 de la LOES..."
```

Ejemplo de salida:
```json
{
  "personas": ["Juan Pérez"],
  "cargos": ["Secretario General"],
  "fechas": ["2025-08-22"],
  "montos": [],
  "proyectos": [],
  "articulos": [{"articulo_numero": 25, "loes_titulo": "Del régimen académico..."}]
}
```

---

### 3️⃣ Generación de borradores
```bash
python main.py draft --tipo "Nombramiento" \
  --persona "Juan Pérez" \
  --cargo "Coordinador de Carrera" \
  --proyecto "Tecnología de la Información" \
  --fecha "2025-08-22" \
  --monto "1170 USD" \
  --articulo "Art. 25 de la LOES"
```

Ejemplo de salida:
```json
{
  "numero_resolucion": "OCS-84609-2025",
  "fecha": "2025-08-22",
  "tipo": "Nombramiento",
  "considerandos": "Que Juan Pérez ha demostrado méritos suficientes...",
  "resolutivos": "Primero: Designar a Juan Pérez como Coordinador de Carrera...",
  "articulo_referencia": "Art. 25 de la LOES"
}
```

---

## 📊 Resultados
- Dataset: 120 resoluciones sintéticas.
- Modelo: **TF–IDF + Logistic Regression**.
- Exactitud: **100% en conjunto de prueba**.
- Reporte PDF con cuestionario de ética incluido: [`outputs/reporte_isty_resoluciones.pdf`](outputs/reporte_isty_resoluciones.pdf)

---

## 🔒 Ética y seguridad
- Uso de datos **sintéticos** para entrenamiento.  
- Protección de datos sensibles mediante cifrado y control de accesos.  
- Validación humana obligatoria en cada resolución generada.  
- Cumplimiento con la **LOES** y trazabilidad documental garantizada.  

---

## 👤 Autor
**Anthony Alexis Arias Hurtado**  
Postulante – Centro de Producción de IA  
Instituto Superior Tecnológico Yaruquí  

---

## 📌 Nota final
Este repositorio cumple con los entregables solicitados en la evaluación:  
- Código ejecutable en Python.  
- Dataset sintético.  
- Modelos entrenados.  
- Reporte PDF (2–3 páginas) con resultados y cuestionario ético.  

---
