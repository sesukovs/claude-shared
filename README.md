# claude-shared

Shared Python package for the `year-planner` and `wishlist` apps: everything that talks to Claude
or is the same in both serverless backends.

| Module | What it does |
| --- | --- |
| `client` | Anthropic client factory, `FAST_MODEL` / `SMART_MODEL` (overridable via env) |
| `config` | API key from `ANTHROPIC_API_KEY` (local) or SSM SecureString named by `ANTHROPIC_API_KEY_PARAM` (Lambda) |
| `structured` | `extract()` — forced tool call returning a dict that matches a JSON schema |
| `research` | `research()` — server-side web search, handles `pause_turn`, returns text + cited sources |
| `jobs` | `JobStore` — async jobs in DynamoDB (API Gateway's ~30 s limit is too short for agent runs) |
| `dynamo` | float ↔ Decimal conversion for DynamoDB |

## Use from an app

Pin a released tag:

```
claude-shared @ git+https://github.com/sesukovs/claude-shared@v0.1.0
```

The repo is private, so app CI needs read access to it: a fine-grained token with
**Contents: read** on this repo only, stored as the `SHARED_REPO_TOKEN` secret in each app repo.

## Develop

```bash
python -m venv .venv && . .venv/bin/activate
pip install -e ".[dev]"
ruff check . && ruff format --check . && pytest
```

## Release

1. Bump `version` in `pyproject.toml` (semver; breaking change → major).
2. Merge to `main`, then `git tag vX.Y.Z && git push --tags`.
3. The Release workflow tests, builds the wheel and creates a GitHub release.
4. Bump the pin in each app deliberately.
