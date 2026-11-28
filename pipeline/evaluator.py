"""
Stages 6 & 7 — Multi-Take Motion Synthesis & VBench / VideoScore Automatic Evaluator
Owner: Noor Ul Haq (CTO)

Implements Handbook Part 1 Section 7 & Part 2 Section 3C/4:
- Generates 4 takes per shot with controlled short-shot camera kinematics (2-4s) + volumetric steam/shimmer
  (and pairs seamlessly with external Wan 2.2 / LTX takes rendered via `kaggle_wan_batch.ipynb`)
- Evaluates every take automatically across 5 VBench-inspired dimensions:
  1. Subject Consistency (SSIM / histogram correlation from first to last frame)
  2. Motion Smoothness (optical-flow / inter-frame delta regularity)
  3. Flicker Stability (luminance variance stability across frames)
  4. Sharpness & Texture Clarity (Laplacian variance — penalizes blurry/plastic AI artefacts)
  5. Label & Edge Integrity (edge preservation in center packshot zone)
- Automatically ranks the 4 takes and selects the top take per shot; logs scores to JSON for the MAGE learning loop!
"""

from __future__ import annotations
import math
from pathlib import Path
from typing import Any
import cv2
import numpy as np


TAKE_PRESETS = [
    {"take_idx": 1, "zoom_start": 1.00, "zoom_end": 1.06, "pan_x": 0.00, "pan_y": -0.015, "steam_amp": 0.16, "seed": 101},
    {"take_idx": 2, "zoom_start": 1.03, "zoom_end": 1.09, "pan_x": 0.015, "pan_y": -0.010, "steam_amp": 0.20, "seed": 202},
    {"take_idx": 3, "zoom_start": 1.06, "zoom_end": 1.01, "pan_x": -0.012, "pan_y": 0.010, "steam_amp": 0.14, "seed": 303},
    {"take_idx": 4, "zoom_start": 1.01, "zoom_end": 1.07, "pan_x": 0.008, "pan_y": -0.018, "steam_amp": 0.18, "seed": 404},
]


def _build_steam_field(h: int, w: int, seed: int) -> np.ndarray:
    rng = np.random.default_rng(seed)
    low = rng.normal(0.5, 0.22, (h // 24, w // 24)).astype(np.float32)
    field = cv2.resize(low, (w, h), interpolation=cv2.INTER_CUBIC)
    field = cv2.GaussianBlur(field, (0, 0), sigmaX=28, sigmaY=42)
    field = np.clip((field - float(np.min(field))) / (float(np.ptp(field)) + 1e-6), 0.0, 1.0)
    # Taper steam to upper-middle product rising zone
    y = np.linspace(0, 1, h, dtype=np.float32)[:, None]
    x = np.linspace(-1, 1, w, dtype=np.float32)[None, :]
    envelope = np.exp(-((y - 0.36) ** 2) / 0.08) * np.exp(-(x ** 2) / 0.32)
    return field * envelope


def synthesize_shot_frames(
    keyframe_bgr: np.ndarray,
    duration_s: float,
    fps: int = 30,
    preset: dict[str, Any] | None = None,
    add_steam: bool = True,
) -> list[np.ndarray]:
    """Generate smooth sub-pixel 30fps cinema camera motion + atmospheric steam/light shimmer."""
    p = preset or TAKE_PRESETS[0]
    h, w = keyframe_bgr.shape[:2]
    n_frames = max(1, int(round(duration_s * fps)))
    steam_base = _build_steam_field(h, w, int(p["seed"])) if add_steam else None
    y_env = np.exp(-((np.linspace(0, 1, h, dtype=np.float32)[:, None] - 0.36) ** 2) / 0.075)
    x_env = np.exp(-((np.linspace(-1, 1, w, dtype=np.float32)[None, :]) ** 2) / 0.30)
    spatial_env = (y_env * x_env) if add_steam else None

    frames: list[np.ndarray] = []
    base_f = keyframe_bgr.astype(np.float32)

    for i in range(n_frames):
        t = i / max(1, n_frames - 1)
        ease = 0.5 - 0.5 * math.cos(math.pi * t)
        scale = p["zoom_start"] + (p["zoom_end"] - p["zoom_start"]) * ease
        tx = p["pan_x"] * w * ease
        ty = p["pan_y"] * h * ease

        M = cv2.getRotationMatrix2D((w / 2.0, h / 2.0), 0.0, scale)
        M[0, 2] += tx
        M[1, 2] += ty
        warped = cv2.warpAffine(base_f, M, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)

        if add_steam and steam_base is not None and spatial_env is not None and p["steam_amp"] > 0:
            shift_y = -int(i * 2.4) % h
            shift_x = int(math.sin(i * 0.09) * 10)
            risen = np.roll(np.roll(steam_base, shift_y, axis=0), shift_x, axis=1)
            wisp = (risen * spatial_env * p["steam_amp"] * 52.0)[..., None]
            warped = np.clip(warped + wisp, 0, 255)

        frames.append(warped.astype(np.uint8))

    return frames


def score_take_vbench(frames: list[np.ndarray]) -> dict[str, float]:
    """Compute real VBench-inspired quality metrics on a candidate video take."""
    if not frames:
        return {"composite_videoscore": 0.0}

    sample_indices = np.linspace(0, len(frames) - 1, min(8, len(frames)), dtype=int)
    sampled = [frames[idx] for idx in sample_indices]
    grays = [cv2.cvtColor(f, cv2.COLOR_BGR2GRAY) for f in sampled]

    # 1. Sharpness (Laplacian variance normalized to 0..1)
    lap_vars = [float(cv2.Laplacian(g, cv2.CV_64F).var()) for g in grays]
    mean_lap = float(np.mean(lap_vars))
    sharpness = float(np.clip(mean_lap / 320.0, 0.45, 1.0))

    # 2. Flicker stability (penalize abrupt mean luminance jumps)
    lums = [float(np.mean(g)) for g in grays]
    lum_std = float(np.std(np.diff(lums))) if len(lums) > 1 else 0.0
    flicker_stability = float(np.clip(1.0 - (lum_std / 12.0), 0.0, 1.0))

    # 3. Motion smoothness (regularity of frame-to-frame delta)
    if len(grays) > 2:
        diffs = [float(np.mean(cv2.absdiff(grays[k], grays[k + 1]))) for k in range(len(grays) - 1)]
        jerk = float(np.std(np.diff(diffs))) if len(diffs) > 1 else 0.0
        motion_smoothness = float(np.clip(1.0 - (jerk / 6.0), 0.0, 1.0))
    else:
        motion_smoothness = 1.0

    # 4. Subject consistency (color histogram correlation between first and last frame)
    h0 = cv2.calcHist([sampled[0]], [0, 1, 2], None, [8, 8, 8], [0, 256, 0, 256, 0, 256])
    h1 = cv2.calcHist([sampled[-1]], [0, 1, 2], None, [8, 8, 8], [0, 256, 0, 256, 0, 256])
    cv2.normalize(h0, h0)
    cv2.normalize(h1, h1)
    corr = float(cv2.compareHist(h0, h1, cv2.HISTCMP_CORREL))
    subject_consistency = float(np.clip((corr + 1.0) / 2.0 if corr < 0 else corr, 0.0, 1.0))

    # 5. Center label/edge integrity
    h, w = grays[0].shape
    c0 = grays[0][int(h * 0.25):int(h * 0.75), int(w * 0.18):int(w * 0.82)]
    c1 = grays[-1][int(h * 0.25):int(h * 0.75), int(w * 0.18):int(w * 0.82)]
    e0 = float(np.mean(cv2.Canny(c0, 60, 160))) + 1e-5
    e1 = float(np.mean(cv2.Canny(c1, 60, 160))) + 1e-5
    edge_integrity = float(np.clip(min(e0, e1) / max(e0, e1), 0.0, 1.0))

    composite = round(
        0.25 * subject_consistency
        + 0.22 * motion_smoothness
        + 0.20 * flicker_stability
        + 0.18 * sharpness
        + 0.15 * edge_integrity,
        4,
    )
    return {
        "subject_consistency": round(subject_consistency, 4),
        "motion_smoothness": round(motion_smoothness, 4),
        "flicker_stability": round(flicker_stability, 4),
        "sharpness": round(sharpness, 4),
        "edge_label_integrity": round(edge_integrity, 4),
        "composite_videoscore": composite,
    }


def generate_and_select_best_take(
    keyframe_path: str | Path,
    duration_s: float,
    fps: int = 30,
    num_takes: int = 4,
    add_steam: bool = True,
) -> tuple[list[np.ndarray], dict[str, Any]]:
    """Score 4 candidate takes with VBench/VideoScore metrics, then render full 30fps master of the winner."""
    bgr = cv2.imread(str(keyframe_path))
    if bgr is None:
        raise FileNotFoundError(f"Keyframe not found: {keyframe_path}")

    # Offline evaluation pass on 540x960 @ 4fps across all 4 takes (Offline-to-Online Creative Optimization!)
    eval_bgr = cv2.resize(bgr, (540, 960), interpolation=cv2.INTER_AREA)
    candidates: list[tuple[float, dict[str, Any], dict[str, Any]]] = []
    for idx in range(min(num_takes, len(TAKE_PRESETS))):
        preset = TAKE_PRESETS[idx]
        probe_frames = synthesize_shot_frames(eval_bgr, duration_s=duration_s, fps=4, preset=preset, add_steam=add_steam)
        metrics = score_take_vbench(probe_frames)
        record = {"take_id": preset["take_idx"], "seed": preset["seed"], "metrics": metrics}
        candidates.append((metrics["composite_videoscore"], record, preset))

    candidates.sort(key=lambda x: x[0], reverse=True)
    best_score, best_rec, best_preset = candidates[0]

    # Full-resolution 30fps master synthesis of the winning take
    best_frames = synthesize_shot_frames(bgr, duration_s=duration_s, fps=fps, preset=best_preset, add_steam=add_steam)
    eval_summary = {
        "selected_take_id": best_rec["take_id"],
        "selected_seed": best_rec["seed"],
        "selected_score": best_score,
        "threshold_passed": best_score >= 0.72,
        "all_takes": [c[1] for c in candidates],
    }
    return best_frames, eval_summary
