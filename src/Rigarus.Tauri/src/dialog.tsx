import { useEffect, useId, useRef, type ReactNode } from "react";
import { modalTabTarget } from "./dialog-focus";

export function Dialog({
  title,
  children,
  onClose,
  busy = false,
  initialFocus,
  className,
  containFocus = false,
}: {
  title: string;
  children: ReactNode;
  onClose: () => void;
  busy?: boolean;
  initialFocus?: string;
  className?: string;
  containFocus?: boolean;
}) {
  const ref = useRef<HTMLDialogElement>(null);
  const titleId = useId();
  const close = useRef(onClose);
  close.current = onClose;
  useEffect(() => {
    const previous = document.activeElement as HTMLElement | null;
    ref.current?.showModal();
    if (initialFocus)
      ref.current?.querySelector<HTMLElement>(initialFocus)?.focus();
    return () => {
      ref.current?.close();
      if (previous?.isConnected) previous.focus();
    };
  }, [initialFocus]);
  return (
    <dialog
      ref={ref}
      className={`desktop-dialog ${className ?? ""}`}
      aria-labelledby={titleId}
      onKeyDown={(event) => {
        if (!containFocus || event.key !== "Tab") return;
        const controls = Array.from(
          event.currentTarget.querySelectorAll<HTMLElement>(
            'button:not(:disabled), a[href], input:not(:disabled), select:not(:disabled), textarea:not(:disabled), [tabindex]:not([tabindex="-1"])',
          ),
        ).filter((node) => node.tabIndex >= 0 && node.getClientRects().length);
        const target = modalTabTarget(
          controls.indexOf(document.activeElement as HTMLElement),
          controls.length,
          event.shiftKey,
        );
        if (target !== undefined) {
          event.preventDefault();
          controls[target].focus();
        }
      }}
      onCancel={(event) => {
        event.preventDefault();
        if (!busy) close.current();
      }}
    >
      <div className="dialog-heading">
        <h2 id={titleId}>{title}</h2>
        <button
          type="button"
          aria-label="Close dialog"
          disabled={busy}
          onClick={onClose}
        >
          ×
        </button>
      </div>
      {children}
    </dialog>
  );
}
