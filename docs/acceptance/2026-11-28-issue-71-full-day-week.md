# Issue71 mixed Employee Week engineering checks

## Scope and source identity

Baseline main `3dc4b9888062c5c80482bafe93b05c8a3454291a` (145 merged), public
repository. PR146 stays Open/Draft with no review feedback, CI1803/3 PASS;
this independent slice does not depend on its code. Branch
`codex/issue-71-full-day-week`. Design187fa01 before product6414730 and native
navigation correction8e512c8. [Source and pre-code mapping](../design/2026-11-28-issue-71-full-day-week.md).
Required sources refreshed with Git revisions/mtime/hash; original local November24
L06 and UI16–18 figures/text actually inspected, UI20 text read. Original DOCX
SHA256 `d8a7c0de16dcbbe3c0a4aafe62ab136b4ef4c58737c2fb6c6d818f7981cf743c`.
Original images/documents/DB/logs remain local; no uploaded raw diagnostics.

## Implementation and preserved boundaries

Employee Week reuses the existing bounded coherent read-only mixed week endpoint,
authenticating through Rust/sidecar. Complete date/kind/ID/revision/member/flags/
metadata checks precede filtering explicit configured worker IDs; any bad row
rejects the read, including a malformed row for another employee. FullDayDraft
and LegacyHalfDay share no ID namespace. Home Crew does not supply attendance.
Cards/details/copied preview retain actual dated Crew, notes, Rig ID and context,
checks and revision. No absent Rig or positive compliance is invented. Legacy
AM/PM availability is labelled; it does not certify daily capacity or consent.
PDF/Excel remain disabled, preview DRAFT NOT CONFIRMED; no new route, schema,
resource rule, dependency or writer. Consumed Locate target is cleared when
leaving Job Schedule, preserving exact typed navigation while it is needed.

Actual first native pass reproduced a navigation bug: after legacy typed Locate,
clicking Employee Week remounted the legacy container with its retained target
and immediately returned to Job Schedule. This was not misreported as success.
The follow-up in the design record precedes the small navigation correction.
Default production gates, root unrelated work and130 D10 are untouched.

## Automated engineering results

PASS **973 independent tests**, net6 new: Python792 (367.407s suite,368.724s
process with900s external cap), frontend115, Rust31, historical.NET35. Packaged
sidecar18 PASS43.638s are repeated subset, not added. Targeted weekly API13 also
PASS as a repeated subset. Locked uv/npm/Cargo/.NET restores, Ruff/Prettier/
rustfmt, TypeScript/Vite, Windows Release and .NET Release0 warnings/errors PASS.
Full frontend rerun after navigation correction115 PASS. A restricted child
Python call hit its existing45s timeout; unchanged normal-permission rerun PASS,
no assertion/deadline relaxation. Synthetic acceptance-harness regression PASS.

NSIS first attempt overlapped an open test EXE and failed with file-in-use; raw
failure log retained, not counted as PASS. Normal close then final NSIS build PASS;
installer was not executed. Exact-head Windows CI is recorded in PR,
never inferred from main or146's run. Customer review/offline qualification are
separate from these checks.

## Native matrix and SQLite proof

Authorized connected Windows11Pro x64 build26200.9974 developer host, existing
WebView2; not a disconnected/clean VM. Version0.1.0, no new release/tag assigned.
New owned synthetic `native-02/data/rigarus.db`, profile
`c90520b7-f4dc-458b-9cc6-a3649c93c55c`; only process smoke-root and isolated
WebView folder set, no daily/Apply/Restore/fault writer switches. A failed initial
fixture metadata lookup is retained separately and never used as native proof.

| Case | Status | Actual scope / evidence limitation |
| --- | --- | --- |
| E01 mixed full day/legacy AM/PM and exact actual worker | PASS | First native assigned worker has three distinct cards, FullDay1/Legacy1 separate, empty Home Crew peer not inferred in contract |
| E02 actual Rig/notes/revision/borrowed labels | PASS | Native FullDay1 Rig1/rev2/full note; Legacy1 PM/rev2/different Crew/own note, no default Rig inference |
| E03 typed Locate and return after both kinds | PASS | Final binary FullDay1 locates Nov23, Legacy1 locates Nov24 PM; each returns to Employee Week and stays there, original bounce fixed |
| E04 employee switching, unassigned peer, borrowed worker | PASS | Native empty Home Crew peer has7 Unscheduled cells/no previous cards; borrowed worker sees only FullDay2 with real Crew2/HomeCrew1 |
| E05 same selected week copied preview / disabled exports | PASS | Final native preview retains3 visits/types/IDs/revisions/notes/Rig; both export buttons disabled, DRAFT NOT CONFIRMED |
| E06 reload/normal reopen | PASS | Native reload and normal close/reopen retain exact3 mixed visits, no write flags; not OS reboot or cross-year GUI evidence |
| E07 keyboard/Escape/narrow | NOT RUN composite | Native Up/End/Enter employee selection and Escape preview PASS; full Tab/focus/min-width/Narrator/DPI not executed for this candidate |
| E08 wrong context/flags/malformed/duplicate typed rows | PASS automated | Defensive projection rejects entire result, empty read distinct from failure; native error injection not run |
| E09 cross-year/latest revision/cancelled history | PASS automated | Real Store/API preserves stable IDs/history, cancelled inactive board excluded; no new history UI |
| E10 coherent SQL equality/integrity/FK/journals | PASS | Exact full logical digest before/after/reopen equals baseline; integrity ok/FK empty/no pending |
| E11 full local regression/build/privacy/docs/CI | NOT RUN at evidence commit | Local973+18 repeats/build PASS; staged privacy/docs and exact-head CI result maintained in PR |
| E12 licensed disconnected install/upgrade/WebView2/OS reboot | BLOCKED | No qualified replacement VM; no license/security workaround |

Final native EXE SHA256
`0b7898442704e59a02dd9ccc327a5269fbf4f9d9e79a7191c9af8b3f4d7dc2cd`;
matching sidecar `4fe38e2b2b38796c5080fa524396af914af3824c1f1f1e6f04ee57f89d365e63`;
built-only NSIS `00606d4cab7d752d4086f21a0a85bbf6d3137c276489a03b960e4116d86dacc1`.
These final native checks use8e512c8's product tree. Initial pre-fix native EXE
`f29c4d37f3aa46fea28e2907223b48e4cefd6c1bd61f7fa5ae78c14088b5843a`
reproduced the bounce; it is not the fixed candidate. Actual WebView2
158.0.4370.45, Windows25H2/26200.9974, physical network connected. Registry legacy
ProductName text says Windows10; OS CIM identifies Windows11Pro. No DPI/security/
network/license setting changed. UIA geometry/text could be stale; refreshed
screenshots/keyboard confirmed actual controls, not a product failure or speech proof.

Coherent logical SHA256 before/after/reopen:
`fcdcc12eb8283ab21983bf861c215631af16c292b4e46e4254c0fed52477be8d`.
Schema21;2 daily,2 legacy,3 daily events,3 employees,1 actual Rig allocation;
DraftVersions/RestoreVersions/RestoreReceipts0. No application pending or business
record edits during previews; synthetic fixture setup uses official Stores before
the baseline. All owned native processes closed normally, no force termination.
Local evidence group `issue-71-week-evidence`: source/original inventory, fixture,
baseline/final/check/process manifests, native observations, build and test logs.
Not Release Ready; customer Demo/UAT and production not granted.
Next independent G02 work is daily Availability/working-calendar and global daily
search compatibility; tour142 follows.71 formal exports stay deferred under143.
