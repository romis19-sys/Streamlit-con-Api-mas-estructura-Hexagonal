import socket
from Dominio.puertos import ConectividadPort


class VerificadorConectividad(ConectividadPort):
    def __init__(self, host: str = "1.1.1.1", puerto: int = 80, timeout: int = 3):
        self._host = host
        self._puerto = puerto
        self._timeout = timeout

    def hay_internet(self) -> bool:
        try:
            socket.create_connection((self._host, self._puerto), timeout=self._timeout)
            return True
        except OSError:
            return False


hay_internet = VerificadorConectividad().hay_internet
