from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def pretty(value):
    return 'infinito' if value == 'oo' else str(value)


def write_report(run_id, action, result, fichas, output_dir=None):
    directory = Path(output_dir) if output_dir is not None else ROOT / 'outputs'
    directory.mkdir(parents=True, exist_ok=True)
    lines = ['# GENIAHW-U5-LOCAL', '', f'**ID:** {run_id}',
             f'**Herramienta:** `{action}`', '',
             'Material sintético para revisión docente.', '']
    if action == 'explain_concept':
        lines += ['## Concepto recuperado', '']
        for f in fichas:
            lines += [f"**[{f['id']}] {f['tema']}**", '', f['contenido'], '']
    else:
        K, a, b = (result[key] for key in ('K', 'a', 'b'))
        G = f'G(s) = {K}/[s(s+{a})(s+{b})]'
        if action == 'generate_exercise':
            lines += ['## Enunciado', '', 'Considere un sistema con realimentación negativa unitaria:', '',
                      f'`{G}`', '', 'Determine el tipo de sistema, la estabilidad mediante Routh-Hurwitz, '
                      'los coeficientes estáticos y los errores ante escalón, rampa y parábola unitarios.', '',
                      f"Semilla reproducible: {result['seed']}", '', '## Solución', '']
        else:
            lines += ['## Análisis del sistema', '', f'`{G}`', '']
        lines += [f"- Tipo: {result['tipo']}",
                  f"- Polinomio característico: `{result['polinomio_caracteristico']}`",
                  f"- Ganancia crítica: {result['ganancia_critica']}",
                  f"- Estabilidad: **{result['estabilidad']}**", '']
        if result['estabilidad'] == 'MARGINAL':
            lines += ['La fila s^1 es nula; se requiere el polinomio auxiliar. '
                      'El límite de estabilidad es K = ab(a+b).', '']
        else:
            lines += ['Primera columna de Routh: ' + ', '.join(result['primera_columna_routh']), '']
        if action != 'analyze_stability':
            if result['error_autorizado']:
                lines += ['### Coeficientes estáticos', '', '| Coeficiente | Valor |', '|---|---|']
                lines += [f'| {k} | {pretty(v)} |' for k, v in result['coeficientes'].items()]
                lines += ['', '### Error en estado estacionario', '', '| Entrada unitaria | Error |', '|---|---|']
                lines += [f'| {k} | {pretty(v)} |' for k, v in result['errores'].items()]
                lines += ['']
            else:
                lines += ['**Errores no autorizados:** no procede aplicar las fórmulas de error estacionario '
                          'para este sistema marginal o inestable.', '']
    lines += ['## Referencias locales', '']
    lines += [f"- [{f['id']}] {f['tema']} — {f['fuente']}" for f in fichas]
    lines += ['', 'No sustituye la revisión del docente.', '']
    path = directory / f'{run_id}.md'
    with path.open('x', encoding='utf-8') as f:
        f.write('\n'.join(lines))
    return path
