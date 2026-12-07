# O2 first-failed identity/phase observation evidence

## Authority and exact slice

[Owner7468433873](https://github.com/Winfred01/rigarus-offline-dispatch-scheduler/issues/169#issuecomment-7468433873)
authorizes only observations/pure mocks. Independent base main
`4ef376e3ad7804112836f918ec013e237e8a0c1c`, branch
`codex/issue-169-o2-identity-observation`; pre-code plan c130333.
See [checklist](../design/2026-12-06-issue-169-o2-identity-observation.md).
No O1 code is inherited. Original source91937de/failed package remain untouched.

## Recorded facts and unchanged safety contract

- Private observations identify first failed Container/ContainerAncestor,
  SourceAncestor/Database or DBPath. A/B/C conditions are true/false/Error or
  NotEvaluated. Ancestor ordinal is root-first, not a pathname or native ID.
- The complete current==original dictionary, **including size**, is still the
  decision. Stable-pair/size equality flags are calculated only after that decision
  fails, from metadata already read. They never approve or change the result.
- Original all() and AND remain lazy. No downstream branch is sampled after a
  failure, and no new native metadata or DB query is performed for diagnostics.
- Fixed phase markers distinguish PreBegin, PostBegin, BaselineDigest,
  SafetyPoint, Rebuild, CandidateVerify, RollbackVerify, PostRollbackRead and final
  observation. begin_observed becomes true only after existing BEGIN returns.
  ConfirmedActive derives from the existing passed reservation check. Before
  BEGIN/after rollback the transaction field is NotEvaluated, not invented False.
- Only a bounded first-failure snapshot is attached to the original exception
  and added to fixed CLI error JSON. Original reason, exit2, Blocked and all false
  flags remain. No path/username/handle/Volume/File ID/size/Profile is emitted.
  No observation is a transferable maintenance permission.
- No change to handles/access/share flags, ordinary/physical/parent/link/reparse
  checks, initializer, SQL, transaction/rollback, dependency inventory, backup,
  Image.file_id or C0/C1/S2. No native retry or new descriptor.

## Actual verification

| Layer | Actual result |
| --- | --- |
| test_s3_identity_observation.py | **18 PASS /0 FAIL**, CPython3.13.7; this is a new suite, distinct from PR200's18 |
| Pure fake identity cases | A/B/C failures and all8 boolean combinations; ancestor short circuit; size-only directory/DB divergence still refuses; volume/file ID changes; preserved metadata/path errors; unchanged unobserved pins |
| Call-count contracts | Same original root→leaf open/read/close order and access/share/open flags; no added physical/native query; not Windows enforcement qualification |
| Phase/redaction contracts | Fake phase state plus static source-marker ordering around existing BEGIN; bounded first failure; no raw identity/size/path; diagnostic loss does not approve or mask exception |
| Locked restore/format/static/privacy | Fixed uv0.10.12 sync --locked --offline; final checks/current HEAD CI recorded in Draft PR ledger |
| Actual native/pipe/worker/DB/ConstructDescriptor/build | **NOT RUN**, prohibited; no new Lab/Request/guard |

This test suite imports source definitions but does not initialize a profile,
connect SQLite, explicitly probe a DLL or call construct. Ordinary Python/backend
module imports are not Runtime qualification. Native APIs/path metadata
are fakes; they do not prove OS replacement resistance or the original file size.
No new executable or package identity exists in this slice.

## What is still unknown

The sole original refusal is still S3_IDENTITY_LOST, Worker2/launcher1. Its first
false subcondition/ancestor and actual pre/post-BEGIN phase are **Unconfirmed**.
These new fields do not retroactively populate that run. Original descriptor is
NOT GENERATED; no candidate can be frozen. Existing logical integrity/FK/physical
audit remains historical evidence, not newly executed qualification.

CI337's independent S2 failure stays2 PASS/1 FAIL and unclassified. Baseline338
and this branch's auto CI are separate; no new native qualification is inherited.
Original15 core files/192 package files, DB/WAL/SHM, request and single-use guard
remain local and byte-preservation is checked read-only.

**Ready with conditions for observation-only human review**, not a corrected
identity guard. A future native observation/build/construction still requires
explicit source/package/scope approval. Any stable-identity/content separation
is a different decision and is not implemented here.

`migration_allowed=false`, `preparation_allowed=false`, `Verified Quiescent=false`.
A04 FAIL, B19/B22 BLOCKED, S3-A NOT RUN/S3-B BLOCKED, PR A/175/ZIP unauthorized.
No merge, Release, schema/runtime/host/automation or protected-data action.
