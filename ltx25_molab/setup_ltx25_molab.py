#!/usr/bin/env python3
"""
Cài ComfyUI + tải 5 file LTX-2.5 Distilled INT8 cho molab (Marimo).

Mặc định:
- ComfyUI v0.49.0 + PyTorch cu130 nếu driver NVIDIA >= 580.
- Tự hạ xuống ComfyUI v0.35.0 + PyTorch cu128 nếu driver 570-579
  (v0.35 vẫn có template LTX-2.5 native, cần >= v0.32.0).
- Chỉ tải đúng 5 file INT8 (~39,7 GB), KHÔNG tải prompt enhancer.
  Trong template LTX-2.5 nhớ tắt "Prompt Enhance".
- Token Hugging Face đọc từ biến môi trường HF_TOKEN (repo gated).
  Script không in token ra log.

Chạy trong molab bằng một cell marimo (marimo không có lệnh "!"):
    import os, subprocess, sys
    env = dict(os.environ, HF_TOKEN=hf_token.value)
    subprocess.run([sys.executable, "setup_ltx25_molab.py", "--start"],
                   env=env, check=True)

Chạy thử không tải gì:  python setup_ltx25_molab.py --dry-run
Chỉ kiểm tra máy:       python setup_ltx25_molab.py --check-only
"""

from __future__ import annotations

import argparse
import getpass
import json
import os
import shutil
import subprocess
import sys
import time
import urllib.request
import zipfile
from pathlib import Path

REPO_ID = "Lightricks/LTX-2.5"
COMFY_REPO = "https://github.com/Comfy-Org/ComfyUI.git"

# (đường dẫn trong repo HF = đường dẫn đích dưới ComfyUI/models/, dung lượng GB xấp xỉ)
MODEL_FILES = [
    ("diffusion_models/ltx-2.5-22b-distilled-transformer-comfy-int8-convrot.safetensors", 21.50),
    ("text_encoders/gemma4-12b-with-proj-ltx-2.5-comfy-int8-convrot.safetensors", 15.37),
    ("vae/ltx-2.5-video-vae-bf16.safetensors", 1.47),
    ("vae/ltx-2.5-audio-vae-bf16.safetensors", 0.36),
    ("latent_upscale_models/ltx-2.5-latent-spatial-upscaler-x2-bf16-1.0.safetensors", 1.00),
]
TOTAL_MODEL_GB = sum(size for _, size in MODEL_FILES)  # ~39,7 GB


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
        # Driver chưa đủ cho cu130: dùng ComfyUI cũ hơn nhưng vẫn có LTX-2.5 native.
        return comfy_ref or "v0.35.0", cuda or "cu128"
    # Không rõ driver (máy không GPU / --skip-gpu-check): mặc định bản mới.
    return comfy_ref or "v0.49.0", cuda or "cu130"


def existing_model_bytes(models_dir: Path) -> int:
    total = 0
    for rel, _ in MODEL_FILES:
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
        if gpu["vram_gb"] < 30:
            log("CẢNH BÁO: VRAM dưới 32GB, LTX-2.5 sẽ phải offload nhiều.")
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
    have_gb = existing_model_bytes(root / "ComfyUI" / "models") / 1e9
    need_gb = max(0.0, TOTAL_MODEL_GB - have_gb) + 15.0  # model còn thiếu + torch/ComfyUI/cache
    info["free_gb"] = round(free_gb, 1)
    info["need_gb"] = round(need_gb, 1)
    log(f"Đĩa trống: {free_gb:.1f} GB | ước tính cần thêm: ~{need_gb:.1f} GB "
        f"(model {TOTAL_MODEL_GB:.1f} GB, đã có {have_gb:.1f} GB)")
    if free_gb < need_gb and not args.ignore_disk:
        raise SystemExit(
            f"Đĩa trống không đủ ({free_gb:.1f} GB < ~{need_gb:.1f} GB). "
            "Dừng trước khi tải dở. Nếu chắc chắn đủ, thêm --ignore-disk."
        )
    if free_gb < 100:
        log("Lưu ý: Lightricks khuyến nghị 100GB trống; bộ INT8 này nhẹ hơn nên ~60GB vẫn chạy được.")
    return info


def get_token(args: argparse.Namespace) -> str | None:
    token = os.environ.get("HF_TOKEN") or os.environ.get("HUGGING_FACE_HUB_TOKEN")
    if token:
        return token.strip()
    if args.check_only or args.dry_run:
        log("Chưa có HF_TOKEN (repo LTX-2.5 gated, sẽ cần token khi tải thật).")
        return None
    if sys.stdin.isatty():
        token = getpass.getpass("Dán Hugging Face read token (không hiện chữ): ").strip()
        return token or None
    raise SystemExit(
        "Thiếu HF_TOKEN. Vào huggingface.co/Lightricks/LTX-2.5 accept license, "
        "tạo read token, rồi đặt biến môi trường HF_TOKEN trước khi chạy script. "
        "Đừng ghi token cứng vào notebook nếu notebook được chia sẻ bằng link."
    )


def ensure_venv(root: Path) -> Path:
    venv_python = root / ".venv" / "bin" / "python"
    if not venv_python.exists():
        log("Tạo virtualenv .venv ...")
        run([sys.executable, "-m", "venv", str(root / ".venv")])
    run([str(venv_python), "-m", "pip", "install", "--upgrade", "pip", "--quiet"])
    return venv_python


def verify_hf_access(venv_python: Path, token: str | None) -> None:
    """Kiểm tra token + license + đúng 5 đường dẫn file TRƯỚC khi tải nặng."""
    if not token:
        return
    run([str(venv_python), "-m", "pip", "install", "--quiet", "huggingface_hub>=0.34"])
    code = (
        "import os, sys\n"
        "from huggingface_hub import HfApi\n"
        "api = HfApi(token=os.environ['HF_TOKEN'])\n"
        f"files = {[rel for rel, _ in MODEL_FILES]!r}\n"
        f"infos = api.get_paths_info({REPO_ID!r}, files, expand=True)\n"
        "found = {i.path: i.size for i in infos}\n"
        "missing = [f for f in files if f not in found]\n"
        "for f in files:\n"
        "    print(f, round(found.get(f, 0) / 1e9, 2), 'GB')\n"
        "sys.exit(2 if missing else 0)\n"
    )
    env = dict(os.environ, HF_TOKEN=token)
    log("Kiểm tra quyền truy cập repo gated + 5 file trên Hugging Face ...")
    result = subprocess.run([str(venv_python), "-c", code], env=env, text=True)
    if result.returncode != 0:
        raise SystemExit(
            "Không truy cập được đủ 5 file. Kiểm tra: (1) đã accept license tại "
            "huggingface.co/Lightricks/LTX-2.5 bằng đúng tài khoản của token, "
            "(2) token là read token còn hạn."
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
    run([str(venv_python), "-m", "pip", "install", "--quiet", "huggingface_hub>=0.34"])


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


def download_models(venv_python: Path, comfy: Path, token: str | None,
                    force: bool) -> list[dict]:
    models_dir = comfy / "models"
    results = []
    for rel, size_gb in MODEL_FILES:
        dest = models_dir / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        if dest.is_file() and dest.stat().st_size >= size_gb * 1e9 * 0.98 and not force:
            log(f"Đã có, bỏ qua: {rel} ({dest.stat().st_size / 1e9:.2f} GB)")
            results.append({"file": rel, "gb": round(dest.stat().st_size / 1e9, 2), "skipped": True})
            continue
        log(f"Tải {rel} (~{size_gb:.2f} GB) ...")
        code = (
            "import os\n"
            "from huggingface_hub import hf_hub_download\n"
            f"print(hf_hub_download({REPO_ID!r}, {rel!r}, "
            f"local_dir={str(models_dir)!r}, token=os.environ.get('HF_TOKEN')))\n"
        )
        env = dict(os.environ)
        if token:
            env["HF_TOKEN"] = token
        for attempt in range(1, 4):
            result = subprocess.run([str(venv_python), "-c", code], env=env, text=True)
            if result.returncode == 0 and dest.is_file():
                break
            log(f"Tải lỗi lần {attempt}/3, thử lại sau 10 giây (file dở sẽ được resume) ...")
            time.sleep(10)
        else:
            raise SystemExit(f"Tải thất bại sau 3 lần: {rel}. Chạy lại script để resume.")
        got_gb = dest.stat().st_size / 1e9
        log(f"Xong: {rel} ({got_gb:.2f} GB)")
        if got_gb < size_gb * 0.95:
            raise SystemExit(f"File có vẻ thiếu dung lượng: {rel} chỉ {got_gb:.2f} GB. Chạy lại để tải tiếp.")
        results.append({"file": rel, "gb": round(got_gb, 2), "skipped": False})
    return results


def start_comfyui(venv_python: Path, comfy: Path, root: Path,
                  port: int, listen: str) -> None:
    log_path = root / "comfyui.log"
    log_file = open(log_path, "ab")
    proc = subprocess.Popen(
        [str(venv_python), "main.py", "--listen", listen, "--port", str(port)],
        cwd=comfy, stdout=log_file, stderr=subprocess.STDOUT,
        start_new_session=True,
    )
    log(f"Đã khởi động ComfyUI (PID {proc.pid}), log: {log_path}")
    url = f"http://127.0.0.1:{port}/system_stats"
    for _ in range(60):
        if proc.poll() is not None:
            tail = log_path.read_bytes()[-3000:].decode(errors="replace")
            raise SystemExit(f"ComfyUI thoát sớm. Cuối log:\n{tail}")
        try:
            with urllib.request.urlopen(url, timeout=3) as resp:
                if resp.status == 200:
                    log(f"ComfyUI sẵn sàng tại http://127.0.0.1:{port} (trong molab).")
                    log("Nếu molab không forward cổng ra ngoài, dùng API từ cell notebook "
                        "hoặc tunnel riêng — đừng mở --listen 0.0.0.0 khi chưa có mật khẩu.")
                    return
        except Exception:  # noqa: BLE001
            time.sleep(2)
    log("ComfyUI chưa phản hồi sau 2 phút, xem comfyui.log để biết thêm.")


def main() -> int:
    parser = argparse.ArgumentParser(description="Cài ComfyUI + LTX-2.5 INT8 cho molab")
    parser.add_argument("--root", default=os.environ.get("LTX_ROOT", "ltx25_workspace"),
                        help="Thư mục cài (mặc định ./ltx25_workspace)")
    parser.add_argument("--comfy-ref", default=None, help="Tag ComfyUI, vd v0.49.0 (mặc định tự chọn theo driver)")
    parser.add_argument("--cuda", default=None, choices=["cu128", "cu130"],
                        help="Bản PyTorch CUDA (mặc định tự chọn theo driver)")
    parser.add_argument("--check-only", action="store_true", help="Chỉ kiểm tra máy/đĩa/token rồi dừng")
    parser.add_argument("--dry-run", action="store_true", help="In kế hoạch, không cài/tải gì")
    parser.add_argument("--skip-gpu-check", action="store_true", help="Cho phép chạy khi không thấy GPU")
    parser.add_argument("--skip-install", action="store_true", help="Bỏ qua cài ComfyUI/PyTorch, chỉ tải model")
    parser.add_argument("--skip-download", action="store_true", help="Bỏ qua tải 5 file model")
    parser.add_argument("--force-download", action="store_true", help="Tải lại cả file đã đủ dung lượng")
    parser.add_argument("--update-comfy", action="store_true", help="Checkout ComfyUI về --comfy-ref nếu đã cài")
    parser.add_argument("--ignore-disk", action="store_true", help="Bỏ qua cảnh báo thiếu đĩa")
    parser.add_argument("--start", action="store_true", help="Khởi động ComfyUI sau khi cài xong")
    parser.add_argument("--port", type=int, default=8188)
    parser.add_argument("--listen", default="127.0.0.1",
                        help="Địa chỉ listen (mặc định 127.0.0.1 cho an toàn)")
    args = parser.parse_args()

    root = Path(args.root).expanduser().resolve()
    gpu = gpu_info()
    comfy_ref, cuda = pick_versions(gpu["driver"] if gpu else None, args.comfy_ref, args.cuda)
    log(f"Kế hoạch: ComfyUI {comfy_ref} + PyTorch {cuda} + 5 file INT8 ({TOTAL_MODEL_GB:.1f} GB)")
    for rel, size_gb in MODEL_FILES:
        log(f"  - ComfyUI/models/{rel} (~{size_gb:.2f} GB)")
    if args.dry_run:
        log("Dry-run: không cài/tải gì cả.")
        return 0

    state = preflight(root, args)
    state.update({"comfy_ref": comfy_ref, "cuda": cuda, "root": str(root)})
    token = get_token(args)

    venv_python = ensure_venv(root)
    verify_hf_access(venv_python, token)
    if args.check_only:
        log("Check-only xong: máy/đĩa/token đạt yêu cầu để cài thật.")
        return 0

    comfy = ensure_comfyui(root, comfy_ref, args.update_comfy)
    if not args.skip_install:
        install_python_deps(venv_python, comfy, cuda)
    state["torch"] = verify_torch(venv_python, args.skip_gpu_check)

    if not args.skip_download:
        state["models"] = download_models(venv_python, comfy, token, args.force_download)

    (root / "setup_state.json").write_text(
        json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8")
    log("HOÀN TẤT. Nhớ tắt Prompt Enhance trong template LTX-2.5 (chưa tải enhancer).")
    log("Setting gợi ý: Distilled INT8, 736x1280, 97 frame quét seed / 121 frame chốt, "
        "24fps, 8+3 bước, CFG 1. Render xong tải clip về ngay, session molab tối đa 12 giờ.")

    if args.start:
        start_comfyui(venv_python, comfy, root, args.port, args.listen)
    else:
        log(f"Chạy ComfyUI: cd {comfy} && {venv_python} main.py --listen 127.0.0.1 --port {args.port}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
