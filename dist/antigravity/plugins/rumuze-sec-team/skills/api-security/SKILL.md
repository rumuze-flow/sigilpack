---
name: "api-security"
description: "Test an API against the OWASP API Security Top 10 2023, object-level authorization first. Use for REST, GraphQL or gRPC endpoints, an OpenAPI spec, a mobile backend, or a partner integration."
license: "Apache-2.0"
compatibility: "any model, no code shipped with the entry; no third-party packages; network: yes"
metadata:
  sigilpack.version: "0.1.0"
  sigilpack.owner: "rumuze-flow"
  sigilpack.status: "draft"
  sigilpack.runtime: "any model, no code shipped with the entry + 0 packages"
  sigilpack.permissions: "filesystem=read-write network=true exec=0 credentials=0"
  sigilpack.source: "sigilpack/plugins/rumuze-sec-team/skills/api-security"
  sigilpack.measurement: "unmeasured, no benefit claimed"
  sigilpack.target: "antigravity"
---

# API security review

The 2023 list is still the current edition, and its first three entries are all authorization. Start there and spend most of the time there.

## Inputs
- The spec if one exists (OpenAPI, GraphQL schema, protobuf), plus the gateway or middleware config.
- The identity model: how callers authenticate, what a token carries, how tenancy is decided.
- The object model: which resources belong to whom, and what identifies the owner.
- At least two identities in different tenants or roles, and one with elevated rights.

## Procedure
1. **Inventory endpoints and versions** (API9:2023). Include deprecated versions, debug routes, and anything reachable but undocumented. *Proof: an endpoint list with the auth requirement for each.*
2. **Attack object-level authorization** (API1:2023, and CWE-639 at rank 24). For every endpoint that takes an object identifier: request your own object, then another tenant's, then a deleted object, then an identifier of a different type. *Proof: a two-identity result per endpoint.*
3. **Attack property-level authorization** (API3:2023): send fields the client should not set (role, owner, price, balance), and read responses for fields the caller should not see. *Proof: the request that added a field, and the response that leaked one.*
4. **Check function-level authorization** (API5:2023): call admin or internal functions as a normal user, with the right path, method, and headers. *Proof: status codes for both identities.*
5. **Check authentication and token handling** (API2:2023): token lifetime, refresh, revocation, algorithm confusion, audience and issuer checks, secrets in URLs. *Proof: the decoded token and the server's rejection behaviour.*
6. **Check consumption limits** (API4:2023) and business-flow abuse (API6:2023): pagination caps, per-key rate limits, expensive queries, bulk actions, and flows that cost money per call. *Proof: the limit you hit, or the absence of one.*
7. **Check SSRF (API7:2023), misconfiguration (API8:2023) and third-party trust (API10:2023)**: URL-taking parameters, verbose errors, CORS, methods allowed, and whether data from another API is trusted more than user input.
8. **Write the matrix**: endpoint x risk, with verdict and evidence. Findings carry a CVSS v4.0 vector and the ASVS requirement they violate. *Proof: the matrix has a verdict in every cell that applies.*

## Done when
- Every endpoint that takes an identifier has an authorization verdict backed by two identities.
- Every finding has a request, a response, a vector string and a fix.
- Undocumented endpoints and deprecated versions are either tested or listed as untested.

## When it fails
- **Only one identity.** Say that object-level authorization is untested, at the top of the report. This is the finding most likely to matter, and an untested one must not read as clean.
- **No spec.** Build the inventory from traffic, gateway logs, or route definitions, and mark it `derived, incomplete`.
- **The API is a vendor's.** Testing it needs that vendor's permission. Offer a configuration review and a questionnaire instead.
- **GraphQL.** Depth and complexity limits, introspection in production, and per-field authorization are the tests that matter; a plain endpoint sweep will miss them.
- **Rate limits block the work.** Record the limit as a control, stop, and test the rest with a slower cadence. Do not defeat the control to finish the checklist.

## Sources

*All sources read on 2026-12-09; versions are in `SOURCES.md` at the pack root.*

- OWASP API Security Top 10, 2023 edition (S3) — https://owasp.org/API-Security/editions/2023/en/0x11-t10/ — read 2026-12-09
- OWASP ASVS 5.0.0, access control and API requirements (S2) — https://asvs.owasp.org/
- CWE Top 25 2025, CWE-639 authorization bypass through user-controlled key (S13) — https://cwe.mitre.org/top25/archive/2025/2025_cwe_top25
- FIRST CVSS v4.0, for scoring (S22) — https://www.first.org/cvss/v4-0/
