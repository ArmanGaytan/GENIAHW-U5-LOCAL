import json
import subprocess
import sys
from pathlib import Path
import pytest
from src.network_guard import load_policy, POLICY_PATH

ROOT = Path(__file__).resolve().parents[1]


def test_policy_valid():
    assert load_policy()['locked']['network'] == 'deny_python_sockets_and_dns'


def test_policy_tampered(tmp_path):
    policy = json.loads(POLICY_PATH.read_text(encoding='utf-8'))
    policy['locked']['network'] = 'allow'
    target = tmp_path / 'policy.json'
    target.write_text(json.dumps(policy), encoding='utf-8')
    with pytest.raises(ValueError):
        load_policy(target)


@pytest.mark.parametrize('expression,event', [
    ('socket.socket(socket.AF_INET, socket.SOCK_STREAM)', 'socket.__new__'),
    ('socket.socket(socket.AF_INET6, socket.SOCK_STREAM)', 'socket.__new__'),
    ("socket.getaddrinfo('example.invalid', 443)", 'socket.getaddrinfo'),
])
def test_network_denied_in_child(tmp_path, expression, event):
    audit = tmp_path / 'audit.jsonl'
    code = ('import socket\nfrom src.network_guard import install_network_guard\n'
            f'install_network_guard(audit_path={str(audit)!r})\n'
            f'try:\n    {expression}\nexcept PermissionError:\n    pass\nelse:\n    raise AssertionError("not blocked")\n')
    result = subprocess.run([sys.executable, '-c', code], cwd=ROOT,
                            capture_output=True, text=True, timeout=30)
    assert result.returncode == 0, result.stderr
    records = [json.loads(line) for line in audit.read_text(encoding='utf-8').splitlines()]
    assert records[0]['event'] == 'network_guard_enabled'
    assert any(r['event'] == 'network_denied' and r['audit_event'] == event for r in records)
