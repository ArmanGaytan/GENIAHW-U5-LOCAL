"""Process-local Python audit hook; not an OS firewall or native-code sandbox."""
import json
import os
import sys
import uuid
from pathlib import Path
from src.audit_logger import AuditLogger

ROOT = Path(__file__).resolve().parents[1]
POLICY_PATH = ROOT / 'config' / 'security_policy.json'
LOCKED = {
    'network': 'deny_python_sockets_and_dns',
    'inference': 'local_only',
    'tools': ['analyze_error', 'analyze_stability', 'explain_concept', 'generate_exercise'],
    'unknown_requests': 'deny',
    'audit': 'required',
    'pilot_data': 'synthetic_only'
}
BLOCKED_EVENTS = frozenset({
    'socket.__new__', 'socket.connect', 'socket.bind', 'socket.sendto',
    'socket.sendmsg', 'socket.getaddrinfo', 'socket.getnameinfo',
    'socket.gethostbyname', 'socket.gethostbyaddr', 'socket.gethostbyname_ex'
})
_installed = False


def load_policy(path=POLICY_PATH):
    policy = json.loads(Path(path).read_text(encoding='utf-8-sig'))
    if policy.get('version') != '1.0' or policy.get('locked') != LOCKED:
        raise ValueError('Politica bloqueada modificada: inicio rechazado.')
    return policy


def install_network_guard(policy_path=POLICY_PATH, audit_path=None):
    global _installed
    if _installed:
        raise RuntimeError('Guardia ya instalado en este proceso.')
    load_policy(policy_path)
    os.environ['HF_HUB_OFFLINE'] = '1'
    os.environ['HF_HUB_DISABLE_TELEMETRY'] = '1'
    os.environ['TRANSFORMERS_OFFLINE'] = '1'
    audit = AuditLogger(audit_path)
    run_id = 'security-' + uuid.uuid4().hex[:16]

    def guard(event, args):
        if event in BLOCKED_EVENTS:
            try:
                audit.log(run_id, 'network_denied', audit_event=event,
                          policy_version='1.0', decision='DENY')
            finally:
                raise PermissionError('Politica local: operacion de red Python denegada.')

    # If the audit hook cannot be installed, startup is rejected.
    # Verify installation by observing a harmless custom audit event.
    probe = 'geniahw.guard.verify.' + uuid.uuid4().hex
    verified = False

    def checked_hook(event, args):
        nonlocal verified
        if event == probe:
            verified = True
        guard(event, args)

    sys.addaudithook(checked_hook)
    sys.audit(probe)
    if not verified:
        raise RuntimeError('No se pudo activar el guardia de red.')
    _installed = True
    audit.log(run_id, 'network_guard_enabled', policy_version='1.0',
              scope='python_socket_audit_events', decision='DENY',
              native_code_isolation=False)
    return run_id
