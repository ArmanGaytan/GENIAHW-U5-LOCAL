# GENIAHW-U5-LOCAL — Declaración de soberanía tecnológica

**Fecha:** 15 de diciembre de 2026. **Estado:** prototipo académico funcional; liberación pública condicionada a las verificaciones finales. **Afirmación:** offline-capable (operación local después de aprovisionar software y modelo), no instalación completamente offline ni independencia absoluta de terceros.

## 1. Arquitectura y control de datos

| Componente funcional | Ubicación y tecnología | Conexión externa requerida durante la tarea |
|---|---|---|
| Interfaz docente | Terminal local, run_local.py / main.py | No |
| Orquestación | Python, src/agent.py | No |
| Modelo e inferencia | Qwen2-0.5B-Instruct, exportación local INT4 propia; OpenVINO GenAI CPU/SDPA | No |
| Autorización | src/guardrails.py, cuatro acciones permitidas | No |
| Herramientas matemáticas | src/control_tools.py, SymPy y validación determinista | No |
| Conocimiento | data/knowledge_base.json y src/retriever.py; ocho fichas originales | No |
| Reportes y auditoría | Markdown y JSONL en disco local | No |
| Control de red | src/network_guard.py y config/security_policy.json | No |

Conteo por bloques funcionales definidos en esta tabla: 8/8 locales, 0/8 servicios remotos necesarios para la tarea evaluada. El conteo no representa la totalidad de las bibliotecas internas ni prueba la inexistencia de toda comunicación posible del sistema operativo.

El LLM propone una acción; la gramática determinista puede corregirla o rechazarla. La solución académica se construye con herramientas simbólicas, no mediante texto matemático libre generado por el modelo. La recuperación de conocimiento se basa en fichas locales y etiquetas, no en un servicio de embeddings externo. El agente no requiere servidor HTTP ni API remota.

## 2. Evidencia de localidad

- E11_SECURITY_TESTS.txt: 39/39 pruebas automatizadas (incluidas pruebas con LLM simulado y controles de seguridad).
- E11_NETWORK_GUARD.txt: tres operaciones Python bloqueadas (IPv4, IPv6 y DNS).
- E12_NETWORK_EXPOSURE.txt: sin conexiones ni puertos detectados para los dos procesos Python inspeccionados (PID 868 y 7756). Observación puntual, no captura continua de tráfico.
- E12_OFFLINE_ADAPTERS.txt: adaptadores físicos desconectados; Tailscale figuraba activo como interfaz virtual en la primera comparación. E12_OFFLINE_CONNECTIVITY.txt: conexión TCP al destino 1.1.1.1:443 fallida. Una prueba de destino único no descarta todas las rutas de red.
- E12_ONLINE_OFFLINE_COMPARISON.json: mismo ejercicio y semilla 2026, resultados matemáticos idénticos. Ejecución online 1bf11f59e36a4a35: 34.62 s (LLM 30.67 s); offline 7dc8eb82be0a474f: 46.46 s (LLM 42.93 s). Una observación por condición; no permite atribuir diferencias de latencia a la red.
- Arranque desde un proceso nuevo sin Internet: el usuario confirmó la conclusión de la prueba; el tiempo de carga y los registros de esa ejecución deberán incorporarse a la evidencia final antes de formular una afirmación más fuerte.

## 3. Dependencias, procedencia y trazabilidad

- Sistema de prueba: Windows, Python 3.12.10, Intel Core i5-3320M, aproximadamente 7.94 GB de RAM. Runtime en CPU, atención SDPA; sin NPU. No se afirma aceleración por GPU.
- Fuente del modelo: https://huggingface.co/Qwen/Qwen2-0.5B-Instruct ; licencia declarada Apache-2.0. Se realizó una conversión propia a OpenVINO y compresión mixta de pesos INT4 (ratio 0.8, grupo 128, respaldo INT8 asimétrico). Se conservan los registros de conversión. No se redistribuyen los pesos con el repositorio.
- requirements.txt fija 28 paquetes; SBOM.json inventaría 29 componentes, incluido pip. pip check: sin conflictos declarados. No se ha realizado un escaneo de vulnerabilidades ni una auditoría exhaustiva de licencias transitivas o bibliotecas nativas.
- MODEL_MANIFEST.json registra SHA-256, tamaños y procedencia del modelo local. La revisión de origen se extrae de la evidencia E06 cuando está disponible; si no se recupera, queda nula. Los hashes locales permiten detectar modificaciones respecto al manifiesto conservado, no autenticar al proveedor ni garantizar reconstrucción bit a bit.
- Las descargas iniciales, instalación de paquetes, obtención de herramientas y publicación en GitHub pueden requerir Internet. No se exige conectividad durante la inferencia ni la tarea académica demostrada. La reproducción desde un entorno limpio se verificará por separado.

## 4. Política bloqueada y ajustable

| Bloqueado en el flujo oficial run_local.py | Ajustable por el docente dentro del alcance |
|---|---|
| Sockets IPv4/IPv6 y DNS mediante el mecanismo de auditoría Python; no servidor de red requerido | Semilla reproducible (2026 por defecto) |
| Acciones ajenas a las cuatro permitidas; solicitudes no reconocidas | Solicitud académica dentro de la gramática autorizada |
| Publicación de un resultado matemático que no supere validación; aplicación de TVF cuando no procede | Parámetros enteros positivos válidos K, a, b |
| Inferencia remota no configurada; no ejecución de código generado | Selección entre las tareas permitidas |
| Uso de datos sintéticos y revisión docente (política de uso, no detector automático) | Revisión académica posterior del reporte |

El guardia no es un firewall del sistema operativo. No debe considerarse un límite de seguridad contra código nativo, manipulación del propio proceso o ejecución directa de main.py. La operación oficial debe iniciarse con run_local.py. No se almacenan las entradas textuales originales en el log del agente, pero parámetros y resultados siguen siendo datos que deben protegerse. No se ha implementado cifrado ni control de acceso multiusuario.

## 5. Decisión de liberación

**GO condicionado:** uso local supervisado, demostración y publicación del código y evidencias sintéticas previamente revisadas. Antes de publicar: comprobar hashes, completar la prueba de instalación limpia, excluir .env, credenciales, modelos, entornos virtuales, logs brutos, reportes no revisados y datos protegidos; revisar los archivos efectivamente incluidos y acceso al repositorio. Mantener las condiciones y limitaciones expresas en README.

**NO-GO:** uso con datos reales de estudiantes, exposición como servicio de red, despliegue autónomo sin supervisión, o afirmaciones de seguridad integral. No se autoriza ampliar el dominio académico sin nuevas pruebas.

## 6. Aprendizajes y limitación

1. La selección de SDPA permitió utilizar el equipo antiguo donde PagedAttention falló; compresión y elección del backend son decisiones distintas y necesarias.
2. Un modelo pequeño no es suficiente por sí solo para seleccionar herramientas con fiabilidad; la supervisión determinista elevó la exactitud del sistema de 25% a 100% en cuatro casos, sin alterar el modelo.
3. Limitación principal: el dominio y la gramática son reducidos, la calidad del LLM cuantizado es limitada y el tiempo de inferencia varía en hardware de recursos restringidos. El guardia Python tampoco ofrece aislamiento total de red.

## 7. Cierre de validacion experimental

Fecha: 16 de diciembre de 2026.

- E12: ejecucion desde una nueva sesion offline.
- Tiempo de tarea: 13.09 s.
- Latencia del LLM: 12.53 s.
- Validacion matematica: PASS.
- Equivalencia con los resultados online: confirmada.
- E13: integridad SHA-256 del modelo confirmada.
- E14: instalacion limpia en el mismo equipo, 39/39 pruebas.
- E15: benchmark repetido del modelo INT4.
- E16-R02: diez solicitudes correctas mediante el
  punto de entrada protegido run_local.py.

La afirmacion de soberania se mantiene limitada a
la operacion local despues del aprovisionamiento.

No se garantiza aislamiento absoluto, instalacion
completamente offline ni independencia de terceros.
La validacion de RC1 no sustituye la comprobacion
del paquete definitivo.
