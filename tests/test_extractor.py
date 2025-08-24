import json
from utils import extract_entities

def test_extract_basic_entities():
    text = "Que Juan Pérez ha demostrado méritos... Art. 25 de la LOES ... 2025-08-22 ... $5.000 ..."
    ents = extract_entities(text, loes_index={25: "Del sistema de educación superior"})
    assert any("Juan Pérez" in p for p in ents["personas"])
    assert any(a.get("articulo_numero") == 25 for a in ents["articulos"])
    assert any(a.get("loes_titulo") for a in ents["articulos"])
    assert "2025-08-22" in ents["fechas"]
    assert "5.000" in ents["montos"] or "5000" in ents["montos"]

def test_extract_projects_and_roles():
    text = "Que el proyecto Acreditación Institucional requiere apoyo del Coordinador de Carrera."
    ents = extract_entities(text)
    assert "Acreditación Institucional" in ents["proyectos"][0]
    assert any("Coordinador de Carrera" in c for c in ents["cargos"])
