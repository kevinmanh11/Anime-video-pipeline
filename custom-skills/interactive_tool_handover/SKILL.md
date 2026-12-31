# Interactive Tool Handover

## Inventory what must survive the edit

- Use this method whenever you build or change a tool the user operates by hand, such as a scene or character editor, a render studio, a notebook interface or a Space with controls.

- List the existing features before editing, including the ones the current request does not touch. A feature lost in an unrelated edit is a new break, not progress.

- Record the assets and data the user supplied, such as motion clips, images or presets, and confirm the tool actually offers and uses them. A placeholder movement or a built-in substitute is not the supplied asset.

- Snapshot every configuration, scene or layout the user saved by hand, with its exact values, before changing the tool. Compare against that snapshot after the edit and restore it unchanged unless the user asked to change it.

- Note the layout constraints the user set, such as one screen with no scrolling, controls on one side and the result on the other, phone use, or a default value. Treat each one as a requirement to verify, not a preference to approximate.

- Record the exact delivery form the user chose, such as one single file, a folder opened through its `index.html`, a Space, or a notebook, with no server or port when they said none. These forms are not interchangeable, and the lightest form that keeps every feature is the target, not the lightest form that drops features to fit.

## Build for live use

- Build the interface first for a notebook or studio test, preset with the default image, prompt and options so the user can press run without assembling inputs. Show a progress bar, elapsed timer and current stage inside the interface itself for any long job, because chat updates alone leave the surface the user is watching looking frozen.

- Put preview and editing on the same surface when the user adjusts positions, timing or options by hand, with a play preview in the same tool so placed positions can be watched in motion. Making the user render or export just to see a change hides exactly the errors they are trying to fix.

- Give every movable element start and end position controls, including secondary subjects, animals and props, not only the main character. A scene the user can place the hero in but not the bird, horse or falling object is half placed.

- Make every visible image selectable and editable, including faded start and end markers, ghost poses and destination placeholders, in every scene. A marker the user can see but cannot click reads as a broken picture, and a full strength destination pose reads as a second person, so render markers visibly distinct and labelled as markers while keeping the same drag, scale, flip and pose controls as a solid subject, and confirm play shows one subject travelling between them.

- Fit the whole tool inside one viewport in both dimensions. Scale the stage from the smaller of the available width and the height left after controls, because capping width alone still leaves a stage taller than the screen that forces scrolling to reach sliders.

- Keep one shared state when scenes or tabs must match. When the user sets zoom, pan or positions for one scene and expects the next scene or a merged tool to use the same framing, carry the identical values over instead of holding a separate zoom in each place. Two tools that each hold their own framing drift apart however carefully the user copies numbers between them.

- Save hand placement automatically as the user works, and read the saved values back yourself when they say they are done instead of asking them to paste a configuration block back into chat.

- Make the first paint show the subject itself, head and body included, never a loading message standing in for it. Preload or bake in the default subject and the assets its first view needs, lazy load only what later tabs or modes need, and remove duplicated embedded assets that inflate the first load. Measure the time until the subject is visible, not the time until the page shell appears. A background that renders while heavy character layers are still loading is a failed first paint, so lighten, split or progressively load those layers until subjects appear with the scene on a cold throttled load.

- Keep the controls the user asked for visible with plain labels and the defaults they set. Do not add headings, helper lines or extra buttons they asked to remove, and do not bury a basic option behind a tab they did not ask for.

- Keep the scope the user named exactly, such as cutting one named part and not its neighbour, and show the inventory of items the tool holds, such as separately drawn parts, where the user can see it without asking.

- Split long notebook or studio code into small, clearly named files that the visible cells or controls only call. A single long cell or file is where edits silently break unrelated controls.

- Honor an explicit clean restart literally. Delete the old cells, controls and stale state and rebuild from the interface, instead of reopening the previous notebook or layering a new test on top of it. Preserve only the saved configuration the user told you to keep.

## Exercise it yourself before handover

- Run the finished tool live yourself before saying it is ready. A builder report, a code read or a page that merely loads does not prove the controls work.

- Press play and watch the whole sequence, not just the first moment. Check that subjects actually move, in the intended direction and order, with a normal pose and head and limb orientation at full size.

- Verify each named part visibly moves between its extremes, legs included, by comparing frames or measuring displacement. Playback running is not proof of movement, and a part with no joint or separate piece has a structural limit to state plainly instead of implying a bone rig exists.

- Work every tab and mode yourself at the size the user will use, especially a newly added preview or movement tab. Confirm the subject actually moves there, because playback in one mode says nothing about a mode that opens blank or frozen.

- Work the editing path the way the user will. Add, remove and reorder segments or items, switch subject or scene while an item is selected and then edit, and confirm the edit lands on the selected subject only.

- Exercise the pointer interactions themselves, not only the buttons. Drag each subject, pan the background, move the zoom slider, use mouse drag or wheel zoom if the tool offers it, flip a subject left to right, and switch scenes from the dropdown if there is one. Confirm the subject actually moves, scales and flips with no jump, and when a drag zoom path is faulty, remove or disable that path and leave the working slider as the only zoom instead of shipping both.

- Check a depth entrance in the play preview, where the figure grows along its path from far to near with real stepping motion rather than sliding at one size. Set zoom, pan and positions in one scene, switch scene or tab, and verify the identical values carried over where framing must match.

- Save, reload and reopen the tool, then check the saved state and the user snapshot from the inventory are still intact. A save indicator is not proof the data persisted. Repeat that check in each delivery form separately, because saved state inside a hosted card and saved state in a standalone file live in different storage and one persisting says nothing about the other. State plainly which form you can read back yourself and which form keeps its state only on the user device.

- Try the extremes the controls allow, such as smallest and largest scale, nearest and farthest position, and empty or single item states. Edge states are where labels overlap, values slide sideways and empty lists show a phantom item.

- Check the layout at the real viewport, including a phone-sized one when the user works on a phone. Confirm stage, controls and sliders are all visible together, with no scrolling where none was wanted and no control cut off or pushed below the fold.

- Load the largest result the tool can show and confirm it does not overlap or cover the controls, with any spacing the user specified measured in the rendered layout. A result pane that covers the options only appears once real output is on screen, not in an empty tool.

- Run one real job end to end through the interface before handover when the tool exists to produce output, such as one actual render or one scene. Controls that respond are not proof the job behind them completes, and when the user asked to test it themselves before a longer run, stop after that one unit and report instead of scaling up.

- Exercise file input with a real file of the type and size the user will supply, through the exact path they will use. An upload control that renders is not proof the uploaded file reaches the code that consumes it, and session state after a pause or reload is where that path breaks.

- After removing a feature the user asked to drop, verify the remaining path works on its own and no stale control, label or error message still refers to the removed feature. A half-removed feature leaves the user hitting errors from code they asked to delete.

- Test the exact handover artifact in the form the user will open it, cold. Download and unzip the package, or open the shared page fresh away from the development folder, with no cache, at phone size when the user works on a phone, on a throttled slow network, and through the exact address form their device gets, with and without a trailing slash. Open every tab on that first visit and screenshot each one with the subject visible, and confirm every asset and layer loads with a count matching the inventory and no relative path that only resolves on your machine or from one entry address. A tool that works warm in its Space can still ship a package with missing layers, and a tab that only works after another tab loaded its assets fails the user who opens it first.

- When the package is meant to unzip over an existing project, simulate that exact unzip into a copy of the target root before handover and confirm every file lands where the tool looks for it. A package nested one folder too deep unzips cleanly and still leaves the new work invisible, so check the archive root itself, keep it flat against the stated target folder, and name any existing file the package overwrites together with the revision your version was based on, so the user can compare before replacing newer work of their own.

- Check that every asset a scene, tab or preset references actually exists inside the package or repository, and search the code for hardcoded paths from one operating system or one machine. A tool that runs where it was built can still fail every scene elsewhere on one missing referenced file or one fixed browser path, and that only shows when you run it away from its home folder.

- When fetching a large repository or asset set file by file through an API to test it, prefer one archive download, and otherwise fetch in a single stream with the subset needed to run first and a size check that lets an interrupted fetch resume. Parallel per file fetching can trip a rate limit after a few dozen files and leave neither the tool nor the test runnable, while the prioritised single stream finishes the part that matters first.

- Fix every break you find and rerun the failing path before handover.

## Hand over with what you actually checked

- Say which paths you exercised live, such as play, segment editing, save and reload, and which you did not test. Never claim a thorough test on the strength of a subagent or builder claim alone.

- Show the live state with a screenshot or short recording when the result is visual. The user judges position, scale and pose from the picture, not from a description of them.

- Name any remaining flaw and the next fix in the same message. A known bug reported by you costs a sentence, and the same bug found by the user costs trust in every earlier claim.

## Available connectors

- Use `muse.connector_search` to find other connectors and `muse.skill_search` to find related skills.

- If nothing here fits, look on the web for a maintained API or MCP server and set it up with [Custom Connectors and MCPs](/opt/muse/skills/custom-connector-setup/SKILL.md), or build a custom connector.

## Alternatives for better results

- Keep a short regression checklist in the project and rerun it after every edit, adding each break the user catches as a permanent line. The checklist grows from real failures instead of guesses.

- Keep the previous working version reachable until the new one passes its live check, so a regressing edit can be rolled back instead of repaired under pressure.

- Record a scripted smoke run for controls that can be driven automatically, and reserve manual checking for pose, layout and other visual judgments.
