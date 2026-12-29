# For Neon workers (29 Dec 2026, evening)
Read docs/briefs/final/team.md (rules, owners; ignore its clock times) and docs/PLAN.md (contract), then your brief. You take over files whose first owner has stopped; you are now their only owner. Work in the existing style; keep what is good. Other workers are active: touch nothing else.
- A snapshot build is being checked by ASSEMBLY meanwhile, so your files must build at every pause.
- Judge in the real viewer as well as Blender: copy web/ to your scratch (node_modules may be linked), set WALK_PUBLIC_DIR to a folder with your own build and a copy of web/public/data, use the port in your brief, stop the server at the end. Example scripts: /private/tmp/claude-501/s/752084970177/scratchpad/assembly/shoot.mjs and final.sh.
- Stop after about 45 minutes, or sooner when the list is done.
- End with SUPERSET_WORKER_DONE (task, summary, files, checks, handoff), or SUPERSET_WORKER_BLOCKED with the reason.
