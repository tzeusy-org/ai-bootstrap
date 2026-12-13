# Failure cases for consequential changes

Pick the row that could invalidate the outcome. Start with an existing
check or a disposable reproduction using synthetic data. Observe what
escaped the operation as well as what it returned. Keep the project’s
guarantee precise. Some contracts allow retries, partial results or delay.

| Change | Try to break the guarantee | Observe |
|---|---|---|
| Permissions or private data | Compare an allowed request with the same operation under the wrong identity or scope. Include cached results and error paths where applicable. | Denial produces no protected result or forbidden effect. Inspect diagnostics for sensitive material. |
| Write followed by another effect | Interrupt between effects, lose the acknowledgement, then repeat the request. | Inspect durable records and external effects after recovery. Distinguish no commit, committed once, partial success and unknown outcome. |
| Concurrent access | Arrange competing operations at the same decision point. Control their order with a barrier or a deterministic test double. | Check the final state, both callers’ results, and what happens to a competing or cancelled write. |
| Format or rollout change | Replay an old record. Exercise the versions that can coexist during rollout and rollback. Interrupt and resume the migration where supported. | Verify data survives, readers handle supported versions and the retirement condition holds. See the [compatibility boundary](../../cruft-cleanup/references/compat-boundary.md). |
| Resource lifetime or capacity | Exercise a realistic limit, cancellation or a slow dependency, then a normal request. | Verify bounded work, release of resources and recovery. Compare like workloads before claiming a performance change. |
| Configuration or generated output | Start from the supported defaults, exercise an override and check the installed or built artifact. | Verify what the consumer loads, including failure on invalid values where required. |

## Example of a misleading pass

An export must publish one file per job. A test that calls the worker
once and observes success passes even if a crash between publishing and
marking the job complete would produce two files.

In isolation, let publishing succeed, interrupt before the completion
write and redeliver the job. Inspect the destination by job ID and the
job’s terminal state. One file with a permanently pending job still fails
the completion requirement. A mock reporting one client call cannot
establish what the destination committed.

If only local state is observable, say which external effect remains
unverified. Leave real writes, replay or rollback outside the experiment
unless specifically authorized.
