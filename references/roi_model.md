# ROI Model

The skill should rank learning tasks by hiring return, not by intellectual completeness.

## Scoring

Baseline formula:

`ROI = hiring_impact * role_relevance * student_multiplier / sqrt(estimated_hours)`

Where:

- `hiring_impact`: how strongly the skill affects resume screens, interviews, or project credibility.
- `role_relevance`: how directly the skill maps to the target role.
- `student_multiplier`: boosts route blockers for weak resumes, no projects, weak coding, short timelines, or poor English.
- `estimated_hours`: practical time to reach interview-usable competence, not expert level.

## Priority Thresholds

- P1: start this week. It unblocks screening, interviews, or project proof.
- P2: high return but should follow P1 or be bundled into a project.
- P3: useful but not urgent.
- P4: valid skill but poor first move for the user's current route.

## Skill Categories

Critical missing skills:
- appear in many target postings or screens
- block project completion or interview survival
- are absent or weak in the user's current state

High ROI skills:
- create visible proof quickly
- improve resume screening
- improve near-term interview performance
- connect to a project deliverable

Low ROI now:
- require many hours before proof appears
- are advanced for a narrow niche
- do not match the target company level or timeline
- are useful only after the minimum route is already working

## Fake Productivity Warnings

Warn against:

- studying CUDA before PyTorch/HuggingFace/project proof for near-term AI internships
- reading papers for weeks without reproducing or shipping anything
- taking another broad ML course when the resume has no evidence
- polishing notes instead of building a demo, writing bullets, or applying
- delaying Git/Linux until after model work
- waiting for perfect confidence before applications

## Dynamic Route Correction

If the user falls behind:

1. Keep P1 skills that unblock screening or project proof.
2. Cut P4 and most P3 tasks immediately.
3. Convert broad learning into project-integrated learning.
4. Reduce project scope before reducing proof quality.
5. Move applications earlier once a minimally credible resume exists.

Treat English or Chinese `progress_update` text as a rerouting signal when it mentions falling behind, unfinished work, blocked/stuck progress, delays, not enough time, or CUDA/GPU detours.

Examples:

- Replace "CUDA fundamentals" with "RAG project evaluation" for a 45-day LLM internship route.
- Replace "full ML course" with "PyTorch basics plus one supervised baseline" for ML engineer screening.
- Replace "learn every backend framework" with "one FastAPI AI service with logs and README" for backend AI roles.
