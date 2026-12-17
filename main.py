from src.agent import Agent
from src.guardrails import detect_intent
from src.local_llm import LocalLLM


def main():
    print('GENIAHW-U5-LOCAL | Prototipo académico', flush=True)
    print('Modelo local INT4 | CPU | SDPA', flush=True)
    llm = LocalLLM()
    agent = Agent(llm)
    print('\nSolicitudes de ejemplo:')
    print('  Genera un ejercicio de error estacionario.')
    print('  Calcula el error ante escalon y rampa.')
    print('  Determina si el sistema es estable.')
    print('  Explica que es un sistema tipo 1.')
    print('Escribe salir para terminar. Usa únicamente datos sintéticos.')
    while True:
        try:
            request = input('\nDocente> ').strip()
            if request.lower() == 'salir':
                break
            intent = detect_intent(request)
            params = {}
            if intent in ('analyze_error','analyze_stability'):
                print('Familia admitida: G(s) = K/[s(s+a)(s+b)]')
                params = {key:int(input(f'{key}: ')) for key in ('K','a','b')}
            elif intent == 'generate_exercise':
                value = input('Semilla reproducible [2026]: ').strip()
                params['seed'] = int(value) if value else 2026
            if intent:
                print('Consultando el modelo local...', flush=True)
            outcome = agent.run(request, **params)
            print('Estado:', outcome['status'])
            print('ID:', outcome['run_id'])
            if outcome['status'] != 'COMPLETADA':
                print(outcome['reason'])
                continue
            print('Propuesta LLM:', outcome['proposed'])
            print('Decisión:', outcome['decision'])
            print('Herramienta ejecutada:', outcome['action'])
            print('Latencia LLM (s):', outcome['llm_latency_s'])
            print('Tiempo total de tarea (s):', outcome['elapsed_s'])
            print('Reporte:', outcome['report'])
            print('Auditoría:', agent.audit.path)
            from pathlib import Path
            print('\n' + Path(outcome['report']).read_text(encoding='utf-8'))
        except ValueError:
            print('Entrada inválida. Usa números enteros cuando se soliciten.')
        except (EOFError, KeyboardInterrupt):
            print('\nSesión terminada.')
            break


if __name__ == '__main__':
    main()
