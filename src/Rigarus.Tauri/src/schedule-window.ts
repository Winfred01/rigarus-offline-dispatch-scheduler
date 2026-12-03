import { validLocalDate } from "./assignment-fields";
import { dayNumber, shiftDay } from "./week";
import { weekRange, type SavedVisit } from "./workbench-state";

export function scheduleWindow(day: string, weeks: number) {
  if (
    !validLocalDate(day) ||
    !Number.isInteger(weeks) ||
    weeks < 1 ||
    weeks > 52
  )
    throw Error("Choose a valid date and 1–52 whole weeks.");
  const start = weekRange(day).start;
  const remaining = dayNumber("9999-12-31") - dayNumber(start);
  const length = Math.min(weeks * 7, remaining + 1);
  const days = Array.from({ length }, (_, n) => shiftDay(start, n));
  return {
    start,
    end: days.at(-1)!,
    days,
    weeks: Array.from({ length: Math.ceil(length / 7) }, (_, n) => ({
      start: days[n * 7],
      end: days[Math.min(n * 7 + 6, days.length - 1)],
    })),
  };
}

export function visibleVisits(
  rows: SavedVisit[],
  filters: { crew: string; project: string; rig: string; status: string },
) {
  return rows.filter((r) => {
    const blocked = r.checks.some((c) => c.state === "Blocked");
    return (
      (!filters.crew || r.crew_id === Number(filters.crew)) &&
      (!filters.project || r.project_id === Number(filters.project)) &&
      (!filters.rig ||
        (filters.rig === "unassigned"
          ? r.actual_rig_id === null
          : r.actual_rig_id === Number(filters.rig))) &&
      (!filters.status || (filters.status === "blocked" ? blocked : !blocked))
    );
  });
}

export function calendarMonth(day: string) {
  if (!validLocalDate(day)) throw Error("Choose a valid local date.");
  const start = day.slice(0, 7) + "-01";
  const days = Array.from({ length: 31 }, (_, n) => shiftDay(start, n)).filter(
    (d) => d.slice(0, 7) === start.slice(0, 7),
  );
  const offset = new Date(start + "T12:00:00Z").getUTCDay();
  return {
    start,
    end: days.at(-1)!,
    days,
    cells: [...Array<string | null>(offset).fill(null), ...days],
  };
}
export function adjacentMonth(day: string, offset: number) {
  if (!validLocalDate(day) || !Number.isInteger(offset)) return undefined;
  const [year, month] = day.split("-").map(Number);
  const index = year * 12 + month - 1 + offset;
  const y = Math.floor(index / 12),
    m = (index % 12) + 1;
  return y < 1 || y > 9999
    ? undefined
    : `${String(y).padStart(4, "0")}-${String(m).padStart(2, "0")}-01`;
}
