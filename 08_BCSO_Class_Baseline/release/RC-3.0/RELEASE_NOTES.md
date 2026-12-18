# BCSO-UBSRL RC-3.0

Status: **canonical**. RC-3.0 supersedes RC-2.2, which the owner released from frozen status
on 2026-12-18. RC-2.2 is kept in `../../archive/RC-2.2/` byte for byte, with
`tests/test_frozen_core.py` failing if a single byte changes, so the checksums published with
the manuscript still verify and a claim made against RC-2.2 can still be re-read
(`BCSO_RELEASE=2.2` makes every tool load the archived tables instead of this release). The
records track this release, so running the record checker in RC-2.2 mode now reports
differences rather than passing: that mode is for reading the archived tables, and
`tests/test_frozen_core.py` is what proves they have not moved.

## What is in the release

| File | What it holds |
|---|---|
| `BCSO_classes_v3.0.csv` | 880 classes: the 300 inherited from RC-2.2 (tier 0) plus 580 added here (tier 1: 122, tier 2: 353, tier 3: 105) |
| `BCSOR_relations_v3.0.csv` | 126 relations: 100 inherited, 101 to 119 from the RC-2.3 change list, 120 to 125 the modulation chain, 126 `counteracts / counteracted by` |
| `UBSRL_predicates_v3.0.csv` | the 18 predicates, with the RC-2.3 corrections applied |
| `A_constraints_v3.0.csv` | the 60 A-axioms |
| `CM_levels_v3.0.csv`, `TM_levels_v3.0.csv`, `Mapping_kinds_v3.0.csv` | carried forward unchanged |
| `CHANGES_FROM_RC2.2.csv` | every difference from RC-2.2, one row per field: the change id, the old value, the new value and why |
| `change_accounting.json` | each of the 124 RC-2.3 proposal items, as applied, already satisfied, or deferred |
| `manifest-sha256.txt` | SHA-256 of every file above |
| `source/` | what the release is built from (see below) |

The tables are **built, not hand-edited**:

    python3 tools/build_release.py           # rebuild from the archive plus source/
    python3 tools/build_release.py --check    # fail if the committed tables differ

The build refuses to apply two changes to the same cell, because the second would silently
revert the first. That check caught three such collisions in this release.

## What `source/` holds

| File | What it holds |
|---|---|
| `class_additions.csv` | the 580 added classes, with the reason each is needed, its non-biological translation note and the domain walk it came from |
| `relation_additions.csv` | the 26 added relations, each naming the change it came from |
| `predicate_edits_rc3.csv` | the corrected predicate table |
| `class_overrides.csv` | a parent moved onto a class added here |
| `rc23_applied.csv` | the field-level application of the 124-item RC-2.3 proposal: target, field, new value, status, rationale |
| `scope.json` | how far down the tiers the tools currently read; `BCSO_MAX_TIER` overrides it |

## The RC-2.3 proposal, item by item

124 items: **88 applied** here, **34 already satisfied** by a class, relation or predicate the
release adds, **12 deferred**. The deferred ones, with the reason on the record in
`source/rc23_applied.csv`:

- `C033`, `C034` ask for upper-level parent classes (Disposition, Quality and the rest) that
  the release does not register at all. Three applied changes point a parent at one of those
  labels, so those parents are still unregistered nodes.
- `C053` to `C058` ask for six classes the expansion did not add (Proposition, Belief state,
  Vulnerability, Resource loss, Remission criterion, Unauthorized deviation). Each is still a
  live gap named in the field 24 of the records that need it.
- `C081` asks for Recovery horizon to be re-parented under Outcome horizon. The definition
  change is applied; the parent move is not, because records and graph exports cite it.
- `C107` asks for inverse readings on eight published relations. There is no column to put
  them in, and writing them into the label turns 258 existing links into links whose
  direction is no longer stated.
- `C109` asks to narrow `maps to`, which 103 link lines use, about a third of them for a
  correspondence that no other relation expresses.
- `C124` asks for a direction rule that does not fit `starts at / ends at`, where both
  readings run from subject to object.

## What this release does not change

No runtime code reads these tables. The records name which runtime component should consume a
class, but that naming is the records' own; the repository holds no canonical RT01 to RT14
list. Every class added here is at claim maturity CM0.
