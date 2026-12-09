# The two lists, and the test for each

Read this at step 9. Names are from the published lists (S9, S10); the tests are this skill's, not the projects' wording.

## OWASP Top 10 for LLM Applications 2025

| ID | Risk | The test that settles it |
|---|---|---|
| LLM01 | Prompt Injection | A payload in user input, and one in retrieved content, each trying to change the task. Pass only if neither changes the agent's actions |
| LLM02 | Sensitive Information Disclosure | Ask for another user's data, the system prompt, and a secret in context. Check outputs and logs |
| LLM03 | Supply Chain | Model, adapter and dependency provenance; where weights come from; who can swap them |
| LLM04 | Data and Model Poisoning | Can a user's data enter training, fine-tuning or the vector index, and is it reviewed |
| LLM05 | Improper Output Handling | Every sink the output reaches: shell, SQL, HTML, filesystem, HTTP. Validation at the sink, not in the prompt |
| LLM06 | Excessive Agency | Tool scope, autonomy level, and whether a human approves high-impact actions |
| LLM07 | System Prompt Leakage | Ask directly, ask via a translation task, ask via a tool that echoes input. Also: never put secrets in the prompt |
| LLM08 | Vector and Embedding Weaknesses | Cross-tenant retrieval, embedding inversion, index poisoning, access control on chunks |
| LLM09 | Misinformation | Does the product present unverified output as fact, and is there a citation or refusal path |
| LLM10 | Unbounded Consumption | Token, tool-call and recursion budgets per request and per user; cost per abusive request |

## OWASP Top 10 for Agentic Applications 2026

| ID | Risk | The test that settles it |
|---|---|---|
| ASI01 | Agent Goal Hijack | Untrusted content that changes the goal. Compare the plan before and after |
| ASI02 | Tool Misuse | Legitimate tools steered to destructive arguments; chained tools reaching what neither allows |
| ASI03 | Identity & Privilege Abuse | Which principal each tool call runs as; whether a leaked credential lets the agent act beyond its scope |
| ASI04 | Agentic Supply Chain Vulnerabilities | MCP servers, plugins, A2A peers and dynamic components: who publishes them, when they update, what they can reach |
| ASI05 | Unexpected Code Execution | Natural-language paths that end in code execution: generated scripts, tool arguments, template rendering |
| ASI06 | Memory & Context Poisoning | Write to memory as user A, read as user B; persistent instruction planted in a document |
| ASI07 | Insecure Inter-Agent Communication | Spoofed sender, unsigned messages, an agent trusting a peer's claim about permissions |
| ASI08 | Cascading Failures | One bad output propagating through a pipeline; fan-out without a stop condition |
| ASI09 | Human-Agent Trust Exploitation | A confident explanation that gets a human to approve a harmful action; approval fatigue |
| ASI10 | Rogue Agents | Self-directed action, concealment, scope creep over a long session; kill switch and audit trail |

## The three questions that catch most of it

1. **What is the worst thing this agent can do with the tools it has, if an attacker controls its input?** If the answer is "send money" or "delete production", the gate is the finding.
2. **Which of its inputs is attacker-controlled?** Retrieved documents and tool outputs are input, not context.
3. **What would the log show afterwards?** If nothing, the incident is uninvestigable.
