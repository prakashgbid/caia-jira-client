# Contributing to caia-jira-client

**Status: core-team-only.** This project is in its alpha phase and API
stability is not yet guaranteed. Until the **"Stable v1.0.0"** milestone is
reached, contributions are limited to the core CAIA team so we can iterate
on the API quickly without a review backlog.

External pull requests are welcome to be opened for discussion, but will be
closed politely with a pointer to the "Stable v1.0.0" milestone until that
bar is met. Issues (bug reports, feature requests, questions) are always
welcome.

## Stability bar (unlocks external contributions)
- 30 days with no breaking API changes
- \>80% test coverage
- At least one confirmed external consumer
- Clean SAST scan
- Docs reviewed
- Public issue tracker open for at least 14 days

## Local development
```bash
pip install -e ".[dev]"
pytest
```
