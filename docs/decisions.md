# Decisions

A short log of decisions about how this repo is built, newest first. An entry is added when a
decision is hard to reverse, surprising without context, or a real trade-off between options.
Old entries are not edited; a reversed decision gets a new entry that says so.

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
