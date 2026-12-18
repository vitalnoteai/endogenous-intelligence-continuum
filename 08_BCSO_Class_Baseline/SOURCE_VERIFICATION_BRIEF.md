# Source verification brief

**Working directory:** /home/user/endogenous-intelligence-continuum/08_BCSO_Class_Baseline/

**Goal:** check every source-register entry (field 23) in your assigned modules that is marked "to confirm" (also "page to confirm", "edition and page to confirm", "values to confirm"), and check the claims in the record that cite it. Use WebSearch and WebFetch, through PubMed, publisher pages, DOI resolvers, Google Scholar snippets, guideline bodies and standards bodies. Run standard-mode searches first. Batch searches where you can.

For each entry:
1. **Confirm the bibliographic facts:** authors (first author is enough), year, title, journal or publisher, volume(issue), pages or article number, and the DOI if one exists.
   - For books and guidelines, confirm the edition and year. Add a chapter or page only if you actually found it. Otherwise write "chapter/page not verified" instead of "to confirm".
   - For standards (ISO, IEC, ICH, HL7 and similar), confirm the number, part, year and title.
2. **Check the claim it supports.** Read the citing sentences in the record (search the file for `[S#,`) and compare each with the abstract or source. Then:
   - If the claim matches the source, leave it, and keep or raise the grade only if the evidence justifies it.
   - If a number is wrong, correct it to the source's value.
   - If the source does not support the claim, re-cite a correct source you verified, or downgrade the claim to `[authoring judgment]` and soften it, or remove the claim.
3. **Rewrite the register entry** with the verified details and drop the "to confirm" wording. Add "verified 2026-12-18" at the end.
4. **If you cannot verify a source at all** (it may not exist, or nothing can be found):
   - Remove it from the register and remove or replace every citation of it.
   - Never leave a fabricated or unverifiable reference in place.
   - List it in your report.

## Rules
- Edit only records in your assigned modules, and only fields 7–16, 23 and 24.
  - Field 24 may gain one line per corrected or removed source.
  - Never change front matter, field 1 or links.
- Never invent page numbers, DOIs or values. When in doubt, write "not verified".
- Keep every rule in TEMPLATE.md:
  - Every citation needs a grade.
  - Every register entry must be cited.
  - Fact sections need a citation or the `[authoring judgment]` marker.
  - Field 16 rows keep 5 cells.
- Do not commit. Do not run tools/build_graph.py.

## Done
`python3 tools/check_module.py <M..>` passes for each assigned module. Ignore the graph line unless it says OUT OF DATE because you changed links; you must not change links.

Run `grep -c "to confirm"` on your modules: the count should be zero, or every remaining one must be explained.

## Report back, briefly
- Counts: verified, corrected, removed.
- Every number that was wrong: record, old value, new value, source.
- Every source removed as unverifiable.
- Any claim downgraded to authoring judgment.
