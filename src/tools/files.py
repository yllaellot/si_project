"""Time real file operations in an isolated process per size."""

import json
import subprocess
import sys
from filecmp import cmp
from pathlib import Path
from statistics import median
from tempfile import TemporaryDirectory
from time import perf_counter_ns

from vault.files import process


def _peak_mib() -> float | None:
    if sys.platform == "linux":
        for line in Path("/proc/self/status").read_text().splitlines():
            if line.startswith("VmHWM:"):
                return int(line.split()[1]) / 1024
    return None


def _trial(size: int, repeats: int) -> list[float | None]:
    with TemporaryDirectory() as directory:
        source = Path(directory) / "plain"
        box = source.with_suffix(".vlt")
        restored = source.with_suffix(".out")
        source.write_bytes(bytes(size))
        times = []
        for _ in range(repeats + 1):
            start = perf_counter_ns()
            process("encrypt", source, box, "test")
            encrypted = perf_counter_ns()
            process("decrypt", box, restored, "test")
            end = perf_counter_ns()
            times.append(((encrypted - start) / 1e6, (end - encrypted) / 1e6))
            if not cmp(source, restored, shallow=False):
                raise ValueError("Данные после расшифрования отличаются")
            box.unlink()
            restored.unlink()
        enc, dec = zip(*times[1:], strict=True)
        return [median(enc), median(dec), _peak_mib()]


def measure_files(size: int, repeats: int = 5) -> list[float | None]:
    if size <= 0 or repeats <= 0:
        raise ValueError("Размер и число повторов должны быть положительными")
    command = [sys.executable, "-m", "tools.files", str(size), str(repeats)]
    return json.loads(subprocess.check_output(command))


if __name__ == "__main__":
    print(json.dumps(_trial(int(sys.argv[1]), int(sys.argv[2]))))
