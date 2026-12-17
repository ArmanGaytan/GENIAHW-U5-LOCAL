"""Official protected entry point for the local agent."""
from src.network_guard import install_network_guard


def run():
    install_network_guard()
    print('Politica 1.0 | Sockets y DNS de Python: DENEGADOS', flush=True)
    # Import the runtime only after enabling the guard.
    from main import main
    main()


if __name__ == '__main__':
    run()
