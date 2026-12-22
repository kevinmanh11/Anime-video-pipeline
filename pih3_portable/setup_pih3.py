#!/usr/bin/env python3
"""Cài ComfyUI + pi-H3 1.5 DWD 4-step + Spark-Attn trên máy Linux thuê qua SSH.

Đường chính đã đo thật trên molab (RTX PRO 6000, 2026-12-20):
INT8 ConvRot + Spark-Attn 4-step, 1344x768, 141 frame: 30 giây/clip 5,875 giây,
chất lượng tự chấm ~8,3/10. Preset mặc định của gói: 1152x640, steps 4,
121 frame, phát 18fps (6,72 giây video, đo 17,47 giây trên molab bản direct).

Profile theo card (tự chọn theo tên GPU, hoặc ép bằng --profile):
  blackwell : RTX PRO 6000 / RTX 5090. Diffusion INT8 + encoder NVFP4-AWQ.
              Đây là đúng bộ file đã đo thật trên molab. ~42,3 GB.
  fp8       : H100 / H200 / L40S (có FP8 phần cứng). Diffusion FP8 scaled +
              encoder INT8. File tồn tại thật trên Hugging Face (kiểm tra
              2026-12-21) nhưng CHƯA đo tốc độ/chất lượng trên các card này.
              ~53,7 GB.
  int8      : A100 và card Ampere/Ada khác. Diffusion INT8 + encoder INT8.
              Chưa đo trên A100. ~53,7 GB.

Không cần token (repo công khai). Không chứa mật khẩu. Idempotent:
chạy lại sẽ bỏ qua phần đã xong, tải dở được resume.
Weights theo MiniMax H3 Community License; ComfyUI-piFlow Apache-2.0.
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
PIFLOW_REPO = "https://github.com/Lakonik/ComfyUI-piFlow.git"

# (repo HF, đường dẫn trong repo, đích dưới ComfyUI/models/, GB xấp xỉ đo 2026-12-21)
_COMMON = [
    ("Lakonik/pi-H3",
     "pi_h3_1_5_4step_dwd_adapter_int8_convrot.safetensors",
     "loras/pi_h3_1_5_4step_dwd_adapter_int8_convrot.safetensors", 2.19),
    ("Comfy-Org/MiniMax-H3",
     "vae/minimax_h3_video_vae_int8_convrot.safetensors",
     "vae/minimax_h3_video_vae_int8_convrot.safetensors", 2.81),
    ("Comfy-Org/MiniMax-H3",
     "vae/minimax_h3_audio_vae_fp32.safetensors",
     "vae/minimax_h3_audio_vae_fp32.safetensors", 0.61),
]
PROFILES = {
    "blackwell": [
        ("Comfy-Org/MiniMax-H3",
         "diffusion_models/minimax_h3_fl2va_pruned_int8_convrot.safetensors",
         "diffusion_models/minimax_h3_fl2va_pruned_int8_convrot.safetensors", 20.97),
        ("Comfy-Org/MiniMax-H3",
         "text_encoders/qwen3vl_32b_minimax_h3_nvfp4_awq.safetensors",
         "text_encoders/qwen3vl_32b_minimax_h3_nvfp4_awq.safetensors", 15.69),
    ] + _COMMON,
    "fp8": [
        ("Comfy-Org/MiniMax-H3",
         "diffusion_models/minimax_h3_fl2va_pruned_fp8_scaled.safetensors",
         "diffusion_models/minimax_h3_fl2va_pruned_fp8_scaled.safetensors", 20.96),
        ("Comfy-Org/MiniMax-H3",
         "text_encoders/qwen3vl_32b_minimax_h3_int8_convrot.safetensors",
         "text_encoders/qwen3vl_32b_minimax_h3_int8_convrot.safetensors", 27.14),
    ] + _COMMON,
    "int8": [
        ("Comfy-Org/MiniMax-H3",
         "diffusion_models/minimax_h3_fl2va_pruned_int8_convrot.safetensors",
         "diffusion_models/minimax_h3_fl2va_pruned_int8_convrot.safetensors", 20.97),
        ("Comfy-Org/MiniMax-H3",
         "text_encoders/qwen3vl_32b_minimax_h3_int8_convrot.safetensors",
         "text_encoders/qwen3vl_32b_minimax_h3_int8_convrot.safetensors", 27.14),
    ] + _COMMON,
}
# Adapter 2-step chỉ tải khi --with-2step (có vệt ngang cận cảnh, không mặc định).
ADAPTER_2STEP = ("Lakonik/pi-H3",
                 "pi_h3_1_5_2step_dwd_adapter_int8_convrot.safetensors",
                 "loras/pi_h3_1_5_2step_dwd_adapter_int8_convrot.safetensors", 2.19)

# Tên file đang dùng cho build_graph; set_files() cập nhật theo profile/state.
BASE_FILE = Path(PROFILES["blackwell"][0][2]).name
ENCODER_FILE = Path(PROFILES["blackwell"][1][2]).name
ADAPTER_FILES = {4: "pi_h3_1_5_4step_dwd_adapter_int8_convrot.safetensors",
                 2: "pi_h3_1_5_2step_dwd_adapter_int8_convrot.safetensors"}
VAE_FILE = "minimax_h3_video_vae_int8_convrot.safetensors"
AUDIO_VAE_FILE = "minimax_h3_audio_vae_fp32.safetensors"


def set_files(profile: str) -> None:
    global BASE_FILE, ENCODER_FILE
    BASE_FILE = Path(PROFILES[profile][0][2]).name
    ENCODER_FILE = Path(PROFILES[profile][1][2]).name


def log(msg: str) -> None:
    print(f"[{time.strftime('%H:%M:%S')}] {msg}", flush=True)


def run(cmd, cwd=None, check=True):
    log("$ " + " ".join(str(c) for c in cmd))
    return subprocess.run([str(c) for c in cmd], cwd=cwd, check=check, text=True)


def gpu_info():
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


def pick_profile(gpu_name: str | None, forced: str | None) -> str:
    if forced and forced != "auto":
        return forced
    name = (gpu_name or "").upper()
    if any(k in name for k in ("PRO 6000", "5090", "5080", "5070", "B200", "GB200")):
        return "blackwell"
    if any(k in name for k in ("H100", "H200", "L40S", "L40", "4090", "4080")):
        return "fp8"
    return "int8"


def pick_versions(driver, comfy_ref, cuda):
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
    # Driver cũ hơn 570: vẫn thử cu128 nhưng cảnh báo rõ.
    if driver:
        log(f"CẢNH BÁO: driver {driver} cũ. Khuyến nghị driver >=570 (cu128) "
            "hoặc >=580 (cu130). Card Blackwell bắt buộc driver >=570.")
    return comfy_ref or "v0.35.0", cuda or "cu128"


def model_files(profile: str, with_2step: bool):
    files = list(PROFILES[profile])
    if with_2step:
        files.append(ADAPTER_2STEP)
    return files


def preflight(root: Path, profile: str, with_2step: bool, args) -> dict:
    info = {}
    py = sys.version_info
    log(f"Python {py.major}.{py.minor}.{py.micro} | thư mục cài: {root} | profile: {profile}")
    if not (3, 10) <= (py.major, py.minor) <= (3, 14):
        log("CẢNH BÁO: ComfyUI khuyến nghị Python 3.10-3.14, tốt nhất 3.12.")
    gpu = gpu_info()
    info["gpu"] = gpu
    if gpu:
        log(f"GPU: {gpu['name']} | VRAM {gpu['vram_gb']:.0f} GB | driver {gpu['driver']}")
        if gpu["vram_gb"] < 32:
            log("CẢNH BÁO: VRAM dưới 32GB. Peak đã biết ~29GB trên RTX 5090; "
                "card nhỏ hơn sẽ offload nặng hoặc OOM. Gói này thiết kế cho >=32GB.")
            if gpu["vram_gb"] < 24 and not args.allow_small_vram:
                raise SystemExit("VRAM dưới 24GB, dừng. Muốn thử bất chấp: --allow-small-vram")
    elif not args.skip_gpu_check:
        raise SystemExit(
            "Không thấy GPU NVIDIA (nvidia-smi). Kiểm tra máy đã gắn GPU và driver. "
            "Muốn tải model trước không cần GPU: thêm --skip-gpu-check")
    else:
        log("Bỏ qua kiểm tra GPU (--skip-gpu-check).")

    root.mkdir(parents=True, exist_ok=True)
    files = model_files(profile, with_2step)
    total_gb = sum(s for *_, s in files)
    have_gb = sum((root / "ComfyUI" / "models" / rel).stat().st_size
                  for _, _, rel, _ in files
                  if (root / "ComfyUI" / "models" / rel).is_file()) / 1e9
    free_gb = shutil.disk_usage(root).free / 1e9
    need_gb = max(0.0, total_gb - have_gb) + 15.0  # model thiếu + torch/ComfyUI/cache
    info.update({"free_gb": round(free_gb, 1), "need_gb": round(need_gb, 1),
                 "model_total_gb": round(total_gb, 1)})
    log(f"Đĩa trống: {free_gb:.1f} GB | ước tính cần thêm: ~{need_gb:.1f} GB "
        f"(model {total_gb:.1f} GB, đã có {have_gb:.1f} GB)")
    if free_gb < need_gb and not args.ignore_disk:
        raise SystemExit(
            f"Đĩa trống không đủ ({free_gb:.1f} GB < ~{need_gb:.1f} GB). "
            "Dừng trước khi tải dở. Nếu chắc chắn đủ: --ignore-disk")
    return info


def ensure_venv(root: Path) -> Path:
    venv_python = root / ".venv" / "bin" / "python"
    if not venv_python.exists():
        log("Tạo virtualenv .venv ...")
        run([sys.executable, "-m", "venv", str(root / ".venv")])
    run([venv_python, "-m", "pip", "install", "--upgrade", "pip", "--quiet"])
    run([venv_python, "-m", "pip", "install", "--quiet", "huggingface_hub>=0.34"])
    return venv_python


def verify_hf_files(venv_python: Path, files) -> None:
    entries = [(repo, path) for repo, path, _, _ in files]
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
    log("Kiểm tra file model trên Hugging Face trước khi tải nặng ...")
    if subprocess.run([str(venv_python), "-c", code], text=True).returncode != 0:
        raise SystemExit(
            "Không thấy đủ file trên Hugging Face (xem log trên). File có thể đã "
            "đổi tên/di chuyển — báo lại để cập nhật gói, đừng tự tải weights 126GB.")


def ensure_comfyui(root: Path, ref: str) -> Path:
    comfy = root / "ComfyUI"
    if (comfy / "main.py").exists():
        log(f"ComfyUI đã có tại {comfy}")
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
        (root / f"ComfyUI-{ref.lstrip('v')}").rename(comfy)
        zip_path.unlink(missing_ok=True)
    return comfy


def ensure_piflow(venv_python: Path, comfy: Path) -> None:
    dest = comfy / "custom_nodes" / "ComfyUI-piFlow"
    if dest.is_dir():
        log(f"ComfyUI-piFlow đã có tại {dest}")
    elif shutil.which("git"):
        run(["git", "clone", "--depth", "1", PIFLOW_REPO, str(dest)])
    else:
        raise SystemExit("Không có git để clone ComfyUI-piFlow. Cài git rồi chạy lại.")
    req = dest / "requirements.txt"
    if req.is_file():
        run([venv_python, "-m", "pip", "install", "-r", str(req)])


def install_python_deps(venv_python: Path, comfy: Path, cuda: str) -> None:
    log(f"Cài PyTorch ({cuda}) — tải vài GB, chờ một lúc ...")
    run([venv_python, "-m", "pip", "install", "torch", "torchvision", "torchaudio",
         "--extra-index-url", f"https://download.pytorch.org/whl/{cuda}"])
    run([venv_python, "-m", "pip", "install", "-r", str(comfy / "requirements.txt")])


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
        cap = info.get("capability") or [0, 0]
        if cap[0] >= 12 and "sm_120" not in str(info.get("arch_list")):
            log("CẢNH BÁO: torch build chưa có kernel sm_120 cho Blackwell, render sẽ lỗi. "
                "Cần driver >=580 + cu130.")
    elif not skip_gpu:
        raise SystemExit(
            "PyTorch không thấy CUDA. Thường do driver cũ hơn bản CUDA của torch: "
            "driver >=580 dùng cu130, driver 570-579 dùng --cuda cu128 --comfy-ref v0.35.0.")
    return info


def download_models(venv_python: Path, root: Path, comfy: Path, files, force: bool):
    models_dir = comfy / "models"
    staging = root / "_hf_downloads"
    results = []
    for repo, repo_path, rel, size_gb in files:
        dest = models_dir / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        if dest.is_file() and dest.stat().st_size >= size_gb * 1e9 * 0.98 and not force:
            log(f"Đã có, bỏ qua: {rel} ({dest.stat().st_size / 1e9:.2f} GB)")
            results.append({"file": rel, "gb": round(dest.stat().st_size / 1e9, 2),
                            "skipped": True})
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
            log(f"Tải lỗi lần {attempt}/3, thử lại sau 10 giây (resume file dở) ...")
            time.sleep(10)
        else:
            raise SystemExit(f"Tải thất bại sau 3 lần: {repo_path}. Chạy lại để resume.")
        got_gb = downloaded.stat().st_size / 1e9
        if got_gb < size_gb * 0.95:
            raise SystemExit(f"File thiếu dung lượng: {repo_path} chỉ {got_gb:.2f} GB. "
                             "Chạy lại để tải tiếp.")
        shutil.move(str(downloaded), str(dest))
        log(f"Xong: ComfyUI/models/{rel} ({got_gb:.2f} GB)")
        results.append({"file": rel, "gb": round(got_gb, 2), "skipped": False})
    return results


def server_ready(port: int) -> bool:
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/system_stats",
                                    timeout=3) as resp:
            return resp.status == 200
    except Exception:  # noqa: BLE001
        return False


def start_comfyui(venv_python: Path, comfy: Path, root: Path, port: int) -> None:
    if server_ready(port):
        log(f"ComfyUI đã chạy tại http://127.0.0.1:{port}, không khởi động thêm.")
        return
    # Chỉ nghe 127.0.0.1: ComfyUI không có xác thực, đừng mở ra internet.
    cmd = [str(venv_python), "main.py", "--listen", "127.0.0.1", "--port", str(port)]
    log_path = root / "comfyui.log"
    log_file = open(log_path, "ab")  # noqa: SIM115
    proc = subprocess.Popen(cmd, cwd=comfy, stdout=log_file,
                            stderr=subprocess.STDOUT, start_new_session=True)
    (root / "comfyui.pid").write_text(str(proc.pid), encoding="utf-8")
    log(f"Đã khởi động ComfyUI (PID {proc.pid}), log: {log_path}")
    for _ in range(90):
        if proc.poll() is not None:
            tail = log_path.read_bytes()[-3000:].decode(errors="replace")
            raise SystemExit(f"ComfyUI thoát sớm. Cuối log:\n{tail}")
        if server_ready(port):
            log(f"ComfyUI sẵn sàng tại http://127.0.0.1:{port}. "
                "Render bằng run_queue.py; muốn xem giao diện thì dùng SSH tunnel.")
            return
        time.sleep(2)
    raise SystemExit("ComfyUI chưa phản hồi sau 3 phút, xem comfyui.log.")


# ---------------------------------------------------------------------------
# Dựng graph API (đúng workflow đã chạy thật trên molab)
# ---------------------------------------------------------------------------

def http_json(url: str, payload=None, timeout: int = 30) -> dict:
    data = json.dumps(payload).encode() if payload is not None else None
    req = urllib.request.Request(
        url, data=data,
        headers={"Content-Type": "application/json"} if data else {})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode())


def node_info(port: int, class_type: str) -> dict:
    try:
        return http_json(
            f"http://127.0.0.1:{port}/object_info/{urllib.parse.quote(class_type)}",
            timeout=15).get(class_type, {})
    except Exception:  # noqa: BLE001
        return {}


def fill_defaults(port: int, class_type: str, overrides: dict) -> dict:
    """Điền input bắt buộc theo /object_info thật rồi ghi đè overrides."""
    info = node_info(port, class_type)
    if not info:
        raise SystemExit(f"ComfyUI thiếu node {class_type}. Cập nhật ComfyUI rồi chạy lại.")
    inputs = {}
    required = info.get("input", {}).get("required", {})
    optional = info.get("input", {}).get("optional", {})
    for name, spec in required.items():
        kind = spec[0] if isinstance(spec, (list, tuple)) and spec else None
        opts = spec[1] if isinstance(spec, (list, tuple)) and len(spec) > 1 else {}
        if isinstance(kind, list):
            inputs[name] = (opts or {}).get("default", kind[0] if kind else None)
        elif kind in ("INT", "FLOAT", "STRING", "BOOLEAN"):
            inputs[name] = (opts or {}).get("default", 0 if kind != "STRING" else "")
    for key, value in overrides.items():
        if key in required or key in optional:
            inputs[key] = value
        else:
            match = [n for n in list(required) + list(optional)
                     if key.replace("_", "") in n.replace("_", "")
                     or n.replace("_", "") in key.replace("_", "")]
            if match:
                inputs[match[0]] = value
            else:
                log(f"CẢNH BÁO: node {class_type} không có input '{key}', bỏ qua. "
                    f"Inputs: {sorted(required)}")
    return inputs


def upload_image(port: int, path: Path) -> str:
    if not path.is_file():
        raise SystemExit(f"Không thấy ảnh: {path}")
    boundary = uuid.uuid4().hex
    mime = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
    body = b"".join([
        f"--{boundary}\r\n".encode(),
        f'Content-Disposition: form-data; name="image"; filename="{path.name}"\r\n'.encode(),
        f"Content-Type: {mime}\r\n\r\n".encode(),
        path.read_bytes(),
        f"\r\n--{boundary}\r\n".encode(),
        b'Content-Disposition: form-data; name="overwrite"\r\n\r\ntrue\r\n',
        f"--{boundary}--\r\n".encode(),
    ])
    req = urllib.request.Request(
        f"http://127.0.0.1:{port}/upload/image", data=body,
        headers={"Content-Type": f"multipart/form-data; boundary={boundary}"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        result = json.loads(resp.read().decode())
    name = result.get("name", path.name)
    sub = result.get("subfolder", "")
    return f"{sub}/{name}" if sub else name


def all_node_classes(port: int) -> dict:
    try:
        return http_json(f"http://127.0.0.1:{port}/object_info", timeout=60)
    except Exception as exc:  # noqa: BLE001
        log(f"CẢNH BÁO: không đọc được /object_info đầy đủ: {exc}")
        return {}


def find_adapter_node(port: int, steps: int = 4) -> str:
    classes = all_node_classes(port)
    cands = [n for n in classes
             if any(k in n.lower() for k in ("lakon", "pi-h3", "pih3", "pi_h3"))]
    log(f"Node pi-H3/Lakon tìm thấy: {cands}")
    for name in cands:
        if ADAPTER_FILES[steps] in json.dumps(classes[name]):
            return name
    for name in cands:
        if "adapter" in name.lower():
            return name
    raise SystemExit(f"Không thấy node nạp adapter pi-H3 (thấy: {cands}). "
                     "ComfyUI-piFlow chưa nạp được; xem comfyui.log.")


def adapter_inputs(port: int, cls: str, model_link, steps: int = 4) -> dict:
    info = node_info(port, cls)
    inputs = fill_defaults(port, cls, {})
    for name, spec in {**info.get("input", {}).get("required", {}),
                       **info.get("input", {}).get("optional", {})}.items():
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
    return inputs


def sparse_inputs(port: int, cls: str, model_link) -> dict:
    """BlockSparseAttention tích hợp, selection='spark-attn' format phẳng."""
    info = node_info(port, cls)
    inputs = fill_defaults(port, cls, {})
    for name, spec in {**info.get("input", {}).get("required", {}),
                       **info.get("input", {}).get("optional", {})}.items():
        kind = spec[0] if isinstance(spec, (list, tuple)) and spec else None
        opts = spec[1] if isinstance(spec, (list, tuple)) and len(spec) > 1 else {}
        if kind == "MODEL" or name == "model":
            inputs[name] = model_link
        elif name == "selection":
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
            # keep_percent=20 là cấu hình đã đo thật trên molab.
            if "selection.keep_percent" in inputs:
                inputs["selection.keep_percent"] = 20.0
        elif name == "method":
            inputs[name] = "spark-attn"
        elif name == "sink_conditioning":
            inputs[name] = "exact_kv_and_rows"
        elif name == "verbose":
            inputs[name] = True
    return inputs


def build_graph(port: int, *, prompt: str, seed: int, width: int, height: int,
                length: int, fps: float, first_image: str | None,
                last_image: str | None, filename_prefix: str,
                sparse: bool = True, steps: int = 4) -> dict:
    """pi-H3 1.5 DWD 4-step i2v: UNET -> adapter -> sigma shift 12/3 ->
    spark-attn -> pi-Flow Scheduler -> euler -> DWD Decode + audio VAE."""
    if height % 32 != 0:
        raise SystemExit(f"Chiều cao {height} không chia hết cho 32 "
                         "(gây trôi dọc/wrap, đã đo 2026-12-21).")
    graph = {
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
        log("CẢNH BÁO: không có BlockSparseAttention, chạy dense (chậm hơn).")

    cond_overrides = {"clip": ["2", 0], "vae": ["3", 0], "prompt": prompt,
                      "width": width, "height": height, "length": length}
    if first_image:
        graph[str(nid)] = {"class_type": "LoadImage",
                           "inputs": {"image": first_image}}
        cond_overrides["first_frame"] = [str(nid), 0]
        nid += 1
    if last_image:
        graph[str(nid)] = {"class_type": "LoadImage",
                           "inputs": {"image": last_image}}
        cond_overrides["last_frame"] = [str(nid), 0]
        nid += 1
    cond_id = str(nid)
    graph[cond_id] = {"class_type": "MiniMaxH3ImageToVideo",
                      "inputs": fill_defaults(port, "MiniMaxH3ImageToVideo",
                                              cond_overrides)}
    nid += 1

    noise_id, guider_id, sel_id, sched_id, samp_id = (str(nid + i) for i in range(5))
    graph[noise_id] = {"class_type": "RandomNoise", "inputs": {"noise_seed": seed}}
    graph[guider_id] = {"class_type": "BasicGuider",
                        "inputs": {"model": model_link, "conditioning": [cond_id, 0]}}
    graph[sel_id] = {"class_type": "KSamplerSelect",
                     "inputs": {"sampler_name": "euler"}}
    sched_cls = None
    for cand in ("pi-Flow Scheduler", "PiFlowScheduler", "piFlow Scheduler"):
        if node_info(port, cand):
            sched_cls = cand
            break
    if not sched_cls:
        hits = [n for n in all_node_classes(port)
                if "scheduler" in n.lower() and ("pi" in n.lower() or "flow" in n.lower())]
        sched_cls = hits[0] if hits else None
    if not sched_cls:
        raise SystemExit("Không thấy pi-Flow Scheduler; ComfyUI-piFlow chưa nạp.")
    graph[sched_id] = {"class_type": sched_cls,
                       "inputs": fill_defaults(
                           port, sched_cls,
                           {"model": model_link, "steps": steps, "min_raw_t": 0.0,
                            "max_raw_t": 1.0, "final_step_size_scale": 0.5})}
    graph[samp_id] = {"class_type": "SamplerCustomAdvanced",
                      "inputs": {"noise": [noise_id, 0], "guider": [guider_id, 0],
                                 "sampler": [sel_id, 0], "sigmas": [sched_id, 0],
                                 "latent_image": [cond_id, 1]}}
    nid += 5
    dwd_cls = None
    for cand in ("DWD Decode", "DWDDecode"):
        if node_info(port, cand):
            dwd_cls = cand
            break
    if not dwd_cls:
        hits = [n for n in all_node_classes(port) if "dwd" in n.lower()]
        dwd_cls = hits[0] if hits else None
    if not dwd_cls:
        raise SystemExit("Không thấy DWD Decode; ComfyUI-piFlow chưa nạp.")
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
                                                 "fps": float(fps)})}
    graph[save_id] = {"class_type": "SaveVideo",
                      "inputs": {"video": [create_id, 0],
                                 "filename_prefix": filename_prefix,
                                 "format": "auto", "codec": "auto"}}
    return graph


def generate_one(port: int, graph: dict, out_dir: Path, label: str,
                 timeout_min: int) -> tuple[Path, float]:
    client_id = uuid.uuid4().hex
    submitted = http_json(f"http://127.0.0.1:{port}/prompt",
                          {"prompt": graph, "client_id": client_id})
    prompt_id = submitted.get("prompt_id")
    if not prompt_id:
        raise SystemExit(f"ComfyUI không nhận graph: {submitted}")
    log(f"Đã gửi render {label} (prompt_id {prompt_id}), đang chờ ...")
    started = time.time()
    while time.time() - started < timeout_min * 60:
        time.sleep(5)
        entry = http_json(f"http://127.0.0.1:{port}/history/{prompt_id}").get(prompt_id)
        if not entry:
            continue
        status = entry.get("status", {})
        if status.get("status_str") == "error":
            raise SystemExit("Render lỗi phía ComfyUI. Xem cuối comfyui.log. Chi tiết: "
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
                        elapsed = time.time() - started
                        log(f"Xong {label} sau {elapsed:.0f} giây: {dest}")
                        return dest, elapsed
        raise SystemExit("Render báo hoàn tất nhưng không thấy file video.")
    raise SystemExit(f"Render {label} quá {timeout_min} phút chưa xong.")


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Cài ComfyUI + pi-H3 1.5 DWD 4-step + Spark trên máy Linux thuê")
    parser.add_argument("--root", default=os.environ.get(
        "PIH3_ROOT", str(Path(__file__).resolve().parent / "pih3_workspace")))
    parser.add_argument("--profile", default="auto",
                        choices=["auto", "blackwell", "fp8", "int8"])
    parser.add_argument("--comfy-ref", default=None)
    parser.add_argument("--cuda", default=None, choices=["cu128", "cu130"])
    parser.add_argument("--check-only", action="store_true")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--skip-gpu-check", action="store_true")
    parser.add_argument("--allow-small-vram", action="store_true")
    parser.add_argument("--skip-install", action="store_true")
    parser.add_argument("--skip-download", action="store_true")
    parser.add_argument("--force-download", action="store_true")
    parser.add_argument("--with-2step", action="store_true")
    parser.add_argument("--ignore-disk", action="store_true")
    parser.add_argument("--start", action="store_true")
    parser.add_argument("--port", type=int, default=8188)
    args = parser.parse_args()

    root = Path(args.root).expanduser().resolve()
    gpu = gpu_info()
    profile = pick_profile(gpu["name"] if gpu else None, args.profile)
    set_files(profile)
    comfy_ref, cuda = pick_versions(gpu["driver"] if gpu else None,
                                    args.comfy_ref, args.cuda)
    files = model_files(profile, args.with_2step)
    total_gb = sum(s for *_, s in files)
    log(f"Kế hoạch: profile {profile} | ComfyUI {comfy_ref} + PyTorch {cuda} | "
        f"{len(files)} file model ({total_gb:.1f} GB), không cần token")
    for repo, repo_path, rel, size_gb in files:
        log(f"  - {repo}/{repo_path} -> ComfyUI/models/{rel} (~{size_gb:.2f} GB)")
    if args.dry_run:
        log("Dry-run: không cài/tải gì.")
        return 0
    state = preflight(root, profile, args.with_2step, args)
    state.update({"profile": profile, "comfy_ref": comfy_ref, "cuda": cuda,
                  "root": str(root), "base_file": BASE_FILE,
                  "encoder_file": ENCODER_FILE})
    venv_python = ensure_venv(root)
    verify_hf_files(venv_python, files)
    if args.check_only:
        log("Check-only xong.")
        return 0
    comfy = ensure_comfyui(root, comfy_ref)
    if not args.skip_install:
        install_python_deps(venv_python, comfy, cuda)
    ensure_piflow(venv_python, comfy)
    state["torch"] = verify_torch(venv_python, args.skip_gpu_check)
    if not args.skip_download:
        state["models"] = download_models(venv_python, root, comfy, files,
                                          args.force_download)
    (root / "setup_state.json").write_text(
        json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8")
    log("HOÀN TẤT CÀI ĐẶT. Render bằng: python3 run_queue.py queue/queue_mau.json")
    if args.start:
        start_comfyui(venv_python, comfy, root, args.port)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
