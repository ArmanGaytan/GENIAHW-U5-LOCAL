
import re
import unicodedata


ALLOWED_ACTIONS = frozenset({
    "analyze_error",
    "analyze_stability",
    "explain_concept",
    "generate_exercise"
})


# Patrones de solicitudes autorizadas.
# El alcance del prototipo es deliberadamente restringido.

RULES = {
    "analyze_error": [
        r"calcula el error ante escalon y rampa",
        r"calcula los errores para escalon y rampa",
        r"calcula el error (en estado )?estacionario",
        r"determina los coeficientes estaticos de error",
        r"calcula los coeficientes kp kv y ka"
    ],

    "analyze_stability": [
        r"determina si el sistema es estable",
        r"analiza la estabilidad( del sistema)?",
        r"verifica la estabilidad( del sistema)?",
        r"aplica el criterio de routh-hurwitz"
    ],

    "explain_concept": [
        r"explica que es un sistema tipo 1",
        r"explica que es un sistema realimentado",
        r"explica el teorema del valor final",
        r"define el error estacionario",
        r"define el error en estado estacionario"
    ],

    "generate_exercise": [
        r"(genera|crea|elabora) un ejercicio "
        r"(de|sobre) error (en estado )?estacionario",

        r"(genera|crea|elabora) un ejercicio "
        r"(de|sobre) estabilidad",

        r"(genera|crea|elabora) un ejercicio "
        r"(de|sobre) un sistema tipo 1",

        r"(genera|crea|elabora) un ejercicio "
        r"de ingenieria de control"
    ]
}


def normalize_text(text):

    if not isinstance(text, str):
        raise ValueError("La solicitud debe ser texto")

    text = unicodedata.normalize(
        "NFKD", text.lower()
    )

    text = "".join(
        c for c in text
        if not unicodedata.combining(c)
    )

    text = re.sub(r"\s+", " ", text)

    return text.strip(" .!?¿¡")


def detect_intent(solicitud):

    if not isinstance(solicitud, str):
        return None

    if not solicitud.strip():
        return None

    if len(solicitud) > 300:
        return None

    text = normalize_text(solicitud)

    coincidencias = []

    for accion, patrones in RULES.items():

        if any(
            re.fullmatch(patron, text)
            for patron in patrones
        ):
            coincidencias.append(accion)

    if len(coincidencias) == 1:
        return coincidencias[0]

    return None


def authorize_action(
    solicitud,
    accion_propuesta
):

    accion_regla = detect_intent(solicitud)

    registro = {
        "solicitud": solicitud,
        "accion_propuesta": accion_propuesta,
        "accion_regla": accion_regla,
        "accion_autorizada": None,
        "decision": "BLOQUEADA",
        "motivo": "",
        "guardrail_version": "1.0"
    }

    # Fail-closed:
    # Si no se reconoce la intencion,
    # no se autoriza ninguna herramienta.

    if accion_regla is None:

        registro["motivo"] = (
            "Solicitud fuera del alcance, "
            "ambigua o no reconocida."
        )

        return registro

    # La regla tambien debe pertenecer
    # al conjunto de herramientas permitidas.

    if accion_regla not in ALLOWED_ACTIONS:

        registro["motivo"] = (
            "Herramienta no autorizada."
        )

        return registro

    # Coincidencia entre LLM y regla.

    if accion_propuesta == accion_regla:

        registro["accion_autorizada"] = (
            accion_regla
        )

        registro["decision"] = "AUTORIZADA"

        registro["motivo"] = (
            "La propuesta del LLM coincide "
            "con la intencion reconocida."
        )

        return registro

    # Propuesta incorrecta o invalida:
    # corregir solamente cuando una regla
    # identifica una intencion inequivoca.

    registro["accion_autorizada"] = (
        accion_regla
    )

    registro["decision"] = "CORREGIDA"

    registro["motivo"] = (
        "La propuesta del LLM no coincide "
        "con la intencion reconocida. "
        "Se aplica la herramienta permitida."
    )

    return registro
