# Verification - 5 November 2026

## Automated

15 isolated API/domain tests passed. Covered session/logout, team isolation (including export), viewer/agent permissions, supervisor-only actions, idempotent replay and conflicting keys, stale/expired snapshots, no duplicate notification, no identity approval, adversarial customer text, wrong model classifications/citations, timeout fallback and local host/origin checks. JavaScript syntax and Python compilation checked.

Six synthetic scenario checks matched their deterministic expected labels. They are developer-authored fixtures, not an independent benchmark.

## Live local model

Six development scenarios with llama3.2:3b: 3 validated, 3 rejected. Complete raw responses and latency are in live-scenarios.json. Correct label alone is insufficient: operational and policy quotations must pass validation. A small set with known rules cannot establish broad model accuracy or a production success rate.

The first browser run was rejected because it cited policies without operational records. The prompt was clarified to require an operational citation first and a policy citation second. A subsequent browser notification investigation passed. Retained records are in browser-run-evidence.json. Prompt refinement followed observed failures, so these runs are development evidence.

## Browser

Verified supervisor sign-in, scoped case queue, live classification/fallback rendering, two simulated approved actions, receipts, audit history and persistence after reload. Notification action left request status pending; escalation left identity pending. Read-back database assertions confirmed both and exactly two action records. Desktop three-column layout and narrow layout inspected; screenshots retained. Viewport override reset after desktop testing.

## Limits

No live customer tickets, remote notification provider, funds movement, production deployment, independent user feedback, load test or public GitHub publication. All action effects are in synthetic SQLite records. Model outputs cannot override server gates. The optional LLM adds evidence classification in this simplified prototype; superiority over deterministic rules is not demonstrated.
