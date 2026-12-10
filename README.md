# engine

Turns public job postings from company ATS feeds into an evidence-backed map of what AI
engineering roles ask for, for developers moving into AI engineering. A learning project built
to be run for real.

**Status:** just bootstrapped. Nothing is implemented yet.

## Idea

```
ATS feeds -> ingest -> postings
                         |
                    extractor (LLM workflow)
                         v
                    extractions -> curator (agent, human approval) -> graph
                                                                       |
                  card researcher (agent) <----------------------------+
                         |                                             |
                         v                                             v
                       cards ---------------------------------->  MCP server -> users' own agents
```

- Postings come from companies' public ATS feeds (Greenhouse, Lever, Ashby), not from job boards.
- Users bring their own agent. The engine exposes read-only tools and an advisor skill, and
  makes no model calls on a user's behalf, so it has no per-user model cost.
- Agents run as batch jobs from the command line. State lives in one Postgres.
- Models are called through LangChain, agents are LangGraph graphs, and everything is traced
  in Langfuse.

## Planned layout

```
contract/            schema and MCP tool definitions
packages/core/       models, database access, model and tracing setup
services/ingest/     registry and feed polling
services/mcp_server/ read-only tools
services/agents/     extractor, curator, researcher, judges and evals
skill/               advisor skill
infra/               local Postgres, deployment
```

## How it is built

The agents in `services/agents/` are written by hand, as a way to learn LangChain, LangGraph
and Langfuse. The rest is built with Claude from written specs. Decisions are recorded in
[`docs/decisions.md`](docs/decisions.md).

## Development

Needs [`uv`](https://docs.astral.sh/uv/) and [`just`](https://github.com/casey/just).

```sh
just setup    # install dependencies and the secret-scanning hook
just check    # everything CI runs
just          # list all recipes
```

The engine and the tests read the Postgres connection string from `DATABASE_URL`. For the
local database started by `just db-up` (Docker, see `infra/compose.yaml`):

```sh
just db-up
export DATABASE_URL=postgresql://engine@127.0.0.1:5432/engine
uv run ingest migrate        # create or update the schema
uv run ingest registry list  # the company feeds that are polled
just test
```

## Data

No scraped posting text is stored in this repository. Postings belong to their employers;
the engine keeps its own analysis and links back to the source.

## Licence

[Apache-2.0](LICENSE)
