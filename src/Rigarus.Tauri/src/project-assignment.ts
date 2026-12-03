import type { AssignmentSeed } from "./assignment-fields";

export function assignmentWorkItem(
  works: readonly { id: number; project_id: number }[],
  seed: AssignmentSeed,
) {
  if (
    !Number.isSafeInteger(seed.projectId) ||
    seed.projectId <= 0 ||
    !Number.isSafeInteger(seed.workItemId) ||
    seed.workItemId <= 0 ||
    !works.some(
      (work) =>
        work.id === seed.workItemId && work.project_id === seed.projectId,
    )
  )
    throw Error(
      "This WorkItem is no longer available for that Project. Reload Projects and choose Assign again.",
    );
  return seed.workItemId;
}
