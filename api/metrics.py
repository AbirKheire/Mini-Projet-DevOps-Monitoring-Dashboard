"""Helper for reading current system metrics with psutil."""
import psutil


def get_system_metrics() -> dict:
    """Return a snapshot of CPU, memory and disk usage for the local machine.

    Uses the non-blocking form of cpu_percent (interval=None). It relies on
    an internal psutil counter, so the very first call after import may
    return 0.0 - that's expected and gets accurate on subsequent calls.
    """
    memory = psutil.virtual_memory()
    disk = psutil.disk_usage("/")

    return {
        "cpu_percent": psutil.cpu_percent(interval=None),
        "memory_percent": memory.percent,
        "memory_used_gb": round(memory.used / (1024 ** 3), 2),
        "disk_percent": disk.percent,
    }
