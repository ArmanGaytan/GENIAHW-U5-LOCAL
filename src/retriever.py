
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]

KB_PATH = ROOT / "data" / "knowledge_base.json"

TEMAS_PERMITIDOS = {
    "conceptos",
    "error",
    "estabilidad",
    "ejercicio"
}


def load_knowledge_base():

    with KB_PATH.open(
        "r",
        encoding="utf-8-sig"
    ) as archivo:

        return json.load(archivo)


def retrieve_knowledge(tema):

    if tema not in TEMAS_PERMITIDOS:

        raise ValueError(
            f"Tema no autorizado: {tema}"
        )

    fichas = load_knowledge_base()

    return [
        ficha
        for ficha in fichas
        if tema in ficha["tags"]
    ]


def build_context(tema):

    fichas = retrieve_knowledge(tema)

    return "\n\n".join(
        f"[{ficha['id']}] "
        f"{ficha['tema']}: "
        f"{ficha['contenido']}"
        for ficha in fichas
    )
