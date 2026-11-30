import { invoke } from "@tauri-apps/api/core";
import { useEffect, useRef, useState } from "react";
import { Dialog } from "./dialog";
import { DatabaseRecovery } from "./database-recovery";
import {
  backupActive,
  backupMessage,
  backupResult,
  type BackupContext,
  type BackupInspection,
  type BackupOperation,
} from "./safe-backup-state";

const read = (action: string, input: object = {}) =>
  invoke<BackupContext>("safe_backups", { action, input });
export function SafeBackups() {
  const [context, setContext] = useState<BackupContext>();
  const [inspection, setInspection] = useState<BackupInspection>();
  const [operation, setOperation] = useState<BackupOperation>();
  const [busy, setBusy] = useState(false);
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");
  const epoch = useRef(0);
  const lock = useRef(false);
  const mounted = useRef(true);
  const current = (n: number) => mounted.current && epoch.current === n;

  async function reload() {
    if (lock.current) return;
    lock.current = true;
    setBusy(true);
    setError("");
    const n = ++epoch.current;
    try {
      const result = backupResult(await read("context"));
      if (!current(n)) return;
      setContext(result);
      if (result.job) {
        setOperation({ id: result.job.request_id, profile: result.profile_id });
        setMessage(backupMessage(result.job));
      }
    } catch (e) {
      if (current(n)) setError(String(e));
    } finally {
      if (current(n)) {
        lock.current = false;
        setBusy(false);
      }
    }
  }
  useEffect(() => {
    mounted.current = true;
    void reload();
    return () => {
      mounted.current = false;
      epoch.current++;
      lock.current = false;
    };
  }, []);

  async function monitor(original: BackupOperation, n: number) {
    const deadline = Date.now() + 90000;
    while (current(n)) {
      const result = backupResult(
        await read("status", { profile_id: original.profile, id: original.id }),
        original,
      );
      if (!current(n)) return;
      setMessage(backupMessage(result.job!));
      if (!backupActive(result.job)) {
        setInspection(result.job?.inspection ?? undefined);
        if (result.job?.state === "Failed") setError(backupMessage(result.job));
        // Re-read catalogue after success/cancel; keep the exact operation ID for
        // manual checks even if the subsequent catalogue read fails.
        try {
          const list = backupResult(await read("context"));
          if (list.profile_id !== original.profile)
            throw new Error("Profile changed.");
          if (current(n)) setContext(list);
        } catch (e) {
          if (current(n))
            setError(
              `Original operation result retained. Catalogue reload failed: ${String(e)}`,
            );
        }
        return;
      }
      if (Date.now() >= deadline)
        throw new Error(
          "Status wait budget exceeded. Check original operation ID; do not create a replacement.",
        );
      await new Promise((resolve) => setTimeout(resolve, 750));
    }
  }
  async function start(kind: "Create" | "Verify", backupId: string | null) {
    if (lock.current || !context || operation) return;
    const original = { id: crypto.randomUUID(), profile: context.profile_id };
    // Remember before IPC. A lost response cannot silently create another job.
    setOperation(original);
    lock.current = true;
    setBusy(true);
    setError("");
    setMessage("Starting original operation…");
    const n = ++epoch.current;
    try {
      const result = backupResult(
        await read("start", {
          profile_id: original.profile,
          request_id: original.id,
          kind,
          backup_id: backupId,
        }),
        original,
      );
      if (!current(n)) return;
      setMessage(backupMessage(result.job!));
      await monitor(original, n);
    } catch (e) {
      if (current(n)) {
        setError(String(e));
        setMessage(
          "Result not certified. Keep the original operation ID and check its status.",
        );
      }
    } finally {
      if (current(n)) {
        lock.current = false;
        setBusy(false);
      }
    }
  }
  async function checkOriginal(cancel = false) {
    if (!operation || (!cancel && lock.current)) return;
    const original = operation;
    if (cancel) {
      try {
        const result = backupResult(
          await read("cancel", {
            profile_id: original.profile,
            id: original.id,
          }),
          original,
        );
        if (mounted.current && original.id === operation.id)
          setMessage(backupMessage(result.job!));
      } catch (e) {
        if (mounted.current) setError(String(e));
      }
      return;
    }
    lock.current = true;
    setBusy(true);
    setError("");
    const n = ++epoch.current;
    try {
      await monitor(original, n);
    } catch (e) {
      if (current(n)) setError(String(e));
    } finally {
      if (current(n)) {
        lock.current = false;
        setBusy(false);
      }
    }
  }
  async function inspect(id: string) {
    if (lock.current || !context) return;
    lock.current = true;
    setBusy(true);
    setError("");
    const n = ++epoch.current;
    const profile = context.profile_id;
    try {
      const result = backupResult(
        await read("inspect", { id, profile_id: profile }),
      );
      if (result.profile_id !== profile || result.inspection?.backup_id !== id)
        throw new Error("Inspection identity mismatch.");
      if (current(n)) setInspection(result.inspection);
    } catch (e) {
      if (current(n)) setError(String(e));
    } finally {
      if (current(n)) {
        lock.current = false;
        setBusy(false);
      }
    }
  }
  const terminal =
    message.startsWith("Backup created and verified") ||
    message.startsWith("Backup verified") ||
    message.startsWith("Backup operation cancelled") ||
    message.startsWith("Backup operation failed");
  return (
    <main className="backup-panel">
      <h1>Local backups</h1>
      <p>
        SQLite-consistent database snapshots. Verification checks integrity,
        hashes and scope; it does not restore data or prove authenticity.
      </p>
      <p className="notice">
        Database only. Attachments are not implemented. External Apply/Restore
        journals and pending files are excluded and untouched. This is not a
        complete disaster-recovery backup.
      </p>
      {context && (
        <p>
          Profile <code>{context.profile_id}</code> · App{" "}
          {context.application_version} · Build{" "}
          <code>{context.build_commit.slice(0, 12)}</code>
        </p>
      )}
      {context && !context.creation_enabled && (
        <p role="note">
          Creation is closed in this build's default mode. Unencrypted backup
          creation is available only in an explicitly enabled, isolated
          synthetic test profile. Production encryption and recovery policy
          remain under review.
        </p>
      )}
      <div className="button-row">
        <button
          id="backup-create"
          disabled={busy || !!operation || !context?.creation_enabled}
          onClick={() => void start("Create", null)}
        >
          Create Backup
        </button>
        <button
          id="backup-reload"
          disabled={busy}
          onClick={() => void reload()}
        >
          Reload backups
        </button>
      </div>
      {busy && (
        <p role="status">
          Working… Operations have a 60-second deadline; the UI status wait is
          bounded to 90 seconds.
        </p>
      )}
      {message && (
        <p role="status" id="backup-status">
          {message}
        </p>
      )}
      {error && (
        <p role="alert" id="backup-error">
          {error}
        </p>
      )}
      {operation && (
        <section aria-label="Original backup operation">
          <p>
            Original operation ID:{" "}
            <code id="backup-operation-id">{operation.id}</code>
          </p>
          <div className="button-row">
            <button
              id="backup-check"
              disabled={busy}
              onClick={() => void checkOriginal()}
            >
              Check original operation
            </button>
            <button
              id="backup-cancel"
              disabled={!busy}
              onClick={() => void checkOriginal(true)}
            >
              Cancel operation
            </button>
            <button
              id="backup-dismiss"
              disabled={busy || !terminal}
              onClick={() => {
                setOperation(undefined);
                setMessage("");
                setError("");
              }}
            >
              Acknowledge result
            </button>
          </div>
          <p>
            Cancel is best effort before final publication. A completed backup
            is retained. Unknown results must be checked with this ID.
          </p>
        </section>
      )}
      {context && (
        <div
          className="backup-scroll"
          tabIndex={0}
          role="region"
          aria-label="Managed backups list"
        >
          <table>
            <thead>
              <tr>
                <th>Backup ID</th>
                <th>File modified (UTC)</th>
                <th>Bytes</th>
                <th>Status</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              {context.backups.map((item) => (
                <tr key={item.backup_id}>
                  <td>
                    <code>{item.backup_id}</code>
                  </td>
                  <td>{item.modified_utc}</td>
                  <td>{item.size.toLocaleString()}</td>
                  <td>Unverified — run Verify</td>
                  <td>
                    <button
                      aria-label={`Inspect backup ${item.backup_id}`}
                      disabled={busy}
                      onClick={() => void inspect(item.backup_id)}
                    >
                      Inspect
                    </button>{" "}
                    <button
                      aria-label={`Verify backup ${item.backup_id}`}
                      disabled={busy || !!operation}
                      onClick={() => void start("Verify", item.backup_id)}
                    >
                      Verify
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
          {!context.backups.length && (
            <p>
              No managed backups recorded. A read error is reported separately.
            </p>
          )}
        </div>
      )}
      {inspection && (
        <Dialog
          title="Backup details"
          containFocus
          initialFocus="#backup-details-close"
          onClose={() => setInspection(undefined)}
          className="backup-dialog"
        >
          <p role="status">
            {inspection.validation_status === "Verified"
              ? "Verified — full archive and database checks passed."
              : "Metadata only — content has not been verified."}
          </p>
          <dl>
            <dt>Backup ID</dt>
            <dd>{inspection.backup_id}</dd>
            <dt>Created UTC</dt>
            <dd>{inspection.manifest.created_utc}</dd>
            <dt>Application / schema</dt>
            <dd>
              {inspection.manifest.application_version} /{" "}
              {inspection.manifest.database.schema_version}
            </dd>
            <dt>Build</dt>
            <dd>
              <code>{inspection.manifest.build_commit}</code>
            </dd>
            <dt>Profile</dt>
            <dd>{inspection.manifest.database.profile_id}</dd>
            <dt>Bytes</dt>
            <dd>{inspection.archive_size}</dd>
            <dt>Archive SHA-256</dt>
            <dd>
              <code>{inspection.archive_sha256 ?? "Not checked"}</code>
            </dd>
          </dl>
          <p>
            SHA-256 detects changed content; it is not encryption, a signature
            or source authentication.
          </p>
          <p>{inspection.manifest.restore_compatibility}</p>
          <p>
            Coverage: database included; no implemented attachment model;
            external recovery files excluded. Not a disaster-recovery package.
            Unencrypted synthetic data only.
          </p>
          <details>
            <summary>Members and complete manifest</summary>
            <pre tabIndex={0}>
              {JSON.stringify(inspection.manifest, null, 2)}
            </pre>
          </details>
          <div className="dialog-actions">
            <button
              id="backup-details-close"
              onClick={() => setInspection(undefined)}
            >
              Close
            </button>
          </div>
        </Dialog>
      )}
      <DatabaseRecovery />
    </main>
  );
}
