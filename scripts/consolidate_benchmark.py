import json
import statistics as st
from pathlib import Path
from datetime import datetime

base = Path("docs/evidencias")

archivos = [
    base / f"E15_BENCHMARK_INT4_R{i:02d}.json"
    for i in range(1, 4)
]

runs = [
    json.loads(p.read_text(encoding="utf-8-sig"))
    for p in archivos
]

resultados = [
    caso
    for run in runs
    for caso in run["resultados"]
]

latencias = [r["latencia_s"] for r in resultados]
cargas = [r["tiempo_carga_s"] for r in runs]
ram_pico = [r["ram_peak_mib"] for r in runs]

tokens = sum(r["tokens"] for r in resultados)
aciertos = sum(r["correcto"] for r in resultados)

def estadisticas(datos):
    return {
        "media": round(st.mean(datos), 4),
        "mediana": round(st.median(datos), 4),
        "minimo": min(datos),
        "maximo": max(datos),
        "desviacion_muestral": round(st.stdev(datos), 4),
        "p95_interpolado": round(
            st.quantiles(datos, n=100, method="inclusive")[94],
            4
        )
    }

por_caso = {}

for identificador in sorted({r["id"] for r in resultados}):
    casos = [
        r for r in resultados
        if r["id"] == identificador
    ]

    por_caso[identificador] = {
        "pruebas": len(casos),
        "aciertos": sum(r["correcto"] for r in casos),
        "latencia_media_s": round(
            st.mean(r["latencia_s"] for r in casos),
            4
        )
    }

latencias_posteriores = [
    caso["latencia_s"]
    for run in runs
    for caso in run["resultados"][1:]
]

resumen = {
    "proyecto": "GENIAHW-U5-LOCAL",
    "evidencia": "E15",
    "fecha": datetime.now().isoformat(),
    "archivos_fuente": [p.name for p in archivos],
    "modelo": runs[0]["modelo"],
    "precision": runs[0]["precision"],
    "dispositivo": runs[0]["dispositivo"],
    "atencion": runs[0]["atencion"],
    "tamano_mib": runs[0]["tamano_mib"],
    "ejecuciones": len(runs),
    "inferencias": len(resultados),
    "tiempo_carga_s": estadisticas(cargas),
    "latencia_s": estadisticas(latencias),
    "ram_peak_mib": estadisticas(ram_pico),
    "latencia_posterior_primera_s": round(
        st.mean(latencias_posteriores), 4
    ),
    "tokens_totales": tokens,
    "tiempo_inferencia_total_s": round(sum(latencias), 4),
    "tokens_s_global": round(tokens / sum(latencias), 4),
    "aciertos": aciertos,
    "exactitud_pct": round(
        100 * aciertos / len(resultados), 2
    ),
    "resultados_por_caso": por_caso,
    "observaciones": [
        "Tres procesos independientes sin reiniciar Windows.",
        "Estado de cache del sistema no controlado.",
        "RAM post-carga R01 atipica: 12.17 MiB.",
        "Percentil 95 descriptivo con muestra pequena.",
        "Exactitud correspondiente al LLM aislado."
    ]
}

salida = base / "E15_BENCHMARK_SUMMARY.json"

with salida.open("x", encoding="utf-8") as f:
    json.dump(resumen, f, indent=4, ensure_ascii=False)

print(json.dumps(resumen, indent=4, ensure_ascii=False))
print("\nEvidencia guardada:", salida)
