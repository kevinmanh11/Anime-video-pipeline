import json, pathlib, sys
p = pathlib.Path(__file__).with_name('shots.json')
d = json.loads(p.read_text())
errors, warnings = [], []
for s in d['shots']:
    sid = s['shot_id']
    if len(s['characters']) != s['named_people_in_frame']:
        errors.append(f"{sid}: character list != named_people_in_frame")
    t = 0
    for b in s['action_beats']:
        if b['t_start'] != t: errors.append(f"{sid}: beat gap at {b['t_start']} != {t}")
        if not b.get('end_state'): errors.append(f"{sid}: beat missing end_state")
        t = b['t_end']
    if t != s['duration_s']: errors.append(f"{sid}: beats end {t} != duration {s['duration_s']}")
    for cid, color in s['keyframe_observed']['outfit_colors'].items():
        canon = d['characters'][cid]['outfit_color']
        if color != canon:
            warnings.append(f"{sid}: {cid} outfit '{color}' != canon '{canon}' -> REJECT KEYFRAME")
    if s['keyframe_observed']['has_text']:
        warnings.append(f"{sid}: text/speech bubble in keyframe -> REJECT KEYFRAME")
    if not s['keyframe_observed']['canon_pass']:
        warnings.append(f"{sid}: canon_pass=false -> do not render")
    if not s['steven_approved']:
        warnings.append(f"{sid}: steven_approved=false -> render gate CLOSED")
    if len(s['generability_risks']) >= 4:
        warnings.append(f"{sid}: high generability risk {s['generability_risks']}")
print(f"shots={len(d['shots'])} schema_errors={len(errors)} gate_warnings={len(warnings)}")
for x in errors: print('ERROR', x)
for x in warnings: print('WARN ', x)
passed = [s['shot_id'] for s in d['shots'] if s['keyframe_observed']['canon_pass']]
print('canon_pass_shots=', ','.join(passed) or 'none')
print('render_allowed=', ','.join(s['shot_id'] for s in d['shots'] if s['steven_approved'] and s['keyframe_observed']['canon_pass']) or 'none')
sys.exit(1 if errors else 0)
