"""Verify actual Python denials without making external connections."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import socket
from src.network_guard import install_network_guard


def main():
    run_id = install_network_guard()
    print('Guardia activo:', run_id)
    cases = [
        ('socket IPv4', lambda: socket.socket(socket.AF_INET, socket.SOCK_STREAM)),
        ('socket IPv6', lambda: socket.socket(socket.AF_INET6, socket.SOCK_STREAM)),
        ('DNS', lambda: socket.getaddrinfo('example.invalid', 443)),
    ]
    failures = 0
    for name, operation in cases:
        try:
            result = operation()
        except PermissionError as exc:
            print(f'{name}: PASS | {exc}')
        except Exception as exc:
            failures += 1
            print(f'{name}: FAIL | {type(exc).__name__}: {exc}')
        else:
            if isinstance(result, socket.socket):
                result.close()
            failures += 1
            print(f'{name}: FAIL | no bloqueado')
    print(f'Pruebas de red: {len(cases)-failures}/{len(cases)}')
    return int(bool(failures))


if __name__ == '__main__':
    sys.exit(main())
