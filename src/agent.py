from fractions import Fraction
from uuid import uuid4
from time import perf_counter

from src.audit_logger import AuditLogger
from src.control_tools import analyze_type1, generate_type1_exercise
from src.guardrails import detect_intent, authorize_action, normalize_text
from src.retriever import retrieve_knowledge
from src.report_generator import write_report

CONCEPT_IDS = {
    'explica que es un sistema tipo 1': 'KB07',
    'explica que es un sistema realimentado': 'KB01',
    'explica el teorema del valor final': 'KB05',
    'define el error estacionario': 'KB04',
    'define el error en estado estacionario': 'KB04',
}


def validate_parameters(K, a, b):
    for name, value in {'K': K, 'a': a, 'b': b}.items():
        if type(value) is not int or not 1 <= value <= 10000:
            raise ValueError(f'{name} debe ser entero entre 1 y 10000')


def validate_math(r):
    """Comprobación independiente por fórmulas exactas para la familia admitida."""
    K, a, b = (r[k] for k in ('K', 'a', 'b'))
    validate_parameters(K, a, b)
    critical = a*b*(a+b)
    stable = K < critical
    status = 'ESTABLE' if stable else 'MARGINAL' if K == critical else 'INESTABLE'
    if (r['tipo'] != 1 or r['ganancia_critica'] != critical or
        r['estabilidad'] != status or r['error_autorizado'] is not stable):
        raise ValueError('Validación de estabilidad no superada')
    if stable:
        expected_c = {'Kp': 'oo', 'Kv': str(Fraction(K,a*b)), 'Ka': '0'}
        expected_e = {'escalon': '0', 'rampa': str(Fraction(a*b,K)), 'parabolico': 'oo'}
        if r.get('coeficientes') != expected_c or r.get('errores') != expected_e:
            raise ValueError('Validación de error no superada')
    elif 'errores' in r or 'coeficientes' in r:
        raise ValueError('Resultados no autorizados')


class Agent:
    def __init__(self, llm, audit=None, output_dir=None):
        self.llm = llm
        self.audit = audit if audit is not None else AuditLogger()
        self.output_dir = output_dir

    def run(self, solicitud, *, K=None, a=None, b=None, seed=2026):
        run_id = uuid4().hex[:16]
        start = perf_counter()
        intent = detect_intent(solicitud)
        self.audit.log(run_id, 'request_received', intent=intent,
                       length=len(solicitud) if isinstance(solicitud,str) else None)
        if intent is None:
            self.audit.log(run_id, 'blocked', reason='Solicitud no reconocida')
            return {'status':'BLOQUEADA', 'run_id':run_id, 'reason':'Solicitud fuera del alcance.'}
        try:
            if intent in ('analyze_error','analyze_stability'):
                validate_parameters(K,a,b)
            if intent == 'generate_exercise' and (type(seed) is not int or not 0 <= seed <= 2**32-1):
                raise ValueError('Semilla fuera del rango permitido')
            proposal = self.llm.propose_action(solicitud)
            self.audit.log(run_id, 'llm_proposal',
                           action=proposal.get('accion_propuesta'),
                           format_valid=proposal.get('formato_valido'),
                           metrics={k:proposal.get(k) for k in ('latencia_s','tokens','tokens_s','ram_mib','ram_peak_mib')})
            decision = authorize_action(solicitud, proposal.get('accion_propuesta'))
            action = decision['accion_autorizada']
            self.audit.log(run_id, 'authorization', action=action,
                           decision=decision['decision'], reason=decision['motivo'],
                           guardrail_version=decision['guardrail_version'])
            if action != intent:
                self.audit.log(run_id, 'blocked', reason='Acción no autorizada')
                return {'status':'BLOQUEADA','run_id':run_id,'reason':'Acción no autorizada.'}
            # Despacho explícito; no se ejecutan nombres o código arbitrario del modelo.
            if action == 'generate_exercise':
                result = generate_type1_exercise(seed=seed)
                fichas = retrieve_knowledge('ejercicio')
                validate_math(result)
            elif action in ('analyze_error','analyze_stability'):
                result = analyze_type1(K,a,b)
                fichas = retrieve_knowledge('error' if action == 'analyze_error' else 'estabilidad')
                validate_math(result)
            elif action == 'explain_concept':
                target = CONCEPT_IDS[normalize_text(solicitud)]
                fichas = [f for f in retrieve_knowledge('conceptos' if target in ('KB01','KB07') else 'error') if f['id']==target]
                if len(fichas) != 1:
                    raise ValueError('Ficha local no encontrada')
                result = {'ficha': fichas[0]['id']}
            else:
                raise ValueError('Acción fuera del despacho permitido')
            if not fichas:
                raise ValueError('No se encontraron fuentes locales')
            self.audit.log(run_id, 'tool_completed', action=action, sources=[f['id'] for f in fichas],
                           math_validation='PASS' if action != 'explain_concept' else 'NOT_APPLICABLE',
                           result=result)
            report = write_report(run_id, action, result, fichas, self.output_dir)
            elapsed = round(perf_counter()-start,2)
            self.audit.log(run_id, 'report_created', file=report.name, elapsed_s=elapsed)
            return {'status':'COMPLETADA', 'run_id':run_id, 'action':action,
                    'decision':decision['decision'], 'proposed':proposal.get('accion_propuesta'),
                    'result':result, 'report':str(report), 'elapsed_s':elapsed,
                    'llm_latency_s':proposal.get('latencia_s')}
        except Exception as exc:
            self.audit.log(run_id, 'failed', error_type=type(exc).__name__)
            return {'status':'ERROR','run_id':run_id,'reason':f'Proceso detenido: {type(exc).__name__}. No se autoriza el resultado.'}
