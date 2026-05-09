# Mini Doc QA Service

## Goal
Build a minimal HTTP service that answers documentation questions with a stub response.

## Acceptance
- `/health` returns `{"ok": true}`.
- `/qa?q=` returns JSON with fields `q` and `a`.
