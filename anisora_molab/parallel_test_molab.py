#!/usr/bin/env python3
"""Test render song song 2 cảnh AniSora trên cùng 1 GPU molab.

Ý tưởng của Steven: VRAM 96GB còn thừa, chạy 2 instance ComfyUI song song
(cổng 8188 + 8189, dùng chung thư mục models) thì 2 clip 5 giây có xong
trong thời gian của 1 clip không? GPU compute vẫn phải chia nhau nên
kết quả thật phải đo: script này khởi động instance 2, warm-up nạp model,
rồi render song song seed 401 (cổng 8188) + seed 402 (cổng 8189) ở
preset turbo20 (640x368, 4 bước, đơn lẻ đo thật 20 giây) và in tổng
thời gian tường (wall time) của cả hai.
"""

from __future__ import annotations

import subprocess
import sys
import time
import urllib.request
from pathlib import Path

ROOT = Path("anisora_workspace").resolve()
ROOT2 = Path("anisora_workspace2").resolve()
COMFY = ROOT / "ComfyUI"
VENV_PYTHON = ROOT / ".venv" / "bin" / "python"
PROMPT = (
    "Wide horizontal 2.5D anime landscape, three-quarter view. A tiny distant "
    "female swordswoman in a flowing white hanfu with pale blue gradient skirt "
    "and dark teal sash walks along a snowy mountain path from far away toward "
    "the camera while performing an elegant sword dance, her slender jian sword "
    "sweeping in graceful arcs, wide sleeves, skirt and long black hair flowing "
    "with each step. She gradually grows larger in the frame as she approaches, "
    "starting very small in the vast snowy valley and ending at medium distance, "
    "still full body. Layered parallax depth: blurred snow branches in the near "
    "foreground, pine forests and misty blue mountains behind, falling snow, "
    "soft morning light, clean 2D anime cel shading, smooth continuous walking "
    "motion toward the viewer."
)


def log(message: str) -> None:
    print(f"[{time.strftime('%H:%M:%S')}] {message}", flush=True)


def server_ready(port: int) -> bool:
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/system_stats", timeout=3) as r:
            return r.status == 200
    except Exception:
        return False


def start_second_instance() -> None:
    if server_ready(8189):
        log("Instance 2 đã chạy ở cổng 8189.")
        return
    for name in ("output", "temp", "input", "user"):
        (ROOT2 / name).mkdir(parents=True, exist_ok=True)
    log_file = open(ROOT2 / "comfyui2.log", "ab")
    proc = subprocess.Popen(
        [str(VENV_PYTHON), "main.py", "--listen", "127.0.0.1", "--port", "8189",
         "--use-sage-attention",
         "--output-directory", str(ROOT2 / "output"),
         "--temp-directory", str(ROOT2 / "temp"),
         "--input-directory", str(ROOT2 / "input"),
         "--user-directory", str(ROOT2 / "user")],
        cwd=COMFY, stdout=log_file, stderr=subprocess.STDOUT,
        start_new_session=True,
    )
    (ROOT2 / "comfyui.pid").write_text(str(proc.pid), encoding="utf-8")
    log(f"Đã khởi động instance 2 (PID {proc.pid}), chờ sẵn sàng ...")
    for _ in range(120):
        if server_ready(8189):
            log("Instance 2 sẵn sàng tại http://127.0.0.1:8189")
            return
        if proc.poll() is not None:
            raise SystemExit(f"Instance 2 chết sớm, xem log {ROOT2 / 'comfyui2.log'}")
        time.sleep(1)
    raise SystemExit("Instance 2 không sẵn sàng sau 120 giây.")


def generate_cmd(port: int, seed: int, preset: str) -> list[str]:
    return [sys.executable, "setup_anisora_molab.py", "--generate",
            "--image", "hanfu_far_34_16x9.png", "--preset", preset,
            "--port", str(port), "--seeds", str(seed), "--prompt", PROMPT]


def main() -> int:
    if not server_ready(8188):
        raise SystemExit("Instance 1 (cổng 8188) chưa chạy.")
    start_second_instance()

    log("Warm-up instance 2 (nạp model, seed 400 turbo10, không tính giờ) ...")
    warm = subprocess.run(generate_cmd(8189, 400, "turbo10"), text=True)
    if warm.returncode != 0:
        raise SystemExit("Warm-up instance 2 thất bại.")

    log("BẮT ĐẦU SONG SONG: seed 401 cổng 8188 + seed 402 cổng 8189, turbo20 ...")
    started = time.time()
    procs = [
        subprocess.Popen(generate_cmd(8188, 401, "turbo20"), text=True),
        subprocess.Popen(generate_cmd(8189, 402, "turbo20"), text=True),
    ]
    codes = [p.wait() for p in procs]
    elapsed = time.time() - started
    log(f"KẾT QUẢ SONG SONG: 2 clip 5 giây xong trong {elapsed:.0f} giây "
        f"(returncode={codes}). Đơn lẻ turbo20 là 20 giây/clip, "
        f"tuần tự 2 clip là ~40 giây.")
    return 0 if all(c == 0 for c in codes) else 1


if __name__ == "__main__":
    raise SystemExit(main())
