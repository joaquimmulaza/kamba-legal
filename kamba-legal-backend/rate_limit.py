"""Limite simples de pedidos por IP (janela deslizante, em memória).

Cada instância do Cloud Run tem o seu próprio contador, por isso o limite
real é por instância. Para o custo total também é preciso limitar o número
máximo de instâncias no Cloud Run (ver README).
"""
import time
from collections import deque
from threading import Lock


class RateLimiter:
    def __init__(self, max_requests: int, window_seconds: float, max_keys: int = 10_000):
        if max_requests < 1 or window_seconds <= 0:
            raise ValueError("max_requests tem de ser >= 1 e window_seconds > 0")
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self.max_keys = max_keys
        self._hits: dict[str, deque[float]] = {}
        self._lock = Lock()

    def check(self, key: str, now: float | None = None) -> float:
        """Regista um pedido. Devolve 0 se for permitido, ou os segundos a esperar."""
        now = time.monotonic() if now is None else now
        cutoff = now - self.window_seconds
        with self._lock:
            hits = self._hits.get(key)
            if hits is None:
                if len(self._hits) >= self.max_keys:
                    self._purge(cutoff)
                hits = self._hits[key] = deque()
            while hits and hits[0] <= cutoff:
                hits.popleft()
            if len(hits) >= self.max_requests:
                return max(hits[0] + self.window_seconds - now, 0.001)
            hits.append(now)
            return 0.0

    def _purge(self, cutoff: float) -> None:
        stale = [k for k, h in self._hits.items() if not h or h[-1] <= cutoff]
        for k in stale:
            del self._hits[k]
        # Se ainda estiver cheio, descarta as chaves mais antigas.
        while len(self._hits) >= self.max_keys:
            del self._hits[next(iter(self._hits))]
