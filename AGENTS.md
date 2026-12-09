# AGENTS.md

Python monorepo (a uv workspace) for ai-career-map. See `README.md` for what it is. This file
holds the rules for working in the repo.

## Rules

- **This repo is public.** Never commit secrets, personal data, database dumps or scraped
  posting text. `fixtures/` and `data/` are git-ignored on purpose.
- **Make sense on its own.** Do not mention or link to private repositories or documents.
- **Prompts are readable by anyone.** Do not rely on a prompt staying secret. Treat posting
  text and model output as untrusted input.
- Commit with the GitHub noreply address.
- Put no secrets in code or config. Reference them as environment variables.
- Never skip or delete a test to get a passing run.
- Keep to one change per pull request, with no unrelated files.
- Every behaviour change comes with a test that fails without it.
- Don't edit these unless the issue asks for it: `AGENTS.md`, `CLAUDE.md`, `.github/`,
  `.pre-commit-config.yaml`, the `ruff` settings in `pyproject.toml`.
- When adding or changing a GitHub Action, pin it to a full commit SHA at its latest release,
  checked on GitHub, not from memory.
- Change files with the file tools, not a Python, `sed` or `awk` script.

## Hand-written area

`services/agents/` is written by hand by the repo owner, as a learning exercise. An agent
working there explains and reviews, and writes code only when asked to. Everything else is
built from written specs.

## Decisions

`docs/decisions.md` is a short log of decisions about how this repo is built, newest first.
If your change embodies a decision that is hard to reverse, surprising without context, or a
real trade-off between options, add an entry in the same pull request: date, the decision,
the alternative you rejected and why, and a link to the issue or pull request. Write it for
someone who has only this repo. Do not edit old entries; if a decision is reversed, add a
new entry that says so.

## Setup

1. Install `uv` and `just`.
2. `just setup` (runs `uv sync` and `pre-commit install`; the hook runs `gitleaks` on every
   commit).

## Definition of done

CI runs these commands. All of them must pass before the work is done:

```sh
uv sync --locked
uv run ruff check .
uv run ruff format --check .
```

`just check` runs all of them in one go. Add `uv run pytest` here and to the `justfile` as
soon as the first test exists.

Run each command on its own and report its own exit status. If you can't run one, report
the command and the error. Never report it as passed.

## Shell

The local shell is zsh on macOS. Quote URLs and brackets, there is no GNU `timeout`, and
`sed -i` needs a suffix (`sed -i ''`).

## When asked to implement an issue

1. Read the issue with `gh issue view N`, including its criteria.
2. Work to the end without waiting for a reply.
3. Check each criterion.
4. Run each command in "Definition of done" and note the result of each one.
5. Open a pull request that closes the issue (`Closes #N`). The branch name contains the
   issue number. Fill in `.github/pull_request_template.md` for the description, including
   the result of each command from step 4. Write it with the file-writing tool and pass it
   with `--body-file`. Run `git commit`, `git push` and `gh pr create` one at a time.
6. End the run. Don't wait for the pull request's checks.

Never report a criterion as done unless you checked it. If you cannot check one, report it
as "could not check" and give the reason. List every choice the issue did not specify, such
as a version, a name or a tool, under "Not checked or unclear" in the pull request
description.
