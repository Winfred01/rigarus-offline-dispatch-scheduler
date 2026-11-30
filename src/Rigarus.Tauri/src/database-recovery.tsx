import { invoke } from "@tauri-apps/api/core";
import { useEffect, useRef, useState } from "react";
import { Dialog } from "./dialog";
import {
  recoveryPreference,
  recoveryResult,
  recoveryTerminal,
  originalResolved,
  recoveryTransition,
  retainedRequest,
  type RecoveryContext,
  type RecoveryPlan,
} from "./database-recovery-state";

export function DatabaseRecovery() {
  const [context, setContext] = useState<RecoveryContext>();
  const [plan, setPlan] = useState<RecoveryPlan>();
  const [backup, setBackup] = useState("");
  const [target, setTarget] = useState("");
  const [original, setOriginal] = useState<string | null>(null);
  const [confirmed, setConfirmed] = useState(false);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const alive = useRef(true);
  const lock = useRef(false);
  const epoch = useRef(0);
  useEffect(() => {
    alive.current = true;
    return () => {
      alive.current = false;
      epoch.current++;
    };
  }, []);
  const current = (n: number) => alive.current && n === epoch.current;
  async function run(action: string, input: object = {}, id?: string) {
    if (lock.current) return;
    lock.current = true;
    setBusy(true);
    setError("");
    const n = ++epoch.current;
    try {
      const value = recoveryResult(
        await invoke<RecoveryContext>("database_recovery", { action, input }),
        id,
      );
      if (!current(n)) return;
      if (action === "context") {
        let retained = original;
        try {
          retained ??= retainedRequest(
            localStorage.getItem(recoveryPreference),
            value.source_root_id,
          );
        } catch {
          /* Durable journal is authoritative. */
        }
        if (retained && value.job?.request_id !== retained) {
          setOriginal(retained);
          setContext({ ...value, job: null });
          setError(
            "An earlier original request is retained. Inspect that request; a newer catalogue entry cannot replace it.",
          );
          return;
        }
      }
      setContext(recoveryTransition(value, context, original, action));
      if (value.plan) {
        setPlan(value.plan);
        setConfirmed(false);
      }
      if (value.job) {
        setOriginal(value.job.request_id);
        try {
          localStorage.setItem(
            recoveryPreference,
            JSON.stringify({
              version: 1,
              source_root_id: value.source_root_id,
              request_id: value.job.request_id,
            }),
          );
        } catch {
          setError(
            "Local preference unavailable. Keep the displayed original request; durable maintenance journal remains authoritative.",
          );
        }
      }
    } catch (e) {
      if (current(n))
        setError(
          String(e) +
            " No replacement request was created. Inspect the original status before continuing.",
        );
    } finally {
      if (current(n)) {
        lock.current = false;
        setBusy(false);
      }
    }
  }
  function start(action: "checkpoint" | "restore") {
    if (lock.current || !context || !originalResolved(context.job, original))
      return;
    const id = crypto.randomUUID();
    try {
      localStorage.setItem(
        recoveryPreference,
        JSON.stringify({
          version: 1,
          source_root_id: context.source_root_id,
          request_id: id,
        }),
      );
    } catch {
      setError(
        "Cannot retain the request before starting. No maintenance was started.",
      );
      return;
    }
    setOriginal(id);
    setContext({ ...context, job: null });
    if (action === "restore") setPlan(undefined);
    void run(
      action,
      action === "restore"
        ? { request_id: id, plan, confirmed }
        : { request_id: id },
      id,
    );
  }
  const unresolved = !originalResolved(context?.job, original);
  return (
    <section aria-label="Synthetic database recovery" className="panel">
      <h2>Database recovery — isolated synthetic lab</h2>
      <p>
        Synthetic test only — not approved for customer database recovery.
        Database only; excluded recovery files and attachments are not restored.
        Not complete disaster recovery.
      </p>
      <p>
        Production Restore, Apply and Publish remain closed. Old
        verification-only backup packages require a separate, newly issued
        synthetic eligibility proof.
      </p>
      <button disabled={busy} onClick={() => void run("context")}>
        Inspect synthetic recovery lab
      </button>
      {error && <p role="alert">{error}</p>}
      {busy && (
        <p role="status">
          Maintenance running. The local service is stopped; keep the original
          request. Closing this panel does not certify cancellation.
        </p>
      )}
      {context && (
        <>
          <p>
            Source root: <code>{context.source_root_id}</code>
          </p>
          <button
            disabled={busy || unresolved}
            onClick={() => start("checkpoint")}
          >
            Create eligible synthetic checkpoint
          </button>
          <label>
            Eligible checkpoint{" "}
            <select
              disabled={busy || unresolved}
              value={backup}
              onChange={(e) => {
                setBackup(e.target.value);
                setPlan(undefined);
              }}
            >
              <option value="">Select a checkpoint</option>
              {context.checkpoints.map((b) => (
                <option key={b.backup_id} value={b.backup_id}>
                  {b.backup_id}
                </option>
              ))}
            </select>
          </label>
          <label>
            Registered isolated target{" "}
            <select
              disabled={busy || unresolved}
              value={target}
              onChange={(e) => {
                setTarget(e.target.value);
                setPlan(undefined);
              }}
            >
              <option value="">Select a target</option>
              {context.targets.map((t) => (
                <option key={t.root_id} value={t.root_id}>
                  {t.label} — {t.root_id}
                </option>
              ))}
            </select>
          </label>
          <button
            disabled={busy || unresolved || !backup || !target}
            onClick={() =>
              void run("prepare", { backup_id: backup, target_root_id: target })
            }
          >
            Test restore preview
          </button>
          {context.job && (
            <div role="status">
              <h3>Original recovery status</h3>
              <p>
                {context.job.kind}: {context.job.phase} —{" "}
                {context.job.error ?? "No recorded error"}
              </p>
              <dl>
                <dt>Request ID</dt>
                <dd>
                  <code>{context.job.request_id}</code>
                </dd>
                <dt>Safety backup</dt>
                <dd>{context.job.safety_backup_id ?? "Not created"}</dd>
                <dt>Before logical SHA-256</dt>
                <dd>
                  <code>
                    {context.job.before_logical_sha256 ?? "Not checked"}
                  </code>
                </dd>
                <dt>After logical SHA-256</dt>
                <dd>
                  <code>
                    {context.job.after_logical_sha256 ?? "Not checked"}
                  </code>
                </dd>
              </dl>
            </div>
          )}
        </>
      )}
      {original && (
        <>
          <p>
            Retained original request: <code>{original}</code>
          </p>
          <button
            disabled={busy}
            onClick={() =>
              void run("status", { request_id: original }, original)
            }
          >
            Show original recovery status
          </button>
          {context?.job?.kind === "Restore" && (
            <>
              <button
                disabled={busy || recoveryTerminal(context.job)}
                onClick={() =>
                  void run("reconcile", { request_id: original }, original)
                }
              >
                Reconcile original recovery
              </button>
              <button
                disabled={
                  busy ||
                  !["Committed", "RolledBack"].includes(context.job.phase)
                }
                onClick={() =>
                  void run("verify", { request_id: original }, original)
                }
              >
                Verify recovered database
              </button>
            </>
          )}
          {busy && (
            <button
              onClick={() =>
                void invoke("database_recovery", {
                  action: "cancel",
                  input: { request_id: original },
                }).catch((e) => setError(String(e)))
              }
            >
              Request safe cancellation
            </button>
          )}
        </>
      )}
      {plan && (
        <Dialog
          title="Synthetic database restore preview"
          containFocus
          initialFocus="#database-recovery-close"
          onClose={() => setPlan(undefined)}
          className="backup-dialog"
        >
          <p>
            Synthetic test only. This replaces the selected fresh target
            database after a verified safety backup. Source lineage is retained,
            not rebound to target identity.
          </p>
          <dl>
            <dt>Source root / database</dt>
            <dd>
              {plan.source_root_id} / {plan.source_database.profile_id}
            </dd>
            <dt>Target root / original database</dt>
            <dd>
              {plan.target_root_id} / {plan.target_database.profile_id}
            </dd>
            <dt>Backup / SHA-256</dt>
            <dd>
              {plan.source_backup_id} / {plan.source_archive_sha256}
            </dd>
            <dt>Reviewed plan</dt>
            <dd>{plan.plan_fingerprint}</dd>
          </dl>
          <details>
            <summary>Complete source and target proofs</summary>
            <pre tabIndex={0}>{JSON.stringify(plan, null, 2)}</pre>
          </details>
          <label>
            <input
              type="checkbox"
              checked={confirmed}
              onChange={(e) => setConfirmed(e.target.checked)}
            />
            I confirm this exact registered target is a new, disposable
            synthetic profile. No customer data or unresolved external recovery
            files are included.
          </label>
          <div className="dialog-actions">
            <button
              disabled={!confirmed || busy}
              onClick={() => start("restore")}
            >
              Restore to isolated synthetic profile
            </button>
            <button
              id="database-recovery-close"
              onClick={() => setPlan(undefined)}
            >
              Cancel / Close
            </button>
          </div>
        </Dialog>
      )}
    </section>
  );
}
