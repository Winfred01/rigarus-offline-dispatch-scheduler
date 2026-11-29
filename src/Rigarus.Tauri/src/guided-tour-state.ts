export const tourKey = "rigarus.guided-tour.v1";
export const tourContentVersion = 1;
export type TourExit = "completed" | "skipped" | "dismissed";
export type TourDestination =
  | "projects"
  | "employees"
  | "crews"
  | "rigs"
  | "calendars"
  | "availability"
  | "job-schedule"
  | "employee-week";
export type TourStorage = Pick<Storage, "getItem" | "setItem">;

export function readTour(storage: () => TourStorage): {
  dismissed: boolean;
  unavailable: boolean;
} {
  try {
    const raw = storage().getItem(tourKey);
    if (!raw || raw.length > 256)
      return { dismissed: false, unavailable: false };
    const v: unknown = JSON.parse(raw);
    const valid =
      !!v &&
      typeof v === "object" &&
      !Array.isArray(v) &&
      Object.keys(v).sort().join(",") === "content_version,format,status" &&
      "format" in v &&
      v.format === 1 &&
      "content_version" in v &&
      Number.isSafeInteger(v.content_version) &&
      Number(v.content_version) > 0 &&
      "status" in v &&
      typeof v.status === "string" &&
      ["completed", "skipped", "dismissed"].includes(String(v.status));
    return { dismissed: Boolean(valid), unavailable: false };
  } catch {
    // Malformed values and unavailable storage are both safe first-use states.
    return { dismissed: false, unavailable: true };
  }
}

export function saveTour(
  storage: () => TourStorage,
  status: TourExit,
): boolean {
  try {
    storage().setItem(
      tourKey,
      JSON.stringify({
        format: 1,
        content_version: tourContentVersion,
        status,
      }),
    );
    return true;
  } catch {
    return false;
  }
}

export function tourStep(step: number, direction: -1 | 1): number {
  return Math.max(0, Math.min(tourSteps.length - 1, step + direction));
}

// One click/double-click/key-repeat burst cannot skip several instructions.
export function stepGate() {
  let last = -Infinity;
  return (now: number, repeatedKey = false) => {
    if (!Number.isFinite(now) || repeatedKey || now - last < 350) return false;
    last = now;
    return true;
  };
}

type TourStep = {
  title: string;
  intro: string;
  what: string;
  how: string;
  safety: string;
  links: readonly { label: string; destination: TourDestination }[];
};

export const tourSteps: readonly TourStep[] = [
  {
    title: "Welcome to Rigarus",
    intro:
      "A Windows offline dispatch workspace for one local operator. No account or internet connection is needed for normal use.",
    what: "Manage Projects, WorkItems, Crews, employees, Rigs and scheduling evidence. Data stays in the local workspace.",
    how: "Use Next to follow nine short steps, Previous to review, or Skip Tour at any time. This tour never creates or edits business records.",
    safety:
      "Draft and recommendations are not confirmed dispatch schedules. This engineering preview has not been approved for production dispatch.",
    links: [],
  },
  {
    title: "Project Management",
    intro:
      "A Project identifies a job or site. Its WorkItems describe the individual work to plan.",
    what: "View, search, create and edit Projects and inspect their WorkItems. Creation and editing require your own explicit action outside this tour.",
    how: "Open Project Management, search for a saved job, and open its details. For recommendations, go to Job Schedule → Locate & Auto-Recommend and select a WorkItem.",
    safety:
      "Estimated half-days are historical metadata, not confirmed Remaining Days. Do not practise on real customer data without approval.",
    links: [{ label: "View Project Management", destination: "projects" }],
  },
  {
    title: "People, Crews & Rigs",
    intro:
      "Keep employees, Home Crews, Foreman appointments and Rig inventory distinct from dated attendance.",
    what: "Inspect employee details, Crew rosters, Foreman and Rig records. Review temporarily borrowed workers when choosing actual employees for an assignment.",
    how: "People → Employees or Crews opens the roster; Items opens Rig inventory. Explicitly choose actual employees in a supported Draft editor outside this tour.",
    safety:
      "Home Crew does not prove attendance. A default Rig does not prove the vehicle used that day. Neither proves driver, skill or safety compliance.",
    links: [
      { label: "View Employees", destination: "employees" },
      { label: "View Crews", destination: "crews" },
      { label: "View Rigs", destination: "rigs" },
    ],
  },
  {
    title: "Working Calendars & Availability",
    intro:
      "Crew and Project working calendars are independent. WorkItems inherit their Project calendar; employee Availability is separate evidence.",
    what: "Compare read-only Full Day Daily Evidence with Legacy AM/PM. Working / Not Working / Not recorded and Available / Unavailable / Not recorded retain their different meanings.",
    how: "Select a Crew or Project in Schedule → Working calendars, or an employee in People → Availability. Navigate Sunday–Saturday and Reload after source changes. Check revisions, sources and Needs Review / Stale labels.",
    safety:
      "Two old AM/PM Available records do not prove new Full Day Available. Calendar matches do not approve drivers, qualifications, Rigs or weekend consent. New daily production writing remains closed.",
    links: [
      { label: "View Working calendars", destination: "calendars" },
      { label: "View Availability", destination: "availability" },
    ],
  },
  {
    title: "Schedule & Employee Week",
    intro:
      "Job Schedule, Crew Board and Employee Week share saved Full Day and Legacy AM/PM records without merging them.",
    what: "Inspect dates, actual employees, recorded Rigs, notes and checks. Employee Week shows explicitly saved actual people, not everyone in a Home Crew.",
    how: "Switch Schedule tabs and weeks. Expand Locate & Auto-Recommend to locate an exact saved type and ID. Ctrl+K opens Global Search; saved schedule results carry their type, date and revision into Locate.",
    safety:
      "FullDayDraft #1 and LegacyHalfDay #1 are different records. Missing attendance or Rig data stays missing. A visible Draft is not approved dispatch.",
    links: [
      { label: "View Job Schedule", destination: "job-schedule" },
      { label: "View Employee Week", destination: "employee-week" },
    ],
  },
  {
    title: "Auto-Recommend",
    intro: "Generate a few explainable date alternatives for a saved WorkItem.",
    what: "Compare Earliest Finish and Earliest Start, skipped dates, hard conflicts and missing evidence. Select a candidate for review or reject all candidates.",
    how: "In Job Schedule expand Locate & Auto-Recommend, choose a WorkItem, explicitly confirm positive Remaining Days, then open Auto-Recommend. Inspect every independent resource warning before comparing.",
    safety:
      "Recommendations are read-only until separately approved and applied. Pending is not Passed; Current is not a reservation or permission to dispatch. This tour cannot apply a candidate.",
    links: [{ label: "View Job Schedule", destination: "job-schedule" }],
  },
  {
    title: "Preview Downstream Impact",
    intro:
      "Review how changed remaining effort could affect an explicitly supplied A → B → C chain.",
    what: "Compare multiple WorkItems Before / After, dependency reasons, Start Date Lock, Crew Lock, Full Assignment Lock, Blocked and Needs Review. Switch candidate sorting or cancel.",
    how: "From a WorkItem's Auto-Recommend choose Preview Downstream Impact. It currently requires matching, explicitly supplied synthetic review JSON. Refresh source status to compare Current / Stale; input changes invalidate the old review.",
    safety:
      "This is not a saved customer dependency manager and never updates B/C automatically. No chain Apply or Publish exists here. The tour will not insert example JSON or infer dependencies.",
    links: [{ label: "View Job Schedule", destination: "job-schedule" }],
  },
  {
    title: "Draft History & Recovery",
    intro:
      "Revisions and Change History preserve saved changes. DraftVersions retain reviewed Before / After; single-version Restore has a separate safety review.",
    what: "Understand Pending, Blocked and Stale. For an uncertain dispatched request, keep its original identity: Unknown / NotFound is not proof of failure. Resolve checks its receipt; Archive retires only a fully verified matching request.",
    how: "Schedule exposes Draft plan recovery / Versions and Draft Restore / Recovery for supported read/recovery workflows. Preparation and writes remain limited by engineering test and production gates. Ask a maintainer before practising recovery.",
    safety:
      "Draft Restore is not a whole-database backup. Do not practise on customer data, delete old history, clear an uncertain request or submit a new key blindly. Production Restore and formal Publish remain closed.",
    links: [],
  },
  {
    title: "Help, Settings & Next Steps",
    intro:
      "Help provides offline instructions. Settings → Appearance controls this Windows user's local display preferences.",
    what: "Use Ctrl+K for search, labelled error recovery and read-only Reload after source changes. Protect local data and use a separately verified backup procedure; a Draft Restore is not a disaster-recovery backup.",
    how: "Finish Tour to return to the workspace. Help → Restart Guided Tour always starts at Step 1. View-section links leave this tour; the same Help action brings it back. You can close or skip without changing business data.",
    safety:
      "Formal PDF / Excel export is a Future Update after the first customer feature review. Production dispatch, customer UAT, release and deployment still require separate approval.",
    links: [],
  },
];
