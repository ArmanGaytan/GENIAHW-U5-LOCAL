# GENIAHW-U5-LOCAL

Prototipo académico de IA agéntica local para la generación y resolución supervisada de ejercicios de Ingeniería de Control. Proyecto de la Unidad 5, Intel AI for Future Workforce. Uso previsto: demostración y piloto docente con datos sintéticos.

**Estado:** candidato de liberación, sujeto a revisión de publicación. **Localidad:** offline-capable después de aprovisionar modelo y dependencias. No requiere API, servidor HTTP ni clave de acceso para la tarea académica.

## 1. Problema y alcance

Apoyar al docente en la preparación de material de práctica verificable sin depender de un servicio de IA remoto durante la tarea. Se admite la familia de sistemas con realimentación negativa unitaria `G(s)=K/[s(s+a)(s+b)]`, con K, a y b enteros de 1 a 10000. No es un solucionador general ni sustituye la revisión académica.

| Antes (GENIAHW-U4, arquitectura de referencia) | Ahora (U5) |
|---|---|
| Gemini / inferencia remota | Qwen2-0.5B-Instruct, pesos INT4 mixtos, OpenVINO GenAI en CPU |
| LangGraph y consulta MCP a Supabase | Orquestación Python, ocho fichas JSON recuperadas por etiquetas |
| Dependencia de servicios externos para esas operaciones | Ejecución y persistencia locales tras el aprovisionamiento |

```mermaid
flowchart LR
    D[Docente] --> O[Orquestador y filtro de intención]
    O -->|Solicitud reconocida| L[LLM local: propone acción]
    O -->|Fuera de alcance| X[Bloqueo]
    L --> G[Guardrail: autoriza o corrige]
    G --> T[SymPy y validación exacta]
    G --> K[Fichas JSON locales]
    T --> R[Reporte Markdown]
    K --> R
    O --> A[Auditoría JSONL]
    G --> A
    R --> A
```

`run_local.py` instala el guardia de sockets y DNS de Python antes de importar el agente. Ocho bloques funcionales locales: interfaz, orquestación, inferencia, guardrails, cálculo, conocimiento, reportes/auditoría y control de red. Cero servicios remotos necesarios para la tarea ensayada. El LLM propone la acción, pero el filtro determinista es quien decide; no se ejecuta código generado por el LLM.

## 2. Requisitos y aprovisionamiento (Windows, PowerShell)

Configuración ensayada: Python 3.12.10 x64, Intel Core i5-3320M, 7.94 GB RAM, OpenVINO 2025.4.0, OpenVINO GenAI 2025.4.0.0, CPU/SDPA. No requiere GPU o NPU. Se recomienda disponer de varios GB libres para dependencias y modelo. Ver [HARDWARE_PLAN.md](HARDWARE_PLAN.md).

Desde la raíz del repositorio clonado o del ZIP extraído:

```powershell
python --version
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pip check
```

Utilizar Python 3.12.10 para reproducir el entorno ensayado. La instalación inicial puede requerir Internet. No se requiere copiar `.env.example` ni configurar claves: es una plantilla informativa.

### Modelo requerido (no incluido en el repositorio ni en el ZIP)

Copiar los 14 archivos de la exportación verificada a `models/qwen2-0.5b-int4-own/`. Para reconstruirla desde el modelo fuente, seguir la sección de conversión de [HARDWARE_PLAN.md](HARDWARE_PLAN.md). La revisión de origen y el inventario de los bytes del modelo ensayado se encuentran en [MODEL_MANIFEST.json](MODEL_MANIFEST.json). Una nueva conversión puede no producir bytes idénticos: no sustituir silenciosamente el manifiesto de referencia. Si difiere, documentar como variante y repetir las pruebas.

```powershell
.\.venv\Scripts\python.exe scripts\model_manifest.py --verify
.\.venv\Scripts\python.exe -m pytest tests -v
.\.venv\Scripts\python.exe scripts\probe_network_guard.py
```

Resultados de referencia: integridad PASS (14 archivos, 385468533 bytes), 39 pruebas aprobadas, tres operaciones de red bloqueadas.

## 3. Ejecución oficial

```powershell
.\.venv\Scripts\python.exe run_local.py
```

No ejecutar `main.py` directamente como modo protegido. Esperar la carga del modelo y escribir una sola solicitud reconocida en `Docente>`:

| Solicitud de ejemplo | Parámetros |
|---|---|
| Genera un ejercicio de error estacionario. | Enter para semilla 2026 |
| Calcula el error ante escalon y rampa. | K=10, a=3, b=5 |
| Determina si el sistema es estable. | K=150, a=3, b=5 |
| Explica que es un sistema tipo 1. | Ninguno |

La semilla es un entero de 0 a 4294967295. La gramática es deliberadamente estricta. Las solicitudes duplicadas, ambiguas o fuera de alcance se bloquean. `salir` termina la sesión. Se crean `outputs/<run_id>.md` y `logs/audit.jsonl` localmente cuando corresponde.

Para semilla 2026: K=33, a=2, b=4; ganancia crítica 48; sistema estable; Kp=∞, Kv=33/8, Ka=0; error escalón=0, rampa=8/33, parábola=∞. Si el sistema no es estable no se autorizan errores estacionarios por TVF.

## 4. Resultados experimentales

| Caso | Latencia LLM (s) | Tiempo tarea (s) | Resultado |
|---|---:|---:|---|
| Guardia activo, online | 30.67 | 34.62 | Correcto |
| Guardia activo, offline, sesión ya cargada | 42.93 | 46.46 | Idéntico al online |
| Instalación limpia en el mismo PC | 23.92 | 24.47 | Mismo ejercicio |

Carga en instalación limpia: 40.62 s. 39/39 pruebas en 5.68 s, modelo copiado y verificado; paquetes instalados desde caché de pip. El ZIP RC1 probado tenía 23 archivos y 31570 bytes. Su SHA-256 figura en `docs/EVIDENCE_INDEX.md`; no confundir con el paquete final. No se ha probado otro hardware ni instalación sin caché. Las latencias son observaciones individuales.

Mitigación: replay de cuatro propuestas reales del LLM, 1/4 correctas antes y 4/4 autorizaciones correctas después (25% a 100%, +75 puntos porcentuales). No mejora la exactitud intrínseca del modelo. La prueba de puertos no detectó conexiones ni listeners de los dos procesos inspeccionados. En la primera prueba offline las interfaces físicas estaban desconectadas y el destino TCP de prueba resultó inaccesible; Tailscale figuraba activo. El arranque offline desde proceso nuevo fue confirmado por el operador y respaldado por E12_OFFLINE_COLD_AUDIT.jsonl: tarea completada en 13.09 s, sin incluir el tiempo de carga.

## 5. Evidencias y gobernanza

- [Índice de evidencias](docs/EVIDENCE_INDEX.md): correspondencia con archivos locales y resultados; publicar únicamente copias revisadas.
- [Plan de hardware](HARDWARE_PLAN.md), [SBOM](SBOM.json), [manifiesto del modelo](MODEL_MANIFEST.json).
- [Matriz de riesgos](RISK_MATRIX.md), [declaración de soberanía](SOVEREIGNTY.md).
- Video de 5–8 minutos: enlace por incorporar antes de la entrega.

Para inspección de red, utilizar `netstat -ano` y filtrar los PID de ambos procesos `run_local.py` en otra terminal. Para la prueba offline, desconectar Wi-Fi, Ethernet y VPN/otras interfaces, comprobar adaptadores y conectividad, repetir la misma solicitud/semilla y cotejar los resultados de auditoría. La ausencia de puertos en una observación puntual no equivale a una captura continua. El guardia Python no sustituye un firewall y no garantiza el aislamiento de bibliotecas nativas.

## 6. Liberación responsable

GO condicionado para demostración local supervisada y publicación de código y evidencias sintéticas revisadas. NO-GO para datos reales de estudiantes, exposición de red o despliegue institucional autónomo. No se ha realizado auditoría exhaustiva de vulnerabilidades ni licencias transitivas. Los logs contienen parámetros y resultados, aunque no almacenan la solicitud textual original. No publicar logs brutos, datos protegidos, credenciales, pesos ni entornos virtuales.

Modelo fuente: [Qwen/Qwen2-0.5B-Instruct](https://huggingface.co/Qwen/Qwen2-0.5B-Instruct), licencia declarada Apache-2.0. Esa licencia corresponde al modelo fuente; no constituye una licencia automática para el código propio. No se redistribuyen pesos. La licencia del código propio deberá decidirla su titular antes de conceder permisos de reutilización.

## 7. Validacion experimental final

Fecha: 16 de diciembre de 2026.

### Rendimiento del LLM aislado (E15)

- Modelo INT4: 367.61 MiB.
- Tres ejecuciones y 12 inferencias.
- Tiempo medio de carga: 23.1467 s.
- Latencia media: 5.3617 s.
- Latencia mediana: 2.615 s.
- Percentil 95 descriptivo: 17.07 s.
- Latencia media posterior a la primera inferencia: 2.5022 s.
- Rendimiento efectivo: 0.373 tokens/s.
- Exactitud: 6/12 (50%).
- RAM pico maxima observada: 4383 MiB.

### Agente integrado (E16-R02)

- Solicitudes completadas y correctas: 10/10.
- Cinco casos distintos, repetidos dos veces.
- Seleccion correcta del LLM: 2/10 (20%).
- Seleccion correcta tras guardrails: 10/10 (100%).
- Mejora observada: 80 puntos porcentuales.
- Duracion de sesion: 76.208 s.
- Tiempo medio por tarea: 3.978 s.
- CPU media normalizada: 23.313%.
- CPU maxima muestreada: 47.429%.
- RAM RSS agregada media: 1017.308 MiB.
- RAM RSS agregada maxima muestreada: 2963.309 MiB.
- RAM disponible minima del equipo: 25.488 MiB.
- Modelo y entorno virtual: 717.20 MiB.

### Limitaciones experimentales

La cache del sistema operativo no fue controlada.
E15 contiene una medicion atipica de RAM post-carga.
E16-R01 midio solo el proceso lanzador; E16-R02
corrige la instrumentacion incluyendo procesos hijos.

El RSS agregado puede contabilizar memoria compartida.
Se observo presion elevada de memoria del equipo.
No se midio energia electrica.

La exactitud observada del agente se limita a los
casos evaluados y no se generaliza a otras solicitudes.
