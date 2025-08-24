#!/usr/bin/env python3
import argparse, json, joblib
from pathlib import Path
from sklearn.pipeline import Pipeline

from utils import extract_entities, generar_borrador

BASE = Path(__file__).resolve().parent
MODEL_PATH = BASE / "models" / "classifier.joblib"

def cmd_classify(args):
    pipe: Pipeline = joblib.load(MODEL_PATH)
    text = args.text
    pred = pipe.predict([text])[0]
    print(f"Predicción de tipo: {pred}")

def cmd_extract(args):
    text = args.text
    # Cargar índice LOES si existe
    loes_index = None
    idx_path = BASE / "docs" / "loes_index.json"
    if idx_path.exists():
        loes_index = {int(k): v for k, v in json.loads(idx_path.read_text(encoding="utf-8")).items()}
    ents = extract_entities(text, loes_index=loes_index)
    print(json.dumps(ents, ensure_ascii=False, indent=2))

def cmd_draft(args):
    # Unir el monto por si viene como lista: ['1170', 'USD'] o ['$1170']
    monto_val = ""
    if args.monto:
        monto_val = " ".join(args.monto)

    payload = generar_borrador(
        tipo=args.tipo,
        persona=args.persona or "",
        cargo=args.cargo or "",
        proyecto=args.proyecto or "",
        fecha=args.fecha or "",
        monto=monto_val,
        articulo=args.articulo or ""
    )
    print(json.dumps(payload, ensure_ascii=False, indent=2))

def main():
    ap = argparse.ArgumentParser(description="Asistente para Resoluciones - ISTY")
    sub = ap.add_subparsers()

    # Subcomando: classify
    ap_c = sub.add_parser("classify", help="Clasificar texto de resolución")
    ap_c.add_argument("--text", required=True, help="Texto a clasificar (considerandos + resolutivos)")
    ap_c.set_defaults(func=cmd_classify)

    # Subcomando: extract
    ap_e = sub.add_parser("extract", help="Extraer entidades del texto")
    ap_e.add_argument("--text", required=True, help="Texto de entrada")
    ap_e.set_defaults(func=cmd_extract)

    # Subcomando: draft
    ap_d = sub.add_parser("draft", help="Generar borrador a partir de parámetros")
    ap_d.add_argument("--tipo", required=True,
        choices=["Nombramiento","Aprobación Académica","Modificación Presupuestaria","Convenio","Reglamento"])
    ap_d.add_argument("--persona", help="Nombre de la persona")
    ap_d.add_argument("--cargo", help="Cargo")
    ap_d.add_argument("--proyecto", help="Proyecto")
    ap_d.add_argument("--fecha", help="Fecha YYYY-MM-DD")
    ap_d.add_argument("--monto", help="Monto (ej: 1170, $1170, 1170 USD)", nargs="+")
    ap_d.add_argument("--articulo", help="Artículo de referencia ej: 'Art. 25 de la LOES'")
    ap_d.set_defaults(func=cmd_draft)

    args = ap.parse_args()
    if hasattr(args, "func"):
        args.func(args)
    else:
        ap.print_help()

if __name__ == "__main__":
    main()
