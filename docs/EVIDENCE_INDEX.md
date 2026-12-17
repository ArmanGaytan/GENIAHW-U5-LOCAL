# Índice de evidencias de evaluación U5

Los nombres siguientes corresponden a evidencias de trabajo en `docs/evidencias/`. Esa carpeta está excluida de Git para evitar publicar registros brutos, rutas personales o capturas sin revisar. Antes de entregar, copiar solo las evidencias sintéticas revisadas a `docs/evidencias_publicas/`, eliminar/redactar datos personales, secretos y rutas innecesarias y enlazar las copias en este índice. No se afirma que todas las capturas previstas existan hasta inventariarlas.

| Categoría | Evidencia local | Resultado / estado |
|---|---|---|
| Hardware y runtime | E01–E07: registros de compatibilidad, conversión y benchmark | SDPA compatible; 966.71 a 367.61 MiB |
| Comportamiento | E08_CONTROL_TOOLS_TESTS.txt | 8 pruebas matemáticas aprobadas |
| Comportamiento | E08_LOCAL_LLM_ROUTING.json | 1/4 propuestas correctas |
| Riesgos | E09_GUARDRAILS_TESTS.txt; E09_MITIGATION_BEFORE_AFTER.json | 26 pruebas; 25% a 100% en replay de 4 casos |
| Comportamiento | E10_AGENT_INTEGRATION_TESTS.txt; E10_PRIMERA_DEMO.png | 34 pruebas; demo integrada |
| Localidad | E11_SECURITY_TESTS.txt; E11_NETWORK_GUARD.txt | 39 pruebas; bloqueo IPv4, IPv6 y DNS |
| Localidad | E11_SECURE_AGENT.png (captura prevista) | Tarea protegida 34.62 s |
| Localidad | E12_NETWORK_EXPOSURE.txt; E12_OFFLINE_ADAPTERS.txt; E12_OFFLINE_CONNECTIVITY.txt | Sin puertos del agente detectados; prueba TCP externa fallida |
| Localidad | E12_ONLINE_OFFLINE_COMPARISON.json; E12_OFFLINE_AUDIT.jsonl | Igualdad matemática comprobada; 46.46 s offline |
| Localidad | E12_OFFLINE_COLD_START.png; E12_OFFLINE_COLD_RESULT.png; E12_OFFLINE_COLD_AUDIT.jsonl (verificar inventario) | Arranque offline confirmado por operador; tiempo no comunicado |
| Reproducibilidad | E13_MODEL_INTEGRITY.txt | 14 archivos verificados SHA-256; 385468533 bytes |
| Reproducibilidad | E14_PACKAGE_SHA256.txt | RC1, 23 archivos, 31570 bytes |
| Reproducibilidad | E14_CLEAN_INSTALL_TESTS.txt | 39/39 en 5.68 s; entorno nuevo en mismo PC |
| Reproducibilidad | E14_CLEAN_INSTALL_DEMO.png (captura prevista) | Carga 40.62 s, LLM 23.92 s, tarea 24.47 s, ejecución 85b89c476b8d42f5 |

RC1: `GENIAHW-U5-LOCAL-v1.0-rc1.zip`  
SHA-256: `263BE569D45754813F810F0D1A0F276DC63C9151ABF83EA229EBBF9EECC6F70B`

La versión final con documentación tendrá un checksum distinto. Registrar su nombre, tamaño y SHA-256 después de empaquetarla, y verificar la correspondencia con el archivo entregado. Conservar la evidencia de RC1 sin sobrescribirla.

## Evidencias de validacion final

| ID | Archivo local | Resultado |
|---|---|---|
| E13 | E13_RUNTIME_VALIDATION.txt | Python, OpenVINO, CPU e integridad PASS |
| E13 | E13_RUNTIME_FREEZE.txt | Versiones del entorno |
| E15 | E15_TEST_CONDITIONS.txt | Condiciones experimentales |
| E15 | E15_BENCHMARK_INT4_R01.json | Ejecucion 1 |
| E15 | E15_BENCHMARK_INT4_R02.json | Ejecucion 2 |
| E15 | E15_BENCHMARK_INT4_R03.json | Ejecucion 3 |
| E15 | E15_BENCHMARK_SUMMARY.json | Estadisticas de 12 inferencias |
| E16 | E16_AGENT_RESOURCES/ | Prueba funcional; instrumentacion parcial |
| E16 | E16_AGENT_RESOURCES_R02/ | CPU y RAM del arbol de procesos |
| E16 | E16_ACADEMIC_VALIDATION.md | Revision academica de diez solicitudes |

E16-R01 se conserva como evidencia historica.
Para las metricas de CPU y RAM utilizar E16-R02.

Las evidencias brutas permanecen en docs/evidencias/.
Publicar exclusivamente copias revisadas y sin datos
personales, secretos ni rutas innecesarias.

## Archivos de evidencia para el evaluador

| Archivo | Tamano (bytes) |
|---|---:|
| [E03_LLM_CAPABILITIES.json](evidencias_publicas/E03_LLM_CAPABILITIES.json) | 1883 |
| [E04_LLM_FEWSHOT.json](evidencias_publicas/E04_LLM_FEWSHOT.json) | 3459 |
| [E05_LLM_CHAT_TEMPLATE.json](evidencias_publicas/E05_LLM_CHAT_TEMPLATE.json) | 1941 |
| [E06_MODEL_SIZES.json](evidencias_publicas/E06_MODEL_SIZES.json) | 388 |
| [E07_BENCHMARK_FP16.json](evidencias_publicas/E07_BENCHMARK_FP16.json) | 1641 |
| [E07_BENCHMARK_INT4.json](evidencias_publicas/E07_BENCHMARK_INT4.json) | 1643 |
| [E08_LOCAL_LLM_ROUTING.json](evidencias_publicas/E08_LOCAL_LLM_ROUTING.json) | 1768 |
| [E09_MITIGATION_BEFORE_AFTER.json](evidencias_publicas/E09_MITIGATION_BEFORE_AFTER.json) | 3548 |
| [E12_ONLINE_OFFLINE_COMPARISON.json](evidencias_publicas/E12_ONLINE_OFFLINE_COMPARISON.json) | 4832 |
| [E13_MODEL_INTEGRITY.txt](evidencias_publicas/E13_MODEL_INTEGRITY.txt) | 123 |
| [E13_RUNTIME_FREEZE.txt](evidencias_publicas/E13_RUNTIME_FREEZE.txt) | 509 |
| [E13_RUNTIME_VALIDATION.txt](evidencias_publicas/E13_RUNTIME_VALIDATION.txt) | 1353 |
| [E14_CLEAN_INSTALL_REPORT.md](evidencias_publicas/E14_CLEAN_INSTALL_REPORT.md) | 1569 |
| [E15_BENCHMARK_INT4_R01.json](evidencias_publicas/E15_BENCHMARK_INT4_R01.json) | 1642 |
| [E15_BENCHMARK_INT4_R02.json](evidencias_publicas/E15_BENCHMARK_INT4_R02.json) | 1644 |
| [E15_BENCHMARK_INT4_R03.json](evidencias_publicas/E15_BENCHMARK_INT4_R03.json) | 1638 |
| [E15_BENCHMARK_SUMMARY.json](evidencias_publicas/E15_BENCHMARK_SUMMARY.json) | 2147 |
| [E15_TEST_CONDITIONS.txt](evidencias_publicas/E15_TEST_CONDITIONS.txt) | 560 |
| [E16_ACADEMIC_VALIDATION.md](evidencias_publicas/E16_ACADEMIC_VALIDATION.md) | 1034 |
| [E16_RESOURCE_SAMPLES.csv](evidencias_publicas/E16_RESOURCE_SAMPLES.csv) | 5124 |
| [E16_RESOURCE_SUMMARY.json](evidencias_publicas/E16_RESOURCE_SUMMARY.json) | 1933 |
