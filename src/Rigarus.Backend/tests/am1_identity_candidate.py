"""Pure S3 correction proposal, deliberately outside the runtime package.

No handle acquisition, file read, admission or execution capability. These input
booleans model independent obligations; they are NOT transferable attestation.
The original pins() full comparison remains the only running implementation.
"""

from dataclasses import dataclass


BOUNDARIES = frozenset(
    (
        "live_original_handle",
        "owner_process_generation",
        "owner_thread_session",
        "path_and_all_ancestors",
        "no_reparse_or_links",
        "lease_reservation_deadline",
        "schema_profile_history",
        "phase_content_integrity",
        "known_directory_inventory",
        "registered_participants_only",
    )
)


@dataclass(frozen=True)
class Comparison:
    legacy_full_equal: bool
    stable_equal: bool
    size_equal: bool
    model_state: str
    execution_allowed: bool = False


def metadata(value):
    if type(value) is not dict or set(value) != {"volume", "file_id", "size"}:
        raise ValueError("IDENTITY_METADATA_SHAPE")
    for key, bits in (("volume", 32), ("file_id", 64), ("size", 64)):
        if type(value[key]) is not int or not 0 <= value[key] < 2**bits:
            raise ValueError("IDENTITY_METADATA_VALUE")
    return value


def compare_candidate(before, current, boundaries):
    """Keep legacy refusal visible; classify modeled continuity, never authorize.

    Size inequality is never sufficient for continuity. A future approved runtime
    adapter would have to independently establish EVERY boundary using real
    resources/content checks. In this module all evidence is explicitly modeled.
    """
    before, current = metadata(before), metadata(current)
    stable = all(before[k] == current[k] for k in ("volume", "file_id"))
    complete = (
        type(boundaries) is dict
        and set(boundaries) == BOUNDARIES
        and all(value is True for value in boundaries.values())
    )
    return Comparison(
        before == current,
        stable,
        before["size"] == current["size"],
        "ModelOnly" if stable and complete else "Blocked",
    )
