import re, random, datetime as dt

# --- CATEGORÍAS SOPORTADAS ---
TYPES = [
    "Nombramiento",
    "Aprobación Académica",
    "Modificación Presupuestaria",
    "Convenio",
    "Reglamento"
]

# --- PLANTILLAS DE TEXTO ---
def gen_considerandos(tipo, nombre, cargo, proyecto, fecha, monto, articulo):
    templates = {
        "Nombramiento": (
            f"Que {nombre} ha demostrado méritos suficientes y cumple con los requisitos establecidos para el cargo de {cargo}; "
            f"que, conforme {articulo}, el Órgano Colegiado Superior está facultado para designaciones; "
            f"que se considera pertinente el fortalecimiento institucional en la fecha {fecha}."
        ),
        "Aprobación Académica": (
            f"Que el proyecto {proyecto} se alinea con los objetivos académicos institucionales; "
            f"que se ha verificado la disponibilidad presupuestaria y la pertinencia curricular; "
            f"que, de conformidad con {articulo}, corresponde su aprobación en {fecha}."
        ),
        "Modificación Presupuestaria": (
            f"Que se requiere optimizar el uso de recursos para la ejecución del proyecto {proyecto}; "
            f"que existe la necesidad de redistribuir partidas hasta por {monto}; "
            f"que, conforme {articulo}, el OCS puede aprobar modificaciones en {fecha}."
        ),
        "Convenio": (
            f"Que la cooperación interinstitucional fortalece la gestión académica; "
            f"que se propone suscribir un convenio específico vinculado al proyecto {proyecto}; "
            f"que, conforme {articulo}, es procedente autorizar su suscripción en {fecha}."
        ),
        "Reglamento": (
            f"Que es necesario actualizar disposiciones internas para mejorar procesos; "
            f"que la reforma propuesta se ajusta al marco de {articulo}; "
            f"que, en sesión del {fecha}, se discutió la pertinencia de los cambios."
        ),
    }
    return templates[tipo]

def gen_resolutivos(tipo, nombre, cargo, proyecto, fecha, monto, articulo):
    if tipo == "Nombramiento":
        return (f"Primero: Designar a {nombre} como {cargo}. "
                f"Segundo: Notifíquese a la Dirección de Talento Humano. "
                f"Tercero: De la ejecución encárguese al Secretario General.")
    if tipo == "Aprobación Académica":
        return (f"Primero: Aprobar la implementación del proyecto {proyecto}. "
                f"Segundo: Encargar a la Coordinación Académica la ejecución. "
                f"Tercero: Informar resultados en el término de 90 días.")
    if tipo == "Modificación Presupuestaria":
        return (f"Primero: Autorizar la modificación presupuestaria por {monto}. "
                f"Segundo: Encargar a la Dirección Financiera los ajustes correspondientes. "
                f"Tercero: Socializar la modificación con las áreas involucradas.")
    if tipo == "Convenio":
        return (f"Primero: Autorizar la suscripción del convenio vinculado a {proyecto}. "
                f"Segundo: Encargar a Asesoría Jurídica la revisión legal. "
                f"Tercero: Disponer la publicación en los medios institucionales.")
    if tipo == "Reglamento":
        return (f"Primero: Aprobar la reforma al Reglamento interno. "
                f"Segundo: Encargar al Secretario General su difusión y archivo. "
                f"Tercero: Disponer su cumplimiento inmediato.")
    return ""

# --- PATRONES (RegEx) ---
ARTICLE_PATTERN = re.compile(
    r"\b(?:Art(?:í?culo)?\.?\s*)(\d{1,3})\s*(?:[-–—.]*)\s*(?:de(?:l)?\s+(?:LOES|Reglamento de Régimen Académico|Estatuto Interno))?",
    re.IGNORECASE
)
NAME_PATTERN = re.compile(r"\b([A-ZÁÉÍÓÚÑ][a-záéíóúñ]+(?:\s+[A-ZÁÉÍÓÚÑ][a-záéíóúñ]+)+)\b")
CARGO_PATTERN = re.compile(
    r"(Coordinador(?:a)? de Carrera|Docente Titular|Analista Académico|Director(?:a)? de Tecnología|Rector(?:a)?|Vicerrector Académico|Secretario General)",
    re.IGNORECASE
)
DATE_PATTERN = re.compile(r"\b(20\d{2}-\d{2}-\d{2}|\d{1,2}/\d{1,2}/20\d{2})\b")
MONEY_PATTERN = re.compile(r"(?:\$|\bUSD\s*)(\d{1,3}(?:[\.,]\d{3})*(?:[\.,]\d{2})?|\d+)", re.IGNORECASE)
PROJECT_PATTERN = re.compile(
    r"(Fortalecimiento de Laboratorios de TI|Programa de Innovación Docente|Modernización de Bibliotecas|Vinculación con la Comunidad 2025|Acreditación Institucional)",
    re.IGNORECASE
)

# --- EXTRACCIÓN ---
def extract_entities(text, loes_index: dict | None = None):
    """
    Extrae entidades clave. Si 'loes_index' se provee, valida artículos contra LOES y
    adjunta fragmentos del encabezado/título.
    """
    names = list({m.group(1) for m in NAME_PATTERN.finditer(text)})
    cargos = list({m.group(1) for m in CARGO_PATTERN.finditer(text)})
    dates = list({m.group(1) for m in DATE_PATTERN.finditer(text)})
    amounts = list({m.group(1) for m in MONEY_PATTERN.finditer(text)})
    projects = list({m.group(1) for m in PROJECT_PATTERN.finditer(text)})

    art_nums = [m.group(1) for m in ARTICLE_PATTERN.finditer(text)]
    art_nums_unique = sorted(set(art_nums), key=lambda x: int(x))

    articulos = []
    for num in art_nums_unique:
        item = {"articulo_numero": int(num)}
        if loes_index and int(num) in loes_index:
            item["loes_titulo"] = loes_index[int(num)]
        articulos.append(item)

    return {
        "personas": names,
        "cargos": cargos,
        "fechas": dates,
        "montos": amounts,
        "articulos": articulos,
        "proyectos": projects
    }

# --- GENERADOR DE BORRADORES ---
def generar_borrador(tipo: str, persona: str = "", cargo: str = "", proyecto: str = "", fecha: str = "", monto: str = "", articulo: str = ""):
    fecha = fecha or dt.date.today().strftime("%Y-%m-%d")
    articulo = articulo or "Art. 10 de la LOES"
    if tipo not in TYPES:
        raise ValueError(f"Tipo no soportado: {tipo}")
    cons = gen_considerandos(tipo, persona or "N/A", cargo or "N/A", proyecto or "N/A", fecha, monto or "$0", articulo)
    reso = gen_resolutivos(tipo, persona or "N/A", cargo or "N/A", proyecto or "N/A", fecha, monto or "$0", articulo)
    numero = f"OCS-{random.randint(10000,99999)}-{dt.date.today().year}"
    return {
        "numero_resolucion": numero,
        "fecha": fecha,
        "tipo": tipo,
        "considerandos": cons,
        "resolutivos": reso,
        "articulo_referencia": articulo
    }
