
import sympy as sp
import random


def analyze_type1(K, a, b):
    """
    Analiza un sistema tipo 1 con realimentacion
    negativa unitaria.

    G(s) = K / [s(s+a)(s+b)]
    """

    # Validacion de parametros
    for nombre, valor in {
        "K": K, "a": a, "b": b
    }.items():

        if type(valor) is not int or valor <= 0:
            raise ValueError(
                f"{nombre} debe ser un entero positivo"
            )

    s = sp.symbols("s")

    G = sp.Integer(K) / (
        s * (s + a) * (s + b)
    )

    denominador = sp.expand(
        s * (s + a) * (s + b)
    )

    caracteristico = denominador + K

    K_critico = a * b * (a + b)

    if K < K_critico:
        estabilidad = "ESTABLE"
    elif K == K_critico:
        estabilidad = "MARGINAL"
    else:
        estabilidad = "INESTABLE"

    primera_columna_routh = [
        sp.Integer(1),
        sp.Integer(a + b),
        sp.Rational(
            K_critico - K, a + b
        ),
        sp.Integer(K)
    ]

    resultado = {
        "herramienta": "analyze_type1",
        "K": K,
        "a": a,
        "b": b,
        "tipo": 1,
        "funcion_transferencia": str(G),
        "polinomio_caracteristico": str(
            caracteristico
        ),
        "ganancia_critica": K_critico,
        "primera_columna_routh": [
            str(x) for x in primera_columna_routh
        ],
        "estabilidad": estabilidad,
        "error_autorizado": False
    }

    # El TVF no se aplica directamente
    # a sistemas marginales o inestables.
    if estabilidad != "ESTABLE":

        resultado["advertencia"] = (
            "No se autorizan los errores en "
            "estado estacionario mediante el TVF."
        )

        return resultado

    # Coeficientes estaticos
    Kp = sp.limit(G, s, 0, dir="+")
    Kv = sp.limit(s * G, s, 0, dir="+")
    Ka = sp.limit(s**2 * G, s, 0, dir="+")

    # Errores para entradas unitarias
    error_escalon = 1 / (1 + Kp)
    error_rampa = 1 / Kv
    error_parabolico = (
        sp.oo if Ka == 0 else 1 / Ka
    )

    resultado["coeficientes"] = {
        "Kp": str(Kp),
        "Kv": str(Kv),
        "Ka": str(Ka)
    }

    resultado["errores"] = {
        "escalon": str(error_escalon),
        "rampa": str(error_rampa),
        "parabolico": str(error_parabolico)
    }

    resultado["error_autorizado"] = True

    return resultado


def generate_type1_exercise(seed=None):
    """
    Genera parametros de un sistema tipo 1 estable.
    La semilla permite reproducir el ejercicio.
    """

    rng = random.Random(seed)

    a = rng.randint(2, 6)
    b = rng.randint(2, 8)

    K_critico = a * b * (a + b)

    K = rng.randint(1, K_critico - 1)

    resultado = analyze_type1(K, a, b)

    resultado["herramienta"] = (
        "generate_type1_exercise"
    )

    resultado["seed"] = seed

    return resultado
