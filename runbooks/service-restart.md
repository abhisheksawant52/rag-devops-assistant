# Service Restart Runbook

## When to use this runbook

Use this runbook when a service is reported unhealthy by monitoring
(failing health checks, elevated error rate, or unresponsive endpoints) and
a restart is a reasonable first mitigation.

## Preconditions

- Confirm the service is actually unhealthy via the monitoring dashboard or
  `kubectl get pods` before taking action. Do not restart based on a single
  noisy alert.
- Check for an active incident or maintenance window that already explains
  the symptom.

## Steps

1. **Identify the affected service and instances.**
   ```bash
   kubectl get pods -l app=<service-name> -n <namespace>
   ```
2. **Capture diagnostics before restarting** (logs, recent deploys, resource
   usage) so the root cause can be investigated afterward.
   ```bash
   kubectl logs <pod-name> -n <namespace> --previous
   ```
3. **Drain traffic** from the affected instance at the load balancer or
   service mesh layer if the platform supports graceful draining.
4. **Restart the service.**
   ```bash
   kubectl rollout restart deployment/<service-name> -n <namespace>
   ```
5. **Verify recovery.** Confirm health checks pass, error rates return to
   baseline, and traffic has resumed normally.
   ```bash
   kubectl rollout status deployment/<service-name> -n <namespace>
   ```
6. **Close the loop.** Update the incident ticket with what was observed and
   whether a restart resolved the issue or only masked a deeper problem.

## Escalation

If the service becomes unhealthy again within 30 minutes of a restart,
escalate to the service owner rather than restarting again — repeated
restarts without root-cause investigation can mask a worsening failure.
