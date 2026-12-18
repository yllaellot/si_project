"""Compare in-memory encryption without password derivation or file I/O."""

from os import urandom
from statistics import median
from time import perf_counter_ns

from cryptography.hazmat.primitives.ciphers.aead import AESGCM, ChaCha20Poly1305


def measure(size: int, repeats: int = 11) -> dict[str, float]:
    """Return median throughput in MiB/s for a message of size bytes."""
    if size <= 0 or repeats <= 0:
        raise ValueError("Размер и число повторов должны быть положительными")
    data = urandom(size)
    speeds = {}
    for algorithm in (AESGCM, ChaCha20Poly1305):
        cipher = algorithm(urandom(32))
        cipher.encrypt(urandom(12), data, None)
        times = []
        for _ in range(repeats):
            nonce = urandom(12)
            start = perf_counter_ns()
            cipher.encrypt(nonce, data, None)
            times.append(perf_counter_ns() - start)
        speeds[algorithm.__name__] = size * 1e9 / median(times) / 2**20
    return speeds
