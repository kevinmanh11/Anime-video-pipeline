#!/usr/bin/env bash
# Cài pi-H3 portable một lệnh trên máy Linux thuê qua SSH.
# Dùng: bash install.sh [--profile auto|blackwell|fp8|int8] [--start]
# Idempotent: chạy lại bỏ qua phần đã xong, tải dở được resume.
set -euo pipefail
cd "$(dirname "$0")"

echo "=== pi-H3 portable: kiểm tra máy ==="
if ! command -v nvidia-smi >/dev/null 2>&1; then
  echo "LỖI: không có nvidia-smi. Máy chưa gắn GPU NVIDIA hoặc chưa cài driver." >&2
  echo "Kiểm tra lại loại máy đã thuê; muốn tải model trước không cần GPU:" >&2
  echo "  python3 setup_pih3.py --skip-gpu-check" >&2
  exit 1
fi
nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv,noheader || true

PY=""
for cand in python3.12 python3.11 python3.10 python3; do
  if command -v "$cand" >/dev/null 2>&1; then PY="$cand"; break; fi
done
if [ -z "$PY" ]; then
  echo "LỖI: không có python3. Cài Python 3.12 rồi chạy lại." >&2
  exit 1
fi
echo "Python: $($PY --version 2>&1) ($PY)"
if ! "$PY" -c "import venv" 2>/dev/null; then
  echo "LỖI: thiếu module venv. Trên Ubuntu/Debian: sudo apt install python3-venv" >&2
  exit 1
fi
command -v git >/dev/null 2>&1 || echo "CẢNH BÁO: không có git, sẽ tải ComfyUI dạng zip; ComfyUI-piFlow cần git."

echo "Đĩa trống tại thư mục này:"
df -h . | tail -1
echo "Cần khoảng 60-70 GB trống (model 42-54 GB tùy card + PyTorch/ComfyUI/cache)."

echo "=== Bắt đầu cài (setup_pih3.py) ==="
exec "$PY" setup_pih3.py "$@"
