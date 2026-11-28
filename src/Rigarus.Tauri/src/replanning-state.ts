import { PreviewEpoch } from "./day-preview-state.ts";
export { PreviewEpoch };
export const chainFormat = "rigarus-chain-desktop-v1";
export type ChainQuery = {
  contract: string;
  expected_database_identity: string;
  start_date: string;
  end_date: string;
  nodes: {
    work_item_id: number;
    expected_project_id: number;
    remaining: { days: number; confirmed_by_operator: true } | null;
    [key: string]: unknown;
  }[];
  edges: unknown[];
  changed_work_item_ids: number[];
  traversal_order: number[];
  dependency_coverage_complete: boolean;
  replacements: unknown[];
  order: "EarliestFinish" | "EarliestStart";
  max_options: number;
};
export function chainQuery(
  text: string,
  source: number,
  project: number,
  days: string,
  confirmed: boolean,
  profile: string,
  order: ChainQuery["order"],
): ChainQuery {
  if (new TextEncoder().encode(text).length > 1_900_000)
    throw new Error("Review input exceeds budget. Narrow the scope.");
  if (
    !/^[1-9]\d*$/.test(days) ||
    !Number.isSafeInteger(Number(days)) ||
    !confirmed
  )
    throw new Error(
      "Explicitly confirm positive Remaining Days for the source WorkItem.",
    );
  if (!text.trim())
    throw new Error(
      "Dependencies not confirmed — downstream planning needs review.",
    );
  const query: ChainQuery = JSON.parse(text);
  if (
    query?.contract !== "rigarus-synthetic-fs-calendar-days-v1" ||
    !Array.isArray(query.nodes) ||
    query.nodes.length < 1 ||
    query.nodes.length > 64 ||
    !Array.isArray(query.edges) ||
    query.edges.length > 256 ||
    !Array.isArray(query.replacements) ||
    query.replacements.length > 512
  )
    throw new Error(
      "Supply the bounded explicit synthetic review contract, scope, dependencies and lock observations.",
    );
  const root = query.nodes.find(
    (n) => n.work_item_id === source && n.expected_project_id === project,
  );
  if (!root)
    throw new Error(
      "Source WorkItem/Project must match the explicit review scope.",
    );
  if (
    query.expected_database_identity &&
    query.expected_database_identity !== profile
  )
    throw new Error(
      "Review belongs to another database identity. Load the matching synthetic profile.",
    );
  root.remaining = { days: Number(days), confirmed_by_operator: true };
  query.expected_database_identity = profile;
  query.changed_work_item_ids = [source];
  query.order = order;
  query.max_options = 3;
  return query;
}
export function chainFlags(v: unknown): boolean {
  const r = v as Record<string, unknown> | null;
  return (
    !!r &&
    r.format === chainFormat &&
    r.validation_status === "Pending" &&
    r.applyable === false &&
    r.publishable === false
  );
}
export class ChainReviewState {
  epoch = new PreviewEpoch();
  stale = false;
  edit() {
    this.stale = true;
    return this.epoch.next();
  }
  recompute() {
    this.stale = false;
    return this.epoch.next();
  }
  observe(status: string) {
    if (status !== "Current" && status !== "Stale")
      throw new Error("Source Error; Current is not certified.");
    if (status === "Stale") this.stale = true;
    return this.stale ? "Stale" : "Current";
  }
}
export async function chainDeadline<T>(
  work: Promise<T>,
  milliseconds = 70_000,
): Promise<T> {
  let timer: ReturnType<typeof setTimeout> | undefined;
  try {
    return await Promise.race([
      work,
      new Promise<never>((_, reject) => {
        timer = setTimeout(
          () =>
            reject(
              new Error(
                "Chain preview timed out. No schedule changes saved. Recompute or close.",
              ),
            ),
          milliseconds,
        );
      }),
    ]);
  } finally {
    if (timer !== undefined) clearTimeout(timer);
  }
}
