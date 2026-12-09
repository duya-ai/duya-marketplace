# Publishing a Duya Connector

An official remote Connector is an inert Marketplace package. Add a folder
under plugins/, a connector.json, and a README. For a newly listed Connector,
add its name/description metadata in connector-listing.json. Run
python3 scripts/generate-v1.py and its --check mode. The v4 catalog hashes
the generated artifact. v1–v3 are published unchanged for older clients.

## OAuth and credentials

Set transport to streamable-http and declare the provider’s HTTPS MCP URL.
The auth registration strategy is auto (CIMD, then DCR), cimd, dcr,
registered (public clientId) or broker (public clientId and vendor
tokenEndpoint). oauthOrigins lists any additional HTTPS issuer origins used by
metadata, authorization and token exchange. The Desktop app supplies the
official metadata document and loopback callback. Never include a secret,
OAuth token, client credential header or broker URL in a plugin.

Brokered providers require a trusted profile and dedicated route on duya.dev
with fixed upstream, callback, server-side credentials, and active rate
limiting. Adding a Marketplace declaration does not configure a broker. A
public standard OAuth provider does not need a broker.

## Permissions and activation

The official installer verifies the download digest and registers declarations
only from its trusted v4 catalog. Other markets and local folders do not gain
official Connector authority merely by naming their publisher duya-official.
Installed definitions are local and available offline; disabling the plugin
removes its tools. Changes to the connection definition require a fresh
authorization before stored credentials can be used again. Install/update does
not enlarge the provider’s grants.

A provider can declare a server-enforced read-only mode via readOnly.headers.
Existing read-only compatibility profiles may instead name reviewed readTools
when the upstream cannot provide a read-only endpoint. Otherwise Duya mounts
no callable tools until read-write mode is enabled. The remote service defines
the actual schemas and access once connected. Duya applies Kernel capability
approval and confirmation for unknown-risk calls on writable transports.

GitHub (broker), ClickUp (CIMD) and Notion (standard OAuth discovery) are the
three configuration examples. An artifact build or published metadata URL
does not demonstrate a real user's sign-in, tool permissions or writes.
