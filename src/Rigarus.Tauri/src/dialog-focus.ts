// Undefined preserves native interior traversal. An initial heading is not
// tabbable; start at the appropriate boundary instead of leaving the modal.
export function modalTabTarget(
  activeIndex: number,
  count: number,
  backwards: boolean,
): number | undefined {
  if (count < 1) return undefined;
  if (activeIndex < 0 || activeIndex >= count) return backwards ? count - 1 : 0;
  if (backwards && activeIndex === 0) return count - 1;
  if (!backwards && activeIndex === count - 1) return 0;
  return undefined;
}
