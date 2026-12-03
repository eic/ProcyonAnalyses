# Completed plans

Plans the maintainers have declared complete. Completion is a human judgment against the plan's
`README.md` and the acceptance criteria of its `analysis.yaml`, made on results that the trusted
pipeline of the code repo produced; it is never inferred from the existence of code.

A declared-complete plan is archived here, outside `ProcyonAnalyses/`, so that it no longer
appears in the list of plans offered to contributors (human or AI): the worker tooling, the
issue-template dropdowns and the root README all enumerate the directories under
`ProcyonAnalyses/` only. It keeps its `<Area>/<AnalysisName>/` path below `Completed/`, and its
identifier, so that targets of active plans that depend on it still resolve.

The analysis itself stays in the code repo and keeps running: a completed analysis is
re-executed against every change of the environment like any other.
