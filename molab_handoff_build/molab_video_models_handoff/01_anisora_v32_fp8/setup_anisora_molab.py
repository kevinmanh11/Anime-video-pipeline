#!/usr/bin/env python3
"""
Cài ComfyUI + tải AniSora V3.2 FP8 (Kijai) cho molab (Marimo), và render
image-to-video qua API ComfyUI ngay trong notebook — không cần mở giao diện.

Model tải về (4 file, ~37,0 GB, đều công khai, KHÔNG cần token/license):
- diffusion_models/  AniSora V3.2 HIGH + LOW FP8 scaled (Kijai), 15,0 + 15,0 GB
- text_encoders/     umt5_xxl_fp8_e4m3fn_scaled.safetensors, ~6,74 GB
- vae/               wan_2.1_vae.safetensors (VAE cho Wan2.2 14B), ~0,25 GB
KHÔNG tải weights chính thức V3.2 trên Hugging Face (thư mục 126 GB).

Mặc định render: dọc 720x1280, 81 frame @16fps (~5 giây), 8 bước
(3 bước high-noise + 5 bước low-noise), CFG 1, shift 5, sampler uni_pc.
Prompt tự được nối đuôi "aesthetic score / motion score / no text"
theo format AniSora nếu bạn chưa viết.

Chạy trong molab bằng cell marimo (marimo không có lệnh "!"):
    import subprocess as _subprocess, sys as _sys
    _subprocess.run([_sys.executable, "setup_anisora_molab.py", "--start"], check=True)

Rồi render (ảnh đầu vào upload lên molab qua sidebar trước):
    import subprocess as _subprocess, sys as _sys
    _subprocess.run([_sys.executable, "setup_anisora_molab.py", "--generate",
                     "--image", "hanfu_first_frame.png",
                     "--seeds", "101,102,103"], check=True)

Chạy thử không tải gì:  python setup_anisora_molab.py --dry-run
Chỉ kiểm tra máy:       python setup_anisora_molab.py --check-only
Xem graph API sẽ gửi:   python setup_anisora_molab.py --print-graph
"""

from __future__ import annotations

import argparse
import json
import mimetypes
import os
import shutil
import subprocess
import sys
import time
import urllib.parse
import urllib.request
import uuid
import zipfile
from pathlib import Path

COMFY_REPO = "https://github.com/Comfy-Org/ComfyUI.git"

# (repo HF, đường dẫn trong repo, đích dưới ComfyUI/models/, dung lượng GB xấp xỉ)
MODEL_FILES = [
    ("Kijai/WanVideo_comfy_fp8_scaled",
     "I2V/AniSora/Wan2_2-I2V_AniSoraV3_2_HIGH_14B_fp8_e4m3fn_scaled_KJ.safetensors",
     "diffusion_models/Wan2_2-I2V_AniSoraV3_2_HIGH_14B_fp8_e4m3fn_scaled_KJ.safetensors",
     15.00),
    ("Kijai/WanVideo_comfy_fp8_scaled",
     "I2V/AniSora/Wan2_2-I2V_AniSoraV3_2_LOW_14B_fp8_e4m3fn_scaled_KJ.safetensors",
     "diffusion_models/Wan2_2-I2V_AniSoraV3_2_LOW_14B_fp8_e4m3fn_scaled_KJ.safetensors",
     15.00),
    ("Comfy-Org/Wan_2.1_ComfyUI_repackaged",
     "split_files/text_encoders/umt5_xxl_fp8_e4m3fn_scaled.safetensors",
     "text_encoders/umt5_xxl_fp8_e4m3fn_scaled.safetensors",
     6.74),
    ("Comfy-Org/Wan_2.2_ComfyUI_Repackaged",
     "split_files/vae/wan_2.1_vae.safetensors",
     "vae/wan_2.1_vae.safetensors",
     0.25),
]
TOTAL_MODEL_GB = sum(size for *_, size in MODEL_FILES)  # ~37,0 GB

HIGH_FILE = Path(MODEL_FILES[0][2]).name
LOW_FILE = Path(MODEL_FILES[1][2]).name
ENCODER_FILE = Path(MODEL_FILES[2][2]).name
VAE_FILE = Path(MODEL_FILES[3][2]).name

DEFAULT_PROMPT = (
    "A beautiful anime swordswoman with long black hair in a flowing white hanfu "
    "with pale blue gradient hems and a golden floral sash stands in gentle falling "
    "snow, then performs one elegant, powerful sword swing: she steps forward with "
    "weight and inertia, her wide sleeves and skirt billowing, the blade tracing a "
    "clean arc with a faint trail of light, snowflakes scattering from the slash. "
    "Clean cel shading, crisp line art, consistent character design and outfit, "
    "full body in frame, smooth dynamic anime motion, fixed camera."
)
# CFG = 1 nên negative prompt gần như không có tác dụng; vẫn điền chuẩn Wan.
DEFAULT_NEGATIVE = (
    "photorealistic, 3d render, blurry, deformed hands, extra limbs, "
    "changing outfit, changing face, text, watermark, subtitles"
)

# Preset tốc độ/chất lượng. Baseline đo thật trên molab: final = 180 giây/clip.
# preview/turbo là ước tính, cần đo lại trên molab (kèm --sage sẽ nhanh hơn nữa).
PRESETS = {
    "final":   {"width": 720, "height": 1280, "steps": 8, "high_steps": 3, "upscale": False},
    "preview": {"width": 480, "height": 832,  "steps": 6, "high_steps": 2, "upscale": True},
    "turbo":   {"width": 480, "height": 832,  "steps": 4, "high_steps": 2, "upscale": True},
    # Đo thật 2026-12-19: ngang 640x368/4 bước + sage = 20 giây/clip, chất lượng tốt.
    # Dọc thì dùng --width 368 --height 640. KHÔNG giảm xuống 3 bước: cảnh vỡ,
    # tối bùn và lòi watermark bilibili (seed 304).
    "turbo20": {"width": 640, "height": 368,  "steps": 4, "high_steps": 2, "upscale": True},
    # Đo thật 2026-12-19: ngang 512x288/4 bước + sage = 10 giây/clip (576x320
    # vẫn 20 giây, có ngưỡng overhead). Chất lượng preview còn dùng được.
    "turbo10": {"width": 512, "height": 288,  "steps": 4, "high_steps": 2, "upscale": True},
    # Đo thật 2026-12-19: ngang 960x544/4 bước + sage = 40 giây/clip 5 giây,
    # chất lượng gần bản final 1280x720/8 bước (151 giây). Clip 10 giây một
    # lần (--length 161) ở preset này = 100 giây.
    "balanced40": {"width": 960, "height": 544, "steps": 4, "high_steps": 2, "upscale": True},
}


def log(msg: str) -> None:
    print(f"[{time.strftime('%H:%M:%S')}] {msg}", flush=True)


def run(cmd: list[str], *, cwd: Path | None = None, env: dict | None = None,
        check: bool = True) -> subprocess.CompletedProcess:
    log("$ " + " ".join(cmd))
    return subprocess.run(cmd, cwd=cwd, env=env, check=check, text=True)


def gpu_info() -> dict | None:
    """Trả về dict(name, vram_gb, driver) hoặc None nếu không có nvidia-smi/GPU."""
    exe = shutil.which("nvidia-smi")
    if not exe:
        return None
    try:
        out = subprocess.run(
            [exe, "--query-gpu=name,memory.total,driver_version",
             "--format=csv,noheader,nounits"],
            capture_output=True, text=True, timeout=30, check=True,
        ).stdout.strip().splitlines()
    except Exception as exc:  # noqa: BLE001
        log(f"CẢNH BÁO: nvidia-smi lỗi: {exc}")
        return None
    if not out:
        return None
    name, mem_mib, driver = [p.strip() for p in out[0].split(",")]
    return {"name": name, "vram_gb": float(mem_mib) / 1024, "driver": driver}


def pick_versions(driver: str | None, comfy_ref: str | None,
                  cuda: str | None) -> tuple[str, str]:
    """Chọn cặp (ComfyUI ref, PyTorch CUDA) hợp với driver."""
    major = 0
    if driver:
        try:
            major = int(driver.split(".")[0])
        except ValueError:
            major = 0
    if comfy_ref and cuda:
        return comfy_ref, cuda
    if major >= 580:
        return comfy_ref or "v0.49.0", cuda or "cu130"
    if major >= 570:
        return comfy_ref or "v0.35.0", cuda or "cu128"
    return comfy_ref or "v0.49.0", cuda or "cu130"


def existing_model_bytes(models_dir: Path) -> int:
    total = 0
    for _, _, rel, _ in MODEL_FILES:
        p = models_dir / rel
        if p.is_file():
            total += p.stat().st_size
    return total


def preflight(root: Path, args: argparse.Namespace) -> dict:
    info: dict = {}
    py = sys.version_info
    log(f"Python {py.major}.{py.minor}.{py.micro} | thư mục cài: {root}")
    if not (3, 12) <= (py.major, py.minor) <= (3, 14):
        log("CẢNH BÁO: ComfyUI khuyến nghị Python 3.12-3.14.")

    gpu = gpu_info()
    info["gpu"] = gpu
    if gpu:
        log(f"GPU: {gpu['name']} | VRAM {gpu['vram_gb']:.0f} GB | driver {gpu['driver']}")
        if gpu["vram_gb"] < 24:
            log("CẢNH BÁO: VRAM dưới 24GB, AniSora FP8 720x1280 sẽ phải offload nhiều.")
    elif not args.skip_gpu_check:
        raise SystemExit(
            "Không thấy GPU NVIDIA. Trên molab: bấm nút specs ở header notebook "
            "để attach RTX PRO 6000 Blackwell trước, rồi chạy lại. "
            "(Muốn tải model trước không cần GPU: thêm --skip-gpu-check)"
        )
    else:
        log("Bỏ qua kiểm tra GPU (--skip-gpu-check).")

    root.mkdir(parents=True, exist_ok=True)
    free_gb = shutil.disk_usage(root).free / 1e9
    if free_gb > 100_000:  # overlay fs của molab báo số phi lý, không tin được
        log(f"Lưu ý: hệ thống báo đĩa trống {free_gb:,.0f} GB (không đáng tin), "
            "bỏ qua kiểm tra đĩa.")
        free_gb = float("inf")
    have_gb = existing_model_bytes(root / "ComfyUI" / "models") / 1e9
    need_gb = max(0.0, TOTAL_MODEL_GB - have_gb) + 15.0  # model còn thiếu + torch/ComfyUI/cache
    info["free_gb"] = None if free_gb == float("inf") else round(free_gb, 1)
    info["need_gb"] = round(need_gb, 1)
    log(f"Đĩa trống: {'không đo được' if free_gb == float('inf') else f'{free_gb:.1f} GB'} "
        f"| ước tính cần thêm: ~{need_gb:.1f} GB "
        f"(model {TOTAL_MODEL_GB:.1f} GB, đã có {have_gb:.1f} GB)")
    if free_gb < need_gb and not args.ignore_disk:
        raise SystemExit(
            f"Đĩa trống không đủ ({free_gb:.1f} GB < ~{need_gb:.1f} GB). "
            "Dừng trước khi tải dở. Nếu chắc chắn đủ, thêm --ignore-disk."
        )
    return info


def ensure_venv(root: Path) -> Path:
    venv_python = root / ".venv" / "bin" / "python"
    if not venv_python.exists():
        log("Tạo virtualenv .venv ...")
        run([sys.executable, "-m", "venv", str(root / ".venv")])
    run([str(venv_python), "-m", "pip", "install", "--upgrade", "pip", "--quiet"])
    run([str(venv_python), "-m", "pip", "install", "--quiet", "huggingface_hub>=0.34"])
    return venv_python


def verify_hf_files(venv_python: Path) -> None:
    """Kiểm tra đúng 4 file tồn tại trên HF (kèm dung lượng thật) TRƯỚC khi tải nặng.

    Repo đều công khai nên không cần token; nếu có HF_TOKEN trong môi trường
    thì dùng để đỡ bị giới hạn tốc độ, script không in token ra log.
    """
    entries = [(repo, path) for repo, path, _, _ in MODEL_FILES]
    code = (
        "import os, sys\n"
        "from huggingface_hub import HfApi\n"
        "api = HfApi(token=os.environ.get('HF_TOKEN'))\n"
        f"entries = {entries!r}\n"
        "missing = []\n"
        "for repo, path in entries:\n"
        "    infos = api.get_paths_info(repo, [path], expand=True)\n"
        "    if not infos:\n"
        "        missing.append(repo + '/' + path)\n"
        "    else:\n"
        "        print(repo, path, round(infos[0].size / 1e9, 2), 'GB')\n"
        "sys.exit(2 if missing else 0)\n"
    )
    log("Kiểm tra 4 file model trên Hugging Face ...")
    result = subprocess.run([str(venv_python), "-c", code], text=True)
    if result.returncode != 0:
        raise SystemExit(
            "Không thấy đủ 4 file trên Hugging Face (xem log phía trên). "
            "Có thể file đã bị đổi tên/di chuyển — báo lại để cập nhật script, "
            "đừng tự tải bản weights chính thức 126 GB."
        )


def ensure_comfyui(root: Path, ref: str, update: bool) -> Path:
    comfy = root / "ComfyUI"
    if (comfy / "main.py").exists():
        log(f"ComfyUI đã có tại {comfy}")
        if update and shutil.which("git") and (comfy / ".git").exists():
            dirty = subprocess.run(["git", "-C", str(comfy), "status", "--porcelain"],
                                   capture_output=True, text=True).stdout.strip()
            if dirty:
                raise SystemExit("ComfyUI có thay đổi local, không tự checkout đè. Tự xử lý rồi chạy lại.")
            run(["git", "-C", str(comfy), "fetch", "--tags", "--depth", "1", "origin", ref])
            run(["git", "-C", str(comfy), "checkout", ref])
        return comfy

    if shutil.which("git"):
        run(["git", "clone", "--depth", "1", "--branch", ref, COMFY_REPO, str(comfy)])
    else:
        log("Không có git, tải ComfyUI dạng zip ...")
        url = f"https://codeload.github.com/Comfy-Org/ComfyUI/zip/refs/tags/{ref}"
        zip_path = root / f"ComfyUI-{ref}.zip"
        urllib.request.urlretrieve(url, zip_path)
        with zipfile.ZipFile(zip_path) as zf:
            zf.extractall(root)
        extracted = root / f"ComfyUI-{ref.lstrip('v')}"
        extracted.rename(comfy)
        zip_path.unlink(missing_ok=True)
    return comfy


def install_python_deps(venv_python: Path, comfy: Path, cuda: str) -> None:
    log(f"Cài PyTorch ({cuda}) — bước này tải vài GB, chờ một lúc ...")
    run([str(venv_python), "-m", "pip", "install",
         "torch", "torchvision", "torchaudio",
         "--extra-index-url", f"https://download.pytorch.org/whl/{cuda}"])
    run([str(venv_python), "-m", "pip", "install", "-r", str(comfy / "requirements.txt")])


def verify_torch(venv_python: Path, skip_gpu: bool) -> dict:
    code = (
        "import json, torch\n"
        "info = {'torch': torch.__version__, 'cuda_build': torch.version.cuda,\n"
        "        'cuda_available': torch.cuda.is_available()}\n"
        "if torch.cuda.is_available():\n"
        "    info['device'] = torch.cuda.get_device_name(0)\n"
        "    info['capability'] = torch.cuda.get_device_capability(0)\n"
        "    info['arch_list'] = torch.cuda.get_arch_list()\n"
        "print(json.dumps(info))\n"
    )
    out = subprocess.run([str(venv_python), "-c", code],
                         capture_output=True, text=True, check=True).stdout.strip()
    info = json.loads(out.splitlines()[-1])
    log(f"PyTorch {info['torch']} | CUDA build {info['cuda_build']} | "
        f"cuda_available={info['cuda_available']}")
    if info["cuda_available"]:
        log(f"Thiết bị: {info.get('device')} | capability {info.get('capability')} | "
            f"arch {info.get('arch_list')}")
        if "sm_120" not in str(info.get("arch_list")) and "Blackwell" in str(info.get("device")):
            log("CẢNH BÁO: torch build chưa có kernel sm_120 cho Blackwell, render sẽ lỗi.")
    elif not skip_gpu:
        raise SystemExit(
            "PyTorch không thấy CUDA. Thường do driver cũ hơn bản CUDA của torch: "
            "driver >=580 dùng cu130, driver 570-579 dùng --cuda cu128 --comfy-ref v0.35.0."
        )
    return info


def download_models(venv_python: Path, root: Path, comfy: Path,
                    force: bool) -> list[dict]:
    models_dir = comfy / "models"
    staging = root / "_hf_downloads"  # tải vào đây (resume được) rồi chuyển về models/
    results = []
    for repo, repo_path, rel, size_gb in MODEL_FILES:
        dest = models_dir / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        if dest.is_file() and dest.stat().st_size >= size_gb * 1e9 * 0.98 and not force:
            log(f"Đã có, bỏ qua: {rel} ({dest.stat().st_size / 1e9:.2f} GB)")
            results.append({"file": rel, "gb": round(dest.stat().st_size / 1e9, 2), "skipped": True})
            continue
        log(f"Tải {repo}/{repo_path} (~{size_gb:.2f} GB) ...")
        code = (
            "import os\n"
            "from huggingface_hub import hf_hub_download\n"
            f"print(hf_hub_download({repo!r}, {repo_path!r}, "
            f"local_dir={str(staging)!r}, token=os.environ.get('HF_TOKEN')))\n"
        )
        downloaded = staging / repo_path
        for attempt in range(1, 4):
            result = subprocess.run([str(venv_python), "-c", code], text=True)
            if result.returncode == 0 and downloaded.is_file():
                break
            log(f"Tải lỗi lần {attempt}/3, thử lại sau 10 giây (file dở sẽ được resume) ...")
            time.sleep(10)
        else:
            raise SystemExit(f"Tải thất bại sau 3 lần: {repo_path}. Chạy lại script để resume.")
        got_gb = downloaded.stat().st_size / 1e9
        if got_gb < size_gb * 0.95:
            raise SystemExit(f"File có vẻ thiếu dung lượng: {repo_path} chỉ {got_gb:.2f} GB. Chạy lại để tải tiếp.")
        shutil.move(str(downloaded), str(dest))
        log(f"Xong: ComfyUI/models/{rel} ({got_gb:.2f} GB)")
        results.append({"file": rel, "gb": round(got_gb, 2), "skipped": False})
    return results


def server_ready(port: int) -> bool:
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/system_stats", timeout=3) as resp:
            return resp.status == 200
    except Exception:  # noqa: BLE001
        return False


def ensure_sageattention(venv_python: Path) -> bool:
    """Cài SageAttention (attention 8-bit, nhanh ~1,6x/bước trên Wan).

    Trả về True nếu import được. Cài lỗi thì cảnh báo và chạy không sage,
    không làm hỏng cả setup.
    """
    check = subprocess.run([str(venv_python), "-c", "import sageattention"],
                           capture_output=True, text=True)
    if check.returncode == 0:
        log("SageAttention đã có sẵn.")
        return True
    log("Cài SageAttention ...")
    result = subprocess.run(
        [str(venv_python), "-m", "pip", "install", "sageattention"], text=True)
    if result.returncode != 0:
        log("CẢNH BÁO: cài SageAttention thất bại, chạy tiếp không sage (chậm hơn).")
        return False
    check = subprocess.run([str(venv_python), "-c", "import sageattention"],
                           capture_output=True, text=True)
    if check.returncode != 0:
        log("CẢNH BÁO: SageAttention cài xong nhưng import lỗi, chạy không sage.")
        return False
    log("SageAttention sẵn sàng.")
    return True


def restart_comfyui(root: Path, port: int) -> None:
    """Tắt ComfyUI cũ (theo pid file) để khởi động lại với cờ mới như --sage."""
    pid_file = root / "comfyui.pid"
    killed = False
    if pid_file.is_file():
        try:
            pid = int(pid_file.read_text().strip())
            os.kill(pid, 15)
            killed = True
            log(f"Đã gửi tín hiệu tắt ComfyUI cũ (PID {pid}), chờ cổng {port} trống ...")
        except (ValueError, ProcessLookupError, PermissionError) as exc:
            log(f"Không tắt được ComfyUI cũ qua pid file: {exc}")
    if not killed and server_ready(port):
        # Bản script cũ chưa ghi pid file: tắt theo đúng dòng lệnh ComfyUI của mình.
        pattern = f"main.py --listen .* --port {port}"
        result = subprocess.run(["pkill", "-f", pattern], capture_output=True, text=True)
        log(f"Tắt ComfyUI cũ bằng pkill theo cổng {port} (returncode={result.returncode}), "
            "chờ cổng trống ...")
    for _ in range(30):
        if not server_ready(port):
            return
        time.sleep(1)
    raise SystemExit(f"Cổng {port} vẫn bị chiếm sau 30 giây. Tắt ComfyUI cũ thủ công rồi chạy lại.")


def start_comfyui(venv_python: Path, comfy: Path, root: Path,
                  port: int, listen: str, sage: bool = False) -> None:
    if server_ready(port):
        log(f"ComfyUI đã đang chạy tại http://127.0.0.1:{port}, không khởi động thêm. "
            "Muốn bật/tắt --sage phải chạy lại với --restart-comfy.")
        return
    cmd = [str(venv_python), "main.py", "--listen", listen, "--port", str(port)]
    if sage and ensure_sageattention(venv_python):
        cmd.append("--use-sage-attention")
        log("Bật SageAttention cho ComfyUI (--use-sage-attention).")
    log_path = root / "comfyui.log"
    log_file = open(log_path, "ab")
    proc = subprocess.Popen(
        cmd, cwd=comfy, stdout=log_file, stderr=subprocess.STDOUT,
        start_new_session=True,
    )
    (root / "comfyui.pid").write_text(str(proc.pid), encoding="utf-8")
    log(f"Đã khởi động ComfyUI (PID {proc.pid}), log: {log_path}")
    for _ in range(90):
        if proc.poll() is not None:
            tail = log_path.read_bytes()[-3000:].decode(errors="replace")
            raise SystemExit(f"ComfyUI thoát sớm. Cuối log:\n{tail}")
        if server_ready(port):
            log(f"ComfyUI sẵn sàng tại http://127.0.0.1:{port} (trong molab).")
            log("Render bằng chính script này với --generate; không cần mở giao diện. "
                "Đừng mở --listen 0.0.0.0 khi chưa có mật khẩu (ComfyUI không có xác thực).")
            return
        time.sleep(2)
    log("ComfyUI chưa phản hồi sau 3 phút, xem comfyui.log để biết thêm.")


# --------------------------------------------------------------------------
# Render qua API
# --------------------------------------------------------------------------

def finalize_prompt(prompt: str, aesthetic: float, motion: float) -> str:
    """Nối đuôi format AniSora nếu prompt chưa có."""
    text = prompt.strip()
    if "aesthetic score" not in text.lower():
        if not text.endswith("."):
            text += "."
        text += f" aesthetic score: {aesthetic:.1f}. motion score: {motion:.1f}."
    if "no text in the video" not in text.lower():
        text += " There is no text in the video."
    return text


def build_graph(*, image_name: str, last_image_name: str | None, prompt: str,
                negative: str, seed: int, width: int, height: int, length: int,
                steps: int, high_steps: int, cfg: float, shift: float,
                fps: float, filename_prefix: str) -> dict:
    """Graph API ComfyUI native Wan2.2 I2V, thay diffusion model bằng AniSora V3.2."""
    if not 0 < high_steps < steps:
        raise SystemExit(f"--high-steps phải nằm giữa 1 và {steps - 1} (đang là {high_steps}).")
    i2v_inputs = {
        "positive": ["6", 0],
        "negative": ["7", 0],
        "vae": ["4", 0],
        "width": width,
        "height": height,
        "length": length,
        "batch_size": 1,
        "start_image": ["5", 0],
    }
    if last_image_name:
        i2v_class = "WanFirstLastFrameToVideo"
        i2v_inputs["end_image"] = ["16", 0]
    else:
        i2v_class = "WanImageToVideo"

    graph = {
        "1": {"class_type": "UNETLoader",
              "inputs": {"unet_name": HIGH_FILE, "weight_dtype": "default"}},
        "2": {"class_type": "UNETLoader",
              "inputs": {"unet_name": LOW_FILE, "weight_dtype": "default"}},
        "3": {"class_type": "CLIPLoader",
              "inputs": {"clip_name": ENCODER_FILE, "type": "wan", "device": "default"}},
        "4": {"class_type": "VAELoader",
              "inputs": {"vae_name": VAE_FILE}},
        "5": {"class_type": "LoadImage",
              "inputs": {"image": image_name}},
        "6": {"class_type": "CLIPTextEncode",
              "inputs": {"text": prompt, "clip": ["3", 0]}},
        "7": {"class_type": "CLIPTextEncode",
              "inputs": {"text": negative, "clip": ["3", 0]}},
        "8": {"class_type": i2v_class, "inputs": i2v_inputs},
        "9": {"class_type": "ModelSamplingSD3",
              "inputs": {"model": ["1", 0], "shift": shift}},
        "10": {"class_type": "ModelSamplingSD3",
               "inputs": {"model": ["2", 0], "shift": shift}},
        "11": {"class_type": "KSamplerAdvanced",
               "inputs": {"model": ["9", 0], "add_noise": "enable",
                          "noise_seed": seed, "steps": steps, "cfg": cfg,
                          "sampler_name": "uni_pc", "scheduler": "simple",
                          "positive": ["8", 0], "negative": ["8", 1],
                          "latent_image": ["8", 2],
                          "start_at_step": 0, "end_at_step": high_steps,
                          "return_with_leftover_noise": "enable"}},
        "12": {"class_type": "KSamplerAdvanced",
               "inputs": {"model": ["10", 0], "add_noise": "disable",
                          "noise_seed": seed, "steps": steps, "cfg": cfg,
                          "sampler_name": "uni_pc", "scheduler": "simple",
                          "positive": ["8", 0], "negative": ["8", 1],
                          "latent_image": ["11", 0],
                          "start_at_step": high_steps, "end_at_step": steps,
                          "return_with_leftover_noise": "disable"}},
        "13": {"class_type": "VAEDecode",
               "inputs": {"samples": ["12", 0], "vae": ["4", 0]}},
        "14": {"class_type": "CreateVideo",
               "inputs": {"images": ["13", 0], "fps": fps}},
        "15": {"class_type": "SaveVideo",
               "inputs": {"video": ["14", 0], "filename_prefix": filename_prefix,
                          "format": "auto", "codec": "auto"}},
    }
    if last_image_name:
        graph["16"] = {"class_type": "LoadImage",
                       "inputs": {"image": last_image_name}}
    return graph


def http_json(url: str, payload: dict | None = None, timeout: int = 30) -> dict:
    data = json.dumps(payload).encode() if payload is not None else None
    req = urllib.request.Request(
        url, data=data,
        headers={"Content-Type": "application/json"} if data else {},
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode())


def check_nodes(port: int, graph: dict) -> None:
    """Báo rõ node nào thiếu (ComfyUI quá cũ) trước khi gửi render."""
    missing = []
    for class_type in sorted({n["class_type"] for n in graph.values()}):
        try:
            info = http_json(f"http://127.0.0.1:{port}/object_info/{class_type}", timeout=10)
        except Exception:  # noqa: BLE001
            info = {}
        if class_type not in info:
            missing.append(class_type)
    if missing:
        raise SystemExit(
            f"ComfyUI đang chạy thiếu node: {', '.join(missing)}. "
            "Hãy cập nhật ComfyUI (chạy lại setup với --update-comfy) rồi render lại."
        )


def upload_image(port: int, path: Path) -> str:
    """Upload ảnh vào ComfyUI/input qua API, trả về tên file phía server."""
    if not path.is_file():
        raise SystemExit(f"Không thấy ảnh đầu vào: {path}. "
                         "Upload ảnh lên molab qua sidebar rồi chỉ đúng đường dẫn.")
    boundary = uuid.uuid4().hex
    mime = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
    body = b"".join([
        f"--{boundary}\r\n".encode(),
        (f'Content-Disposition: form-data; name="image"; '
         f'filename="{path.name}"\r\n').encode(),
        f"Content-Type: {mime}\r\n\r\n".encode(),
        path.read_bytes(),
        f"\r\n--{boundary}\r\n".encode(),
        b'Content-Disposition: form-data; name="overwrite"\r\n\r\ntrue\r\n',
        f"--{boundary}--\r\n".encode(),
    ])
    req = urllib.request.Request(
        f"http://127.0.0.1:{port}/upload/image", data=body,
        headers={"Content-Type": f"multipart/form-data; boundary={boundary}"},
    )
    with urllib.request.urlopen(req, timeout=60) as resp:
        result = json.loads(resp.read().decode())
    name = result.get("name", path.name)
    subfolder = result.get("subfolder", "")
    return f"{subfolder}/{name}" if subfolder else name


def generate_one(port: int, graph: dict, out_dir: Path, seed: int,
                 timeout_min: int) -> Path:
    client_id = uuid.uuid4().hex
    submitted = http_json(f"http://127.0.0.1:{port}/prompt",
                          {"prompt": graph, "client_id": client_id})
    prompt_id = submitted.get("prompt_id")
    if not prompt_id:
        raise SystemExit(f"ComfyUI không nhận graph: {submitted}")
    log(f"Đã gửi render seed {seed} (prompt_id {prompt_id}), đang chờ ...")
    started = time.time()
    while time.time() - started < timeout_min * 60:
        time.sleep(10)
        history = http_json(f"http://127.0.0.1:{port}/history/{prompt_id}")
        entry = history.get(prompt_id)
        if not entry:
            continue
        status = entry.get("status", {})
        if status.get("status_str") == "error":
            raise SystemExit(
                "Render lỗi phía ComfyUI. Xem cuối file comfyui.log trong thư mục cài "
                f"để biết nguyên nhân. Chi tiết: {json.dumps(status)[:1000]}"
            )
        if not status.get("completed"):
            continue
        for node_output in entry.get("outputs", {}).values():
            for items in node_output.values():
                if not isinstance(items, list):
                    continue
                for item in items:
                    if isinstance(item, dict) and item.get("filename", "").lower().endswith(
                            (".mp4", ".webm", ".mov", ".mkv")):
                        query = urllib.parse.urlencode({
                            "filename": item["filename"],
                            "subfolder": item.get("subfolder", ""),
                            "type": item.get("type", "output"),
                        })
                        out_dir.mkdir(parents=True, exist_ok=True)
                        dest = out_dir / f"anisora_v32_seed{seed}{Path(item['filename']).suffix}"
                        urllib.request.urlretrieve(
                            f"http://127.0.0.1:{port}/view?{query}", dest)
                        log(f"Xong seed {seed} sau {time.time() - started:.0f} giây: {dest}")
                        return dest
        raise SystemExit("Render báo hoàn tất nhưng không thấy file video trong output. "
                         "Kiểm tra ComfyUI/output trong thư mục cài.")
    raise SystemExit(f"Render seed {seed} quá {timeout_min} phút chưa xong. "
                     "Kiểm tra comfyui.log; có thể giảm --width/--height/--length.")


def upscale_clip(clip: Path, width: int = 480, height: int = 832) -> Path:
    """Phóng clip preview lên 720x1280 (dọc) hoặc 1280x720 (ngang) bằng ffmpeg."""
    exe = shutil.which("ffmpeg")
    if not exe:
        log("Không có ffmpeg, bỏ qua upscale; clip giữ nguyên độ phân giải preview.")
        return clip
    target = (1280, 720) if width > height else (720, 1280)
    dest = clip.with_name(clip.stem + f"_{target[0]}x{target[1]}.mp4")
    result = subprocess.run(
        [exe, "-y", "-v", "error", "-i", str(clip),
         "-vf", f"scale={target[0]}:{target[1]}:flags=lanczos", "-c:v", "libx264",
         "-crf", "16", "-pix_fmt", "yuv420p", "-an", str(dest)],
        capture_output=True, text=True)
    if result.returncode != 0 or not dest.is_file():
        log(f"Upscale lỗi, giữ clip gốc: {result.stderr[-300:]}")
        return clip
    log(f"Đã upscale: {dest}")
    return dest


def do_generate(root: Path, args: argparse.Namespace) -> int:
    if not server_ready(args.port):
        raise SystemExit(
            f"ComfyUI chưa chạy ở 127.0.0.1:{args.port}. "
            "Chạy setup với --start trước (cùng thư mục cài), rồi mới --generate."
        )
    prompt = finalize_prompt(args.prompt, args.aesthetic, args.motion)
    seeds = [int(s) for s in args.seeds.split(",") if s.strip()]
    image_name = upload_image(args.port, Path(args.image).expanduser())
    last_name = (upload_image(args.port, Path(args.last_image).expanduser())
                 if args.last_image else None)
    out_dir = Path(args.out).expanduser() if args.out else root / "output"
    log(f"Prompt: {prompt}")
    log(f"Ảnh đầu: {image_name}" + (f" | ảnh cuối: {last_name}" if last_name else "")
        + f" | {args.width}x{args.height}, {args.length} frame @{args.fps:g}fps, "
          f"{args.steps} bước ({args.high_steps}+{args.steps - args.high_steps}), "
          f"CFG {args.cfg:g}, shift {args.shift:g}, seeds {seeds}")
    saved = []
    for seed in seeds:  # noqa: B007
        graph = build_graph(
            image_name=image_name, last_image_name=last_name, prompt=prompt,
            negative=args.negative, seed=seed, width=args.width, height=args.height,
            length=args.length, steps=args.steps, high_steps=args.high_steps,
            cfg=args.cfg, shift=args.shift, fps=args.fps,
            filename_prefix=f"anisora_v32_seed{seed}",
        )
        if seed == seeds[0]:
            check_nodes(args.port, graph)
            (root / "anisora_last_graph_api.json").write_text(
                json.dumps(graph, ensure_ascii=False, indent=2), encoding="utf-8")
        clip = generate_one(args.port, graph, out_dir, seed, args.timeout_min)
        if args.upscale and (args.width, args.height) not in ((720, 1280), (1280, 720)):
            clip = upscale_clip(clip, args.width, args.height)
        saved.append(clip)
    log("HOÀN TẤT RENDER. Tải clip về máy ngay — session molab tối đa 12 giờ, "
        "idle lâu sẽ bị tắt và file có thể mất.")
    for path in saved:
        log(f"  - {path}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Cài ComfyUI + AniSora V3.2 FP8 cho molab và render I2V")
    parser.add_argument("--root", default=os.environ.get("ANISORA_ROOT", "anisora_workspace"),
                        help="Thư mục cài (mặc định ./anisora_workspace)")
    parser.add_argument("--comfy-ref", default=None, help="Tag ComfyUI, vd v0.49.0 (mặc định tự chọn theo driver)")
    parser.add_argument("--cuda", default=None, choices=["cu128", "cu130"],
                        help="Bản PyTorch CUDA (mặc định tự chọn theo driver)")
    parser.add_argument("--check-only", action="store_true", help="Chỉ kiểm tra máy/đĩa/4 file HF rồi dừng")
    parser.add_argument("--dry-run", action="store_true", help="In kế hoạch, không cài/tải gì")
    parser.add_argument("--skip-gpu-check", action="store_true", help="Cho phép chạy khi không thấy GPU")
    parser.add_argument("--skip-install", action="store_true", help="Bỏ qua cài ComfyUI/PyTorch, chỉ tải model")
    parser.add_argument("--skip-download", action="store_true", help="Bỏ qua tải 4 file model")
    parser.add_argument("--force-download", action="store_true", help="Tải lại cả file đã đủ dung lượng")
    parser.add_argument("--update-comfy", action="store_true", help="Checkout ComfyUI về --comfy-ref nếu đã cài")
    parser.add_argument("--ignore-disk", action="store_true", help="Bỏ qua cảnh báo thiếu đĩa")
    parser.add_argument("--start", action="store_true", help="Khởi động ComfyUI sau khi cài xong")
    parser.add_argument("--port", type=int, default=8188)
    parser.add_argument("--listen", default="127.0.0.1",
                        help="Địa chỉ listen (mặc định 127.0.0.1 cho an toàn)")
    # Render
    parser.add_argument("--generate", action="store_true", help="Render I2V qua API ComfyUI đang chạy")
    parser.add_argument("--image", help="Ảnh frame đầu (bắt buộc khi --generate)")
    parser.add_argument("--last-image", default=None,
                        help="Ảnh frame cuối (tuỳ chọn, nối shot: clip kết thúc ở ảnh này)")
    parser.add_argument("--prompt", default=DEFAULT_PROMPT, help="Prompt tiếng Anh mô tả chuyển động")
    parser.add_argument("--negative", default=DEFAULT_NEGATIVE)
    parser.add_argument("--aesthetic", type=float, default=5.5, help="aesthetic score (5.0-7.0)")
    parser.add_argument("--motion", type=float, default=4.0, help="motion score (2.0-4.0, cao = động mạnh)")
    parser.add_argument("--seeds", default="101", help="Danh sách seed cách nhau dấu phẩy, vd 101,102,103")
    parser.add_argument("--preset", choices=sorted(PRESETS), default="final",
                        help="final=720x1280/8 bước (~180s đo thật), "
                             "preview=480x832/6 bước, turbo=480x832/4 bước (~30s), "
                             "turbo20=640x368 ngang/4 bước (20s), "
                             "turbo10=512x288 ngang/4 bước (10s đo thật)")
    parser.add_argument("--width", type=int, default=None, help="Ghi đè chiều rộng của preset")
    parser.add_argument("--height", type=int, default=None, help="Ghi đè chiều cao của preset")
    parser.add_argument("--length", type=int, default=81, help="Số frame (81 @16fps ~ 5 giây)")
    parser.add_argument("--fps", type=float, default=16.0)
    parser.add_argument("--steps", type=int, default=None, help="Ghi đè số bước của preset")
    parser.add_argument("--high-steps", type=int, default=None,
                        help="Số bước đầu dùng model high-noise (ghi đè preset)")
    parser.add_argument("--upscale", action="store_true", default=None,
                        help="Phóng clip lên 720x1280 sau render (preview/turbo tự bật)")
    parser.add_argument("--no-upscale", dest="upscale", action="store_false",
                        help="Tắt upscale của preset")
    parser.add_argument("--sage", action="store_true",
                        help="Cài + bật SageAttention khi khởi động ComfyUI (nhanh ~1,6x/bước)")
    parser.add_argument("--restart-comfy", action="store_true",
                        help="Tắt ComfyUI đang chạy rồi khởi động lại (để áp --sage)")
    parser.add_argument("--cfg", type=float, default=1.0)
    parser.add_argument("--shift", type=float, default=5.0)
    parser.add_argument("--out", default=None, help="Thư mục lưu clip (mặc định <root>/output)")
    parser.add_argument("--timeout-min", type=int, default=30, help="Chờ tối đa mỗi clip (phút)")
    parser.add_argument("--print-graph", action="store_true",
                        help="In graph API mẫu rồi dừng (không cần ComfyUI)")
    args = parser.parse_args()
    preset = PRESETS[args.preset]
    for key in ("width", "height", "steps", "high_steps"):
        if getattr(args, key) is None:
            setattr(args, key, preset[key])
    if args.upscale is None:
        args.upscale = preset["upscale"]

    root = Path(args.root).expanduser().resolve()

    if args.print_graph:
        graph = build_graph(
            image_name="first_frame.png", last_image_name=None,
            prompt=finalize_prompt(args.prompt, args.aesthetic, args.motion),
            negative=args.negative, seed=101, width=args.width, height=args.height,
            length=args.length, steps=args.steps, high_steps=args.high_steps,
            cfg=args.cfg, shift=args.shift, fps=args.fps,
            filename_prefix="anisora_v32_seed101",
        )
        print(json.dumps(graph, ensure_ascii=False, indent=2))
        return 0

    if args.generate:
        if not args.image:
            parser.error("--generate cần --image <ảnh frame đầu>")
        return do_generate(root, args)

    gpu = gpu_info()
    comfy_ref, cuda = pick_versions(gpu["driver"] if gpu else None, args.comfy_ref, args.cuda)
    log(f"Kế hoạch: ComfyUI {comfy_ref} + PyTorch {cuda} + AniSora V3.2 FP8, "
        f"4 file ({TOTAL_MODEL_GB:.1f} GB), không cần token")
    for repo, repo_path, rel, size_gb in MODEL_FILES:
        log(f"  - {repo}/{repo_path} -> ComfyUI/models/{rel} (~{size_gb:.2f} GB)")
    if args.dry_run:
        log("Dry-run: không cài/tải gì cả.")
        return 0

    state = preflight(root, args)
    state.update({"comfy_ref": comfy_ref, "cuda": cuda, "root": str(root)})

    venv_python = ensure_venv(root)
    verify_hf_files(venv_python)
    if args.check_only:
        log("Check-only xong: máy/đĩa/4 file model đạt yêu cầu để cài thật.")
        return 0

    comfy = ensure_comfyui(root, comfy_ref, args.update_comfy)
    if not args.skip_install:
        install_python_deps(venv_python, comfy, cuda)
    state["torch"] = verify_torch(venv_python, args.skip_gpu_check)

    if not args.skip_download:
        state["models"] = download_models(venv_python, root, comfy, args.force_download)

    (root / "setup_state.json").write_text(
        json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8")
    log("HOÀN TẤT CÀI ĐẶT. Render ngay bằng --generate (xem README_vi.md), "
        "hoặc mở template Wan2.2 14B I2V trong giao diện ComfyUI và thay "
        "2 diffusion model bằng file AniSora HIGH/LOW.")
    log("Setting mặc định: 720x1280, 81 frame @16fps, 8 bước (3 high + 5 low), "
        "CFG 1, shift 5, uni_pc/simple. Muốn 60fps thì nội suy frame (RIFE) sau render.")

    if args.start:
        if args.restart_comfy:
            restart_comfyui(root, args.port)
        start_comfyui(venv_python, comfy, root, args.port, args.listen, sage=args.sage)
    else:
        log(f"Chạy ComfyUI: cd {comfy} && {venv_python} main.py --listen 127.0.0.1 --port {args.port}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
