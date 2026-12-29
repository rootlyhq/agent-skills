# Microsoft 365 Copilot Cowork

This repository owns the canonical skills and a thin Microsoft adapter.
The production Microsoft 365 package is maintained in
[rootlyhq/rootly-teams](https://github.com/rootlyhq/rootly-teams), where the
Cowork skills and MCP connector extend the existing Rootly AI Teams app.
Preserve that app's published identity and use its update flow.

The standalone adapter and ZIP described below are packaging references and
private test inputs. They do not replace the unified production package or
establish support in every Microsoft host.

## Production installation and updates

Install or update the existing **Rootly AI** app; do not create a separate
Rootly for Copilot app. Available capabilities depend on the published app version.
The production ZIP and Microsoft app version are owned by
[rootlyhq/rootly-teams](https://github.com/rootlyhq/rootly-teams/blob/master/docs/microsoft-package.md).
That package pins a reviewed canonical skill commit from this repository; the
Microsoft app version and canonical skills version are independent.

## Reference adapter package format

The reference adapter is a Microsoft 365 app ZIP, not the generic plugin ZIP.
Its root contains:

```text
manifest.json
color.png
outline.png
skills/<skill-name>/SKILL.md
skills/<skill-name>/references/...
```

The package copies the selected source commit's canonical skill files
unchanged; there is no second set of Microsoft-specific instructions. The
adapter explicitly selects the seven incident workflows. Adding another
canonical skill does not automatically include it in the Microsoft package.

`adapters/microsoft/manifest.json` is generated from `VERSION` by Rootly's
maintainer tooling. The manifest declares each skill folder in `agentSkills`
and Rootly's remote MCP connection in `agentConnectors`. Microsoft loads 37
selected tool definitions from `adapters/microsoft/toolDescription.json` using
[`mcpToolDescription.file`](https://learn.microsoft.com/en-us/plugins/configure-plugin-mcp-servers#define-tool-discovery),
instead of loading the endpoint's full dynamic catalog. The endpoint stays on the
existing server toolsets, so all selected calls work without a server change.
AI Automation, AI Skills, observability and unrelated administration tools are
absent from the packaged catalog.

The snapshot preserves MCP input contracts and annotations.
`toolDescription.source.json` records the reviewed MCP repository, commit and
catalog checksum. This file controls tool discovery; Rootly OAuth permissions
continue to control access to data and operations.

The packaged catalog advertises read-only incident, alert, on-call, catalog and
AI SRE investigation operations. Incident creation/updates, action-item creation
and investigation start/cancel are outside this adapter's scope. The seven skills
remain recommendation and drafting workflows.

The adapter uses Cowork's automatic OAuth dynamic client registration. Copilot
Chat additionally requires an explicit, registered authorization configuration,
configured in the unified production package. The maintainers' build adds the reviewed
PNG icons; they are not stored in this repository.

## Reference adapter download

Approved releases attach `rootly-microsoft-v<VERSION>.zip`, its `.sha256` and a
corresponding `-inventory.json` to the
[GitHub Release](https://github.com/rootlyhq/agent-skills/releases). Download
that ZIP directly; it has no outer folder. The generic plugin ZIP and the
marketplace-preparation bundle are different files.

## Authentication and permissions

The reference adapter and unified production package use this connection:

```text
https://mcp.rootly.com/mcp?toolsets=core,incidents,alerts,oncall,workflows,workflow_tasks,catalog,status_pages,config,users,investigations,audit
```

The unified production package adds an explicit registered DCR authorization
configuration for Copilot Chat. Production uses `AnyApp` and `AnyTenant`, following
[Microsoft's MCP authentication guidance](https://learn.microsoft.com/en-us/plugins/plugin-authentication-oauth#use-the-teams-developer-portal).
Teams SSO and MCP OAuth remain separate sign-in flows. Registration settings and
host validation are maintained with the production package.

The reference adapter intentionally omits the connector's `authorization` object
to use automatic
[OAuth Dynamic Client Registration](https://learn.microsoft.com/en-us/copilot/cowork/cowork-plugin-development#dynamic-client-registration).
Do not retain an importer's placeholder `OAuthPluginVault` registration or add
manually managed client credentials for this flow. Installation and OAuth consent
are separate steps. Verify the connected workspace after signing in.

This Microsoft-specific URL has no `readonly=true` filter. It does not provide
the server-side write restriction described for the default repository connection
in [installation](install.md#read-only-restrictions). The incident workflows still
only recommend and draft. Request the identity permissions required to sign in
and the incident-response/on-call read permissions needed by the workflows;
leave unnecessary write, AI, log and notification-contact permissions unselected.
Check each consent tab separately. A skill instruction is not a security boundary.
Keep the default repository URL and generated read allowlists unchanged.

## Tenant prerequisites

Cowork requires an assigned Copilot license, usage billing and the applicable
admin policy in your tenant. These are tenant prerequisites, not files supplied
by the plugin. Check current Microsoft requirements before provisioning.
