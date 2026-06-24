import socket


def hay_internet(host: str = "1.1.1.1", puerto: int = 80, timeout: int = 3) -> bool:
    try:
        socket.create_connection((host, puerto), timeout=timeout)
        return True
    except OSError:
        return False
