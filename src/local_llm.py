
import os

os.environ["HF_HUB_OFFLINE"] = "1"
os.environ["HF_HUB_DISABLE_TELEMETRY"] = "1"

import time
import psutil
import openvino_genai as ov_genai

from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]

MODEL_PATH = (
    ROOT / "models" / "qwen2-0.5b-int4-own"
)

ACTIONS = {
    "A": "analyze_error",
    "B": "analyze_stability",
    "C": "explain_concept",
    "D": "generate_exercise"
}


class LocalLLM:

    def __init__(self):

        self.process = psutil.Process()

        if not MODEL_PATH.is_dir():

            raise FileNotFoundError(
                f"Modelo no encontrado: {MODEL_PATH}"
            )

        print(
            "Cargando modelo local INT4...",
            flush=True
        )

        inicio = time.perf_counter()

        self.pipe = ov_genai.LLMPipeline(
            str(MODEL_PATH),
            "CPU",
            ATTENTION_BACKEND="SDPA"
        )

        self.tokenizer = self.pipe.get_tokenizer()

        self.load_time = (
            time.perf_counter() - inicio
        )

        print(
            f"Modelo cargado en "
            f"{self.load_time:.2f} s"
        )

    def propose_action(self, solicitud):

        prompt = (
            "Selecciona una herramienta. "
            "A: calcular error estacionario. "
            "B: analizar estabilidad. "
            "C: explicar conceptos. "
            "D: generar ejercicios. "
            f"Solicitud: {solicitud}\n"
            "Responde solamente A, B, C o D."
        )

        mensajes = [
            {
                "role": "user",
                "content": prompt
            }
        ]

        prompt_formateado = (
            self.tokenizer.apply_chat_template(
                mensajes,
                add_generation_prompt=True
            )
        )

        inicio = time.perf_counter()

        result = self.pipe.generate(
            [prompt_formateado],
            max_new_tokens=4,
            do_sample=False,
            apply_chat_template=False
        )

        latencia = time.perf_counter() - inicio

        respuesta = result.texts[0].strip()

        codigo = respuesta.upper()

        accion = ACTIONS.get(codigo)

        tokens = (
            result.perf_metrics
            .get_num_generated_tokens()
        )

        memoria = self.process.memory_info()

        return {
            "respuesta_llm": respuesta,
            "codigo": codigo,
            "accion_propuesta": accion,
            "formato_valido": accion is not None,
            "latencia_s": round(latencia, 2),
            "tokens": tokens,
            "tokens_s": round(
                tokens / latencia, 2
            ),
            "ram_mib": round(
                memoria.rss / 1024**2, 2
            ),
            "ram_peak_mib": round(
                getattr(
                    memoria,
                    "peak_wset",
                    memoria.rss
                ) / 1024**2, 2
            )
        }
