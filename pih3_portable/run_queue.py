#!/usr/bin/env python3
"""Render hàng đợi shot pi-H3 tuần tự qua API ComfyUI, resume được.

Queue là file JSON (list, hoặc {"shots": [...]}) hoặc CSV. Mỗi shot:
  id          tên shot, dùng làm tên file output (bắt buộc, duy nhất)
  prompt      prompt H3 (bắt buộc)
  first_frame ảnh khóa đầu (đường dẫn tương đối so với file queue hoặc tuyệt đối)
  last_frame  ảnh khóa cuối (tùy chọn; node phải hỗ trợ, script tự dò input)
  seed        mặc định 101
  width/height mặc định 1152x640; height phải chia hết cho 32
  frames      số frame, mặc định 121 (lưới 17k+5 của H3: 121, 141, 181, 243...)
  fps         fps phát lại, mặc định 18 (không đổi thời gian render)
  steps       4 mặc định; 2 cần adapter 2-step (cài với --with-2step)
  sparse      true mặc định (Spark-Attn)

Shot đã có file output + bản ghi trong output/queue_state.json sẽ bị bỏ qua
khi chạy lại (resume). Muốn render lại một shot: xóa file output của nó
hoặc chạy với --force. Log từng shot ghi vào output/queue_log.jsonl kèm
thời gian render, seed, độ phân giải, fps theo quy định báo cáo của Steven.

Ví dụ:
  python3 run_queue.py queue/queue_mau.json --dry-run
  python3 run_queue.py queue/queue_cua_toi.json
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import setup_pih3 as core  # noqa: E402

DEFAULTS = {"seed": 101, "width": 1152, "height": 640, "frames": 121,
            "fps": 18, "steps": 4, "sparse": True}


def load_queue(path: Path) -> list[dict]:
    if path.suffix.lower() == ".csv":
        with path.open(newline="", encoding="utf-8-sig") as fh:
            rows = list(csv.DictReader(fh))
        shots = []
        for row in rows:
            shot = {k.strip(): (v.strip() if isinstance(v, str) else v)
                    for k, v in row.items() if k and v not in (None, "")}
            for key in ("seed", "width", "height", "frames", "steps"):
                if key in shot:
                    shot[key] = int(shot[key])
            if "fps" in shot:
                shot["fps"] = float(shot["fps"])
            if "sparse" in shot:
                shot["sparse"] = str(shot["sparse"]).lower() in ("1", "true", "yes")
            shots.append(shot)
        return shots
    data = json.loads(path.read_text(encoding="utf-8"))
    if isinstance(data, dict):
        data = data.get("shots", [])
    if not isinstance(data, list):
        raise SystemExit("Queue JSON phải là list hoặc {\"shots\": [...]}.")
    return data


def validate(shots: list[dict], queue_dir: Path) -> list[dict]:
    seen = set()
    out = []
    for i, raw in enumerate(shots):
        shot = {**DEFAULTS, **raw}
        sid = str(shot.get("id") or f"shot{i + 1:03d}")
        if sid in seen:
            raise SystemExit(f"Trùng id shot: {sid}")
        seen.add(sid)
        shot["id"] = sid
        if not shot.get("prompt"):
            raise SystemExit(f"Shot {sid}: thiếu prompt.")
        if int(shot["height"]) % 32 != 0:
            raise SystemExit(
                f"Shot {sid}: height {shot['height']} không chia hết cho 32 "
                "(gây trôi dọc/wrap). Ví dụ đúng: 640, 768, 544, 480.")
        if int(shot["width"]) % 32 != 0:
            core.log(f"CẢNH BÁO shot {sid}: width {shot['width']} không chia hết "
                     "cho 32, nên dùng 1152/1344/960/832.")
        frames = int(shot["frames"])
        # 121 là preset đã chạy thật trên molab; lưới latent H3 là 17k+5
        # (141, 243, 481...). Ngoài hai dạng này thì cảnh báo.
        if frames != 121 and (frames - 5) % 17 != 0:
            core.log(f"CẢNH BÁO shot {sid}: frames {frames} ngoài lưới 17k+5 của H3 "
                     "(141, 243, 481) và khác preset 121; model có thể tự snap.")
        for key in ("first_frame", "last_frame"):
            if shot.get(key):
                p = Path(shot[key]).expanduser()
                if not p.is_absolute():
                    p = (queue_dir / p).resolve()
                shot[key] = str(p)
        out.append(shot)
    return out


def main() -> int:
    parser = argparse.ArgumentParser(description="Render hàng đợi shot pi-H3")
    parser.add_argument("queue", help="File queue .json hoặc .csv")
    parser.add_argument("--root", default=str(
        Path(__file__).resolve().parent / "pih3_workspace"))
    parser.add_argument("--out", default=None, help="Thư mục output (mặc định <root>/output)")
    parser.add_argument("--port", type=int, default=8188)
    parser.add_argument("--dry-run", action="store_true",
                        help="Chỉ kiểm tra queue và in kế hoạch, không render")
    parser.add_argument("--force", action="store_true",
                        help="Render lại cả shot đã xong")
    parser.add_argument("--timeout-min", type=int, default=30)
    parser.add_argument("--no-start", action="store_true",
                        help="Không tự khởi động ComfyUI nếu chưa chạy")
    args = parser.parse_args()

    queue_path = Path(args.queue).expanduser().resolve()
    if not queue_path.is_file():
        raise SystemExit(f"Không thấy file queue: {queue_path}")
    shots = validate(load_queue(queue_path), queue_path.parent)
    root = Path(args.root).expanduser().resolve()
    out_dir = Path(args.out).expanduser().resolve() if args.out else root / "output"
    out_dir.mkdir(parents=True, exist_ok=True)
    state_path = out_dir / "queue_state.json"
    state = {}
    if state_path.is_file():
        try:
            state = json.loads(state_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            core.log("CẢNH BÁO: queue_state.json hỏng, bắt đầu lại từ đầu.")
            state = {}

    # Profile/model file theo lần cài gần nhất.
    setup_state = root / "setup_state.json"
    if setup_state.is_file():
        profile = json.loads(setup_state.read_text(encoding="utf-8")).get("profile")
        if profile in core.PROFILES:
            core.set_files(profile)
            core.log(f"Profile từ lần cài: {profile} | base {core.BASE_FILE} | "
                     f"encoder {core.ENCODER_FILE}")
    elif not args.dry_run:
        core.log("CẢNH BÁO: chưa thấy setup_state.json, dùng profile blackwell mặc định. "
                 "Đã chạy install.sh chưa?")

    todo, skipped = [], []
    for shot in shots:
        done_file = state.get(shot["id"], {}).get("file")
        if (not args.force and done_file and Path(done_file).is_file()):
            skipped.append(shot["id"])
        else:
            todo.append(shot)
    core.log(f"Queue {queue_path.name}: {len(shots)} shot | bỏ qua đã xong: "
             f"{len(skipped)} {skipped} | sẽ render: {len(todo)}")
    for shot in todo:
        core.log(f"  - {shot['id']}: {shot['width']}x{shot['height']} | "
                 f"{shot['frames']} frame @{shot['fps']}fps "
                 f"({shot['frames'] / float(shot['fps']):.2f}s video) | "
                 f"steps {shot['steps']} | seed {shot['seed']} | "
                 f"first={Path(shot['first_frame']).name if shot.get('first_frame') else '-'} "
                 f"last={Path(shot['last_frame']).name if shot.get('last_frame') else '-'}")
    if args.dry_run:
        missing = [s["id"] for s in todo
                   for k in ("first_frame", "last_frame")
                   if s.get(k) and not Path(s[k]).is_file()]
        if missing:
            core.log(f"CẢNH BÁO dry-run: thiếu file ảnh khóa cho shot: {missing}")
        core.log("Dry-run xong: queue hợp lệ, không render gì.")
        return 0
    if not todo:
        core.log("Không có shot nào cần render.")
        return 0

    if not core.server_ready(args.port):
        if args.no_start:
            raise SystemExit(f"ComfyUI chưa chạy ở 127.0.0.1:{args.port} (--no-start).")
        venv_python = root / ".venv" / "bin" / "python"
        comfy = root / "ComfyUI"
        if not venv_python.exists() or not (comfy / "main.py").exists():
            raise SystemExit("Chưa cài xong (thiếu .venv hoặc ComfyUI). "
                             "Chạy bash install.sh trước.")
        core.start_comfyui(venv_python, comfy, root, args.port)

    log_path = out_dir / "queue_log.jsonl"
    total_started = time.time()
    for idx, shot in enumerate(todo, 1):
        core.log(f"[{idx}/{len(todo)}] Render {shot['id']} ...")
        first_name = (core.upload_image(args.port, Path(shot["first_frame"]))
                      if shot.get("first_frame") else None)
        last_name = (core.upload_image(args.port, Path(shot["last_frame"]))
                     if shot.get("last_frame") else None)
        graph = core.build_graph(
            args.port, prompt=shot["prompt"], seed=int(shot["seed"]),
            width=int(shot["width"]), height=int(shot["height"]),
            length=int(shot["frames"]), fps=float(shot["fps"]),
            first_image=first_name, last_image=last_name,
            filename_prefix=shot["id"], sparse=bool(shot["sparse"]),
            steps=int(shot["steps"]))
        (out_dir / f"{shot['id']}_graph_api.json").write_text(
            json.dumps(graph, ensure_ascii=False, indent=2), encoding="utf-8")
        dest, elapsed = core.generate_one(args.port, graph, out_dir, shot["id"],
                                          args.timeout_min)
        record = {"id": shot["id"], "file": str(dest), "seed": int(shot["seed"]),
                  "width": int(shot["width"]), "height": int(shot["height"]),
                  "frames": int(shot["frames"]), "fps": float(shot["fps"]),
                  "steps": int(shot["steps"]),
                  "render_seconds": round(elapsed, 1),
                  "finished_at": time.strftime("%Y-%m-%dT%H:%M:%S%z")}
        state[shot["id"]] = record
        state_path.write_text(json.dumps(state, ensure_ascii=False, indent=2),
                              encoding="utf-8")
        with log_path.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(record, ensure_ascii=False) + "\n")
        core.log(f"Xong {shot['id']}: {shot['width']}x{shot['height']} | "
                 f"{shot['fps']}fps | seed {shot['seed']} | render {elapsed:.1f}s | {dest}")
    core.log(f"HOÀN TẤT {len(todo)} shot trong {time.time() - total_started:.0f} giây. "
             f"Tải clip về máy ngay (máy thuê có thể bị thu hồi). Output: {out_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
