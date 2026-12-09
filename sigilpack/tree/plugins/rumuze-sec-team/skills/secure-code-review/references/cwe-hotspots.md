# Hotspots, and the 2025 CWE Top 25

Read this at step 4. Cite the rank and ID you found; do not dump the list into a review.

## The 2025 list, with the KEV count that made it matter

"CVEs in KEV" is how many known-exploited vulnerabilities map to that weakness: the difference between a theoretical class and one attackers are using.

| # | CWE | Weakness | KEV |
|---|---|---|---|
| 1 | CWE-79 | Cross-site scripting | 7 |
| 2 | CWE-89 | SQL injection | 4 |
| 3 | CWE-352 | Cross-site request forgery | 0 |
| 4 | CWE-862 | Missing authorization | 0 |
| 5 | CWE-787 | Out-of-bounds write | 12 |
| 6 | CWE-22 | Path traversal | 10 |
| 7 | CWE-416 | Use after free | 14 |
| 8 | CWE-125 | Out-of-bounds read | 3 |
| 9 | CWE-78 | OS command injection | 20 |
| 10 | CWE-94 | Code injection | 7 |
| 11 | CWE-120 | Classic buffer overflow | 0 |
| 12 | CWE-434 | Unrestricted upload of dangerous file type | 4 |
| 13 | CWE-476 | NULL pointer dereference | 0 |
| 14 | CWE-121 | Stack-based buffer overflow | 4 |
| 15 | CWE-502 | Deserialization of untrusted data | 11 |
| 16 | CWE-122 | Heap-based buffer overflow | 6 |
| 17 | CWE-863 | Incorrect authorization | 4 |
| 18 | CWE-20 | Improper input validation | 2 |
| 19 | CWE-284 | Improper access control | 1 |
| 20 | CWE-200 | Exposure of sensitive information | 1 |
| 21 | CWE-306 | Missing authentication for critical function | 11 |
| 22 | CWE-918 | Server-side request forgery | 0 |
| 23 | CWE-77 | Command injection | 2 |
| 24 | CWE-639 | Authorization bypass through user-controlled key | 0 |
| 25 | CWE-770 | Allocation without limits or throttling | 1 |

Source: S13, 2025 list, read 2026-12-09. What the ranking says: three of the top four are access control and injection, and the memory-safety entries carry the highest KEV counts. Weight your time that way.

## What each hotspot looks like in code

- **Authorization (CWE-862, 863, 284, 639)**: a handler that loads `findById(id)` and returns it; a check on the route but not on the object; a role check in the UI; filtering done in the client; an admin path guarded by a header.
- **Injection (CWE-89, 78, 94, 77, 79)**: string-built SQL, shell, templates; `eval`, `exec`, `Function()`, `pickle`, `yaml.load` without a safe loader; HTML built by concatenation; a template that renders user content as markup.
- **Paths and files (CWE-22, 434)**: user-supplied filename joined to a base dir; `..` not normalized after decoding; upload that trusts the extension or content type; an archive extracted without checking entry paths.
- **Memory (CWE-787, 125, 416, 120, 121, 122)**: in C, C++ or unsafe Rust: length computed from input, freed pointer used later, copy without bounds. In memory-safe languages this class is N/A, and you should say so explicitly.
- **Deserialization (CWE-502)**: native object deserialization of untrusted bytes; signed-but-unverified payloads; a JWT whose `alg` comes from the token.
- **Secrets and crypto (A04:2025)**: key or token literal in code, test or CI config; `Math.random()` or `random.random()` for tokens; MD5/SHA1 for passwords; ECB mode; static IV; secret compared with `==`.
- **Outbound requests (CWE-918)**: a URL from user input fetched server-side without an allow-list; redirects followed without re-checking the host; cloud metadata endpoints reachable.
- **Errors (A10:2025, CWE-476, CWE-20)**: unhandled exception returns 500 with a stack trace; a `catch` that returns success; a null from a lookup flowing into a permission check.
- **Limits (CWE-770)**: unbounded pagination, upload size, regex on user input, retries without a cap, per-request token budgets.

## Two habits

1. **A finding without a test is a suggestion.** Name the test: which input, which expected result.
2. **Reachability is part of severity.** A dead-code flaw is not urgent; the same flaw on an unauthenticated route is. Say which you found.
