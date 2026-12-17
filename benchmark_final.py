
import os

os.environ["HF_HUB_OFFLINE"] = "1"
os.environ["HF_HUB_DISABLE_TELEMETRY"] = "1"

import argparse
import json
import time
import psutil
import openvino_genai as ov_genai

from pathlib import Path

parser = argparse.ArgumentParser()

parser.add_argument(
    "--precision",
    choices=["fp16", "int4"],
    required=True
)

args = parser.parse_args()

modelos = {
    "fp16": "models/qwen2-0.5b-fp16",
    "int4": "models/qwen2-0.5b-int4-own"
}

model_path = Path(modelos[args.precision])

process = psutil.Process()

def ram_mib():
    return process.memory_info().rss / (1024 ** 2)

def ram_peak_mib():
    memoria = process.memory_info()
    pico = getattr(memoria, "peak_wset", memoria.rss)
    return pico / (1024 ** 2)

casos = json.loads(
    Path("docs/evidencias/E03_LLM_CAPABILITIES.json")
    .read_text(encoding="utf-8-sig")
)

print("=" * 60)
print("GENIAHW-U5-LOCAL")
print("BENCHMARK DE MODELOS")
print("=" * 60)

print("Modelo:", model_path)
print("Precision:", args.precision.upper())
print("Dispositivo: CPU")
print("Atencion: SDPA")

ram_inicial = ram_mib()

print(f"RAM inicial: {ram_inicial:.2f} MiB")
print("Cargando modelo...", flush=True)

inicio = time.perf_counter()

pipe = ov_genai.LLMPipeline(
    str(model_path),
    "CPU",
    ATTENTION_BACKEND="SDPA"
)

tiempo_carga = time.perf_counter() - inicio

ram_carga = ram_mib()

print(f"Tiempo de carga: {tiempo_carga:.2f} s")
print(f"RAM despues de carga: {ram_carga:.2f} MiB")

tokenizer = pipe.get_tokenizer()

resultados = []

for caso in casos:

    print("\n" + "-" * 60)
    print(caso["id"], "-", caso["nombre"])

    mensajes = [
        {
            "role": "user",
            "content": caso["prompt"]
        }
    ]

    prompt = tokenizer.apply_chat_template(
        mensajes,
        add_generation_prompt=True
    )

    inicio = time.perf_counter()

    result = pipe.generate(
        [prompt],
        max_new_tokens=8,
        do_sample=False,
        apply_chat_template=False
    )

    latencia = time.perf_counter() - inicio

    respuesta = result.texts[0].strip()

    tokens = result.perf_metrics.get_num_generated_tokens()

    correcto = (
        respuesta.upper() ==
        caso["esperado"].upper()
    )

    registro = {
        "id": caso["id"],
        "respuesta": respuesta,
        "esperado": caso["esperado"],
        "correcto": correcto,
        "latencia_s": round(latencia, 2),
        "tokens": tokens,
        "tokens_s": round(tokens / latencia, 2),
        "ram_mib": round(ram_mib(), 2),
        "ram_peak_mib": round(ram_peak_mib(), 2)
    }

    resultados.append(registro)

    print("Respuesta:", repr(respuesta))
    print("Esperado:", caso["esperado"])
    print("Estado:", "PASS" if correcto else "FAIL")
    print(f"Latencia: {latencia:.2f} s")
    print(f"Tokens: {tokens}")
    print(f"RAM: {ram_mib():.2f} MiB")
    print(f"RAM pico: {ram_peak_mib():.2f} MiB")

# Consolidacion de metricas

total = len(resultados)

aciertos = sum(
    r["correcto"] for r in resultados
)

latencia_total = sum(
    r["latencia_s"] for r in resultados
)

tokens_total = sum(
    r["tokens"] for r in resultados
)

tamano = sum(
    f.stat().st_size
    for f in model_path.rglob("*")
    if f.is_file()
) / (1024 ** 2)

resumen = {
    "precision": args.precision,
    "modelo": str(model_path),
    "dispositivo": "CPU",
    "atencion": "SDPA",
    "tamano_mib": round(tamano, 2),
    "tiempo_carga_s": round(tiempo_carga, 2),
    "ram_inicial_mib": round(ram_inicial, 2),
    "ram_carga_mib": round(ram_carga, 2),
    "ram_peak_mib": round(ram_peak_mib(), 2),
    "latencia_promedio_s": round(
        latencia_total / total, 2
    ),
    "tokens_s": round(
        tokens_total / latencia_total, 2
    ),
    "aciertos": aciertos,
    "total_pruebas": total,
    "exactitud_pct": 100 * aciertos / total,
    "resultados": resultados
}

print("\n" + "=" * 60)
print("RESULTADOS DEL BENCHMARK")
print("=" * 60)

for clave, valor in resumen.items():
    if clave != "resultados":
        print(f"{clave}: {valor}")

archivo = Path(
    f"docs/evidencias/E15_BENCHMARK_"
    f"{args.precision.upper()}.json"
)

archivo.write_text(
    json.dumps(
        resumen,
        indent=4,
        ensure_ascii=False
    ),
    encoding="utf-8"
)

print("\nEvidencia guardada en:", archivo)
print("BENCHMARK FINALIZADO")

