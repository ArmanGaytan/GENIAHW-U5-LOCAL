import os
import sys
import csv
import json
import time
import re
import shutil
import statistics as st
import subprocess
import psutil

from pathlib import Path
from datetime import datetime

MIB = 1024 ** 2
base = Path("docs/evidencias/E16_AGENT_RESOURCES")
base.mkdir(parents=True, exist_ok=False)

solicitudes = [
    "Genera un ejercicio de error estacionario.",
    "2026",
    "Calcula el error ante escalon y rampa.",
    "10", "3", "5",
    "Determina si el sistema es estable.",
    "33", "2", "4",
    "Determina si el sistema es estable.",
    "150", "3", "5",
    "Explica que es un sistema tipo 1."
]

entradas = base / "E16_INPUTS.txt"

entradas.write_text(
    "\n".join(solicitudes * 2 + ["salir"]) + "\n",
    encoding="utf-8"
)

def folder_mib(path):
    return round(
        sum(
            f.stat().st_size
            for f in Path(path).rglob("*")
            if f.is_file()
        ) / MIB, 2
    )

modelo_mib = folder_mib(
    "models/qwen2-0.5b-int4-own"
)

entorno_mib = folder_mib(".venv")

disco_inicial = shutil.disk_usage(".").free / MIB

env = os.environ.copy()
env["PYTHONIOENCODING"] = "utf-8"
env["HF_HUB_OFFLINE"] = "1"
env["HF_HUB_DISABLE_TELEMETRY"] = "1"

nucleos = psutil.cpu_count(logical=True)
muestras = []
timeout = False

print("GENIAHW-U5-LOCAL | E16")
print("Evaluacion de recursos del agente integrado")
print("Solicitudes programadas: 10")
print("Procesadores logicos:", nucleos)
print("Modelo (MiB):", modelo_mib)
print("Entorno virtual (MiB):", entorno_mib)
print("Iniciando agente protegido...", flush=True)

salida = base / "E16_AGENT_OUTPUT.txt"

with entradas.open("r", encoding="utf-8") as inp, \
     salida.open("w", encoding="utf-8") as out:

    inicio = time.perf_counter()

    proc = subprocess.Popen(
        [sys.executable, "-u", "run_local.py"],
        stdin=inp,
        stdout=out,
        stderr=subprocess.STDOUT,
        env=env
    )

    p = psutil.Process(proc.pid)

    anterior_t = None
    anterior_cpu = None
    ultimo_aviso = -15

    while proc.poll() is None:

        t = time.perf_counter() - inicio

        if t > 900:
            timeout = True
            proc.kill()
            break

        try:
            mem = p.memory_info()
            cpu = p.cpu_times()
            cpu_total = cpu.user + cpu.system

            porcentaje_cpu = None

            if anterior_t is not None:
                dt = t - anterior_t

                if dt > 0:
                    porcentaje_cpu = (
                        100 * (cpu_total - anterior_cpu)
                        / dt / nucleos
                    )

            muestras.append({
                "tiempo_s": round(t, 3),
                "cpu_pct_normalizado": (
                    round(porcentaje_cpu, 3)
                    if porcentaje_cpu is not None
                    else None
                ),
                "cpu_acumulado_s": round(cpu_total, 3),
                "ram_rss_mib": round(mem.rss / MIB, 3),
                "ram_peak_mib": round(
                    getattr(mem, "peak_wset", mem.rss)
                    / MIB, 3
                ),
                "ram_disponible_sistema_mib": round(
                    psutil.virtual_memory().available
                    / MIB, 3
                ),
                "procesos_hijos": len(
                    p.children(recursive=True)
                )
            })

            anterior_t = t
            anterior_cpu = cpu_total

            if t - ultimo_aviso >= 15:
                print(
                    f"Tiempo: {t:.0f} s | "
                    f"RAM: {mem.rss/MIB:.2f} MiB",
                    flush=True
                )
                ultimo_aviso = t

        except (psutil.NoSuchProcess, psutil.AccessDenied):
            break

        time.sleep(1)

    codigo = proc.wait()
    duracion = time.perf_counter() - inicio

if not muestras:
    raise RuntimeError("No se obtuvieron muestras")

csv_path = base / "E16_RESOURCE_SAMPLES.csv"

with csv_path.open("w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(
        f, fieldnames=list(muestras[0])
    )
    writer.writeheader()
    writer.writerows(muestras)

texto = salida.read_text(
    encoding="utf-8", errors="replace"
)

resultados = re.findall(
    r"(?m)^(?:Docente>[ \t]*)?Estado:[ \t]*([^\n]+)"
    r"\nID:[ \t]*([^\n]+)",
    texto
)

estados = [estado.strip() for estado, _ in resultados]

cpu_valores = [
    m["cpu_pct_normalizado"]
    for m in muestras
    if m["cpu_pct_normalizado"] is not None
]

ram_valores = [m["ram_rss_mib"] for m in muestras]

ventana = (
    muestras[-1]["tiempo_s"]
    - muestras[0]["tiempo_s"]
)

cpu_delta = (
    muestras[-1]["cpu_acumulado_s"]
    - muestras[0]["cpu_acumulado_s"]
)

resumen = {
    "proyecto": "GENIAHW-U5-LOCAL",
    "evidencia": "E16",
    "fecha": datetime.now().isoformat(),
    "entrada_oficial": "run_local.py",
    "solicitudes_programadas": 10,
    "solicitudes_registradas": len(estados),
    "completadas": estados.count("COMPLETADA"),
    "bloqueadas": estados.count("BLOQUEADA"),
    "estados": estados,
    "ids": [identificador for _, identificador in resultados],
    "codigo_salida": codigo,
    "timeout": timeout,
    "duracion_s": round(duracion, 3),
    "muestras": len(muestras),
    "procesadores_logicos": nucleos,
    "cpu_promedio_pct_normalizado": (
        round(100 * cpu_delta / ventana / nucleos, 3)
        if ventana > 0 else None
    ),
    "cpu_maximo_pct_muestreado": (
        max(cpu_valores) if cpu_valores else None
    ),
    "ram_media_mib": round(st.mean(ram_valores), 3),
    "ram_peak_mib": max(
        m["ram_peak_mib"] for m in muestras
    ),
    "ram_disponible_minima_mib": min(
        m["ram_disponible_sistema_mib"]
        for m in muestras
    ),
    "procesos_hijos_maximo": max(
        m["procesos_hijos"] for m in muestras
    ),
    "almacenamiento": {
        "modelo_mib": modelo_mib,
        "entorno_virtual_mib": entorno_mib,
        "disco_libre_inicial_mib": round(disco_inicial, 2),
        "disco_libre_final_mib": round(
            shutil.disk_usage(".").free / MIB, 2
        )
    },
    "observaciones": [
        "Muestreo aproximado de un segundo.",
        "CPU normalizada respecto a todos los nucleos logicos.",
        "CPU y RAM corresponden al proceso principal.",
        "El pico de CPU es un maximo muestreado.",
        "No se mide potencia ni energia electrica.",
        "La correccion matematica requiere revisar las salidas."
    ]
}

archivo = base / "E16_RESOURCE_SUMMARY.json"

archivo.write_text(
    json.dumps(resumen, indent=4, ensure_ascii=False),
    encoding="utf-8"
)

print("\nRESULTADOS CONSOLIDADOS")
print(json.dumps(resumen, indent=4, ensure_ascii=False))
print("\nEvidencia guardada:", archivo)
