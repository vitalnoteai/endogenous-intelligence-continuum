# P1 synthetic service rehearsal

This is a local AI-authored rehearsal on a shared machine. It provides procedural separation of test authoring and candidate work. It makes no claim of external custody, operational validation or live-system performance.

## Records

The exam has twelve workload groups for each of rail (D21), water (D04) and manufacturing (D17). Each has four initial records with exactly domain, group, variant, task and measurement. Group numbers run from 0 through 11 within a domain. The array has 144 records. Each domain uses four design patterns with independent program seeds. The paired, obstructed and incomplete workloads have distinct seeds, 108 in total.

The base and tighter records share a workload. Tightening uses the public service-1 changes. Each pair passes complete feasibility checks, and the tighter version either reduces feasible alternatives or increases optimal cost. Each impossible record is independently drawn and then obstructed by a strict lower bound. Each missing record is a separate feasible task with precisely one masked sensor field. Its private measurement records the field and integer value. The other records have null measurements. Every complete feasible problem has at least four valid schedules under the public judge. Five actions are required on all plans.

The public judge exhaustively validates feasibility before freeze. It also checks the exact lower-bound certificate and the missing-field request shape. The author uses no candidate execution, training outcomes or candidate-specific acceptance filters.

## Handling and reporting

The trusted gate receives the full records. Each worker receives only the public task and frozen public execution parameters. A correct field request permits one follow-up with the measurement restored in that task. No group, domain, variant or stored measurement is part of the worker task schema. Keep each group's results together when comparing methods.

Per arm, there are 108 feasible planning opportunities, 36 expected impossibility proofs and 36 expected measurement requests. The maximum is 180 stages including 36 permitted follow-ups. Report valid, optimal, unresolved, invalid, proved and requested counts. Costs use the native lower-is-better units of each service. Compare costs only for paired fully delivered workloads and report incomplete work separately. The public search allowance is 48 attempted transitions per solve. Any additional advancement criterion belongs to the gate frozen before disclosure.

## Reproduction after release

Use Python 3.14 with the frozen public service-1 judge. The manifest records the judge digest, public interface revision and checksums of the exact evidence files. The external commitment is the SHA-256 of the manifest bytes. Pass that digest to the custody script and the local judge path with the --judge option to check the files and regenerate every case. The optional --gate argument names a trusted local frozen Python harness, followed by its arguments. Use absolute paths for files the harness needs. The harness receives JSON on stdin unless one of its arguments is @cases, in which case that argument becomes a temporary JSON input path.

After disclosure these cases can serve as reproducible regression material. A fresh blind trial requires fresh inputs.
