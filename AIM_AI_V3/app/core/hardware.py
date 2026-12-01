"""Best-effort hardware status for the Command Center. Never required to run."""
from __future__ import annotations

import os
import platform
import shutil
import subprocess


def probe() -> dict:
    info = {
        "os": f"{platform.system()} {platform.release()}",
        "python": platform.python_version(),
        "cpu_count": os.cpu_count() or 0,
        "gpu": "Not detected",
        "vram_gb": None,
        "cuda": False,
        "torch": None,
    }
    try:
        import torch  # optional dependency

        info["torch"] = torch.__version__
        if torch.cuda.is_available():
            props = torch.cuda.get_device_properties(0)
            info.update(gpu=props.name, vram_gb=round(props.total_memory / 2**30, 1), cuda=True)
            return info
    except Exception:
        pass
    smi = shutil.which("nvidia-smi")
    if smi:
        try:
            out = subprocess.run(
                [smi, "--query-gpu=name,memory.total", "--format=csv,noheader,nounits"],
                capture_output=True, text=True, timeout=5, check=True,
            ).stdout.strip().splitlines()
            if out:
                name, mem = [p.strip() for p in out[0].split(",")[:2]]
                info.update(gpu=name, vram_gb=round(float(mem) / 1024, 1))
        except (OSError, subprocess.SubprocessError, ValueError):
            pass
    return info


def recommend_num_gpu(vram_gb: float | None) -> str:
    """Plain-language advice for the local model runtime."""
    if not vram_gb:
        return "No GPU found: run the model on CPU (set GPU layers to 0) and use a small 3B-4B model."
    if vram_gb >= 11:
        return "12 GB class GPU: a 7B-8B model at Q4_K_M or Q5_K_M fits fully on the GPU."
    if vram_gb >= 7:
        return "8 GB class GPU: use a 7B-8B model at Q4_K_M."
    return "Small GPU: use a 3B-4B model, or offload part of the layers to CPU."
