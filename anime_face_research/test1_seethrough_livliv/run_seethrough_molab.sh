#!/usr/bin/env bash
# See-through tren molab — chuan bi san 2026-12-22, CHUA chay, cho Steven chot.
# Yeu cau upstream: Python 3.12, PyTorch 2.8.0+cu128, VRAM ~12-16GB o 1280 (bf16),
# group offload ~10GB neu card 12GB. Model tai tu HF lan dau ~14GB tong
# (LayerDiff3D 9.5GB + Marigold 3.1GB + SAM body parsing 1.3GB).
set -euo pipefail

IMG="${1:-input_face_34view_1280.png}"   # anh goc nghieng 3/4 can tach
RES="${2:-1280}"                          # 768 de so sanh cung dieu kien voi HF, 1280 de lay chat luong that

if [ ! -d see-through ]; then
  git clone https://github.com/shitagaki-lab/see-through.git
fi
cd see-through
ln -sf common/assets assets || true

python3 -m venv .venv --system-site-packages 2>/dev/null || true
# shellcheck disable=SC1091
source .venv/bin/activate
python -c "import torch; print(torch.__version__, torch.cuda.is_available())"
pip install -r requirements.txt
# Cac tier tuy chon (detectron2/SAM2/mmdet) chi cai neu inference_psd bao thieu:
# pip install --no-build-isolation -r requirements-inference-annotators.txt
# pip install --no-build-isolation -r requirements-inference-sam2.txt
# pip install -r requirements-inference-mmdet.txt

mkdir -p workspace/input
cp "../${IMG}" workspace/input/
time python inference/scripts/inference_psd.py \
  --srcp "workspace/input/${IMG}" \
  --save_to_psd
echo "PSD nam trong: see-through/workspace/layerdiff_output/"
ls -lh workspace/layerdiff_output/
