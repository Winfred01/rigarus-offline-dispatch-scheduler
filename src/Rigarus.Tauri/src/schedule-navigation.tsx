import type { ScheduleView } from "./schedule";

export function ScheduleNavigation({
  view,
  onView,
  onLegacy,
  onOverview,
  disabled = false,
  compatibility = false,
}: {
  view: ScheduleView;
  onView: (view: ScheduleView) => void;
  onLegacy: () => void;
  onOverview?: () => void;
  disabled?: boolean;
  compatibility?: boolean;
}) {
  return (
    <nav className="view-tabs" aria-label="Schedule views">
      {(
        [
          "Job Schedule",
          "Crew Board",
          "Rig Board",
          "Employee Week",
          "Needs Attention",
          "Weekend Approvals",
          "Actual Staffing",
          "Working calendars",
        ] as const
      ).map((name) => (
        <button
          key={name}
          aria-current={!compatibility && name === view ? "page" : undefined}
          disabled={disabled}
          onClick={() => onView(name)}
        >
          {name}
        </button>
      ))}
      <button
        disabled
        title="Validated immutable Published snapshots are not implemented. Draft versions remain separate."
      >
        Published History — unavailable
      </button>
      <button
        id="legacy-schedule-mode"
        disabled={disabled}
        aria-current={compatibility ? "page" : undefined}
        onClick={onLegacy}
      >
        Legacy AM/PM compatibility
      </button>
      {onOverview && (
        <button disabled={disabled} onClick={onOverview}>
          Legacy overview
        </button>
      )}
    </nav>
  );
}
