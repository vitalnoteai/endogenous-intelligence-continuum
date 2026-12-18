# Authoring brief for RC-3.0 class records

Working directory: /home/user/endogenous-intelligence-continuum/08_BCSO_Class_Baseline/

You are writing records for classes added in the RC-3.0 draft release. The rules are the same as for the first 300 (AUTHORING_BRIEF.md, TEMPLATE.md); what differs is where the class comes from and what you may link to.

## Read first
1. TEMPLATE.md: the locked 25-field template and its rules.
2. AUTHORING_BRIEF.md: the rules used for the first 300. All of them still apply, except that "the 100 BCSOR relations" now means the relations in this release (below), and "frozen class" means the class row in this release.
3. release_rc3/README.md: what the release layer is.
4. Three finished examples: records/M01/BCSO_0001_System.md, records/M05/BCSO_0065_Compensation.md, records/M09/ (any Intervention record).
5. tools/check_module.py: every rule the checker enforces.

## Where your classes come from
- release_rc3/BCSO_classes_rc3_additions.csv: id, label, parent, definition, module, module_name, tier, why_needed, translation_note, source_areas.
  - Front matter id, label, module and parent must equal the row exactly. The parent may be a BCSO id (e.g. BCSO:0523) or an upper-level label (e.g. Quality, Role, Disposition).
  - Field 1 quotes the definition verbatim.
  - why_needed and translation_note are the reasons the class was added and its non-biological counterpart: use them in fields 3, 12 and 14, but check them, they are drafts.
- Relations: frozen_core/BCSOR_relations_v2.2.csv (BCSOR:001 to 100) plus release_rc3/BCSOR_relations_rc3_additions.csv (BCSOR:101 to 125). The modulation chain relations are 120 binds / bound by, 121 modulates / modulated by, 122 acts at / site of action of, 123 administered by route / route of, 124 transformed into / formed from, 125 has exposure / exposure of. Use them where they fit; do not force them.
- Predicates: release_rc3/UBSRL_predicates_rc3.csv (not the frozen file). Bind every predicate whose source_basis names your class.

## Scope while Tier 1 is written
Run the checker with `BCSO_MAX_TIER=1`. Only RC-2.2 classes (BCSO:0001 to 0300) and Tier 1 added classes are in scope, so links may only target those. If the best target is a Tier 2 or 3 class, link to the nearest in-scope class and name the wanted target in field 24 ("wanted link: BCSOR:xxx BCSO:nnnn, Tier 2").

Every new record should connect into the existing 300 where an honest link exists, not only to other new classes: the point of the expansion is that the old runtime vocabulary can reach the new classes.

## The exemplar
Keep the haemorrhage and shock exemplar where it fits. For pharmacology classes, the shared case is vasopressor and beta-blocker use in shock:
- noradrenaline (norepinephrine) infused IV for septic or haemorrhagic shock: alpha-1 agonism raises vascular tone, beta-1 adds inotropy; typical dose range 0.01 to 1 microgram per kg per minute (verify and cite); short half-life of about 2 to 3 minutes; titrated to a MAP target of 65 mmHg in septic shock (Surviving Sepsis Campaign 2021);
- beta-blockade (e.g. esmolol, or a patient on chronic metoprolol): blunts the heart-rate rise of baroreflex compensation, which masks shock index and tachycardia as signs of compensation;
- desensitization or tachyphylaxis, receptor reserve, partial agonism, therapeutic index, clearance changes in shock (hepatic and renal hypoperfusion).
Use what fits each class. Never force it. Classes in cognition, knowledge systems or physical foundations use an honest example from their own field, and field 14 (non-biological realization) carries the translation.

## Sources: licensed and verifiable only
- Cite textbooks, guidelines, drug labels and papers you are confident exist. Prefer open sources you can point to: PubMed or PMC articles, NCBI Bookshelf (e.g. StatPearls; for closed textbooks such as Goodman & Gilman cite the book itself), FDA labels (DailyMed), IUPHAR/BPS Guide to Pharmacology, guideline publishers' own pages (Surviving Sepsis Campaign, NICE, WHO).
- Never download, open or cite an unofficial copy of a copyrighted book or manual (ATLS, textbooks on file-sharing sites, scanned PDFs). If you cannot check a page, cite the book and write "edition and page to confirm".
- Use web lookup sparingly; the team shares about 100 fetches an hour. Cite from knowledge where you are sure, and grade honestly.
- Never invent a source, a number, a trial or a page. If unsure of a value, grade it low or leave it out.
- Field 13 (intervention and pharmacological evidence) needs an [Evidence: guideline|RCT|observational|mechanistic|expert consensus] tag.

## Boundaries
- Write only the records assigned to you, in records/<MODULE>/, named as record_path() names them. Other agents work in other modules at the same time; touch nothing else.
- Do not edit any existing record, the release_rc3 CSVs, tools, tests or graph. If a class definition, parent or relation set is wrong or awkward, say so in that record's field 24 and in your report.
- Do not run tools/build_graph.py. The line "Graph file: OUT OF DATE" is expected.
- Do not git commit.
- BCSO:0211 is updated by the lead; ignore a front matter parent failure on BCSO:0211.

## Done means
`BCSO_MAX_TIER=1 python3 tools/check_module.py <MODULE>` reports PASS for each module you were given (ignore the graph line, and in M01 to M19 ignore failures in records you did not write if any are reported, but report them).

Then report back briefly:
- the PASS lines;
- release findings: places where a new class's definition, parent, tier or the relation set made the record awkward (also in field 24);
- wanted links to Tier 2 or 3 classes;
- relations you wished existed;
- for M20, M21 and M22 only: the parameter symbols you put in field 16 that a dose-response case test could read (name, symbol, value, unit).

## Lessons from the Tier 1 gate (apply to Tiers 2 and 3)
The pressor and beta-blocker case test (tests/case_pressor_betablocker_shock.py, report in reports/case_pressor_betablocker_shock.md) found:
- Treatment must be able to answer diagnosis. BCSOR:126 counteracts / counteracted by now joins a mechanism of action, intervention or agent to the mechanism (or Mechanism hypothesis BCSO:0114) it opposes. Use it wherever a class sits on the path from a diagnosed mechanism to an action.
- Field 16: follow TEMPLATE.md v0.3.1 (numeric rows versus form rows; one symbol, one quantity and unit). Give a numeric exemplar row whenever a sourced number exists; do not invent one when it does not.
- The noradrenaline 0.01 to 1 microgram/kg/min range is not on the US label (the label doses 8 to 12, then 2 to 4 microgram/min). If you use the weight-based range, mark it [authoring judgment] or cite a source you know states it.
- Never write "verified" on a source you did not open in this session.
- While Tier 2 is written, BCSO_MAX_TIER=2 applies: Tier 2 records may link to RC-2.2, Tier 1 and Tier 2 classes. Wanted Tier 1 to Tier 2 links named in Tier 1 field 24 are added by the lead afterwards; you may not edit Tier 1 records.
