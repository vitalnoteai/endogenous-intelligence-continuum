# Authoring brief for BCSO module records

Working directory: /home/user/endogenous-intelligence-continuum/08_BCSO_Class_Baseline/

Read first: TEMPLATE.md (the locked 25-field template and its rules). Then read three finished examples:
records/M01/BCSO_0001_System.md, one record in records/M04/, and records/M05/BCSO_0065_Compensation.md (or whichever file in M05 is Compensation).
The source of truth is the canonical release in release/RC-3.0/*.csv (RC-2.2 is archived in archive/RC-2.2/): classes with verbatim definitions and parents, the 100 BCSOR relations, the A-axioms, and the UBSRL predicates with their source_basis.
tools/bcso_records.py shows the parser. tools/check_module.py shows every rule the checker enforces.

Write one file per class at records/<MODULE>/BCSO_NNNN_<Label_with_underscores>.md. Name files the way record_path() in tools/bcso_records.py does.

## Rules
- **Front matter** must match the release class row (id, label, module, parent). Field 1 quotes the release definition verbatim.
- **Core fields** (1, 3, 6, 15, 17, 20, 25) are always filled.
- **Other fields** are filled only when they genuinely apply. Otherwise write "Not warranted: <a reason of at least 8 words, specific to this class>". Do not pad.
- **Links:**
  - Use only the 100 BCSOR relations, and only real BCSO targets. Targets may sit in other modules, written or not.
  - Every link appears in field 6.
  - For a two-way relation (its label contains " / "), the link note must start with the reading you mean, e.g. "part of:".
  - No class may be left unconnected.
- **Predicates and constraints:**
  - Bind every UBSRL predicate whose source_basis names the class, and explain it in field 18.
  - Every constraint listed must be a real A-axiom, explained in field 22.
- **Sources:**
  - Every claim in fields 7–14 and 16 cites [S#, high|moderate|low] from the field-23 register, or carries [authoring judgment].
  - Every register entry must be cited.
  - Field 13, when filled, needs an [Evidence: guideline|RCT|observational|mechanistic|expert consensus] tag.
- **Format of specific fields:**
  - Field 16 rows look like: "- name | symbol | value | unit | basis".
  - Field 19 must say what the check refuses.
  - Field 25 states a CM level.
- **Exemplar:** keep the running exemplar wherever it genuinely fits: the cardiovascular system and haemorrhage (baroreflex compensation, oxygen delivery, shock index, lactate, ATLS classes, transfusion, the emergency department workflow). For classes where physiology does not fit (governance, data semantics, security, translation), use an honest example from clinical or computational practice. Never force one.
- **Accuracy:**
  - Be physiologically and technically accurate.
  - Mark sources "edition and page to confirm" when you cannot verify the page.
  - Never invent trial results or numbers. If unsure of a value, grade it low or leave it out.
- **Known lesson from the hemorrhage test:** heart rate alone is not a valid control-effort signal. It falls during phase II decompensation, at roughly 30% loss. Do not treat a falling heart rate as recovery.

## Boundaries
- Edit nothing outside records/<MODULE>/.
- Do not run tools/build_graph.py and do not touch graph/: the lead owns the graph. The checker line "Graph file: OUT OF DATE" is expected.
- Do not git commit.
- If you see an error in another module's record, report it. Do not edit it.

## Done means
`python3 tools/check_module.py <MODULE>` reports `<MODULE> ... PASS`, ignoring the graph line. Iterate until it does.

Then report back briefly:
- the PASS line;
- release findings, meaning places where the definition, parent, predicate source_basis or relation set made a record awkward (also record each one in that record's field 24);
- relations you wished existed;
- errors you spotted in other modules.
