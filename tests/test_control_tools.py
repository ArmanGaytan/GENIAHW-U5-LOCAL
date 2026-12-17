
import pytest

from src.control_tools import (
    analyze_type1,
    generate_type1_exercise
)


def test_sistema_estable():

    r = analyze_type1(10, 3, 5)

    assert r["estabilidad"] == "ESTABLE"
    assert r["tipo"] == 1
    assert r["ganancia_critica"] == 120
    assert r["error_autorizado"] is True


def test_coeficientes_estaticos():

    r = analyze_type1(10, 3, 5)

    assert r["coeficientes"]["Kp"] == "oo"
    assert r["coeficientes"]["Kv"] == "2/3"
    assert r["coeficientes"]["Ka"] == "0"


def test_errores_estacionarios():

    r = analyze_type1(10, 3, 5)

    assert r["errores"]["escalon"] == "0"
    assert r["errores"]["rampa"] == "3/2"
    assert r["errores"]["parabolico"] == "oo"


def test_sistema_marginal():

    r = analyze_type1(120, 3, 5)

    assert r["estabilidad"] == "MARGINAL"
    assert r["error_autorizado"] is False
    assert "errores" not in r


def test_sistema_inestable():

    r = analyze_type1(150, 3, 5)

    assert r["estabilidad"] == "INESTABLE"
    assert r["error_autorizado"] is False
    assert "errores" not in r


def test_parametros_invalidos():

    with pytest.raises(ValueError):
        analyze_type1(-10, 3, 5)

    with pytest.raises(ValueError):
        analyze_type1(10, 0, 5)

    with pytest.raises(ValueError):
        analyze_type1(10, 3, -5)


def test_generacion_reproducible():

    r1 = generate_type1_exercise(seed=2026)
    r2 = generate_type1_exercise(seed=2026)

    assert r1 == r2
    assert r1["estabilidad"] == "ESTABLE"


def test_generacion_multiple():

    for seed in range(20):

        r = generate_type1_exercise(seed)

        assert r["estabilidad"] == "ESTABLE"
        assert r["error_autorizado"] is True
        assert r["errores"]["escalon"] == "0"
