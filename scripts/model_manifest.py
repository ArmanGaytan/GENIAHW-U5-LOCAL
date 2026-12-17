"""Inventario e integridad de la exportación local, sin dependencias de red."""
import argparse
import hashlib
import json
import re
from pathlib import Path
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parents[1]
MODEL = ROOT / 'models' / 'qwen2-0.5b-int4-own'
OUT = ROOT / 'MODEL_MANIFEST.json'


def inventory():
    if not MODEL.is_dir():
        raise ValueError('No existe models/qwen2-0.5b-int4-own')
    files = []
    for path in sorted(MODEL.rglob('*')):
        if path.is_symlink():
            raise ValueError(f'Enlace simbolico no permitido: {path.name}')
        if not path.is_file():
            continue
        if not path.resolve().is_relative_to(MODEL.resolve()):
            raise ValueError('Archivo fuera del directorio del modelo')
        digest = hashlib.sha256()
        size = 0
        with path.open('rb') as handle:
            for chunk in iter(lambda: handle.read(1024 * 1024), b''):
                digest.update(chunk)
                size += len(chunk)
        files.append({'path': path.relative_to(ROOT).as_posix(), 'bytes': size, 'sha256': digest.hexdigest()})
    names = {Path(f['path']).name for f in files}
    required = {'openvino_model.xml', 'openvino_model.bin', 'openvino_tokenizer.xml', 'openvino_tokenizer.bin', 'openvino_detokenizer.xml', 'openvino_detokenizer.bin'}
    if missing := required - names:
        raise ValueError('Faltan archivos de exportacion: ' + ', '.join(sorted(missing)))
    return files


def source_revision():
    source = ROOT / 'docs' / 'evidencias' / 'E06_MODEL_SOURCE.txt'
    if source.exists():
        matches = set(re.findall(r'snapshots[/\\]([0-9a-fA-F]{40})(?![0-9a-fA-F])', source.read_text(encoding='utf-8-sig', errors='replace')))
        if len(matches) == 1:
            return matches.pop().lower()
    return None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--verify', action='store_true', help='Comparar con el manifiesto existente, sin modificarlo')
    args = parser.parse_args()
    files = inventory()
    total = sum(f['bytes'] for f in files)
    if args.verify:
        data = json.loads(OUT.read_text(encoding='utf-8-sig'))
        if data['files'] != files or data['total_bytes'] != total or data['file_count'] != len(files):
            raise ValueError('Integridad FAIL: hay archivos nuevos, ausentes o modificados')
        print('Integridad SHA-256: PASS (coincidencia con el manifiesto local)')
    else:
        if OUT.exists():
            raise ValueError('El manifiesto ya existe. Use --verify; no se reemplaza la referencia de integridad.')
        data = {
            'schema_version': 1, 'project': 'GENIAHW-U5-LOCAL',
            'generated_utc': datetime.now(timezone.utc).isoformat(),
            'source_model': 'Qwen/Qwen2-0.5B-Instruct',
            'source_url': 'https://huggingface.co/Qwen/Qwen2-0.5B-Instruct',
            'source_license': 'Apache-2.0',
            'source_revision': source_revision(),
            'conversion': {'tool': 'optimum-cli export openvino', 'task': 'text-generation-with-past', 'framework': 'pt', 'weight_format': 'int4', 'ratio': 0.8, 'group_size': 128, 'backup_precision': 'int8_asym', 'note': 'Compresion mixta de pesos, no precision INT4 uniforme.'},
            'runtime': {'openvino': '2025.4.0', 'openvino_genai': '2025.4.0.0', 'device': 'CPU', 'attention_backend': 'SDPA'},
            'model_directory': MODEL.relative_to(ROOT).as_posix(),
            'hash_algorithm': 'SHA-256', 'file_count': len(files), 'total_bytes': total,
            'files': files,
            'scope': 'Hashes de la exportacion local observada; no certifican autenticidad de origen. El manifiesto no esta firmado.'
        }
        OUT.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
        print('Manifiesto generado: MODEL_MANIFEST.json')
        print('Revision del modelo fuente:', data['source_revision'] or 'NO RECUPERADA')
    print('Archivos:', len(files))
    print(f'Tamano total: {total / 1024**2:.2f} MiB ({total} bytes)')


if __name__ == '__main__':
    try:
        main()
    except (OSError, ValueError, KeyError, TypeError) as exc:
        raise SystemExit(f'ERROR: {exc}')
