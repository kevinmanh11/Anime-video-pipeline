# Professional AI Video Workflow (pi-H3 / MiniMax H3)

Use for multi-shot AI video production where character, outfit, prop and
continuity consistency matter more than a single lucky generation. Proven on
Steven's 6-scene Anh hung xa dieu test, 2026-12-21 (see Evidence). Written in
Harbor's own words from mechanisms studied across 13 public workflow repos;
no external repo code is run or copied.

## Non-negotiables

- **Steven chốt mới render.** Prepare bible, shotlist, keyframes and prompts
  first; show keyframes full-size; render only after explicit approval of
  that batch. Approval of script ≠ approval of keyframes ≠ approval of render.
- Report every delivered clip with **fps, seed, resolution, render time**.
- Log every step and error in the project `LOG.md` as work happens; name
  clips `vNN_mota` in `clips/`, record versions in `VERSIONS.md`.
- **Retake only the failing shot/segment.** Keep locked shots untouched.
- Evaluate harshly: weakest point first, measured numbers separated from
  estimates and vendor claims.

## Gate A — Canon bible

- One production bible is canon: style lock, per-character locked phrase
  (hair, face marks, outfit colors, signature props, forbidden variants),
  locations, props. State changes only by explicit approval.
- Give real, QC-passed asset files `REF-*` IDs. A prompt or plan is not a
  reference; never claim an asset is verified before the file exists and
  has been viewed full-size.
- Each reference gets named jobs only (identity / outfit / spatial /
  composition / style) and an explicit "do not take from this reference" list.

## Gate B — Shotlist + generability lint

Per shot, machine-readable schema: shot/scene ID, duration, cast (exact
count), REF IDs, locked phrases, blocking left→right, camera, action beats
with timestamps, entry state, **end state**, dialogue/audio, first/last
frame paths, prompt, seed, fps, resolution, render time, QC status, failure
codes, retake lineage. Separate `shot` (creative intent) from `render_task`
(one generation attempt).

Lint before drawing anything:
- Difficulty: action, people count, camera, duration, interaction,
  continuity. Hard shots get split/restaged or a rescue cut — never just a
  longer prompt.
- Red flags: readable text/signage, speech bubbles, crowds with clear faces,
  fine hand manipulation, mirrors, hero physics. Crowds/armies stay a
  distant blurred layer; identity is never assigned to a wide shot.
- Complexity budget: one main action, one camera behavior, one environmental
  motion per shot; default max two acting characters, extra people need a
  stated role or a separate cut.
- **Cast-variant prompts:** a two-person shot never names a third character,
  or the model may invent them.

## Gate C — Keyframes (PRE-QC)

- First frame = **opening state, never the climax/impact moment.** A dragon
  already hitting the rock as frame 1 forces the model to invent what comes
  after impact (measured failure: dragon reappeared at second 8–10).
- Every effect/state needs a lifecycle and closure: birth, peak, dissolve,
  and an end state that occupies the frame (broken rock + settling dust +
  empty air), not merely a prohibition at the end of the prompt. Old elements
  do not vanish on their own (continuation ghosting).
- View each keyframe **full-size** against canon before showing it: count
  people/props, outfit colors, text, hands, scale vs anchors. Contact sheets
  hide exactly the flaws that matter. Reject and redraw locks that break
  canon even when they look good alone.
- Last-frame candidates get the same full-size QC; a flawed last frame
  (extra hand) is rejected and the shot stays first-frame-only.
- Shot lifecycle: `DRAFT → PROPOSED → APPROVED → LOCKED`, `NEEDS_FIX` on
  defect. Fixing one shot never reopens locked shots (narrow repair).

## Gate D — H3 prompt compiler

- Local pi-H3 dialect, three fields: `integrated_multimodal_description`,
  `overall_soundscape`, `non_diegetic_music`. Open with the keyframe
  alignment line ("The provided image is the exact first frame.").
- Repeat identity density verbatim every shot (6–8 locked attributes per
  character); same reference file for every clip of a character; identity
  anchor stays fixed instead of chaining last frames, so drift does not
  compound across shots.
- No true negative prompt: write affirmative end states. At most 3–5
  forbidden pointers, one short no-text line early.
- Beats budgeted by second; main action finishes in the first half, second
  half is a living reaction beat — no long freeze, no reset to frame 1.
- **Rhythm standard (Steven chốt 2026-12-21):** render a fast-paced 10s clip,
  then speed up **1.5× in post** (≈6.7s/scene). Do not render at 2× density;
  Steven judged 1.5× post better than the 2× render.
- Preset proven on molab pih3-direct: **1152×640 (height divisible by 32),
  18fps, steps 4**, first-frame only, no upscale. Height not divisible by 32
  causes vertical drift/wrap.

## Gate E — Render, QC, retake

- Render scene by scene; download each finished scene immediately; a failed
  scene is logged and the batch continues.
- Watch for studio padding: output may carry ~0.6s of reset-to-first-frame
  tail beyond requested frames — trim to requested frame count before QC
  and assembly.
- POST-QC per clip: frames every second minimum, check counts, canon colors,
  text, prop permanence, effect lifecycle, foreground occlusion, end state.
  Failure codes: `CANON_COLOR_DRIFT`, `TEXT_IN_FRAME`, `EXTRA_PERSON`,
  `MISSING_PERSON`, `PROP_TELEPORT`, `POSTURE_ROLLBACK`, `EFFECT_REAPPEAR`,
  `EFFECT_SCALE`, `FOREGROUND_OCCLUSION`, `DURATION_OVERHANG`, `AXIS_FLIP`,
  `CROWD_SYNC_MOTION`.
- Repair before reroll; fix prompts in order remove → change → add.
  **Three-strike rule:** three failures of the same shot design → split or
  restage the shot, no fourth reroll.
- SEQUENCE-QC on the assembly: cut strip at joins, continuity of cast,
  outfits, screen direction; trim duplicated held frames at seams.

## Evidence (2026-12-21, Anh hung xa dieu, 6 scenes)

- Test v1 (no render): workflow blocked 5/6 old keyframes pre-render
  (canon color drift, in-frame text, speech bubble, crowd overload); the one
  passing lock was an impact frame, explaining the dragon reappearing.
- Test v2 render (1152×640/18fps/steps 4, seeds 101–106, 17.82–18.40s/scene):
  **5/6 usable immediately**; S01 failed end state (arrow reset at second 6,
  one condor still flying), S05 passed but near-static. Total 109.03s render
  for 41.33s film = 2.64:1. Audio was OFF (studio default) — unproven.
- Fast 10s round (seeds 201–206, 26.35–26.91s/scene, 160.0s for 60.33s):
  S01 both condors fell, S05 gained real movement; ~0.6s reset padding tail
  trimmed per scene. Steven then chốt 1.5× post speed-up over 2× render.
- Known limits: QC so far is per-second frames, not frame-by-frame motion;
  audio/dialogue on pi-H3 direct untested; first+last-frame and
  multi-reference identity anchor on direct marimo untested; seam-trim
  values from community recipes need A/B at 18fps before trusting.
