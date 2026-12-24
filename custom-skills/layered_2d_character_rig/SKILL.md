# Layered 2D Character Rig

## Start from a separable source pose

- Use this method whenever a still character image is cut into layers and animated as a 2D rig, including face rigs, walk cycles and hand-cut body parts.

- Draw or choose the source in a pose where the parts to separate are visibly apart, with limbs clear of the torso, props clear of clothing, hair clear of the face and shoulders, and feet and shoes readable. A beautiful action pose with overlapping parts is a keyframe, not a rig source.

- Build the rig at the angle the character will actually perform, such as a three-quarter view for dialogue and action. Keep a front view as a reference only, because a front rig does not transfer cleanly to an angled performance.

- Color-code the segmentation with flat, distinct colors per part before cutting, and have the image model do that coloring when hand painting would guess at boundaries. Check the colored version at full size for the grip on a prop, part boundaries and anything the color merged or split wrongly.

- Keep a visible inventory of every separately drawn part with its layer order and pivot. The user should never have to ask where the parts list is, and a missing part is found in the inventory before it is found in the animation.

## Draw what movement will reveal

- Draw an underlayer patch behind every moving part before animating, covering the hair, clothing and body the part hides at rest. A part cut from a flat image leaves a hole where it used to sit, and moving it must never erase what was behind it.

- Test each moving part at both extremes of its range and inspect the revealed area at full size. The underlayer only proves itself where the part has moved away.

- Draw limbs longer than the visible segment so the hidden length slides under sleeves and clothing. Put the elbow or knee pivot inside the garment opening, so rotation reads as a joint bending rather than a cut edge swinging.

- Separate the forearm from a wide sleeve or garment and deform the garment instead of rotating the whole piece as one rigid plate. A rigid sleeve is the usual ceiling on arm quality, and more iterations of the same cut do not raise it.

- Set layer depth per part and verify it at the extremes, such as a weapon arm passing behind hair and sleeve while the hand and grip stay readable. Check the prop sits in the hand in a natural grip with its default orientation clear before animating a swing.

- Treat polygons or cuts the user made by hand as the source of truth and apply them exactly. Score the result honestly even when it is worse, and name the structural cause, such as a rigid garment piece, instead of quietly reverting their edit.

## Rig the face as attached layers

- Split eyes, brows, nose and mouth into separate layers attached to the head movement, so expression changes never drag or blur the whole face. Draw mouth shapes for each speaking angle the rig uses, not only the front view.

- Make each movement either truly smooth and continuous or a fast, decisive snap. A gradual morph between distant poses blurs the eyes and leaves a ghost double image in the middle frames.

- Keep blinks fast, around a tenth of a second, and check the closed-eye layer replaces the open eye cleanly with no iris remnant.

- Inspect smile and speaking frames at full size before delivery. A broken mouth layer is invisible in a contact sheet and obvious to the user in the clip.

## Animate and verify the defects users catch

- Check ground contact and the passing pose in every walk cycle, especially toe against heel overlap, feet sliding and legs crossing through each other. Retargeting real mocap fixes timing, not cut geometry.

- Hunt flicker by comparing consecutive frames and zooming into layer edges. Toggling layers, alpha fringes and expression swaps that alternate frame to frame read as blinking even when each still looks fine.

- Extract frames across the whole clip, including movement extremes, contact moments and expression changes, and score the weakest element first. Report the clip specs with the result, such as fps, resolution and render time.

- Prove a specific fix with before and after frames at the defect timestamp before claiming it is fixed. A code change aimed at a foot or a smile is not evidence the foot or smile is repaired.

- Count iterations against any loop cap the user sets and report the ceiling plainly when scores plateau. Name the structural change that could raise it, such as splitting a garment piece or redrawing an underlayer, instead of running more identical loops.

- Check available memory before heavy local renders and run them one at a time when memory is tight. Parallel renders and background jobs starving each other look like a hang and waste the iteration.

## Available connectors

- Use `muse.connector_search` to find other connectors and `muse.skill_search` to find related skills.

- If nothing here fits, look on the web for a maintained API or MCP server and set it up with [Custom Connectors and MCPs](/opt/muse/skills/custom-connector-setup/SKILL.md), or build a custom connector.

## Alternatives for better results

- Keep a library of approved poses, mouth shapes and motion clips so each new scene reuses rig work instead of recutting the character.

- Render a short test at the final angle and size before building the full action set, since layer depth and underlayer gaps only show at performance scale.

- Pair the rig with locked keyframes for climax shots the rig cannot carry, and keep the rig for dialogue, walking and repeatable volume.
