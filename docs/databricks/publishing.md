# Publish the Databricks integrations

Procedures reviewed against official sources on December 2, 2026. Recheck
the current portal and requirements before external actions.

The public [Rootly MCP Server listing](https://marketplace.cloud.databricks.com/details/d36a76f8-d365-4537-8432-88463ac76ac5/Rootly_Rootly-MCP-Server)
was verified on December 2, 2026, with instant access and free installation.
Rootly product access and Databricks usage charges may apply. The listing
distributes the hosted MCP connection; it does not install canonical skills.

For `SKILL.md` folders, use [Unity Gateway Skills publication](skills.md), including
the official GitHub Action. After publication to Unity Catalog, skills can be
shared within a metastore or distributed through OpenSharing and Marketplace.
A Rootly skills listing is a separate publication; it is not established by the
existing MCP listing or this documentation change.

## Marketplace MCP listing

Public Marketplace publication requires provider approval. Follow the
[provider onboarding guide](https://docs.databricks.com/aws/en/marketplace/become-provider)
and the [partner application](https://partners.databricks.com/s/partner-application).
An organization already in the partner program should use the existing-partner
route rather than create a duplicate application. Confirm the required workspace
plan, Unity Catalog setup and Marketplace administrator role. For Rootly's
existing MCP listing, use the existing provider profile and listing rather than
creating duplicates.

Prepare a provider identity, brand assets, public support and legal URLs, and a
listing that accurately describes the hosted Rootly service. Create the listing
under **Marketplace → Provider console → Listings** and select the MCP asset.
Use the AI category and DCR authentication. Supply Rootly's HTTPS host, port 443
and `/mcp` path; DCR discovers its OAuth endpoints. A tag on this listing does not
pin a continuously deployed server to this skills repository's release.

Use [Databricks' listing field reference](https://docs.databricks.com/aws/en/marketplace/create-listing#mcp-server-listing-fields)
for the current form. This route publishes a connection to a hosted service;
it does not consume the Claude, OpenAI or Microsoft plugin ZIP. Do not imply
that it installs the canonical Rootly skills or shares a customer incident dataset.

Before publication, validate a private consumer installation, per-user sign-in,
selected tools and a bounded successful read. Check the selected connection's
read-only boundary and any query-parameter propagation. Verify public URLs and
service/pricing disclosures. Retain a credential-free receipt and obtain explicit
publication authorization. Report draft, published and consumer-install states
separately. See [listing maintenance](https://docs.databricks.com/aws/en/marketplace/manage-listings)
for updates and unpublishing; removing a listing is not a universal revocation
of existing data copies or credentials.

## Marketplace skills listing

Databricks supports **Agent skills** as a Marketplace data asset. First publish
the reviewed canonical skill bundles to Unity Catalog and add finalized skills
to an OpenSharing share, following [skill distribution](skills.md#distribute-skills-across-accounts-or-on-marketplace).
Only Databricks recipients can install listings containing skills.

With the required provider approval and Marketplace administrator role, create
a listing under **Marketplace → Provider console → Listings**. Select **Agent
skills** under **Data assets** and select the share containing the reviewed
skills. Choose public Marketplace or the intended private exchange and configure
instant access or provider-approved consumer requests deliberately. Complete the
listing details, support/legal URLs and source revision, then review the draft.
See the [current listing fields](https://docs.databricks.com/aws/en/marketplace/create-listing)
and [OpenSharing requirements](https://docs.databricks.com/aws/en/opensharing/create-share#add-agent-skills-to-a-share).

Verify a private recipient installation and source/bundle contents, obtain
explicit publication authorization and retain a credential-free receipt. A
skills listing distributes instructions, not Rootly account access or the MCP
connection. Link consumers to the existing MCP listing when operational tools
are needed. These guides do not configure skills publication or share grants.

## Maintain the integration

Record the deployed server endpoint and the skills source revision separately.
Changing a release tag in this repository does not upgrade or roll back the
hosted server. Recheck discovery, consent, selected tools and bounded reads after
a relevant server, client or configuration change.

The repository's release workflow does not register a Databricks provider,
submit a listing or grant workspace access. Keep current provider state and
private validation receipts outside the public tree. Draft partner messages,
customer permissions, quotes and launch plans also belong outside this repository.
