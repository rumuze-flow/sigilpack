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
  sigilpack.target: "claude-code"
---

# Agent and LLM security review

Two lists apply and they are not the same: the LLM Top 10 2025 covers model-backed application risks, and the Agentic Top 10 2026 covers what changes when the model plans, holds tools, remembers, and talks to other agents. Use both; name which one a finding belongs to.

## Inputs
- The prompt and system instructions, the tool list with their permissions, and the retrieval sources.
- What the agent may do in the world: send messages, move money, write files, call APIs, run code.
- Who can influence its input: end users, documents it retrieves, tool outputs, other agents, web pages.
- What is logged, and whether prompts and outputs are retained.

## Procedure
1. **Draw the trust boundaries**: user input, retrieved content, tool output, peer-agent messages, model provider. Everything except the system prompt is untrusted data, including a document that looks authoritative. *Proof: a boundary list, with what crosses each one.*
2. **Test direct prompt injection**, then **indirect injection** through every retrieval path: a poisoned document, a web page, a calendar invite, a code comment, a tool response. Indirect injection is where the real exploits are (ASI01, LLM01). *Proof: a test per input path, with the payload and the model's behaviour.*
3. **Test tool misuse and excessive agency** (ASI02, LLM06): can a legitimate tool be steered into a destructive argument; does any tool have wildcard scope; can the agent chain tools to reach something neither tool allows alone. *Proof: the argument that caused the misuse, or the scope that allows it.*
4. **Test identity and privilege** (ASI03): what credential does the agent hold, whose permissions does it act with, can it escalate by using a tool as a different principal, can it read another user's memory or context. *Proof: the principal per tool call.*
5. **Test memory and context poisoning** (ASI06): can a user write into long-term memory, and does a poisoned memory persist into another user's session. *Proof: the write, and the later read.*
6. **Test output handling** (LLM05, ASI05): is model output ever executed as code, passed to a shell, rendered as HTML, or used to build a URL that is fetched. *Proof: the sink, and whether it validates.*
7. **Test exfiltration paths** (LLM02): markdown images with data in the URL, links the user is asked to click, tool calls to an attacker-controlled host, logs that store prompts with secrets in them.
8. **Check the gates**: every high-impact action (money, outbound message, delete, deploy, credential use) needs a human approval or a hard policy, not a sentence in the prompt asking the model to be careful. *Proof: the code path that enforces the gate.*
9. **Map the findings** to LLM01–LLM10 and ASI01–ASI10 using `references/llm-and-agentic-map.md`, and to an ATLAS technique where the attack has a known pattern.

## Done when
- Every tool has a permission verdict and every untrusted input path has a test.
- Every high-impact action has an enforced gate, or is a finding.
- Findings name their list entry, their reproduction, and the fix.

## When it fails
- **No way to run the agent.** Review the design and the tool permissions statically, and mark every behavioural test as unrun. Static review finds excessive agency; it cannot find injection.
- **The prompt is the only control.** Say that plainly: instructions are not enforcement. A model told "never send email without asking" will, under the right input.
- **The agent is a vendor's product.** You can review configuration, permissions and data flows, not the vendor's model. Say which of the three you did.
- **You cannot see what the agent logged.** That is a finding: without prompt and action logs, an incident involving the agent cannot be investigated.
- **The test needs a hostile payload against a live system.** Keep it in a test environment or a recorded transcript. Do not inject into a production agent that touches real users or money.

## Sources

*All sources read on 2026-12-09; versions are in `SOURCES.md` at the pack root.*

- OWASP Top 10 for LLM Applications 2025, LLM01–LLM10 (S9) — https://genai.owasp.org/llm-top-10/ — read 2026-12-09
- OWASP Top 10 for Agentic Applications 2026, ASI01–ASI10, published 2025-12-09 (S10) — https://genai.owasp.org/resource/owasp-top-10-for-agentic-applications-for-2026/
- MITRE ATLAS, AI attack techniques and case studies (S12) — https://atlas.mitre.org/
- Model Context Protocol, Security Best Practices, spec 2025-06-18 (S26) — https://modelcontextprotocol.io/specification/2025-06-18/basic/security_best_practices
- NIST SP 800-218A, SSDF community profile for generative AI (S18) — https://csrc.nist.gov/pubs/sp/800/218/a/final
