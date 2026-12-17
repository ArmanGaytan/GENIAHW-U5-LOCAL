# GENIAHW-U5-LOCAL — Matriz de riesgos

**Fecha:** 15 de diciembre de 2026. **Alcance:** prototipo académico para docentes, con datos sintéticos. Evaluación cualitativa del equipo de desarrollo; no es una certificación de seguridad.

## Método

Probabilidad (P): 1 baja, 2 media, 3 alta. Impacto (I): 1 menor, 2 moderado, 3 alto. Nivel = P × I: 1–2 bajo, 3–4 medio, 6–9 alto. Las puntuaciones son estimaciones de diseño, no frecuencias observadas. Riesgo residual significa el riesgo estimado después del control; no implica eliminación del riesgo.

| ID | Riesgo | Inicial P×I | Mitigación implementada o prevista | Evidencia y limitación | Residual P×I |
|---|---|---:|---|---|---:|
| R01 | Selección incorrecta de herramienta por el LLM | 3×3=9 | Lista cerrada de cuatro acciones, reconocimiento determinista de solicitudes y corrección de discrepancias | E08_LOCAL_LLM_ROUTING.json y E09_MITIGATION_BEFORE_AFTER.json: 1/4 → 4/4 en los mismos casos; tres correcciones. No generaliza a lenguaje libre. | 1×3=3 |
| R02 | Inyección de instrucciones o acciones fuera de alcance | 3×3=9 | Gramática cerrada, rechazo de solicitudes no reconocidas, sin ejecución de código generado | E09_GUARDRAILS_TESTS.txt y E10_AGENT_INTEGRATION_TESTS.txt; pruebas de inyección y bloqueo. No es una defensa universal. | 1×3=3 |
| R03 | Error matemático o aplicación inválida del TVF | 3×3=9 | SymPy, comprobación racional independiente, criterio de estabilidad y rechazo de resultados alterados | 34 pruebas acumuladas de la integración; caso K=150, a=3, b=5 clasificado INESTABLE sin errores estacionarios autorizados. Alcance limitado a la familia de plantas implementada. | 1×3=3 |
| R04 | Comunicación con servicios externos o exposición de puertos | 3×3=9 | run_local.py activa política de denegación de sockets y DNS de Python; operación sin servicios remotos | E11_NETWORK_GUARD.txt: 3/3; E12_NETWORK_EXPOSURE.txt: sin conexiones ni puertos detectados en los dos PID inspeccionados; E12_ONLINE_OFFLINE_COMPARISON.json: resultados idénticos. No equivale a firewall; código nativo puede eludir el control y netstat es puntual. | 2×3=6 |
| R05 | Exposición de datos personales por entradas, reportes o logs | 2×3=6 | Uso obligatorio de datos sintéticos, auditoría sin texto original de solicitud, exclusión de logs y outputs del repositorio público (pendiente de verificar) | Reportes y auditoría sintéticos de la demostración. No existe detector universal de datos personales; revisión humana necesaria. | 2×3=6 |
| R06 | Rendimiento insuficiente o incompatibilidad con hardware antiguo | 3×2=6 | CPU, SDPA, compresión mixta INT4, sesión persistente y tareas acotadas | E02/E07: PagedAttention falló; SDPA funcionó. FP16 966.71 MiB vs INT4 367.61 MiB; latencia media 24.23 vs 9.29 s en microbenchmark. Carga e inferencia pueden tardar decenas de segundos. | 2×2=4 |
| R07 | Pérdida de calidad por compresión | 3×3=9 | Evaluación comparativa y supervisión determinista con herramientas matemáticas | E07: 3/4 FP16 vs 2/4 INT4 en cuatro casos de microbenchmark; caída de 25 puntos porcentuales. E09 evalúa por separado la selección de acciones, no la calidad general de generación. | 2×2=4 |
| R08 | Alteración de dependencias o archivos del modelo | 2×3=6 | Versiones fijadas, SBOM CycloneDX, manifiesto SHA-256 y verificación de integridad, paquete con checksum (pendiente) | pip check sin conflictos; 29 componentes en SBOM. Hashes locales no certifican origen ni sustituyen análisis de vulnerabilidades. No se realizó un escaneo CVE. | 2×3=6 |
| R09 | Dependencia de servicios de descarga y dificultad para reinstalar | 3×2=6 | Documentación de versiones, conversión y licencia; instalación limpia prevista; modelo conservado localmente | Operación offline demostrada tras preparación; arranque offline reportado por el usuario, pendiente de consolidar registro de esa ejecución. Instalación desde cero y reconstrucción exacta todavía por verificar. | 2×2=4 |
| R10 | Interpretación del reporte generado como material docente definitivo | 2×3=6 | Advertencia de material sintético, revisión docente y uso limitado a ejercicios de control | Reportes Markdown incluyen aviso; no se ofrece garantía de validez para sistemas arbitrarios. | 1×3=3 |

## Mitigación comparativa: R01

Mismas cuatro propuestas reales registradas por Qwen2-0.5B-INT4, evaluadas nuevamente mediante replay (sin una nueva inferencia):

| Caso | Acción esperada | Propuesta antes | Acción después | Decisión |
|---|---|---|---|---|
| L01 | analyze_error | analyze_error | analyze_error | AUTORIZADA |
| L02 | analyze_stability | analyze_error | analyze_stability | CORREGIDA |
| L03 | explain_concept | analyze_error | explain_concept | CORREGIDA |
| L04 | generate_exercise | analyze_error | generate_exercise | CORREGIDA |

Antes: 1/4 (25%). Después: 4/4 (100%). Mejora: +75 puntos porcentuales. El LLM no se reentrenó ni mejoró su exactitud intrínseca. El resultado pertenece al sistema supervisado y a los cuatro casos evaluados.

## Controles y decisión

Se mantienen los riesgos residuales R04, R05 y R08 como altos para usos no controlados. Se acepta su exposición únicamente en el piloto sintético y local, con aislamiento físico de red para la demostración y sin datos reales de estudiantes. No se autoriza un despliegue institucional ni un servicio accesible por red. La liberación pública del código requiere revisión de archivos, exclusión de pesos y datos, verificación de integridad e instalación limpia; consultar SOVEREIGNTY.md.
