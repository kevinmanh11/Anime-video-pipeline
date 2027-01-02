# Layered 2D Character Rig

## Start from a separable source pose

- Use this method whenever a still character image is cut into layers and animated as a 2D rig, including face rigs, walk cycles and hand-cut body parts.

- Draw or choose the source in a pose where the parts to separate are visibly apart, with limbs clear of the torso, props clear of clothing, hair clear of the face and shoulders, and feet and shoes readable. A beautiful action pose with overlapping parts is a keyframe, not a rig source.

- Build the rig at the angle the character will actually perform, such as a three-quarter view for dialogue and action. Keep a front view as a reference only, because a front rig does not transfer cleanly to an angled performance.

- Check the source pack actually separates the parts the performance needs, such as eyes, mouth, arms and legs, before rigging it. An expression sheet with fused limbs can carry dialogue at best and cannot pass a gesture or walking gate however it is cut.

- Color-code the segmentation with flat, distinct colors per part before cutting, and have the image model do that coloring when hand painting would guess at boundaries. Check the colored version at full size for the grip on a prop, part boundaries and anything the color merged or split wrongly.

- Keep a visible inventory of every separately drawn part with its layer order and pivot. The user should never have to ask where the parts list is, and a missing part is found in the inventory before it is found in the animation.

- Follow a supplied asset sheet specification literally, including the exact piece count, rows and columns, view angles, expressions or mouth shapes, same scale, wide empty gaps and what must not appear. Distinguish what a reference image is for, since a layout and style reference for a new character must not be copied as the character, and an identity reference must keep its face and costume. Count the pieces in the generated result against the specification before calling the set complete. A sheet that looks right at a glance can still hold a duplicate piece and lack the one the rig needs.

- Split a countable set of slots across parallel conversations when speed matters, a small fixed batch of slots per conversation at the observed per conversation image cap, and open every conversation at once instead of queuing them. Give each conversation the approved design sample plus only the template images for its own slots, keep every finished slot, and inventory the whole set against the slot list for duplicates, missing rows and missing parts. Reassign a slot that has not returned inside the agreed window to another conversation or draw it centrally rather than letting one straggler hold the set, and when the user says ship now, assemble and deliver the best version in hand for each slot even below the usual score threshold, name the weak slots, and patch them afterwards.

- Own the collection of parallel work as a named step, not as something a notification will trigger. Give every parallel conversation its exact output path before it starts, check those paths and the conversation results as each piece returns, and assemble and deliver in the same turn the last piece lands. Finished sheets left uncollected for hours while the parent chat sits idle read to the user as work that never happened, and a completion handoff may never arrive. When the user asks where things stand, check the output paths first and hand over anything already finished before reporting status.

- Drop a reference image from every brief the moment the user corrects it as the wrong subject, including briefs already sent to parallel conversations that have not started drawing, and restate the design from the written specification and the remaining style reference. One wrong reference left in one parallel brief contaminates only its slots, so check which slots were drawn from it and redraw those instead of the whole set.

- Compare paired or repeated sheets cell by cell before regenerating. When the same numbered cell fails the same way across variants, such as a back of hand cell flipping to palm or one view duplicating another, treat it as a systematic model failure for that cell. Generate that cell alone and composite it in, or cut the sheet to drop the weak cell, instead of regenerating the whole sheet and likely repeating the same cells. Keep the good cells and their scale and style as the reference for the replacement.

- Draw a part rotation sheet as one chained roll, never as independent rows. Write the canon table first, naming where the thumb, elbow point, palm and back of the hand sit at every angle in the roll, then lock the first sheet and draw the continuing sheet from that locked sheet as its reference so the seam angles and the loop closure back to the first angle match in scale, position and hand side. Check row by row that the roll visibly changes and that palm and back are never mixed up, because rows that repeat the same side at successive angles pass a beauty check and fail as a rotation. Keep any reference that shows a different hand state, such as an open hand or an armoured arm, out of the brief for a closed fist or bare part sheet, since the model copies the reference state into the rows. Assemble the angles into a looping preview and measure overlap and centre jump at each step, naming the seam steps separately, before calling the roll clean.

- Normalize scale from one upright reference figure. Measure its height and width and scale every generated pose or figure to exactly that size before compositing, then check joins for scale jumps. Generated poses drift in size, and mechanical shrinking of a wrongly proportioned pose does not fix it.

- Audit the inherited character frame against a named outfit before recolouring it. List what the frame itself supplies, such as lower body garment, sleeve shape, shoes, hair length and the separate sitting or lying image sets, and check each against what the user named. A recoloured skirt frame is still a skirt however modern the top sheet is, so when the named outfit needs trousers, fitted sleeves or modern shoes the frame cannot supply, build or adapt a frame that can, and say so before generating sheets. Check the join where the top ends against where the lower garment starts in standing, walking and sitting poses, because a top normalised to the waist over lower trousers leaves a bare hip gap no sheet redraw can close.

- Check the assembly pipeline constraints on the source sheets before generating them, such as hair styles its mouth or face processing can handle, and follow the working sample the pipeline ships with. A sheet that looks right can still stop the build at a processing step, and redrawing it to the sample style is cheaper than discovering that after the full set exists.

## Draw what movement will reveal

- Draw an underlayer patch behind every moving part before animating, covering the hair, clothing and body the part hides at rest. A part cut from a flat image leaves a hole where it used to sit, and moving it must never erase what was behind it.

- Test each moving part at both extremes of its range and inspect the revealed area at full size. The underlayer only proves itself where the part has moved away.

- Draw limbs longer than the visible segment so the hidden length slides under sleeves and clothing. Put the elbow or knee pivot inside the garment opening, so rotation reads as a joint bending rather than a cut edge swinging.

- Separate the forearm from a wide sleeve or garment and deform the garment instead of rotating the whole piece as one rigid plate. A rigid sleeve is the usual ceiling on arm quality, and more iterations of the same cut do not raise it.

- Set layer depth per part and verify it at the extremes, such as a weapon arm passing behind hair and sleeve while the hand and grip stay readable. Check the prop sits in the hand in a natural grip with its default orientation clear before animating a swing.

- Treat polygons or cuts the user made by hand as the source of truth and apply them exactly. Score the result honestly even when it is worse, and name the structural cause, such as a rigid garment piece, instead of quietly reverting their edit.

## Generate layers amodally, then audit by numbers

- Have the image model draw each layer complete, including the regions other parts hide: back hair continued behind the torso, a lineless neck plug extended up behind the jaw, irises painted as full ellipses under the lids, brows completed behind bangs, and the clothing or hair behind a moving arm or prop. A layer that only contains what was visible at rest leaves a hole the moment it moves.

- Generate face layers on a zoomed crop around the head and paste them back at the original coordinates. Small features generated on the full canvas drift and reframe. The zoomed crop cuts registration drift and doubles facial resolution.

- Make closed eyes and mouth shapes by editing the whole face crop into the new state and cutting the changed pixels inside a feathered region clamped to the head interior. Generating a transparent patch separately misaligns it, and stray pixels above the lip shift the mouth anchor.

- Extract a whole-character silhouette cutout first and clip every other layer to it, so invented pixels outside the character are removed while amodal fill inside the silhouette survives. Keep color-locking off by default: copying master pixels onto lower layers prints ghost outlines of the layers above.

- Audit before rigging, with numbers: real alpha per layer, holes under about 1.2% of layer area, per-layer registration drift, and a re-composite of all layers against the source at a mean difference around 1 to 2.5 out of 255. Regenerate only the failing layer, then rerun cleaning and audit from the start, because one layer's fix can regress another.

- Guard the known failure spots deterministically: extend short neck plugs, strip stray islands above the mouth patch, and strip bright eyeshadow or skin out of the eye-white layer so an iris mask built from its alpha and brightness cannot bleed onto the lids.

- Draw brows twice when bangs cover them, once in place and once at half alpha over the front hair, and give the nose its own foreground depth so it parallaxes when the head turns.

## Rig the face as attached layers

- Split eyes, brows, nose and mouth into separate layers attached to the head movement, so expression changes never drag or blur the whole face. Draw mouth shapes for each speaking angle the rig uses, not only the front view.

- Make each movement either truly smooth and continuous or a fast, decisive snap. A gradual morph between distant poses blurs the eyes and leaves a ghost double image in the middle frames.

- Keep blinks fast, around a tenth of a second, and check the closed-eye layer replaces the open eye cleanly with no iris remnant.

- Inspect smile and speaking frames at full size before delivery. A broken mouth layer is invisible in a contact sheet and obvious to the user in the clip.

- Zoom into a crop of the face and each moving limb before delivery, not only the full frame. A mouth too small to read, a stray arm or a broken smile hides at full-body size, and dialogue that must be read belongs in a bust or closer framing.

## Animate and verify the defects users catch

- Check ground contact and the passing pose in every walk cycle, especially toe against heel overlap, feet sliding and legs crossing through each other. Retargeting real mocap fixes timing, not cut geometry.

- Hunt flicker by comparing consecutive frames and zooming into layer edges. Toggling layers, alpha fringes and expression swaps that alternate frame to frame read as blinking even when each still looks fine.

- Extract frames across the whole clip, including movement extremes, contact moments and expression changes, and score the weakest element first. Report the clip specs with the result, such as fps, resolution and render time.

- Prove a specific fix with before and after frames at the defect timestamp before claiming it is fixed. A code change aimed at a foot or a smile is not evidence the foot or smile is repaired.

- Count iterations against any loop cap the user sets and report the ceiling plainly when scores plateau. Name the structural change that could raise it, such as splitting a garment piece or redrawing an underlayer, instead of running more identical loops.

- Break a rigid-piece ceiling with a pack of separately drawn poses cut between decisively, each pose scale normalized, instead of more polygon tweaks on the same rigid piece. Pose packs carry action the single cut cannot, at the cost of drawing each pose.

- Use motion clips the user supplied before synthesizing gait or gesture, and name any move their set lacks before substituting another source. A hand-made sine walk beside a supplied mocap library is the wrong default.

- Check available memory before heavy local renders and run them one at a time when memory is tight. Parallel renders and background jobs starving each other look like a hang and waste the iteration.

## Available connectors

- Use `muse.connector_search` to find other connectors and `muse.skill_search` to find related skills.

- If nothing here fits, look on the web for a maintained API or MCP server and set it up with [Custom Connectors and MCPs](/opt/muse/skills/custom-connector-setup/SKILL.md), or build a custom connector.

## Alternatives for better results

- Keep a library of approved poses, mouth shapes and motion clips so each new scene reuses rig work instead of recutting the character.

- Render a short test at the final angle and size before building the full action set, since layer depth and underlayer gaps only show at performance scale.

- Pair the rig with locked keyframes for climax shots the rig cannot carry, and keep the rig for dialogue, walking and repeatable volume.
