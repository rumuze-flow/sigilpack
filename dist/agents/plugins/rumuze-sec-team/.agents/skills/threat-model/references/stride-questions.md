# Questions to ask, by element and boundary

Read this at step 3. One pass per trust boundary. Ask only about elements that exist in the diagram; a question with no matching element is skipped, not answered "no".

## External entity (user, service, partner, model provider)
- Can this entity be impersonated, and what would that get the impersonator?
- Can it send data the system treats as trusted? Where does trust change from "untrusted input" to "instruction"?
- Can it replay, reorder, or suppress messages?
- Does it see more than it needs (responses, errors, timing, headers)?

## Process (service, function, job, agent)
- Is every input validated against an allow-list, or only against a deny-list?
- Is authorization checked at the object level, not only at the route level?
- Can a user-supplied identifier reach a data store, a file path, a command, a template, or an outbound URL?
- What happens on an unexpected exception: fail closed, fail open, or leak internals?
- Is the process holding a secret it does not need? Where does that secret come from at boot?
- Can one request consume unbounded CPU, memory, tokens or money?

## Data store (database, bucket, cache, vector index, memory)
- Who can read this store outside the application, and is that path authenticated?
- Is data encrypted at rest, and who holds the key?
- Can one tenant's record be reached with another tenant's identifier?
- Is anything sensitive written to it that does not need to be there (tokens, full PANs, prompts, PII)?
- Can entries be poisoned by untrusted input that later reads as fact or as instruction?

## Data flow (request, queue message, webhook, tool call, model output)
- Is the flow authenticated in both directions, or only one?
- Is integrity checked, or is a signature merely present and unverified?
- Can the flow be redirected to an attacker-chosen destination (SSRF, open redirect, webhook URL)?
- Does the flow cross a boundary without re-checking authorization on the far side?
- For agent tool calls: is the output of one tool treated as data when it reaches the next?

## Boundary-level (the whole crossing)
- What is the blast radius if everything behind this boundary is compromised?
- Which single control, if it fails, exposes the most? Is it monitored?
- Would an attacker's traversal of this boundary leave a log entry someone would act on?
- Is there a way to reach this boundary without passing the authentication that the design assumes?

## Mapping what you found to a vocabulary (step 4)

| Surface | Vocabulary to name it in |
|---|---|
| Web request handling, sessions, access control | OWASP Top 10 2025 categories A01–A10 |
| REST/GraphQL/gRPC endpoints | OWASP API Security Top 10 2023, API1–API10 |
| Prompts, retrieval, tool-using models | OWASP LLM Top 10 2025, LLM01–LLM10 |
| Multi-step agents, inter-agent messaging, MCP | OWASP Agentic Top 10 2026, ASI01–ASI10 |
| What an attacker does after getting in | MITRE ATT&CK v20.1 technique (e.g. T1078 valid accounts, T1190 exploit public-facing app) |

Two rules for step 6, when you write the control: a control you cannot test is a wish, and a control with no requirement ID cannot be audited later.
