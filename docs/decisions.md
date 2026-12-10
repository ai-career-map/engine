# Decisions

A short log of decisions about how this repo is built, newest first. An entry is added when a
decision is hard to reverse, surprising without context, or a real trade-off between options.
Old entries are not edited; a reversed decision gets a new entry that says so.

## 2026-12-10: psycopg 3 with plain SQL migrations on Postgres 18, configured by `DATABASE_URL`

Database access uses `psycopg` 3 directly, and the schema is built from plain SQL files in
`packages/core/src/engine_core/migrations/`, applied in filename order by a small runner that
records each version in `schema_migrations`. Chosen over SQLAlchemy and Alembic: they are
extra layers to learn and maintain for a few tables. The server is Postgres 18, the newest
major whose current minor was out and supported at the time (postgresql.org/support/versioning
listed 18.7, with final release 2030-11-14); 19 was released on 2026-11-19 and is not used yet.
Code and tests read the connection string from the `DATABASE_URL` environment variable, so no
connection details live in the repo. The closing rule for postings (close after two missed
fetches) keeps its state in `consecutive_misses` and `first_missed_at` on `postings`, rather
than in a separate fetch-history table, which would add tables for the same two-miss rule.
See [#3](https://github.com/ai-career-map/engine/issues/3).

## 2026-12-09: Agents run as batch jobs, with one Postgres for all state

Agents are command-line jobs, and human approvals are commands too; they are scheduled later
with cron or a Kubernetes CronJob. Raw postings, extractions, the graph, cards, the approval
queue and LangGraph checkpoints share one Postgres. Python throughout. Evals run on demand and
report to Langfuse; CI runs only free checks. Chosen over agents as services with an API and
an approval page (more to build and secure, no learning gain yet) and over a separate graph
database (pays off only if graph queries become painful). Agents depend on `core` only and read
postings through a source abstraction, so they can run on fixture files before the database
exists. An approval page, if needed, is the first reason to add a small API.

## 2026-12-09: No hosted user-facing agent

The maintainer pays for building the knowledge, not for each user's reasoning. Users bring their
own agent and use read-only MCP tools plus an advisor skill; neither makes model calls on a
user's behalf. Chosen over a hosted advisor (the model bill grows with every user), bring your
own API key (users must trust the service with a key), and a static site or copy-paste prompt
(little personalisation; may come later). MCP sampling is not a way around this: it is
deprecated as of specification version 2026-07-28. Tools accept skill names, not CV text. The
value has to be in the data, since a skill can be copied. Support for remote MCP servers and
skills in clients is not verified yet.
