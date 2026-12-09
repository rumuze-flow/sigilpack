# Severity, evidence order, and the action log

Read this at step 1. The point of a severity scale is to decide who gets woken and how fast you may act, not to grade your day.

## Severity

| Level | Definition | Response |
|---|---|---|
| SEV1 | Confirmed or likely unauthorized access to production data, credentials, or money movement; or a customer-facing outage caused by an attack | Declare immediately, wake the owner, containment is pre-authorized to the least destructive effective action, external communication starts |
| SEV2 | Confirmed compromise of a system without evidence of data access; or a leaked credential with the power to reach production | Declare within the hour, contain the credential, investigation same day |
| SEV3 | Suspicious activity that could be an attack, or a vulnerability being actively exploited elsewhere in the same product family | Triage same day, contain if cheap |
| SEV4 | Policy breach, misconfiguration, or a finding with no exploitation evidence | Normal queue, fix on the normal clock |

Two rules that keep this useful: when in doubt between two levels, take the higher one for the first hour and downgrade with evidence; and a severity is about impact and confidence, never about how interesting the investigation is.

## Evidence, in order of volatility

Collect in this order, because each item disappears faster than the next:

1. Running processes, memory, loaded modules
2. Network connections, DNS cache, ARP table
3. Logged-in users, sessions, scheduled tasks
4. Container and cloud control-plane events (often the only record of what an attacker did with an API key)
5. Filesystem artefacts: recent files, temp directories, shell history, cron, systemd units
6. Logs held elsewhere: gateway, WAF, identity provider, CI, the model provider if an agent was involved
7. Disk image, if it is warranted

For each: hash it, record the time, the collector, the source path, and where it now lives. A file you copied without a hash is a file whose integrity someone can question later.

## The action log

Every containment action gets a line, written at the time, not reconstructed afterwards:

`2026-12-09T02:41Z | revoke | api token svc-deploy-3 | approved by M. Rumuze | effect: deploy pipeline fails closed`

The log is what lets you tell an auditor, a customer or a court what you did and when. It is also what stops two responders from undoing each other's work.

## Communication, per severity

- SEV1: the owner within 15 minutes; affected customers when the owner decides; the regulator on the clock the jurisdiction sets, and that clock is a legal question, not a security one.
- SEV2: the owner within the hour, an update every four hours until closed.
- SEV3/4: in the normal report.

Never write a message that asserts a cause you have not established. "We are investigating access to X, and we will tell you what we find by <time>" survives being wrong. "The data was not accessed" does not.
