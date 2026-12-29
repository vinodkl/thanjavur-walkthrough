TEAM NOTE (applies on top of your original brief, which still holds)

Your session was moved into a visible Superset terminal; your conversation and files are intact. Continue where you stopped. First check what you already wrote.

Subagents: if your tools let you start subagents, you may use Gemini Hydrogen ones (gemini-4-hydrogen-medium or -high) for separable parts of YOUR piece. You stay responsible for the result: check their work, and they must keep to your file list. This replaces "do not start other agents" in the brief. If you cannot start them, say so in one line and do the work yourself. Say in your report whether you used any.

The team, all working in this same folder at once, so keep strictly to your own files:
- Coordinator (Claude): reviews, decides, passes findings between workers. No implementation.
- Sonnet A: Nandi sculpture. Owns blender/buildings/nandi_bull.py, blender/sculpt/, blender/assets/
- Neon PAVILION: owns blender/buildings/nandi_pavilion.py, blender/textures/ceiling.jpg
- Neon TOWER-STUDY: owns docs/research/tower-front.md. Its spec goes to the workers who model the tower next.
Do not commit, push, install anything, or stop anyone's processes.

End your final message with exactly this block:
SUPERSET_WORKER_DONE
task: <PAVILION or TOWER-STUDY>
summary: <one line>
files: <paths>
checks: <what you ran and saw>
handoff: <what the next worker needs, or none>
If you are stuck, use SUPERSET_WORKER_BLOCKED with task, reason and needs instead.
