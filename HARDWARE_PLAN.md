# HARDWARE_PLAN — GENIAHW-U5-LOCAL

## Equipo y decisión de ejecución

| Recurso | Equipo de referencia | Uso |
|---|---|---|
| Equipo | Dell Latitude E6430, Windows | Desarrollo y prueba local |
| CPU | Intel Core i5-3320M, 2 núcleos / 4 hilos; AVX, sin AVX2 | Inferencia y cálculo simbólico |
| RAM | 7.94 GB reportados | Restricción de memoria |
| GPU | NVIDIA NVS 5200M, aproximadamente 969 MB reportados | No empleada para inferencia |
| NPU | No disponible | No empleada |
| Runtime | OpenVINO 2025.4.0 / GenAI 2025.4.0.0 / Tokenizers 2025.4.0.0 | CPU, ATTENTION_BACKEND=SDPA |

Hipótesis: un modelo pequeño con compresión de pesos y atención compatible con CPU antigua puede ejecutar el selector de herramientas sin GPU/NPU ni servicios remotos. La reducción de almacenamiento y latencia puede venir acompañada de pérdida de exactitud; la supervisión determinista limita esa pérdida en el dominio admitido.

## Model card y procedencia

- Fuente: Qwen/Qwen2-0.5B-Instruct; modelo instruct de aproximadamente 0.5 mil millones de parámetros. Model card: https://huggingface.co/Qwen/Qwen2-0.5B-Instruct
- Revisión de origen registrada: `c540970f9e29518b1d8f06ab8b24cba66ad77b6d`.
- Licencia declarada del modelo fuente: Apache-2.0.
- Uso en este prototipo: propuesta de una de cuatro acciones; las soluciones son simbólicas y las fichas son locales. No se evalúa generación libre ni razonamiento general.
- Exportación propia a OpenVINO: FP16 de referencia e INT4 mixto (ratio 0.8, grupo 128, respaldo INT8 asimétrico). No equivale a INT4 uniforme ni a precisión INT4 de activaciones.

## Conversión reproducible (aprovisionamiento, no ejecución cotidiana)

Se utilizó un entorno separado `.venv_convert`, con Python 3.12.10, torch 2.7.1+cpu, optimum 1.27.0, optimum-intel 1.25.2, nncf 2.18.0, transformers 4.51.3 y OpenVINO 2025.4.0. Conservar el `requirements_convert.txt` de ese entorno si está disponible para registrar las dependencias transitivas exactas; la lista anterior no es un lock completo.

En una copia de trabajo y desde un entorno de conversión compatible ya aprovisionado, recuperar la revisión exacta (requiere Internet si no está en caché):

```powershell
$modelSource = python -c "from huggingface_hub import snapshot_download; print(snapshot_download(repo_id='Qwen/Qwen2-0.5B-Instruct', revision='c540970f9e29518b1d8f06ab8b24cba66ad77b6d'))"
optimum-cli export openvino --model "$modelSource" --task text-generation-with-past --framework pt --weight-format fp16 models\qwen2-0.5b-fp16
optimum-cli export openvino --model "$modelSource" --task text-generation-with-past --framework pt --weight-format int4 --ratio 0.8 --group-size 128 --backup-precision int8_asym models\qwen2-0.5b-int4-own
```

No sobrescribir la exportación de referencia; convertir en una copia independiente. `MODEL_MANIFEST.json` conserva hashes de la versión ensayada. No se garantiza reconstrucción bit a bit. La inferencia usa `run_local.py` y el entorno de ejecución, no el de conversión.

## Compatibilidad y decisión de compresión

PagedAttention presentó un fallo relacionado con BRGEMM después de cargar el modelo; SDPA permitió ejecutar inferencia. Por ello se fijó el backend SDPA y se evitó depender de GPU/NPU.

| Indicador E07 | FP16 | INT4 propio |
|---|---:|---:|
| Tamaño de exportación (MiB) | 966.71 | 367.61 |
| Carga del modelo (s) | 29.61 | 37.18 |
| RAM tras carga (MiB) | 1470.39 | 1060.80 |
| Pico RAM reportado (MiB) | 3431.09 | 3113.44 |
| Latencia media (s) | 24.23 | 9.29 |
| Exactitud, cuatro casos del benchmark | 3/4 (75%) | 2/4 (50%) |

Compresión 2.63x, reducción de tamaño 61.97%, reducción de latencia media 61.66%, reducción del pico de memoria 9.26%. La carga del modelo INT4 fue más lenta en esta medición. Pérdida de exactitud de 25 puntos porcentuales en cuatro casos. Son mediciones del equipo de referencia, sin repeticiones estadísticas suficientes; la primera inferencia afecta la media.

El ensayo posterior del selector de acciones (E08) fue distinto del benchmark E07: 1/4 correctas sin supervisión; guardrail de herramientas 4/4 después (E09). Se eligió INT4 por tamaño y latencia observada, no porque conserve íntegra la calidad del FP16.

## Recursos y límites de aceptación

- La operación debe completar el ejercicio de referencia con validación matemática PASS y reporte local, incluso tras desconectar la red.
- Verificar carga, latencia, RAM del proceso y recursos del sistema durante la demostración. Distinguir RAM física de memoria privada/virtual y distinguir carga del modelo del tiempo de tarea.
- No afirmar aceleración GPU/NPU, ni compatibilidad universal, ni atribuir causalidad a las diferencias de latencia online/offline.
- Los resultados académicos se limitan a la familia de sistemas tipo 1 implementada y requieren revisión docente.
