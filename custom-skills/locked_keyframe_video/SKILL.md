# Locked Keyframe Video

## Lock what must not change

- Use this method whenever a video, GIF or image sequence is built from keyframe or storyboard images, when a pose chain is composited over a locked background, or when the user asks to lock a scene before rendering.

- Write down the invariants before generating anything. Cover character and prop counts, distinctive features such as heads, markings, sails or weapons, clothing, camera angle, background, lighting and each subject size relative to a fixed anchor object in the scene.

- Write down, per frame, the few elements allowed to move or change and the exact change each one makes. Everything not on that list stays identical, and subject scale changes only as a planned depth change on that list, so a figure is never drawn larger in a later frame just to be easier to see.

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

- Pick the hardest representative action for a timed gate test, such as a jump, turn or full swing, never an easy standing or guard pose that flatters the route. Time the test from the request to the delivered clip, including guide preparation, drawing, cutting, measuring and packaging, and report the drawing time separately from that total. A route whose drawing step takes seconds can still take minutes end to end, and the overhead is usually the part that can be cut by preparing guides ahead, drawing in parallel and scripting the post steps.

## Probe an intermittent video tool before fanning out

- Render one scene first when the video tool has been region blocked or intermittent before, even if it worked earlier the same day. Fan out to parallel scenes only after that first render actually returns a clip, because availability can flip between sessions and parallel calls then all fail the same way.

- Prove a remote notebook or render session is alive before announcing that a render has started. Run one trivial execution in the live kernel and confirm the code, model files and inputs the job needs actually exist in that session, because a saved interface can reopen showing its old ready message and old settings over a dead kernel and a reclaimed sandbox. An upload that reports success while its preview still shows no image, or a render timer that does not move, is a dead session until proven otherwise, and setting parameters on it is not progress. Report the session as unverified until that probe returns, and name what must be rebuilt when the probe fails instead of leaving the user waiting on a render that never started.

- Stop at a lasting region or account restriction and do not retry the other scenes, reword prompts or try another route around it. Report plainly that no clip exists and therefore no fps, seed or resolution can be reported, keep the prepared locks and prompts, and offer the still image route instead.

- Follow the user's pivot at once when they choose stills over video. A locked background with a generated pose chain is a different production method with its own checks below, not a degraded retry of the blocked render.

## Build a pose chain over a locked background

- Generate one empty locked background and the character poses separately on a plain key colour, then cut the poses out and composite them over the background. Inspect the cut edges at full size for colour fringe before compositing, especially where automatic segmentation can merge touching hair, clothing or neighbouring figures.

- Check that the poses in a sheet actually differ where the action needs it before building. Near identical walk poses with unreadable legs produce gliding with a bob, however smooth the composite is, and details such as footwear can drift from the reference across a sheet.

- Plan the choreography as one sequential chain of distinct poses and count the pose uses against the duration before generating. Reuse a pose only where repetition is natural, such as a walk cycle or a mirrored turn, and generate more sheets rather than looping a small set through a long clip.

- Check the guide itself travels before painting over it. Measure how far the head, body centre and feet move across the guide frames, and reject a guide where only the weapon or one limb moves while the torso and legs hold one stance, however clean the spacing measures. Painting faithfully over a near static guide produces a figure striking in place, and no cutting or assembly step can add the missing lunge, weight drop, torso turn or step change afterwards. Choose a guide clip whose whole body performs the beat, and check a held middle section too, since a clip can travel at the ends and still freeze through the strike. Scale the guide figure down inside its cell with a clear margin on every side before drawing, especially at foreshortened or top down angles where the model enlarges the shortened body to compensate, because a figure that touches the cell edge gets limbs clipped and fragments of the neighbouring pose intrude into the cut frame.

- Draw the intermediate frames on a motion guide whenever smoothness matters, such as guide frames rendered from a motion clip the user supplied, with the model only painting the character surface over the guide pose. Free drawn rows and sheets each place the figure independently, so position, scale and limb arcs drift inside a row and break hardest at row and sheet boundaries, and more frames of that drift still judder. Budget enough real drawn intermediate frames for each action and for the transition into the next action, since a crossfade or warp between distant poses is a fallback that ghosts, not a substitute for drawn spacing. Count that budget against the real duration and speed of the motion, not against the action name alone, because a fixed frame count spread over several seconds of fast movement leaves each drawn pose too far from its neighbour however well the sheets chain together. A long fast move needs proportionally more drawn frames, and the spacing in seconds between drawn poses belongs in the plan beside the frame count.

- Measure smoothness before delivery instead of judging by frame count. Compute the overlap between adjacent frame silhouettes and the jump of the body centre between neighbours, and report the lowest and median overlap with the frame numbers of the breaks. A low overlap at a fast strike can be correct spacing, so chase even spacing and stable registration rather than a fixed high overlap on every pair, and add drawn frames only in the segment that breaks. Recentring by the whole silhouette lets a weapon drag the body, so anchor on the body centre and keep the planned travel arc.

- Cut sheets on the fixed grid and keep the original canvas coordinates of every pose. An extractor that fits each pose to its cell rescales wide poses down and compact poses up, which destroys film registration even when it suits a game atlas. Keep guide marks and signal colours clear of the key colour, such as magenta marks on a green key or a magenta key under blue marks, or the marks cannot be separated from the background afterwards.

- Plan the blocking path across the whole scene before compositing, with waypoints in the foreground and background and on both sides. Scale the figure by depth, flip it to face its travel direction, and keep enough margin that hair and sleeves are not clipped at the frame edges. A character performing in the centre of the scene for the whole clip is a blocking failure even when every pose is good, so verify positions on a timestamped contact sheet.

- Split the tempo by action group instead of running one pace throughout. Keep locomotion fast and continuous, and slow the featured action down so each form can be read.

- Give each featured pose a clear hold, then a fast transition, then the next hold. Freeze position, scale, angle and motion effects during the hold, and concentrate all travel and crossfade into a few transition frames. Spreading the change evenly across the whole pose slot reads as slow drift and blur, and neither the hold nor the snap survives.

- Match the output frame rate to the display the user will watch on, as a constant frame rate with each pose held for a whole number of frames, and verify the frame timestamps are evenly spaced. A higher frame rate than the display refresh judders when the display drops frames unevenly, so 120fps is not smoother than 60fps on a 60Hz screen. Add light motion blur or frame blending and use a widely hardware decoded codec so playback itself does not drop frames.

- Test motion interpolation on one short featured segment before applying it to the whole clip, and check the interpolated frames for ghosting and warped clothing or hair. Report interpolated frames as estimated motion, not drawn poses, and compare the processing time against building at the target frame rate directly.

- Check the delivered file size and playability for the format chosen. A full size 60fps GIF can reach tens of megabytes and open slowly on a phone, so keep a video master, deliver a smaller GIF when that is the requested form, and say which is which.

- Count generated images per conversation when delegating sheet generation in parallel. Image tools can cap generations per conversation, and retrying inside a capped conversation fails every call the same way. Open a fresh conversation for the next batch, keep each batch at or under the observed cap, and record the count so a capped batch is recognised at once instead of retried.

## Keep choreography continuity across sheets and angle changes

- Write a continuity ledger before generating action sheets, one line per character per beat. Record screen side, facing and gaze direction, travel direction, which hand holds each prop, which hand strikes, blocks or sheathes, and the foot anchor and figure height at the start and end of the beat. Record the start facing and end facing of every turn as their own entries, whether a prop is present or explicitly absent, and how much the free limbs swing, since a named style such as a martial art kick carries its own stance, turn and arm discipline that a generic action prompt loses. Check the first sheet against that ledger before the rest fan out, because a wrong start facing or an unwanted prop drawn into every sheet costs a full redraw. Check every sheet against the ledger at full size before compositing, because a prop that changes hands between running and fighting, or a strike thrown with the prop hand, is invisible in a thumbnail and obvious in motion.

- Keep a held prop in the same hand through locomotion, fighting and sheathing unless the choreography names a hand change as its own beat. When a character strikes or sheathes while holding a prop, use the other hand unless the beat says otherwise, and state the hand and its direction in the generation prompt for that beat.

- Translate anatomical left and right into screen side for every facing before generating, and put both in the prompt, such as the anatomical right arm on the left side of the picture. A bare instruction to use the right hand fails when the chest turns toward the viewer or the figure faces the opposite way, and the error survives a beauty check because the drawing still looks good. Check the prop hand by which side of the picture it is on against the ledger, for the empty arm as well as the prop arm. Mirroring a reference flips anatomical handedness, so a mirrored pose needs the upper body and prop hand redrawn, never a plain flip passed off as the same hand.

- Draw contact between two characters in one shared image, with both figures in the same pose space, so weapons or limbs actually meet. Compositing separately drawn fighters rarely lines up at the contact point. Solo locomotion and solo swings can stay as separate sheets at the locked angle, and opponents should counter with different moves rather than mirroring the same move at each other. Pace the striking limb slowly enough for the contact to read, hold the actual collision for several frames, and sequence approach before exchange, so fighters first close the distance and only then trade blows that visibly meet instead of passing near each other.

- Give every leg a full contact cycle in locomotion and stepping beats. A raised leg extends down, plants flat on the ground line under load, pushes back, and only then folds up again, so no leg stays folded through the phase where it should carry weight. Mark the ground line and the contact foot in the guide cells when the model keeps shortening the planting leg, remove the marks after drawing, and verify the drawn foot actually reaches the ground line in the finished frames. Motion data that contains a contact phase proves nothing about the drawing, and a contact the viewer cannot read against ground or shadow might as well not be there.

- Register positions across sheet boundaries before delivery. The last pose of one sheet and the first pose of the next must share the same foot anchor and figure height unless the beat moves them, and any jump in pixels at the seam gets fixed in the composite rather than explained. Measure the anchor and height on both sides of every seam, and measure body width and silhouette area frame by frame across the whole sequence as well. Height can balance perfectly while one whole sheet is drawn thicker than its neighbours, and that sheet reads as a sudden zoom toward the viewer. Fix a thick sheet by easing its frames back toward the neighbouring width around the support foot while keeping height and ground line unchanged, or redraw that sheet, and remeasure before delivery.

- Normalise figure size by body landmarks, never by tight cropping each drawing and equalising the crop heights. A pose where the weapon, skirt or hair fills more of the frame then shrinks the body itself, and a compact pose grows it, so height drifts pose to pose while every crop measures equal. Keep the original canvas registration and one uniform scale where the drawings share a canvas, or scale from head to foot and belt position against an upright reference, and verify body height in the opening scene as well as mid action.

- Check that a pixel identical half does not freeze against a moving half. Legs cycling under a locked upper body, or a striking upper body over locked legs, reads as a cut out unless the locked half carries its own secondary motion such as bob, counter swing or cloth follow through, and the join between halves needs its seam inspected at full size for key colour fringe where the two drawings meet.

- Choreograph retreat and re-engagement as travel, not as a cut or a turn. After an exchange, each character glides back in opposite directions while keeping gaze on the opponent, then glides back in, with no scene cut and no turned away facing. Flip an existing retreat pose when the direction is wrong instead of redrawing a figure that looks away.

- Treat an angle change as the same place seen from another side, never as a new place. List the landmarks that must persist across the frontal and angled views and where each one sits in both, and reject a view where the building type or terrain changes, such as a row of houses becoming a cliff or a three sided house. Lock the running angle too, so figures travel along the ground plane instead of rising into the air.

- Treat zoom as a camera move on the same background at a named beat, not as a redraw. Move the character within reach of what they strike first, then zoom, then land the impact, such as a chase reaching a wall before the punch that breaks it, and keep subject positions unchanged across the zoom. When an impact changes the environment, swap only the background state at the same framing and keep that changed state for the rest of the scene, with no cut back to the intact background.

- Whitelist ambient motion layer by layer. Name which layers move and how fast, such as clouds drifting very slowly or grass swaying in place, and lock everything else, such as mountains, rocks and the ground under the feet. Sway in place and translation across the frame are different motions, and a locked layer that slides breaks the scene.

- Check figure height before, during and after a featured action against the depth path. Height follows depth only, so a figure that grows for the action and shrinks again after it pops even when each frame looks fine alone. Stop locomotion before a stationary action such as shooting, and keep the height it stopped at.

## Generate each frame from the previous one

- Within one continuous scene, edit from the previous approved frame as the reference image instead of regenerating the whole scene from a text prompt. A fresh generation redraws every invariant and drifts.

- State the preserve list and that frame's allowed changes in every edit prompt. Name the counts and features that must survive, and forbid scale growth, duplicated props and new subjects when those are not allowed changes.

- Build intermediate frames sequentially, each from the frame before it, rather than generating all of them independently from the first frame, unless a motion guide already locks the spacing of every frame. Independent generations drift apart and the drift compounds toward the end of the sequence.

- Change one thing per edit when a frame needs several changes. Verify that change landed before asking for the next one, so a failed edit is caught while it is still the only difference.

- Prefer a masked or regional edit, or compositing the moving element over the locked frame, when the tool supports it and only a small region changes. Regenerating the full frame to move one element risks every invariant for no benefit.

## Verify every frame at full size

- Open each generated frame at full size with `muse.read` and compare it against the invariant list and, within a continuous scene, the previous approved frame, or against the character sheet when it opens a new scene, before showing it or rendering from it. A contact sheet or thumbnail strip hides exactly the flaws that matter here.

- Count the characters and props in the new frame, check each distinctive feature is still present and unchanged, and check subject size against its anchor object. Duplicated weapons, lost heads and figures that grew are the common failures.

- Check the requested change actually happened and reads clearly at full size, such as a turn in the stated direction, a new position or an added action. If the frame looks unchanged or the change is ambiguous, regenerate it instead of presenting it as done.

- Reject and regenerate any frame that breaks an invariant, even when it looks good on its own. One drifting lock forces the video model to morph between two different scenes.

- Treat a request to make frames sharper or clearer for video as a request to redraw every frame at higher resolution, not as a sharpening pass over small frames, and keep source frame size separate from output size. A modest output such as 720p still needs source frames large enough that the figure fills its share of the frame without upscaling. Redrawing each frame alone at maximum resolution breaks registration again, because every generation places and scales the figure afresh, so redraw several poses together on one sheet at the locked canvas and anchor, or lock each frame to its guide, then remeasure adjacent overlap against the approved pose pass before delivering.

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

- Trim unintended duplicated held frames at segment joins and overlap or crossfade joins when segments pause where they meet. Deliberate pose holds inside a segment stay, and the motion should read as one continuous shot unless the user asked for cuts.

- Re-render only the failing segment from corrected locks when a join or end frame breaks an invariant. Keep the segments that already pass, and retake independent scenes separately instead of chaining a retake through its neighbours.

## Deliver clips and image sets with their specs

- Show or download each finished scene as it lands when the user asked to see scenes as they finish, instead of holding everything for one batch at the end.

- Size image set archives by measured megabytes, not by picture count. Splitting evenly by count still ships archives too large to finish downloading when each full size image is heavy, and the smallest last archive arriving proves nothing about the rest. Weigh each archive before posting, split or convert to a lighter format at the same dimensions and file names until every archive sits under the size the user can actually download, verify each archive listing, and never redraw finished pictures to fix a packaging problem.

- Report the fps, seed, resolution and render time with every clip you deliver, plus the per-scene and total render time for a multi-scene set, retake count and time, total machine time and seconds of finished video kept. A clip delivered without its specs cannot be reproduced, compared or retaken on purpose, and cost per usable second, not the fastest single render, is what decides whether a route can carry production.

- Record the time from the user's request to the delivered result in the project log as work happens, split into preparation, image generation, build and export, and report that total with the clip, image generation time included. Render or assembly time alone hides the generation and waiting the user actually experienced, and a failed or blocked attempt still gets its elapsed time recorded.

- Keep frame rate and motion pace separate when the user asks for faster movement. Raising fps or interpolating smooths motion without quickening it, so quicken the action in the prompt or render at a faster pace and speed the result up in post.

## Available connectors

- Use `muse.connector_search` to find other connectors and `muse.skill_search` to find related skills.

- If nothing here fits, look on the web for a maintained API or MCP server and set it up with [Custom Connectors and MCPs](/opt/muse/skills/custom-connector-setup/SKILL.md), or build a custom connector.

## Alternatives for better results

- Use fewer locks, such as first and last frame only, when the model holds a simple scene well. Every extra lock is another chance to drift and another join to verify.

- Add character or scene reference images alongside the locks when the model accepts multiple references. References anchor identity while locks anchor composition.

- Overlay a pixel difference or blink comparison between consecutive locks when a change is subtle. It shows at once whether only the allowed elements moved.
