# Anime Fight Rig — project export

Reusable code-based anime engine: characters from parts-sheet images, rigged
and animated purely with Python + PIL (IK limbs, foot planting, COM gravity,
anticipation/strike/recovery timing), rendered 60fps with ffmpeg.

## Layout
- `anime_engine.py` — engine: 12 motion primitives + scene script as data
- `rig_fight.py` — character rig, parts extraction, effects, audio synth
- `scene_v08_newchar.py` — v08 lightning spearwoman swap
- `scene_v09_kimdung.py` — v09/v10 Kim Dung pair (white swordswoman + teal hero)
- `scene_v11_169.py` — v11/v12/v13 16:9 over-the-shoulder camera
- `motion_test.py` — v04 IK test; `rig_fight_v1.py`/`rig_fight_v2.py` — v01/v02
- `assets/` — background + all character parts sheets (green screen 3x3)
- `clips/` — v01..v13 rendered clips (see VERSIONS.md)
- `archive_mocap_20261217/` — archived mocap experiment (v05/v06)
- `LOG.md` — full creation/error/fix log; `VERSIONS.md` — clip versions

## Run
Requires Python 3, Pillow, numpy, scipy, ffmpeg.
```bash
python3 anime_engine.py preview   # v07 preview frames
python3 anime_engine.py render    # v07 full clip
python3 scene_v11_169.py preview  # 16:9 OTS preview
python3 scene_v11_169.py render   # latest 16:9 clip
```
Current milestone: v13_169_fixarmcoat (1280x720, 60fps, 12s).
