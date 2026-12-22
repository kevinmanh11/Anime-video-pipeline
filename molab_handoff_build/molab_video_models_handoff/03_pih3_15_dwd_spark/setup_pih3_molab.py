#!/usr/bin/env python3
"""Cai ComfyUI + pi-H3 1.5 DWD 4-step cho molab, render i2v qua API.

Notebook MOI tinh: 6 file ~44,3 GB (base FL2VA int8 20,97 + adapter DWD
4-step va 2-step moi cai 2,19 + encoder NVFP4-AWQ 15,69 + video VAE int8 + audio VAE 0,61),
khong can token. Node pack Lakonik/ComfyUI-piFlow (Apache-2.0), workflow
chinh thuc pi-H3-1_5-DWD, sparse attention dung ban tich hop ComfyUI
>=0.48 method=spark-attn (thay node Spark-H3 rieng theo docs piH3.md).
Weights theo MiniMax H3 Community License.
Chay trong molab:
    import subprocess as _subprocess, sys as _sys
    _subprocess.run([_sys.executable, "setup_pih3_molab.py", "--start"], check=True)
    _subprocess.run([_sys.executable, "setup_pih3_molab.py", "--generate",
                     "--image", "duel_key1.png", "--seeds", "31",
                     "--width", "832", "--height", "480"], check=True)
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
    ("Comfy-Org/MiniMax-H3",
     "diffusion_models/minimax_h3_fl2va_pruned_int8_convrot.safetensors",
     "diffusion_models/minimax_h3_fl2va_pruned_int8_convrot.safetensors", 20.97),
    ("Lakonik/pi-H3",
     "pi_h3_1_5_4step_dwd_adapter_int8_convrot.safetensors",
     "loras/pi_h3_1_5_4step_dwd_adapter_int8_convrot.safetensors", 2.19),
    ("Lakonik/pi-H3",
     "pi_h3_1_5_2step_dwd_adapter_int8_convrot.safetensors",
     "loras/pi_h3_1_5_2step_dwd_adapter_int8_convrot.safetensors", 2.19),
    ("Comfy-Org/MiniMax-H3",
     "text_encoders/qwen3vl_32b_minimax_h3_nvfp4_awq.safetensors",
     "text_encoders/qwen3vl_32b_minimax_h3_nvfp4_awq.safetensors", 15.69),
    ("Comfy-Org/MiniMax-H3",
     "vae/minimax_h3_video_vae_int8_convrot.safetensors",
     "vae/minimax_h3_video_vae_int8_convrot.safetensors", 2.60),
    ("Comfy-Org/MiniMax-H3",
     "vae/minimax_h3_audio_vae_fp32.safetensors",
     "vae/minimax_h3_audio_vae_fp32.safetensors", 0.61),
]
TOTAL_MODEL_GB = sum(size for *_, size in MODEL_FILES)  # ~44,3 GB (2 adapter)

BASE_FILE = Path(MODEL_FILES[0][2]).name
ADAPTER_FILES = {4: Path(MODEL_FILES[1][2]).name,
                 2: Path(MODEL_FILES[2][2]).name}
ENCODER_FILE = Path(MODEL_FILES[3][2]).name
VAE_FILE = Path(MODEL_FILES[4][2]).name
AUDIO_VAE_FILE = Path(MODEL_FILES[5][2]).name

DEFAULT_PROMPT = (
    "integrated_multimodal_description: [Shot 1] A hand-drawn 2D anime duel in a "
    "sunlit bamboo forest clearing. A young armored soldier with one steel sword "
    "faces a small elderly woman with one wooden staff. 0.0-1.5s: the soldier "
    "lunges forward and thrusts his sword; the old woman sidesteps and parries "
    "with her staff, sparks flying at the contact point. [Shot 2] 1.5-3.0s: fast "
    "close-up with speed lines, the old woman ducks under the blade and jabs her "
    "staff into the soldier's chest plate, he staggers back with weight. "
    "[Shot 3] 3.0-4.5s: they separate, circle each other with grounded footwork, "
    "weapons raised, robes and armor cloth moving with inertia. [Shot 4] "
    "4.5-6.0s: the soldier leaps and slashes downward; the old woman plants her "
    "feet and blocks overhead with the staff, both landing firmly, dust bursting "
    "from their feet, final held pose. Exactly one sword and one staff for the "
    "whole clip, consistent faces, costumes and weapon lengths, no extra limbs, "
    "no morphing, no text. "
    "overall_soundscape: steel ringing on wood, cloth rustling, feet scraping "
    "dirt, bamboo leaves in the wind. "
    "non_diegetic_music: tense taiko drums and a single shamisen line, rising."
)
# CFG = 1 nên negative prompt gần như không có tác dụng; vẫn điền chuẩn Wan.
DEFAULT_NEGATIVE = (
    "photorealistic, 3d render, blurry, deformed hands, extra limbs, "
    "changing outfit, changing face, text, watermark, subtitles"
)

# Preset tốc độ/chất lượng. Baseline đo thật trên molab: final = 180 giây/clip.
# preview/turbo là ước tính, cần đo lại trên molab (kèm --sage sẽ nhanh hơn nữa).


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
            log("CẢNH BÁO: VRAM dưới 24GB, pi-H3 sẽ phải offload nhiều.")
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


def ensure_piflow(venv_python: Path, comfy: Path) -> None:
    """Clone Lakonik/ComfyUI-piFlow vao custom_nodes + cai requirements neu co."""
    dest = comfy / "custom_nodes" / "ComfyUI-piFlow"
    if (dest / "__init__.py").exists() or dest.is_dir():
        log(f"ComfyUI-piFlow da co tai {dest}")
    elif shutil.which("git"):
        run(["git", "clone", "--depth", "1",
             "https://github.com/Lakonik/ComfyUI-piFlow.git", str(dest)])
    else:
        raise SystemExit("Khong co git de clone ComfyUI-piFlow.")
    for req_name in ("requirements.txt",):
        req = dest / req_name
        if req.is_file():
            run([str(venv_python), "-m", "pip", "install", "-r", str(req)])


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
# Render qua API ComfyUI (pi-H3 1.5 DWD 4-step i2v)
# --------------------------------------------------------------------------

def http_json(url: str, payload: dict | None = None, timeout: int = 30) -> dict:
    data = json.dumps(payload).encode() if payload is not None else None
    req = urllib.request.Request(
        url, data=data,
        headers={"Content-Type": "application/json"} if data else {},
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode())


def node_info(port: int, class_type: str) -> dict:
    try:
        return http_json(f"http://127.0.0.1:{port}/object_info/{urllib.parse.quote(class_type)}",
                         timeout=15).get(class_type, {})
    except Exception:  # noqa: BLE001
        return {}


def fill_defaults(port: int, class_type: str, overrides: dict) -> dict:
    """Dien input bat buoc cua node theo object_info (default/combo dau tien),
    roi ghi de bang overrides (khop ten gan dung). Tranh doan ten field."""
    info = node_info(port, class_type)
    if not info:
        raise SystemExit(f"ComfyUI thieu node {class_type}. Cap nhat ComfyUI roi chay lai.")
    inputs: dict = {}
    required = info.get("input", {}).get("required", {})
    for name, spec in required.items():
        kind = spec[0] if isinstance(spec, (list, tuple)) and spec else None
        opts = spec[1] if isinstance(spec, (list, tuple)) and len(spec) > 1 else {}
        if isinstance(kind, list):  # combo
            inputs[name] = (opts or {}).get("default", kind[0] if kind else None)
        elif kind in ("INT", "FLOAT", "STRING", "BOOLEAN"):
            inputs[name] = (opts or {}).get("default", 0 if kind != "STRING" else "")
        # link inputs (MODEL/CLIP/VAE/...) de overrides cap
    for key, value in overrides.items():
        if key in required or key in info.get("input", {}).get("optional", {}):
            inputs[key] = value
        else:
            # khop gan dung: vd shift_video ~ video_shift
            match = [n for n in list(required) + list(info.get("input", {}).get("optional", {}))
                     if key.replace("_", "") in n.replace("_", "")
                     or n.replace("_", "") in key.replace("_", "")]
            if match:
                inputs[match[0]] = value
            else:
                log(f"CANH BAO: node {class_type} khong co input '{key}', bo qua. "
                    f"Inputs: {sorted(required)}")
    missing = [n for n, spec in required.items()
               if n not in inputs and isinstance(spec, (list, tuple)) and spec
               and not isinstance(spec[0], list)
               and spec[0] not in ("INT", "FLOAT", "STRING", "BOOLEAN")]
    if missing:
        log(f"CANH BAO: {class_type} con thieu input lien ket: {missing}")
    return inputs


def upload_image(port: int, path: Path) -> str:
    if not path.is_file():
        raise SystemExit(f"Khong thay anh: {path}")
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
    sub = result.get("subfolder", "")
    return f"{sub}/{name}" if sub else name


def all_node_classes(port: int) -> dict:
    try:
        return http_json(f"http://127.0.0.1:{port}/object_info", timeout=60)
    except Exception as exc:  # noqa: BLE001
        log(f"CANH BAO: khong doc duoc /object_info day du: {exc}")
        return {}


def find_adapter_node(port: int, steps: int = 4) -> str:
    """Tim node nap adapter pi-H3 theo object_info that, khong doan ten."""
    classes = all_node_classes(port)
    cands = []
    for name, info in classes.items():
        low = name.lower()
        if any(k in low for k in ("lakon", "pi-h3", "pih3", "pi_h3")):
            cands.append(name)
    log(f"Node pi-H3/Lakon tim thay: {cands}")
    # Uu tien node co combo chua dung ten file adapter
    for name in cands:
        blob = json.dumps(classes[name])
        if ADAPTER_FILES[steps] in blob:
            return name
    for name in cands:
        if "adapter" in name.lower():
            return name
    raise SystemExit(
        f"Khong thay node nap adapter pi-H3 (thay: {cands}). "
        "ComfyUI-piFlow chua nap duoc; xem comfyui.log.")


def adapter_inputs(port: int, cls: str, model_link: list, steps: int = 4) -> dict:
    info = node_info(port, cls)
    inputs = fill_defaults(port, cls, {})
    required = info.get("input", {}).get("required", {})
    optional = info.get("input", {}).get("optional", {})
    for name, spec in {**required, **optional}.items():
        kind = spec[0] if isinstance(spec, (list, tuple)) and spec else None
        if kind == "MODEL" or name == "model":
            inputs[name] = model_link
        elif isinstance(kind, list) and ADAPTER_FILES[steps] in kind:
            inputs[name] = ADAPTER_FILES[steps]
        elif name in ("adapter_name", "lora_name", "adapter", "name", "file"):
            inputs[name] = ADAPTER_FILES[steps]
        elif name == "steps":
            inputs[name] = steps
        elif "strength" in name:
            inputs[name] = 1.0
    log(f"Adapter node {cls} inputs: {inputs}")
    return inputs


def sparse_inputs(port: int, cls: str, model_link: list) -> dict:
    """ModelSparseAttention ban tich hop, method spark-attn (ComfyUI >=0.48)."""
    info = node_info(port, cls)
    inputs = fill_defaults(port, cls, {})
    required = info.get("input", {}).get("required", {})
    optional = info.get("input", {}).get("optional", {})
    for name, spec in {**required, **optional}.items():
        kind = spec[0] if isinstance(spec, (list, tuple)) and spec else None
        opts = spec[1] if isinstance(spec, (list, tuple)) and len(spec) > 1 else {}
        if kind == "MODEL" or name == "model":
            inputs[name] = model_link
        elif name == "selection":
            # DynamicCombo qua API serialize dang phang:
            # "selection": "spark-attn", "selection.keep_percent": 20.0
            inputs[name] = "spark-attn"
            for opt in (opts or {}).get("options", []):
                if opt.get("key") == "spark-attn":
                    for sub_name, sub_spec in opt.get("inputs", {}).get(
                            "required", {}).items():
                        sub_kind = sub_spec[0] if sub_spec else None
                        sub_opts = sub_spec[1] if len(sub_spec) > 1 else {}
                        if isinstance(sub_kind, list):
                            value = (sub_opts or {}).get(
                                "default", sub_kind[0] if sub_kind else None)
                        elif sub_kind in ("INT", "FLOAT", "STRING", "BOOLEAN"):
                            value = (sub_opts or {}).get("default", 0)
                        else:
                            continue
                        inputs[f"selection.{sub_name}"] = value
        elif name == "method":
            inputs[name] = "spark-attn"
        elif name in ("sink_conditioning",):
            inputs[name] = "exact_kv_and_rows"
        elif name == "verbose":
            inputs[name] = True
    log(f"Sparse node {cls} inputs: {inputs}")
    return inputs


def build_graph(port: int, *, prompt: str, seed: int, width: int,
                height: int, length: int, image_name: str | None,
                filename_prefix: str, sparse: bool = True,
                steps: int = 4) -> dict:
    """pi-H3 1.5 DWD 2/4-step i2v theo workflow chinh thuc pi-H3-1_5-DWD:
    UNET -> adapter -> sigma shift 12/3 -> spark-attn tich hop ->
    pi-Flow Scheduler (max_raw_t 1.0, final_step_size_scale 0.5) ->
    euler -> DWD Decode (bo VAE decoder) + audio VAE."""
    graph: dict = {
        "1": {"class_type": "UNETLoader",
              "inputs": {"unet_name": BASE_FILE, "weight_dtype": "default"}},
        "2": {"class_type": "CLIPLoader",
              "inputs": {"clip_name": ENCODER_FILE, "type": "minimax",
                         "device": "default"}},
        "3": {"class_type": "VAELoader", "inputs": {"vae_name": VAE_FILE}},
        "4": {"class_type": "VAELoader", "inputs": {"vae_name": AUDIO_VAE_FILE}},
    }
    nid = 5
    adapter_cls = find_adapter_node(port, steps)
    graph[str(nid)] = {"class_type": adapter_cls,
                       "inputs": adapter_inputs(port, adapter_cls, ["1", 0], steps)}
    model_link = [str(nid), 0]
    nid += 1
    graph[str(nid)] = {"class_type": "MiniMaxH3SigmaShift",
                       "inputs": {"model": model_link, "shift_video": 12.0,
                                  "shift_audio": 3.0}}
    model_link = [str(nid), 0]
    nid += 1
    sparse_cls = None
    if sparse:
        # Ten hien thi "Model Sparse Attention", class that la
        # BlockSparseAttention (ten cu, FastH3 da dung chay duoc).
        for cand in ("BlockSparseAttention", "ModelSparseAttention"):
            if node_info(port, cand):
                sparse_cls = cand
                break
    if sparse_cls:
        graph[str(nid)] = {"class_type": sparse_cls,
                           "inputs": sparse_inputs(port, sparse_cls, model_link)}
        model_link = [str(nid), 0]
        nid += 1
    elif sparse:
        log("CANH BAO: khong co BlockSparseAttention/ModelSparseAttention, "
            "chay dense (cham hon).")

    cond_overrides = {"clip": ["2", 0], "vae": ["3", 0], "prompt": prompt,
                      "width": width, "height": height, "length": length}
    if image_name:
        graph[str(nid)] = {"class_type": "LoadImage",
                           "inputs": {"image": image_name}}
        cond_overrides["first_frame"] = [str(nid), 0]
        nid += 1
    cond_id = str(nid)
    graph[cond_id] = {"class_type": "MiniMaxH3ImageToVideo",
                      "inputs": fill_defaults(port, "MiniMaxH3ImageToVideo",
                                              cond_overrides)}
    nid += 1

    noise_id, guider_id, sel_id, sched_id, samp_id = (str(nid + i) for i in range(5))
    graph[noise_id] = {"class_type": "RandomNoise",
                       "inputs": {"noise_seed": seed}}
    graph[guider_id] = {"class_type": "BasicGuider",
                        "inputs": {"model": model_link,
                                   "conditioning": [cond_id, 0]}}
    graph[sel_id] = {"class_type": "KSamplerSelect",
                     "inputs": {"sampler_name": "euler"}}
    sched_cls = None
    for cand in ("pi-Flow Scheduler", "PiFlowScheduler", "piFlow Scheduler"):
        if node_info(port, cand):
            sched_cls = cand
            break
    if not sched_cls:
        classes = all_node_classes(port)
        hits = [n for n in classes if "scheduler" in n.lower()
                and ("pi" in n.lower() or "flow" in n.lower())]
        if hits:
            sched_cls = hits[0]
    if not sched_cls:
        raise SystemExit("Khong thay pi-Flow Scheduler; ComfyUI-piFlow chua nap.")
    graph[sched_id] = {"class_type": sched_cls,
                       "inputs": fill_defaults(
                           port, sched_cls,
                           {"model": model_link, "steps": steps,
                            "min_raw_t": 0.0, "max_raw_t": 1.0,
                            "final_step_size_scale": 0.5})}
    graph[samp_id] = {"class_type": "SamplerCustomAdvanced",
                      "inputs": {"noise": [noise_id, 0],
                                 "guider": [guider_id, 0],
                                 "sampler": [sel_id, 0],
                                 "sigmas": [sched_id, 0],
                                 "latent_image": [cond_id, 1]}}
    nid += 5
    dwd_cls = None
    for cand in ("DWD Decode", "DWDDecode"):
        if node_info(port, cand):
            dwd_cls = cand
            break
    if not dwd_cls:
        classes = all_node_classes(port)
        hits = [n for n in classes if "dwd" in n.lower()]
        if hits:
            dwd_cls = hits[0]
    if not dwd_cls:
        raise SystemExit("Khong thay DWD Decode; ComfyUI-piFlow chua nap.")
    vdec_id, adec_id, create_id, save_id = (str(nid + i) for i in range(4))
    graph[vdec_id] = {"class_type": dwd_cls,
                      "inputs": fill_defaults(port, dwd_cls,
                                              {"samples": [samp_id, 0]})}
    graph[adec_id] = {"class_type": "VAEDecodeAudio",
                      "inputs": {"samples": [samp_id, 0], "vae": ["4", 0]}}
    graph[create_id] = {"class_type": "CreateVideo",
                        "inputs": fill_defaults(port, "CreateVideo",
                                                {"images": [vdec_id, 0],
                                                 "audio": [adec_id, 0],
                                                 "fps": 24.0})}
    graph[save_id] = {"class_type": "SaveVideo",
                      "inputs": {"video": [create_id, 0],
                                 "filename_prefix": filename_prefix,
                                 "format": "auto", "codec": "auto"}}
    return graph


def generate_one(port: int, graph: dict, out_dir: Path, label: str,
                 timeout_min: int) -> Path:
    client_id = uuid.uuid4().hex
    submitted = http_json(f"http://127.0.0.1:{port}/prompt",
                          {"prompt": graph, "client_id": client_id})
    prompt_id = submitted.get("prompt_id")
    if not prompt_id:
        raise SystemExit(f"ComfyUI khong nhan graph: {submitted}")
    log(f"Da gui render {label} (prompt_id {prompt_id}), dang cho ...")
    started = time.time()
    while time.time() - started < timeout_min * 60:
        time.sleep(5)
        history = http_json(f"http://127.0.0.1:{port}/history/{prompt_id}")
        entry = history.get(prompt_id)
        if not entry:
            continue
        status = entry.get("status", {})
        if status.get("status_str") == "error":
            raise SystemExit(
                "Render loi phia ComfyUI. Xem cuoi comfyui.log. Chi tiet: "
                + json.dumps(status)[:1500])
        if not status.get("completed"):
            continue
        for node_output in entry.get("outputs", {}).values():
            for items in node_output.values():
                if not isinstance(items, list):
                    continue
                for item in items:
                    if isinstance(item, dict) and item.get(
                            "filename", "").lower().endswith(
                            (".mp4", ".webm", ".mov", ".mkv")):
                        query = urllib.parse.urlencode({
                            "filename": item["filename"],
                            "subfolder": item.get("subfolder", ""),
                            "type": item.get("type", "output")})
                        out_dir.mkdir(parents=True, exist_ok=True)
                        dest = out_dir / f"{label}{Path(item['filename']).suffix}"
                        urllib.request.urlretrieve(
                            f"http://127.0.0.1:{port}/view?{query}", dest)
                        log(f"Xong {label} sau {time.time() - started:.0f} giay: {dest}")
                        return dest
        raise SystemExit("Render bao hoan tat nhung khong thay file video.")
    raise SystemExit(f"Render {label} qua {timeout_min} phut chua xong.")


def do_generate(root: Path, args: argparse.Namespace) -> int:
    if not server_ready(args.port):
        raise SystemExit(f"ComfyUI chua chay o 127.0.0.1:{args.port}. Chay --start truoc.")
    seeds = [int(x) for x in args.seeds.split(",") if x.strip()]
    image_name = None
    if args.image:
        image_name = upload_image(args.port, Path(args.image).expanduser())
    out_dir = Path(args.out).expanduser() if args.out else root / "output"
    log(f"pi-H3 1.5 DWD {args.steps}-step i2v | {args.width}x{args.height} | "
        f"{args.length} frame @24fps | seeds {seeds} | anh: {image_name} | "
        f"sparse={not args.no_sparse}")
    saved = []
    for seed in seeds:
        label = (f"pih3_{args.steps}step_i2v_{args.width}x{args.height}"
                 f"_seed{seed}{args.label_suffix}")
        graph = build_graph(args.port, prompt=args.prompt, seed=seed,
                            width=args.width, height=args.height,
                            length=args.length, image_name=image_name,
                            filename_prefix=label,
                            sparse=not args.no_sparse, steps=args.steps)
        (root / f"{label}_graph_api.json").write_text(
            json.dumps(graph, ensure_ascii=False, indent=2), encoding="utf-8")
        saved.append(generate_one(args.port, graph, out_dir, label,
                                  args.timeout_min))
    log("HOAN TAT RENDER. Tai clip ve may ngay, session molab toi da 12 gio.")
    for path in saved:
        log(f"  - {path}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Cai ComfyUI + pi-H3 1.5 DWD 4-step cho molab, render i2v")
    parser.add_argument("--root", default=os.environ.get("PIH3_ROOT", "pih3_workspace"))
    parser.add_argument("--comfy-ref", default=None)
    parser.add_argument("--cuda", default=None, choices=["cu128", "cu130"])
    parser.add_argument("--check-only", action="store_true")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--skip-gpu-check", action="store_true")
    parser.add_argument("--skip-install", action="store_true")
    parser.add_argument("--skip-download", action="store_true")
    parser.add_argument("--force-download", action="store_true")
    parser.add_argument("--update-comfy", action="store_true")
    parser.add_argument("--ignore-disk", action="store_true")
    parser.add_argument("--start", action="store_true")
    parser.add_argument("--port", type=int, default=8188)
    parser.add_argument("--listen", default="127.0.0.1")
    parser.add_argument("--generate", action="store_true")
    parser.add_argument("--image", default=None)
    parser.add_argument("--prompt", default=DEFAULT_PROMPT)
    parser.add_argument("--seeds", default="1")
    parser.add_argument("--width", type=int, default=1344)
    parser.add_argument("--height", type=int, default=768)
    parser.add_argument("--length", type=int, default=141,
                        help="Frame @24fps, luoi 17k+5 (141 ~ 5,9 giay)")
    parser.add_argument("--out", default=None)
    parser.add_argument("--timeout-min", type=int, default=30)
    parser.add_argument("--sage", action="store_true")
    parser.add_argument("--no-sparse", action="store_true")
    parser.add_argument("--label-suffix", default="")
    parser.add_argument("--steps", type=int, choices=[2, 4], default=4)
    parser.add_argument("--restart-comfy", action="store_true")
    args = parser.parse_args()
    root = Path(args.root).expanduser().resolve()
    if args.generate:
        return do_generate(root, args)
    gpu = gpu_info()
    comfy_ref, cuda = pick_versions(gpu["driver"] if gpu else None,
                                    args.comfy_ref, args.cuda)
    log(f"Ke hoach: ComfyUI {comfy_ref} + PyTorch {cuda} + pi-H3 1.5 DWD 4-step, "
        f"6 file ({TOTAL_MODEL_GB:.1f} GB), khong can token")
    for repo, repo_path, rel, size_gb in MODEL_FILES:
        log(f"  - {repo}/{repo_path} -> ComfyUI/models/{rel} (~{size_gb:.2f} GB)")
    if args.dry_run:
        log("Dry-run: khong cai/tai gi.")
        return 0
    state = preflight(root, args)
    state.update({"comfy_ref": comfy_ref, "cuda": cuda, "root": str(root)})
    venv_python = ensure_venv(root)
    verify_hf_files(venv_python)
    if args.check_only:
        log("Check-only xong.")
        return 0
    comfy = ensure_comfyui(root, comfy_ref, args.update_comfy)
    if not args.skip_install:
        install_python_deps(venv_python, comfy, cuda)
    ensure_piflow(venv_python, comfy)
    state["torch"] = verify_torch(venv_python, args.skip_gpu_check)
    if not args.skip_download:
        state["models"] = download_models(venv_python, root, comfy,
                                          args.force_download)
    (root / "setup_state.json").write_text(
        json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8")
    log("HOAN TAT CAI DAT. Render bang --generate --image duel_key1.png.")
    if args.start:
        if args.restart_comfy:
            restart_comfyui(root, args.port)
        start_comfyui(venv_python, comfy, root, args.port, args.listen,
                      sage=args.sage)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
