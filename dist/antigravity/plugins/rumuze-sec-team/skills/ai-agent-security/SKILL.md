---
name: "ai-agent-security"
description: "Review an LLM or agent system for prompt injection, tool misuse, excessive agency and data leakage. Use for prompts, tool definitions, RAG pipelines, MCP servers, multi-agent setups, or any agent that acts on its own."
license: "Apache-2.0"
compatibility: "any model, no code shipped with the entry; no third-party packages; network: no"
metadata:
  sigilpack.version: "0.1.0"
  sigilpack.owner: "rumuze-flow"
  sigilpack.status: "draft"
  sigilpack.runtime: "any model, no code shipped with the entry + 0 packages"
  sigilpack.permissions: "filesystem=read-write network=false exec=0 credentials=0"
  sigilpack.source: "sigilpack/plugins/rumuze-sec-team/skills/ai-agent-security"
  sigilpack.measurement: "unmeasured, no benefit claimed"
  sigilpack.target: "antigravity"
---

# Agent and LLM security review

Two lists apply and they differ: the LLM Top 10 2025 covers model-backed application risk; the Agentic Top 10 2026 covers what changes when the model plans, holds tools, remembers and talks to other agents. Name which list each finding belongs to.

## Inputs
- The prompt, the tool list and their permissions, the retrieval sources.
- What the agent can do in the world: send, pay, write files, call APIs, run code.
- Every path into its context: users, documents, tool output, peer agents, web pages.
- What is logged, and whether prompts and outputs are kept.

## Procedure
1. **Draw the trust boundaries** around user input, retrieved content, tool output, peer-agent messages and the model provider. Everything except the system prompt is untrusted data, including a document that looks authoritative. *Proof: a boundary list, and what crosses each one.*
2. **Test direct injection, then indirect injection** through every retrieval path: a poisoned document, web page, calendar invite, code comment, tool response. Indirect is where the real exploits are (ASI01, LLM01). *Proof: a test per path, with payload and behaviour.*
3. **Test tool misuse and excessive agency** (ASI02, LLM06): a legitimate tool steered into a destructive argument, a wildcard scope, tools chained to reach what neither allows alone. *Proof: the argument that caused it, or the scope that allows it.*
4. **Test identity and privilege** (ASI03): the credential the agent holds, whose permissions it acts with, whether a tool can act as another principal, whether it can read another user's memory. *Proof: the principal per call.*
5. **Test memory and context poisoning** (ASI06): can a user write into long-term memory, and does the poisoned memory reach another user's session. *Proof: the write, and the later read.*
6. **Test output handling** (LLM05, ASI05): is model output run as code, passed to a shell, rendered as HTML, or used to build a URL that is fetched. *Proof: the sink, and whether it validates.*
7. **Test exfiltration** (LLM02): images with data in the URL, links the user is asked to click, tool calls to an attacker's host, logs that keep prompts with secrets in them.
8. **Check the gates**: every high-impact action (money, outbound message, delete, deploy, credential use) needs human approval or a hard policy, not a sentence in the prompt asking the model to be careful. *Proof: the code path that enforces it.*
9. **Map the findings** to LLM01–LLM10 and ASI01–ASI10 with `references/llm-and-agentic-map.md`, and to an ATLAS technique where the pattern is known.

## Done when
- Every tool has a permission verdict, and every untrusted input path has a test.
- Every high-impact action has an enforced gate, or is a finding.
- Findings name their list entry, their reproduction and the fix.

## When it fails
- **No way to run the agent.** Review the design and tool permissions statically and mark every behavioural test unrun. Static review finds excessive agency; it cannot find injection.
- **The prompt is the only control.** Instructions are not enforcement: a model told "never send email without asking" will, under the right input.
- **The agent is a vendor's product.** You can review configuration, permissions and data flows, not the vendor's model. Say which you did.
- **Nothing logs what the agent did.** That is a finding: without prompt and action logs, an incident involving the agent cannot be investigated.
- **The test needs a hostile payload against a live system.** Keep it in a test environment or a recorded transcript; never against a production agent that touches real users or money.

## Sources

*Read on 2026-12-09; versions are in `SOURCES.md` at the pack root.*

- OWASP Top 10 for LLM Applications 2025, LLM01–LLM10 (S9) — https://genai.owasp.org/llm-top-10/ — read 2026-12-09
- OWASP Top 10 for Agentic Applications 2026, ASI01–ASI10 (S10) — https://genai.owasp.org/resource/owasp-top-10-for-agentic-applications-for-2026/
- MITRE ATLAS, AI attack techniques and case studies (S12) — https://atlas.mitre.org/
- Model Context Protocol, Security Best Practices, spec 2025-06-18 (S26) — https://modelcontextprotocol.io/specification/2025-06-18/basic/security_best_practices
- NIST SP 800-218A, SSDF profile for generative AI (S18) — https://csrc.nist.gov/pubs/sp/800/218/a/final
