# Locked Keyframe Video

## Lock what must not change

- Use this method whenever a video, GIF or image sequence is built from keyframe or storyboard images, or when the user asks to lock a scene before rendering.

- Write down the invariants before generating anything. Cover character and prop counts, distinctive features such as heads, markings, sails or weapons, clothing, camera angle, background, lighting and each subject size relative to a fixed anchor object in the scene.

- Write down, per frame, the few elements allowed to move or change and the exact change each one makes. Everything not on that list stays identical, including subject scale, so a figure is never drawn larger in a later frame just to be easier to see.

- Get the keyframes approved before an expensive render when the user asked to lock or approve the scene first. Rendering from unapproved locks wastes the render on a scene the user would have rejected as stills.

- Treat approval of the script, approval of the keyframes and approval to render as three separate gates when the user sets an approval rule. Present the finished keyframe set and stop at the gate instead of rendering ahead on an earlier yes.

## Anchor multi-scene work to a character sheet

- Make or obtain a character sheet before drawing scenes when the same characters appear across several scenes. Lock each character's face, hair, age, outfit and outfit colors, signature props and relative height on that sheet first.

- Anchor every scene keyframe to the character sheet, not to the previous scene. Scenes that cut to a new place are independent generations, and chaining them compounds drift from scene to scene.

- Check each scene keyframe against the sheet and the script beat for that scene before showing it. Confirm the exact cast count, that nobody uninvited is present, that the character who performs the action is the one the beat names, and that the image shows that beat rather than a generic scene with the right characters.

- Redraw a scene that breaks the sheet yourself and check the replacement at full size before presenting the set. Do not present a set you already know is inconsistent and let the user catch it scene by scene.

- Count the expected scenes against the finished keyframes before sending, then send the complete set in scene order with the prompt for each scene when the user asks for prompts. A set sent short or out of order forces the user to audit completeness instead of judging quality.

## Plan scene density and test scope before rendering

- Give each scene one action beat at its natural pace and derive the scene count from the target duration. Stretching one beat to fill a long clip reads as slow motion however smooth the frames are.

- Add scenes or shorten the clip when the action feels slow, and treat a post speed change as a pace decision with its own result to check. Report the effective pace after any speed change, not only the rendered duration.

- Count attempts against any cap the user sets for an experiment and stop and report at the cap. Vary one thing per attempt where practical so the comparison shows what helped, and keep the working surface unchanged when the user forbids new cells, files or controls for the test.

- Stay inside the stated purpose of a test. A test of whether a configuration fits a memory limit is not a quality test of a heavier model the user excluded, and pulling that model in answers a question nobody asked. Name the test question and its pass criteria before running, and check prior approvals and interfaces from earlier sessions before asking again or rebuilding them.

- Never rerun a recipe that already failed unchanged at higher volume, with more seeds or scenes, and call it a fix. Change the cause or the structure, such as locks, model, resolution or scene split, or stop and report the ceiling with the evidence.

## Generate each frame from the previous one

- Within one continuous scene, edit from the previous approved frame as the reference image instead of regenerating the whole scene from a text prompt. A fresh generation redraws every invariant and drifts.

- State the preserve list and that frame's allowed changes in every edit prompt. Name the counts and features that must survive, and forbid scale growth, duplicated props and new subjects when those are not allowed changes.

- Build intermediate frames sequentially, each from the frame before it, rather than generating all of them independently from the first frame. Independent generations drift apart and the drift compounds toward the end of the sequence.

- Change one thing per edit when a frame needs several changes. Verify that change landed before asking for the next one, so a failed edit is caught while it is still the only difference.

- Prefer a masked or regional edit, or compositing the moving element over the locked frame, when the tool supports it and only a small region changes. Regenerating the full frame to move one element risks every invariant for no benefit.

## Verify every frame at full size

- Open each generated frame at full size with `muse.read` and compare it against the invariant list and, within a continuous scene, the previous approved frame, or against the character sheet when it opens a new scene, before showing it or rendering from it. A contact sheet or thumbnail strip hides exactly the flaws that matter here.

- Count the characters and props in the new frame, check each distinctive feature is still present and unchanged, and check subject size against its anchor object. Duplicated weapons, lost heads and figures that grew are the common failures.

- Check the requested change actually happened and reads clearly at full size, such as a turn in the stated direction, a new position or an added action. If the frame looks unchanged or the change is ambiguous, regenerate it instead of presenting it as done.

- Reject and regenerate any frame that breaks an invariant, even when it looks good on its own. One drifting lock forces the video model to morph between two different scenes.

- Report what changed and what you verified stayed the same when you show the frames. Name any remaining flaw plainly instead of letting the user find it.

## Verify the whole rendered clip

- Extract and inspect frames across the whole timeline before presenting the clip, at least every second and at the start and end of each segment and every impact, transition and join. Checking only the start, middle and end misses effects and errors that appear for a second in between, and joins are where scale drift, duplicated props, morphed features and held frames that pause the video hide.

- Zoom into the face and any moving feature on mid transition frames at full size. A blend or morph that looks clean at thumbnail size can still show a ghost double image there, so claim no ghost only after those frames pass.

- Score the clip dimension by dimension when the user sets checkpoints, using their exact list. A useful default list is face, weapon or prop, outfit, action, rhythm, background, effects, strange errors, lock adherence and specs, each scored out of 10 with the total capped by the weakest dimension rather than averaged.

- Lead the report with the weakest dimension and the timestamp that proves it. A clean average over a failed dimension is how a clip with one glaring error gets presented as ready.

- Re-render from clean locks when the user asks to remove a generated effect or redo a segment, sweeping seeds if the effect keeps returning. Erasing the effect in post is a different method that can leave trails, so use it only when the user asks for it or agrees to it as the cheaper route, and label the result as a post edit with its own specs.

- Check the locks themselves for the effect before re-rendering. A lock that already shows the unwanted effect teaches the model to reproduce it however the prompt forbids it.

- Inspect the last seconds of each segment as closely as the first. Effects and subjects that should finish or disappear can return near the end, and a reset to the first frame can hide in the tail.

- Write the end state into the prompt as a finished result that occupies the frame, such as the broken object and settled dust with empty air where the effect was. A prohibition alone does not make an effect end, and a first frame that already shows the impact leaves the model to invent what follows it.

- Trim duplicated held frames and overlap or crossfade joins when segments pause where they meet. The motion should read as one continuous shot unless the user asked for cuts.

- Re-render only the failing segment from corrected locks when a join or end frame breaks an invariant. Keep the segments that already pass, and retake independent scenes separately instead of chaining a retake through its neighbours.

## Deliver each clip with its specs

- Show or download each finished scene as it lands when the user asked to see scenes as they finish, instead of holding everything for one batch at the end.

- Report the fps, seed, resolution and render time with every clip you deliver, plus the per-scene and total render time for a multi-scene set, retake count and time, total machine time and seconds of finished video kept. A clip delivered without its specs cannot be reproduced, compared or retaken on purpose, and cost per usable second, not the fastest single render, is what decides whether a route can carry production.

- Keep frame rate and motion pace separate when the user asks for faster movement. Raising fps or interpolating smooths motion without quickening it, so quicken the action in the prompt or render at a faster pace and speed the result up in post, and compare the interpolation time against rendering at the higher fps natively before choosing it.

## Available connectors

- Use `muse.connector_search` to find other connectors and `muse.skill_search` to find related skills.

- If nothing here fits, look on the web for a maintained API or MCP server and set it up with [Custom Connectors and MCPs](/opt/muse/skills/custom-connector-setup/SKILL.md), or build a custom connector.

## Alternatives for better results

- Use fewer locks, such as first and last frame only, when the model holds a simple scene well. Every extra lock is another chance to drift and another join to verify.

- Add character or scene reference images alongside the locks when the model accepts multiple references. References anchor identity while locks anchor composition.

- Overlay a pixel difference or blink comparison between consecutive locks when a change is subtle. It shows at once whether only the allowed elements moved.
