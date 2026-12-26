# Frequent Progress Reports

## Separate the worker from the reporter

- Use this method when the user asks for progress every few minutes or less on a long job such as a render, search, build or quality iteration loop.

- Keep the reporter read only. It reports status and never renders, searches, fixes, scores or continues the underlying work.

- Give the worker one small status file to update after each round, phase or failure. Keep the full log for detail and never make the reporter reconstruct status from it.

- Write the status file atomically by writing a temporary file beside it and renaming it over the old one, so a report never reads a half written update.

- Keep only the fields a report needs in the status file, such as round, state, score or result, current step, next step, artifact name, update time and expected next update time. Keep it to a few lines however long the job runs.

- Record the basis of any time estimate in the status file, such as warm or cold start and which stages it includes or excludes, like setup, download, queueing or diagnosis. A measured time for one stage is not an estimate for the whole job, and quoting it as one is how a report promises a finish the work cannot meet.

- Update the estimate and its basis in the status file as soon as a run proves the old number wrong, noting in the status file that it changed and why so the next report carries the new number. Leaving a stale estimate standing while the job runs past it reads as a broken promise, not a delay.

- Maintain the status file yourself from worker handoffs when the worker cannot write it, such as a browser task or a remote notebook session. Update it on every handoff and milestone you receive, and record the last confirmed step rather than leaving the reporter to hunt for evidence.

- Accept a stale status report when no handoff has arrived since the last update. A reporter that goes looking through logs, download folders and browser windows to fill the gap is the design that times out.

## Set up a report that fits its budget

- Read `~/docs/chat/scheduling-and-watching.md` before creating or changing the schedule, and check existing jobs with `cron.list` first so one job does not report twice.

- Write the scheduled body so each run reads only the status file. Name that exact path in the body instead of pointing the run at a project folder.

- Copy this body shape and fill in the bracketed parts instead of composing a fresh investigation each time. Keep the prohibitions in the body, because a reporter told to find the newest evidence will widen its own search until it runs out of budget.

```text
Report progress on [job] in [language], in 1 to 2 lines.
Read only [exact status file path] with one muse.read call. Make no other tool call.
Do not read logs, list folders or downloads, check browser windows, or load any tool namespace.
Report the time, the step and result in the status file, its update time, and any estimate with its basis exactly as recorded.
If the expected next update time has passed, say the status is stale since that update time and do not claim the job advanced.
If the status file is missing, report that and stop. Do not search for a substitute source.
Do not render, fix, continue or stop the underlying work, and do not remove this schedule.
```

- Allow at most one tool call per report run. A short cadence usually carries a short run budget, and loading a deferred tool namespace or checking a second source can spend most of it before any report is written. Logs and output folders also grow while the job runs, so a search that fits at setup may not fit later.

- Send a no-change scheduled report only when the user asked for a report every run. A live session cadence the user set is that ask, and its updates follow the live session section below.

- Keep schedule removal with the coordinator that owns the job, not the reporter. Deciding whether the job is finished is extra investigation inside the run budget, and the coordinator already learns of completion from the worker handoff.

- Test one run before relying on the cadence and confirm it finishes well inside its time budget. Shrink the body before relying on a run that barely fits.

## Keep a live session visible

- Report in the chat at the cadence the user set for a live session they are watching, such as a remote notebook or browser task, even when there is no news. Silence while waiting for a handoff is what makes the user ask where things stand. When the user is waiting on a repair or test round they demanded, send milestone updates without waiting to be asked, and scope any cadence they set to that job alone, removing it when the job ends instead of carrying it into other work.

- Put the current stage, elapsed time in it, stages still remaining and next milestone in each live update, and report an error in the same update with whether you are restarting it or need the user. Never leave a stuck or failed step unmentioned until the user notices, and never quote the render or compute step time as the expected turnaround when setup, upload, model loading, queueing, download and quality checks take far longer.

- Use the channel the user named for status, such as a paired session log, while still acting in the surface they watch. Switching the status source without saying so reads as going dark.

- Answer a why is this taking so long or where is it question immediately, from the last confirmed state and with the stage breakdown and measured elapsed time per stage, instead of waiting for the next scheduled tick. Check the surface the user is watching for an error they can already see before reporting clean progress over it.

## Report only what the status proves

- Lead with the time, round or phase and the newest verified result. Add the current step in one short line.

- Say the status is stale and give its last update time when the expected next update time has passed with no new status. Do not present an old score or round as current progress.

- Say a field is unknown when the status file does not record it. Never infer a score, completion or next step from a filename alone.

## Repair timeouts instead of repeating them

- Treat two timeouts of the same report job as a design fault to repair, not as noise to leave running. Shrink the body to the copied template above and verify one repaired run. A body that names several evidence sources needs this repair at setup, before its first timeout.

- Keep the cadence the user asked for while repairing. Propose a slower cadence only after a minimal status read still cannot finish in time, and say plainly that the requested cadence is not being met until they choose.

- Check whether a timed out run still delivered before sending a replacement report, so repair does not double report the same round.

- As coordinator, remove or disable the report job in the same turn the user says stop or the worker handoff shows the job finished. Confirm the underlying worker and the reporter are both stopped when the user asked to stop the work itself.

## Available connectors

- Use `muse.connector_search` to find other connectors and `muse.skill_search` to find related skills.

- If nothing here fits, look on the web for a maintained API or MCP server and set it up with [Custom Connectors and MCPs](/opt/muse/skills/custom-connector-setup/SKILL.md), or build a custom connector.

## Alternatives for better results

- Report on each completed round instead of on a clock when rounds finish at uneven times and the user mainly wants each result as it lands.

- Use a hook on the status file change when the user wants to hear only about changes, and reserve a frequent cron for an explicit every run report.

- Put a one line status at the top of the project log when a separate status file is not practical, and name that file in the reporter body with a bounded first line read as its only tool call.
