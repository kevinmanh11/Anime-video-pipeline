#!/usr/bin/env python3
"""GNM Prediction Test A on anime faces.

Inputs (relative to this file):
  inputs/front.png
  inputs/view34.png
  inputs/clip_frames/frame_001.jpg ... frame_030.jpg
  (30 frames sampled every 4 frames from a 5 s, 24 fps clip)

Outputs:
  outputs/results.json
  outputs/openxr_curves.csv
  outputs/overlay_front.jpg
  outputs/overlay_view34.jpg
  outputs/overlay_clip_sheet.jpg
  outputs/gnm_test_a_outputs.zip
"""

from __future__ import annotations

import csv
import gc
import json
import resource
import time
import traceback
import zipfile
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent
INPUTS = ROOT / "inputs"
OUTPUTS = ROOT / "outputs"
OUTPUTS.mkdir(parents=True, exist_ok=True)

# Manual square-ish face crops, used only if the official detector / ROI path
# fails on anime. Coordinates are x0, y0, x1, y1 in source pixels.
MANUAL_CROPS = {
    "front": (330, 150, 950, 770),
    "view34": (280, 220, 900, 840),
    "clip": (170, 80, 530, 440),
}


def rss_mb() -> float:
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0


def load_rgb(path: Path) -> np.ndarray:
    image = cv2.imread(str(path), cv2.IMREAD_COLOR)
    if image is None:
        raise FileNotFoundError(path)
    return cv2.cvtColor(image, cv2.COLOR_BGR2RGB)


def jsonable(value):
    if isinstance(value, np.ndarray):
        return value.tolist()
    if isinstance(value, (np.floating, np.integer)):
        return value.item()
    if isinstance(value, dict):
        return {str(k): jsonable(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [jsonable(v) for v in value]
    return value


def draw_overlay(image: np.ndarray, coords: np.ndarray, title: str) -> Image.Image:
    pil = Image.fromarray(image).convert("RGB")
    draw = ImageDraw.Draw(pil)
    pts = np.asarray(coords, dtype=np.float64).reshape(-1, 2)
    radius = max(2, pil.width // 420)
    for x, y in pts:
        if -20 <= x < pil.width + 20 and -20 <= y < pil.height + 20:
            draw.ellipse((x - radius, y - radius, x + radius, y + radius), fill=(255, 40, 40))
    draw.rectangle((0, 0, min(pil.width, 520), 34), fill=(0, 0, 0))
    draw.text((10, 9), title, fill=(255, 255, 255))
    return pil


def first_box(boxes):
    if boxes is None:
        return None
    try:
        if len(boxes) == 0:
            return None
        return boxes[0]
    except Exception:
        return boxes


def try_roi(model, box):
    """Try official roi_from_box with the detector box, then simple arrays."""
    errors = []
    candidates = [box]
    try:
        arr = np.asarray(box, dtype=np.float32).reshape(-1)
        if arr.size >= 4:
            candidates.extend([arr[:4], tuple(float(v) for v in arr[:4]), [float(v) for v in arr[:4]]])
    except Exception as exc:
        errors.append(repr(exc))
    for candidate in candidates:
        try:
            return model.roi_from_box(candidate), None
        except Exception as exc:
            errors.append(repr(exc))
    return None, errors[-3:]


def manual_crop(image: np.ndarray, crop) -> np.ndarray:
    x0, y0, x1, y1 = crop
    x0 = max(0, x0); y0 = max(0, y0)
    x1 = min(image.shape[1], x1); y1 = min(image.shape[0], y1)
    return image[y0:y1, x0:x1]


def main() -> None:
    started = time.time()
    results = {
        "test": "GNM Prediction Test A on anime",
        "started_unix": started,
        "stills": {},
        "clip": {},
        "errors": [],
    }

    from gnm.prediction.models import catalog
    from gnm.prediction.predictors import gmr, landmarks
    from gnm.prediction.predictors.detectors import iterative_detector
    from gnm.shape import gnm_numpy
    from gnm.shape.conversion.openxr import openxr_conversion

    version = gnm_numpy.GNMMajorVersion.V4
    variant = gnm_numpy.GNMVariant.HEAD

    t0 = time.time()
    landmark_model = landmarks.LandmarkModel.from_remote(
        version=version,
        variant=variant,
        preset=catalog.LandmarkModelPreset.EDGE_XXS,
    )
    detector = iterative_detector.IterativeDetector(model=landmark_model)
    results["load_glr_edge_seconds"] = time.time() - t0
    results["rss_after_glr_mb"] = rss_mb()
    print(f"[GNM-A] GLR edge loaded in {results['load_glr_edge_seconds']:.2f}s RSS={rss_mb():.0f}MB", flush=True)

    still_paths = {"front": INPUTS / "front.png", "view34": INPUTS / "view34.png"}
    clip_paths = sorted((INPUTS / "clip_frames").glob("frame_*.jpg"))
    all_items = [(name, path, MANUAL_CROPS[name]) for name, path in still_paths.items()]
    all_items += [(f"clip_{i:02d}", path, MANUAL_CROPS["clip"]) for i, path in enumerate(clip_paths)]

    landmark_records = {}
    boxes_by_name = {}
    for name, path, crop in all_items:
        image = load_rgb(path)
        record = {"path": str(path.relative_to(ROOT)), "shape": list(image.shape)}
        t_item = time.time()
        box = None
        try:
            boxes = detector.predict_from_image(image)
            box = first_box(boxes)
            record["detector_box_repr"] = repr(box)[:500]
            record["detector_found"] = box is not None
        except Exception as exc:
            record["detector_found"] = False
            record["detector_error"] = repr(exc)
        boxes_by_name[name] = box

        coords = None
        sigmas = None
        method = None
        if box is not None:
            roi, roi_errors = try_roi(landmark_model, box)
            if roi is not None:
                try:
                    pred = landmark_model.predict_from_image(image, roi=roi)
                    coords = np.asarray(pred.image_coordinates)[0]
                    sigmas = np.asarray(pred.image_sigmas)[0]
                    method = "detector_roi"
                except Exception as exc:
                    record["detector_roi_predict_error"] = repr(exc)
            else:
                record["roi_errors"] = roi_errors
        if coords is None:
            # Manual crop fallback: predict on the crop, then shift points back.
            crop_image = manual_crop(image, crop)
            try:
                pred = landmark_model.predict_from_image(crop_image)
                coords = np.asarray(pred.image_coordinates)[0].astype(np.float64)
                coords[:, 0] += crop[0]
                coords[:, 1] += crop[1]
                sigmas = np.asarray(pred.image_sigmas)[0]
                method = "manual_crop_predict_from_image"
            except Exception as exc:
                record["manual_crop_error"] = repr(exc)
                record["traceback"] = traceback.format_exc()
        record["landmark_method"] = method
        record["landmark_seconds"] = time.time() - t_item
        if coords is not None:
            record["landmark_count"] = int(coords.shape[0])
            record["landmark_bbox"] = [
                float(np.min(coords[:, 0])), float(np.min(coords[:, 1])),
                float(np.max(coords[:, 0])), float(np.max(coords[:, 1])),
            ]
            if sigmas is not None:
                s = np.asarray(sigmas, dtype=np.float64).reshape(-1)
                record["sigma_median"] = float(np.median(s))
                record["sigma_p95"] = float(np.percentile(s, 95))
            landmark_records[name] = coords
            if name in still_paths:
                overlay = draw_overlay(image, coords, f"{name} GLR edge {method}")
                overlay.save(OUTPUTS / f"overlay_{name}.jpg", quality=92)
        if name in still_paths:
            results["stills"][name] = record
        else:
            results["clip"].setdefault("frames", []).append(record)
        print(f"[GNM-A] landmark {name}: found={record.get('detector_found')} method={method} {record['landmark_seconds']:.2f}s", flush=True)

    # Clip landmark contact sheet: frames 0, 6(blink ~1s), 12, 21(mouth ~3.5s), 29.
    sheet_names = ["clip_00", "clip_06", "clip_12", "clip_21", "clip_29"]
    thumbs = []
    for name in sheet_names:
        idx = int(name.split("_")[1])
        if idx < len(clip_paths) and name in landmark_records:
            image = load_rgb(clip_paths[idx])
            thumbs.append(draw_overlay(image, landmark_records[name], name).resize((384, 384)))
    if thumbs:
        sheet = Image.new("RGB", (384 * len(thumbs), 384), "white")
        for i, thumb in enumerate(thumbs):
            sheet.paste(thumb, (384 * i, 0))
        sheet.save(OUTPUTS / "overlay_clip_sheet.jpg", quality=92)

    # Free landmark model before loading the 1.9 GB GMR where possible.
    del detector, landmark_model
    gc.collect()
    results["rss_before_gmr_mb"] = rss_mb()

    t0 = time.time()
    gmr_model = gmr.GMRModel.from_remote(
        version=version,
        variant=variant,
        preset=catalog.GMRModelPreset.VIT_LARGE,
    )
    results["load_gmr_seconds"] = time.time() - t0
    results["rss_after_gmr_mb"] = rss_mb()
    print(f"[GNM-A] GMR loaded in {results['load_gmr_seconds']:.2f}s RSS={rss_mb():.0f}MB", flush=True)

    conversion = openxr_conversion.OpenXRConversion.from_remote(version)
    openxr_names = [f"channel_{i}" for i in range(68)]
    try:
        openxr_gnm = gnm_numpy.GNM.from_remote(
            version=version,
            variant=gnm_numpy.GNMVariant.OPENXR_HEAD,
        )
        openxr_names = [str(x) for x in openxr_gnm.expression_names]
        del openxr_gnm
        gc.collect()
    except Exception as exc:
        results["openxr_names_error"] = repr(exc)
    results["openxr_names"] = openxr_names

    gmr_records = {}
    for name, path, crop in all_items:
        image = load_rgb(path)
        record = {}
        t_item = time.time()
        pred = None
        method = None
        box = boxes_by_name.get(name)
        if box is not None:
            roi, roi_errors = try_roi(gmr_model, box)
            if roi is not None:
                try:
                    pred = gmr_model.predict_from_rois([image], [roi])
                    method = "detector_roi"
                except Exception as exc:
                    record["detector_roi_predict_error"] = repr(exc)
            else:
                record["roi_errors"] = roi_errors
        if pred is None:
            crop_image = manual_crop(image, crop)
            crop_252 = cv2.resize(crop_image, (252, 252), interpolation=cv2.INTER_AREA)
            try:
                pred = gmr_model.predict(crop_252[None, ...].astype(np.uint8))
                method = "manual_crop_252_predict"
            except Exception as exc:
                record["manual_crop_error"] = repr(exc)
                record["traceback"] = traceback.format_exc()
        record["gmr_method"] = method
        record["gmr_seconds"] = time.time() - t_item
        if pred is not None:
            identity = np.asarray(pred.identity, dtype=np.float64).reshape(-1)
            expression = np.asarray(pred.expression, dtype=np.float64).reshape(-1)
            rotations = np.asarray(pred.rotations, dtype=np.float64).reshape(-1, 3)
            translation = np.asarray(pred.translation, dtype=np.float64).reshape(-1)
            openxr = np.asarray(conversion.pca_to_openxr(expression.astype(np.float32)), dtype=np.float64).reshape(-1)
            record.update({
                "identity_l2": float(np.linalg.norm(identity)),
                "identity_max_abs": float(np.max(np.abs(identity))),
                "expression_l2": float(np.linalg.norm(expression)),
                "expression_max_abs": float(np.max(np.abs(expression))),
                "rotations": rotations.tolist(),
                "translation": translation.tolist(),
                "openxr_top": [
                    [openxr_names[i] if i < len(openxr_names) else f"channel_{i}", float(openxr[i])]
                    for i in np.argsort(openxr)[-10:][::-1]
                ],
            })
            gmr_records[name] = {
                "identity": identity,
                "expression": expression,
                "rotations": rotations,
                "translation": translation,
                "openxr": openxr,
            }
        if name in still_paths:
            results["stills"][name].update(record)
        else:
            idx = int(name.split("_")[1])
            results["clip"]["frames"][idx].update(record)
        print(f"[GNM-A] GMR {name}: method={method} {record['gmr_seconds']:.2f}s RSS={rss_mb():.0f}MB", flush=True)

    clip_names = [f"clip_{i:02d}" for i in range(len(clip_paths)) if f"clip_{i:02d}" in gmr_records]
    if clip_names:
        identities = np.stack([gmr_records[n]["identity"] for n in clip_names])
        expressions = np.stack([gmr_records[n]["expression"] for n in clip_names])
        openxrs = np.stack([gmr_records[n]["openxr"] for n in clip_names])
        rotations = np.stack([gmr_records[n]["rotations"] for n in clip_names])
        base = identities[0]
        denom = np.linalg.norm(identities, axis=1) * np.linalg.norm(base)
        cosine = (identities @ base) / np.maximum(denom, 1e-12)
        results["clip"]["summary"] = {
            "frames_with_gmr": len(clip_names),
            "identity_cosine_vs_first_min": float(np.min(cosine)),
            "identity_cosine_vs_first_mean": float(np.mean(cosine)),
            "identity_coeff_std_mean": float(np.mean(np.std(identities, axis=0))),
            "expression_l2_min": float(np.min(np.linalg.norm(expressions, axis=1))),
            "expression_l2_max": float(np.max(np.linalg.norm(expressions, axis=1))),
            "head_rotation_std_rad": np.std(rotations[:, 1, :], axis=0).tolist() if rotations.shape[1] > 1 else None,
            "openxr_channel_ranges": {},
        }
        for i, channel in enumerate(openxr_names[:68]):
            values = openxrs[:, i]
            results["clip"]["summary"]["openxr_channel_ranges"][channel] = {
                "min": float(np.min(values)),
                "max": float(np.max(values)),
                "range": float(np.max(values) - np.min(values)),
                "argmax_sample": int(np.argmax(values)),
                "argmin_sample": int(np.argmin(values)),
            }
        with open(OUTPUTS / "openxr_curves.csv", "w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["sample", "source_frame", "time_s"] + openxr_names[:68])
            for row_idx, name in enumerate(clip_names):
                sample = int(name.split("_")[1])
                writer.writerow([sample, sample * 4, sample * 4 / 24.0] + [float(v) for v in openxrs[row_idx]])

    if "front" in gmr_records and "view34" in gmr_records:
        a = gmr_records["front"]["identity"]
        b = gmr_records["view34"]["identity"]
        results["front_vs_view34_identity_cosine"] = float(
            np.dot(a, b) / max(np.linalg.norm(a) * np.linalg.norm(b), 1e-12)
        )

    results["total_seconds"] = time.time() - started
    results["peak_rss_mb"] = rss_mb()
    with open(OUTPUTS / "results.json", "w") as f:
        json.dump(jsonable(results), f, indent=2, ensure_ascii=False)

    zip_path = OUTPUTS / "gnm_test_a_outputs.zip"
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as z:
        for path in sorted(OUTPUTS.iterdir()):
            if path.is_file() and path != zip_path:
                z.write(path, arcname=path.name)
    print(f"[GNM-A] DONE total={results['total_seconds']:.1f}s peakRSS={rss_mb():.0f}MB zip={zip_path}", flush=True)
    print(json.dumps({
        "stills": {k: {kk: v.get(kk) for kk in ("detector_found", "landmark_method", "gmr_method", "sigma_median", "identity_l2", "expression_l2")} for k, v in results["stills"].items()},
        "front_vs_view34_identity_cosine": results.get("front_vs_view34_identity_cosine"),
        "clip_summary": results.get("clip", {}).get("summary", {}),
        "total_seconds": results["total_seconds"],
        "peak_rss_mb": results["peak_rss_mb"],
    }, indent=2, ensure_ascii=False)[:12000], flush=True)


if __name__ == "__main__":
    main()
