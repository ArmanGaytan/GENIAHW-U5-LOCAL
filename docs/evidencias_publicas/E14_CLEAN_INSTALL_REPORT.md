# GENIAHW-U5-LOCAL

**ID:** 85b89c476b8d42f5
**Herramienta:** `generate_exercise`

Material sintético para revisión docente.

## Enunciado

Considere un sistema con realimentación negativa unitaria:

`G(s) = 33/[s(s+2)(s+4)]`

Determine el tipo de sistema, la estabilidad mediante Routh-Hurwitz, los coeficientes estáticos y los errores ante escalón, rampa y parábola unitarios.

Semilla reproducible: 2026

## Solución

- Tipo: 1
- Polinomio característico: `s**3 + 6*s**2 + 8*s + 33`
- Ganancia crítica: 48
- Estabilidad: **ESTABLE**

Primera columna de Routh: 1, 6, 5/2, 33

### Coeficientes estáticos

| Coeficiente | Valor |
|---|---|
| Kp | infinito |
| Kv | 33/8 |
| Ka | 0 |

### Error en estado estacionario

| Entrada unitaria | Error |
|---|---|
| escalon | 0 |
| rampa | 8/33 |
| parabolico | infinito |

## Referencias locales

- [KB01] Sistemas realimentados — Nota academica elaborada para GENIAHW-U5
- [KB02] Tipo de sistema — Nota academica elaborada para GENIAHW-U5
- [KB03] Coeficientes estaticos de error — Nota academica elaborada para GENIAHW-U5
- [KB04] Error en estado estacionario — Nota academica elaborada para GENIAHW-U5
- [KB05] Estabilidad y teorema del valor final — Nota academica elaborada para GENIAHW-U5
- [KB06] Criterio de Routh-Hurwitz — Nota academica elaborada para GENIAHW-U5
- [KB07] Sistema tipo 1 — Nota academica elaborada para GENIAHW-U5
- [KB08] Ejemplo de aplicacion — Ejemplo sintetico de GENIAHW-U5

No sustituye la revisión del docente.
