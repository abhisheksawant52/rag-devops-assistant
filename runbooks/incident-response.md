# Incident Response Runbook

## Severity levels

| Severity | Definition                                          | Response time |
| -------- | ---------------------------------------------------- | -------------- |
| SEV1     | Full outage or data loss affecting all customers      | Immediate      |
| SEV2     | Major functionality degraded for a subset of customers| 15 minutes     |
| SEV3     | Minor degradation, workaround available               | 1 business day |

## Roles

- **Incident Commander (IC)** — owns the response, coordinates
  communication, and makes the call on mitigation vs. rollback.
- **On-call engineer** — first responder, performs initial triage and
  diagnostics.
- **Scribe** — keeps a timestamped log of actions taken and decisions made.

## Steps

1. **Acknowledge the page** within the response-time SLA for the assessed
   severity.
2. **Declare the incident** in the incident channel with severity, affected
   systems, and a short summary.
3. **Triage.** Check dashboards, recent deploys, and related runbooks (for
   example, the Service Restart Runbook) for a known mitigation.
4. **Mitigate first, root-cause later.** Prefer rollback, feature-flag
   disable, or traffic shifting over investigating root cause under
   pressure.
5. **Communicate status** at a regular cadence (every 15-30 minutes for
   SEV1/SEV2) to stakeholders and the status page if customer-facing.
6. **Resolve and stand down** once metrics return to baseline and the
   mitigation is confirmed stable.
7. **Write a postmortem** within 2 business days for SEV1/SEV2 incidents,
   including a timeline, root cause, and follow-up action items.

## Communication templates

**Initial notification:**
> [SEVx] Investigating elevated errors on <service>. IC: <name>. Updates
> every 15 minutes in this channel.

**Resolution notification:**
> [SEVx] Resolved. <service> has returned to baseline as of <time>.
> Postmortem to follow.
