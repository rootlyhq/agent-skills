# Rootly plugin for AI agents

Bring Rootly into Claude Code, Codex, Cursor, Devin, Google Antigravity, and
Microsoft 365 Copilot Cowork. Connect your Rootly account to investigate
incidents, assess deployment risk, and check on-call coverage without leaving
your agent.

Ask “What’s happening with checkout?”, “What should I check before deploying?”,
or “Who’s on call for payments?” Your agent answers using your Rootly incidents,
alerts, services, and schedules.

## How we built it

We drew on lessons from **350,000+ incidents across a subset of the 650+
companies using Rootly**, alongside the expertise of **Ben McBratney, Rootly’s
Head of Incident Strategy**, who previously managed incidents at Braintree,
PayPal, and Chime.

Connection and server capabilities are documented in the
[Rootly MCP server repository](https://github.com/rootlyhq/rootly-mcp-server).

## What's inside

- **Seven skills.** Each is a `SKILL.md` workflow with its own reference
  material: which Rootly records to pull, how to weigh evidence, what the
  answer should look like, and a worked example. They cover incident response,
  alert triage, deploy checks, service health, on-call, incident
  communications, and retrospectives.
- **Rootly MCP connection.** The plugin bundles Rootly's hosted MCP server, so
  after a one-time OAuth sign-in your agent reads live incidents, alerts,
  services, schedules, and retrospectives. No API keys to manage.
- **Slash commands.** Short aliases such as `/rootly:respond`,
  `/rootly:oncall`, and `/rootly:retro` route to the right skill in Claude Code
  and Cursor.
- **Guardrails.** The default bundled connection limits the server to read
  tools, with additional read-tool allowlists for Claude Code and Codex. The
  Microsoft package uses a separate connection; its permission setup is described
  in the [Microsoft guide](docs/microsoft-copilot.md#authentication-and-permissions).
  See [safety](docs/safety.md) for the boundaries and verification steps.

## How it helps

- **During an incident:** impact, recent changes, related incidents, and
  mitigation options with the evidence behind each, plus who to pull in.
- **Before a deploy:** GO / CAUTION / NO-GO from incident history, service
  health, and current on-call coverage.
- **On call:** coverage lookups, complete shift handoffs, and swap options.
- **Afterwards:** stakeholder updates drafted for the right audience, and
  retrospective evidence with facilitation questions.

## Skills

| Skill | What it does |
|---|---|
| [Incident response](skills/incident-response/SKILL.md) | Investigate impact and recent changes; recommend mitigation and responders |
| [Alert triage](skills/alert-triage/SKILL.md) | Recommend a new incident, attachment, wait, or dismissal — with evidence |
| [Deploy check](skills/deploy-check/SKILL.md) | GO / CAUTION / NO-GO with reasons; staffing warnings kept separate |
| [Service health](skills/service-health/SKILL.md) | Errors, latency, and traffic against baselines, plus ownership context |
| [On-call](skills/on-call/SKILL.md) | Coverage lookups, complete shift handoffs, provisional swaps |
| [Incident comms](skills/incident-communications/SKILL.md) | Audience-specific drafts — no invented impact or recovery estimates |
| [Retrospective](skills/retrospective/SKILL.md) | Evidence and facilitation questions; humans own the conclusions |

## Install

Each client installs a package with the seven skills and the Rootly MCP server.
Claude Code and Cursor also have slash-command aliases. Pick your client:

### Claude Code

```sh
claude plugin marketplace add rootlyhq/agent-skills
claude plugin install rootly@rootly-agent-skills --scope local
```

### Codex

```sh
codex plugin marketplace add rootlyhq/agent-skills
codex plugin add rootly@rootly-agent-skills
```

### Cursor

Use a local checkout of this repository as described in
[installation](docs/install.md#cursor). The Cursor Marketplace listing is pending;
the repository includes both Agent Plugins and Cursor manifests.

### Devin

Works in the Devin CLI, Desktop, and cloud sessions.

```sh
devin plugins install rootlyhq/agent-skills
```

### Antigravity

Works in Google Antigravity (app, IDE, and CLI). Installs the seven skills and
the hosted Rootly MCP server.

```sh
agy plugin install https://github.com/rootlyhq/agent-skills
```

Antigravity Marketplace listing is pending.

### Microsoft 365 Copilot Cowork

The Microsoft app is **Rootly for Copilot**, separate from the Rootly Teams app.
Public marketplace availability is pending. Approved releases provide
`rootly-microsoft-v<VERSION>.zip`.

The Microsoft ZIP reuses the canonical skills and version. It uses OAuth Dynamic
Client Registration in Cowork; Copilot Chat is not supported by this authentication
configuration. See [Microsoft setup](docs/microsoft-copilot.md).

### Databricks

Install the [Rootly MCP Server from Databricks Marketplace](https://marketplace.cloud.databricks.com/details/d36a76f8-d365-4537-8432-88463ac76ac5/Rootly_Rootly-MCP-Server),
then follow the [Databricks guides](docs/databricks/README.md) to connect agents.
The listing is free to install and requires a Rootly account with the relevant
product access; Rootly subscription and Databricks usage charges may apply.
Canonical skills are installed separately;
the MCP listing does not install this plugin ZIP.
Databricks also supports [governed skill publication](docs/databricks/skills.md)
to Unity Catalog using the same canonical folders.

### Skills only, any agent

Install `rootlyhq/agent-skills` with the skills CLI, following its own
[install instructions](https://www.skills.sh/docs/cli). This installs the skills as plain `SKILL.md` files without the bundled MCP
server or aliases; connect Rootly MCP through your client yourself.

Then invoke a skill, for example `/rootly:incident-response` in Claude Code
and Devin or `$rootly:incident-response` in Codex. The first call prompts for
Rootly sign-in through the client's MCP flow; never paste a token into chat.
Local checkouts, tool restrictions, and per-client quirks are in
[installation](docs/install.md).

## What the skills will and won't do

The skills recommend and draft only — they never page responders, modify
incidents, change schedules, publish messages, or act on production. Prompt
instructions are not access controls: apply the client restrictions in
`adapters/` before using live data. See [safety](docs/safety.md) and
[migration](docs/migration.md).

Rootly's [Privacy Policy](https://rootly.com/legal/privacy) describes how Rootly
handles personal data when you use its services.
For help with the plugin or your Rootly connection, [contact Rootly support](https://docs.rootly.com/contacting-support).

## Status

`3.0.0` — current source version. See [GitHub Releases](https://github.com/rootlyhq/agent-skills/releases)
for published versions. Marketplace updates are pending.
The earlier plugins' write actions are not included; see
[migration](docs/migration.md).

## Contributing

The manifests, adapters, generated skill references and release metadata in
this repository are produced by Rootly maintainers' build tooling, which also
runs the full checks before a release. Issues and pull requests are welcome,
including edits to skills and docs. Maintainers regenerate the derived files
and run those checks before merging, so a pull request does not need to update
generated files.

## License

Apache-2.0. Copyright 2026 Rootly, Inc. See [LICENSE](LICENSE) and
[NOTICE](NOTICE).
