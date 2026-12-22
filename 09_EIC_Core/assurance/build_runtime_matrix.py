"""Writes RUNTIME_MATRIX.csv: every step of the 13-stage map and of the services CC, CA and EV, and Cody's later rules.

States: verified = a test covers the step for structured systems; partial = part of it is built, or built and not
tested on its own; missing = nothing does it. "Verified" is not a pass mark: no stage has been scored.
Code is written module:name inside eic/foundation unless it has a slash. Tests are file::name inside tests/.
"""
import csv
from pathlib import Path

F, O, E, G, L, P, R, S, V, M = ("test_foundation", "test_operate", "test_effects", "test_growth", "test_laws", "test_procedure",
                                "test_proof", "test_search", "test_evaluate", "test_foundation_run")
Q = "test_sources"
v, p, m = "verified", "partial", "missing"
ROWS = {
 "01 User input": [
  ("Capture the request and keep its original wording", v, "record:Record.open", (F, "test_saved_and_read_back_the_same"), "Kept as given. A structured description is what gets worked on"),
  ("Tell a new case from an old one and find its owner, revision and prior effects", p, "record:Record.open", None, "By the id it is given. It does not recognize a returning case itself"),
  ("Create a task that can be resumed, with its history", v, "record:Case.history", (F, "test_saved_and_read_back_the_same"), ""),
  ("Refuse access that is not allowed without showing data", m, "", None, "There are no users or access rights yet"),
  ("Load the last valid context and open duties", p, "effects:Outside.duties", (E, "test_a_crash_between_intention_and_reply_is_found_later"), "Duties yes, and EIC.owed lists those of every case. Context is the whole case"),
  ("Pause, cancel or revoke stops dispatch and settles open effects", v, "effects:Outside.make", (E, "test_stop_blocks_the_next_effect_and_keeps_the_duty"), ""),
  ("Separate the user's instructions from content that cannot be trusted", m, "", None, "No free content is read yet"),
  ("Connect text, speech, images, video, files, code and tools", m, "", None, "Only structured descriptions and live ports"),
  ("Notice a changed goal or permission", v, "record:Case.learn", (F, "test_a_new_fact_reopens_a_finished_answer_and_the_conflict_goes_to_the_owner"), ""),
  ("Retire affected work and keep completed actions", v, "record:Case.withdraw", (F, "test_a_claim_falls_with_what_it_rests_on"), "")],
 "02 Understanding": [
  ("Identify the underlying objective and the output asked for", m, "", None, "The owner has to state purposes. Needs the LLM partner"),
  ("Name the user, time horizon and cost of a bad result", m, "", None, ""),
  ("Tell hard limits from preferences and assumptions", p, "systems:System", None, "Limits and purposes are separate because the owner writes them so"),
  ("Expose a conflict between goals for the owner to decide", v, "proof:beyond", (R, "test_only_what_stands_in_the_way_is_named"), ""),
  ("Split the goal into connected tasks", p, "work:Work._down", (P, "test_the_gap_is_found_the_ability_made_and_the_same_step_taken_again"), "Into claims that rest on each other, not into projects"),
  ("Say what the finished work must do", p, "systems:Purpose", None, "Taken from the owner"),
  ("Ask only for a choice that is the owner's", v, "making:_grow", (F, "test_a_new_fact_reopens_a_finished_answer_and_the_conflict_goes_to_the_owner"), ""),
  ("Set time, tools, budget and stop rules", v, "loop:Control", (F, "test_stop_and_limits_are_obeyed"), "Given by the owner"),
  ("Identify the present approach and what would improve it", v, "growth:Growth.problem", (F, "test_each_was_broken_before"), ""),
  ("Record format, authority and forbidden effects", p, "effects:Outside.grant", (E, "test_without_a_live_grant_nothing_is_sent"), "Authority only")],
 "03 Knowledge acquisition": [
  ("List the facts that could change the decision", v, "sources/weigh:View._matters", (Q, "test_only_facts_that_can_change_the_choice_are_asked_for"), "For a choice whose worth the owner writes as a formula over numbers. Elsewhere: the claims a target rests on"),
  ("Retrieve eligible memory and check scope and expiry", p, "sources/seek:Heard.fresh", (Q, "test_what_was_read_serves_later_work_until_it_is_too_old"), "Facts read earlier, with an age limit the owner sets. Kept methods have no expiry"),
  ("Gather missing facts from permitted sources", v, "sources/seek:Question.act", (Q, "test_the_loop_finds_a_missing_fact_and_goes_on_with_it"), "Numbers only, from tables, Wikidata and the World Bank, one grant for each request. No documents"),
  ("Decide whether an LLM can help", m, "", None, "By the owner's order, not used yet"),
  ("Pass only the permitted context to it", m, "", None, "A partner exists in eic/llm_partner.py, not joined"),
  ("Label its suggestions as suggestions", p, "record:Case.learn", (F, "test_disputes_stay_visible_and_a_proposal_is_not_knowledge"), "The rule is there. No LLM uses it"),
  ("Check dates, versions, origin and independence of sources", p, "sources/weigh:copies", (Q, "test_what_copies_say_counts_once"), "By the origins sources name, else by their digits. A version is a mark of the page read. A copy that alters digits and names nobody is not found"),
  ("Keep each verified observation", v, "record:Case.learn", (F, "test_saved_and_read_back_the_same"), ""),
  ("Keep a conflict or gap in sight", v, "record:Case.status", (F, "test_disputes_stay_visible_and_a_proposal_is_not_knowledge"), ""),
  ("Separate measured, inferred, simulated and proposed", v, "record:Case.learn", (F, "test_disputes_stay_visible_and_a_proposal_is_not_knowledge"), "")],
 "04 Scientific representation": [
  ("Identify entities, boundaries, state, clocks and quantities", p, "systems:load", (F, "test_the_language_takes_nothing_but_its_own_words"), "From a structured description. No clocks, small whole numbers"),
  ("Map to BCSO roles and keep rival bindings", v, "meaning:meanings", (F, "test_bcso_names_the_new_parts_by_what_they_do_and_raises_what_was_not_asked"), "For parts EIC adds"),
  ("Notice when present terms cannot express a distinction", v, "growth:Growth.blind", (F, "test_what_the_actor_could_not_have_known_is_found"), "Also laws:learn, for causes nobody described"),
  ("Express conditions, order and delays in UBSRL", p, "rules:judge", None, "Registered UBSRL rules judge permission, belief and sharing. Conditions of a system use a small language of their own. Order yes, delay only as hidden counts"),
  ("Check that meanings, units, direction and timing agree", p, "systems:System.__post_init__", (F, "test_nobody_may_use_what_they_cannot_see_or_change_what_they_do_not_hold"), "Types and who may see what. No units"),
  ("Generate constraints and possible changes of state", v, "explore:Engine", (F, "test_both_checks_agree_on_systems_drawn_at_random"), ""),
  ("Track resources, shared demand, delay and uncertainty", p, "operate:Model", (O, "test_what_nobody_can_see_is_never_gambled_with"), "Uncertainty as sets of possible situations. No clocks"),
  ("Keep rival models with their own forecasts", p, "laws:learn", (L, "test_from_trials_on_a_rig_to_a_design_that_never_tears"), "Rival rules are kept and trials are chosen to split them"),
  ("Record where a model may fail", v, "probe:probe", (F, "test_bcso_names_the_new_parts_by_what_they_do_and_raises_what_was_not_asked"), "Four sorts of mishap"),
  ("Keep unknown and conflicting results as they are", v, "rules:judge", (F, "test_disputes_stay_visible_and_a_proposal_is_not_knowledge"), "")],
 "05 Intellectual assessment": [
  ("Read what methods, tools and abilities there are", v, "work:Work.picture", (P, "test_the_gap_is_found_the_ability_made_and_the_same_step_taken_again"), ""),
  ("Build the best present answer", v, "making:_keep", (F, "test_a_system_with_nothing_wrong_is_left_alone"), ""),
  ("Find where it falls short", v, "growth:Growth.problem", (F, "test_each_was_broken_before"), ""),
  ("Tell whether closing the gap would change the result", p, "sources/seek:Question._foreseen", (Q, "test_nothing_is_asked_when_the_choice_is_settled_whatever_the_facts_are"), "For missing facts. For other gaps: only those a target rests on are worked on"),
  ("Name the missing fact, wrong model or missing ability", v, "operate:Operation._unforeseen", (L, "test_what_could_not_be_foreseen_is_written_down_and_the_aim_is_still_reached"), ""),
  ("Fetch the fact if a source has it", v, "sources/seek:Question.problem", (Q, "test_looking_stops_where_it_costs_more_than_it_can_save"), "When it could change the choice and is worth the look"),
  ("Repair a wrong assumption or link", v, "operate:Model.corrected", (O, "test_a_move_that_does_something_else_is_corrected_and_then_used_for_what_it_does"), "Can be taken back"),
  ("Judge whether more effort still helps", p, "search:_Worker.aim", (R, "test_two_who_cannot_tell_each_other_and_a_thing_neither_holds"), "Proves some requests impossible. Otherwise stops at the budget and gives no odds"),
  ("Use a skill it has if that gives a better answer", v, "keeping:Library.fits", (F, "test_a_kept_method_serves_a_subject_it_never_saw_for_far_less"), ""),
  ("Route the missing operation to a tool or a new procedure", v, "skills:Maker", (P, "test_the_gap_is_found_the_ability_made_and_the_same_step_taken_again"), "")],
 "06 Intelligence development": [
  ("Specify the missing ability", v, "operate:Operation._unforeseen", (L, "test_what_could_not_be_foreseen_is_written_down_and_the_aim_is_still_reached"), "Written by EIC from its own failed step. One sort of ability: foreseeing a move"),
  ("Restructure the inputs around what matters", p, "laws:FRAMES", (L, "test_from_trials_on_a_rig_to_a_design_that_never_tears"), "Six ways to pose the question, supplied by the engineer. EIC chooses and says why"),
  ("Use an existing method and keep its origin", v, "skills:Maker", (P, "test_it_is_used_again_elsewhere_by_what_it_does_and_built_on"), ""),
  ("Locate a distinction that was lost", v, "discovered:written", (L, "test_what_was_found_goes_into_a_new_design_that_keeps_track_of_it"), ""),
  ("Reuse the ontology when no new concept is needed", v, "mechanisms:known", (L, "test_what_bcso_states_is_told_apart_from_what_eic_put_together"), ""),
  ("Define the new concept's BCSO role and compile its rule", p, "keeping:Library.suggest", (G, "test_parts_say_where_they_came_from_and_suggested_links_wait_for_the_owner"), "Links are suggested to the owner. No new UBSRL rule is compiled"),
  ("Compose a method from typed operations", v, "procedure:make", (P, "test_a_rule_is_made_from_cases_and_holds_on_new_ones"), "Operations are supplied by the engineer. The composition is EIC's"),
  ("Specify the operation, its output and how it fails", p, "procedure:Made", (P, "test_failing_is_said_and_not_tried_again_without_something_new"), ""),
  ("Run it apart from everything else first", v, "making:_use", (F, "test_each_request_ends_in_work_that_holds_by_two_separate_routes"), "The written module. A made rule is tried on cases held back"),
  ("Bind the method to a working copy", v, "skills:Maker", (P, "test_the_gap_is_found_the_ability_made_and_the_same_step_taken_again"), "")],
 "07 Discovery and invention": [
  ("Look for a dependency the present approach overlooks", v, "operate:Operation._in_sight", (L, "test_from_trials_on_a_rig_to_a_design_that_never_tears"), "On practice systems"),
  ("Form other explanations, analogies and principles", p, "laws:learn", (L, "test_what_bcso_states_is_told_apart_from_what_eic_put_together"), ""),
  ("Combine operations into candidate solutions", v, "growth:Growth", (F, "test_each_request_ends_in_work_that_holds_by_two_separate_routes"), ""),
  ("See an assumption all candidates share, and change it", p, "operate:Operation._reframed", (L, "test_from_trials_on_a_rig_to_a_design_that_never_tears"), "For rules about moves. Not for the design search"),
  ("Transfer relations from other fields by function", v, "shared:fits", (G, "test_a_method_with_a_comparison_carries_over_to_other_names"), ""),
  ("Expand what is viable and drop duplicates", v, "search:Pool", (S, "test_free_ways_never_use_bcso_or_the_past_and_always_get_effort"), ""),
  ("Go back with new constraints when nothing is viable", v, "proof:beyond", (R, "test_only_what_stands_in_the_way_is_named"), ""),
  ("Predict what each candidate achieves and displaces", v, "making:taken_away", (F, "test_each_request_ends_in_work_that_holds_by_two_separate_routes"), ""),
  ("Choose an observation that splits the leading options", v, "operate:Operation._to_prove", (L, "test_from_trials_on_a_rig_to_a_design_that_never_tears"), ""),
  ("Skip a check that would not change the decision", p, "operate:Operation._by_the_way_in_use", None, "")],
 "08 Resolve uncertainty": [
  ("Identify the observable that would change the choice", v, "procedure:make", (P, "test_a_rule_is_made_from_cases_and_holds_on_new_ones"), "The input on which two fitting rules differ"),
  ("Prefer calculation or an observation already there", p, "operate:Operation.routes", None, "Trials come only when nothing known leads on"),
  ("Keep the uncertainty when limits do not allow resolving it", v, "operate:Operation", (L, "test_nothing_is_tried_only_to_find_out_unless_the_owner_allows_it"), ""),
  ("Predict with and without the change", v, "mechanics:blamed", (S, "test_changing_the_facts_shows_which_of_them_mattered"), ""),
  ("Go through the action check for anything outside", v, "effects:Outside.make", (O, "test_without_permission_nothing_moves_and_the_owner_is_asked"), ""),
  ("Calculate, simulate, run or compare", v, "explore:Engine", (F, "test_both_checks_agree_on_systems_drawn_at_random"), ""),
  ("Capture the result with its cost and delay", p, "operate:Operation.picture", None, "Result yes. Cost and delay no"),
  ("Say whether the check told the alternatives apart", v, "laws:Law", (L, "test_from_trials_on_a_rig_to_a_design_that_never_tears"), ""),
  ("Separate the change's effect from other effects", p, "operate:Operation._harmless", None, "Things that happen by themselves are allowed for, not measured"),
  ("Do not claim a cause that cannot be tied", v, "laws:learn", (L, "test_no_rule_is_claimed_where_there_is_none"), "")],
 "09 Recursive optimization": [
  ("Reconsider approach, uncertainty and cost of error", p, "search:Way", (S, "test_lessons_fade_and_mixes_come_and_go"), "The approach to searching"),
  ("Take a better option only if it keeps every hard limit", v, "search:_best", (S, "test_the_full_aim_is_preferred_and_a_lesser_one_said_to_be_lesser"), ""),
  ("Use the better method on the next pass of this task", v, "work:Work.go", (P, "test_the_gap_is_found_the_ability_made_and_the_same_step_taken_again"), ""),
  ("Keep a true finding even if it is not used now", p, "discovered:keep", (L, "test_from_trials_on_a_rig_to_a_design_that_never_tears"), "Rules and methods. Not whether using it would hurt the plan"),
  ("Tell whether a revised approach could close the gap", p, "proof:beyond", (R, "test_what_just_happens_and_cannot_be_kept_up_with"), ""),
  ("Decide when to stop", p, "search:GRACE", (F, "test_stop_and_limits_are_obeyed"), "A fixed share after the first answer"),
  ("Stop when it is enough for the intended use", v, "loop:pursue", (F, "test_a_system_with_nothing_wrong_is_left_alone"), ""),
  ("Weigh another pass against its cost and delay", p, "search:LESSER", None, "By fixed values the engineer chose"),
  ("Do not repeat what was tried", v, "skills:Maker", (P, "test_failing_is_said_and_not_tried_again_without_something_new"), ""),
  ("Let past attempts change how it searches next", v, "search:learned", (S, "test_what_eic_saw_outweighs_what_bcso_says"), "Works as built. Benefit on practice: 2 of 4 problems")],
 "10 Solution synthesis": [
  ("Combine compatible findings into whole alternatives", v, "growth:build", (F, "test_each_request_ends_in_work_that_holds_by_two_separate_routes"), ""),
  ("Include doing nothing", v, "making:_keep", (F, "test_a_system_with_nothing_wrong_is_left_alone"), ""),
  ("Reconcile objectives, time and shared resources", p, "proof:beyond", (R, "test_only_what_stands_in_the_way_is_named"), "Objectives. No scheduling"),
  ("Keep useful discoveries the plan leaves out", v, "keeping:reflect", (F, "test_a_later_method_is_built_on_an_earlier_one"), ""),
  ("Rank alternatives by the user's priorities", p, "search:_best", None, "Everything kept before less, then fewest parts. The user cannot give priorities yet"),
  ("Give a partial answer, a question or a handoff", v, "making:_grow", (F, "test_a_new_fact_reopens_a_finished_answer_and_the_conflict_goes_to_the_owner"), ""),
  ("Specify steps and what each should lead to", v, "operate:Operation.act", (O, "test_the_short_way_is_taken_when_it_works"), ""),
  ("Construct the thing itself", v, "write:module", (F, "test_each_request_ends_in_work_that_holds_by_two_separate_routes"), "A Python module of rules and records. No screens, documents or media"),
  ("Bind steps to real tools, targets and permissions", v, "effects:Outside.make", (E, "test_the_loop_delivers_a_real_file_and_never_writes_over_one"), "One file port and simulated live systems"),
  ("Link decisions to their evidence", v, "record:Case.learn", (F, "test_a_claim_falls_with_what_it_rests_on"), "")],
 "11 Intelligence verification": [
  ("Work the decisive claim out again by another route", v, "recheck:recheck", (F, "test_both_checks_agree_on_systems_drawn_at_random"), ""),
  ("Open the work and see how it behaves", v, "making:_use", (F, "test_each_request_ends_in_work_that_holds_by_two_separate_routes"), ""),
  ("Ask whether an overlooked alternative would change it", p, "search:GRACE", None, "Looks on for a while. Does not challenge the framing of a design"),
  ("Repair a flaw before delivery", p, "making:_probe", None, "Risks are reported, not yet repaired"),
  ("Limit the conclusion to what was shown", v, "making:_answer", (F, "test_each_request_ends_in_work_that_holds_by_two_separate_routes"), "Says up to which sizes"),
  ("Hold back a claim to be better than something else", p, "evaluate:verdict", None, "No such claim is made. No rule stops one"),
  ("Keep only advantages shown under equal conditions", v, "keeping:_elsewhere", (F, "test_a_kept_method_serves_a_subject_it_never_saw_for_far_less"), "For methods"),
  ("Check that it satisfies the request", v, "evaluate:verdict", (V, "test_a_good_answer_holds_and_a_tampered_one_or_an_overclaimed_one_does_not"), "In a process of its own"),
  ("Repair the first faulty dependency", v, "record:Case.withdraw", (F, "test_a_claim_falls_with_what_it_rests_on"), ""),
  ("Disclose the gap and block unsafe effects", v, "operate:Operation.act", (O, "test_a_correction_that_shows_a_limit_can_break_is_reported_and_the_move_not_used"), "")],
 "12 User output": [
  ("Check identity, scope, target and latest instruction again", p, "effects:Outside.grounds", (E, "test_without_a_live_grant_nothing_is_sent"), "No identities"),
  ("Hold what may not be delivered here", m, "", None, "No delivery surfaces"),
  ("Know whether an outside action is part of the plan", v, "operate:Operation.routes", (O, "test_the_short_way_is_taken_when_it_works"), ""),
  ("Check that exactly this effect is allowed", v, "effects:Outside.make", (E, "test_without_a_live_grant_nothing_is_sent"), ""),
  ("Take the next authorized step and save its result", v, "effects:Outside.make", (E, "test_made_once_however_often_it_is_asked"), ""),
  ("Plan again from what really happened", v, "operate:Operation.picture", (O, "test_a_way_that_keeps_failing_is_given_up_for_a_longer_one"), ""),
  ("Check access again before each step", v, "effects:Outside.permits", (O, "test_without_permission_nothing_moves_and_the_owner_is_asked"), ""),
  ("Show result, receipts, outcomes and open duties", p, "operate:operate", None, "As data. No screen"),
  ("See whether delivery worked before trying again", v, "effects:Outside.settle", (E, "test_a_lost_reply_is_settled_by_looking_and_not_by_sending_again"), ""),
  ("Record corrections and what to look at next", v, "record:Case.learn", (F, "test_a_new_fact_reopens_a_finished_answer_and_the_conflict_goes_to_the_owner"), "")],
 "13 Endogenous advancement": [
  ("Match later observations to the effect they belong to", p, "effects:Outside.duties", (E, "test_a_receipt_is_not_an_outcome"), ""),
  ("Follow up an outcome that is due and missing", p, "attending:Attending.wake", ("test_attending", "test_it_wakes_for_what_is_due_and_not_only_when_it_happens_to_look"), "While attend runs. Steps made by EIC.operate are only listed as due"),
  ("Compare what came with the forecast and isolate causes", v, "operate:Operation.picture", (L, "test_what_could_not_be_foreseen_is_written_down_and_the_aim_is_still_reached"), ""),
  ("Reopen what later evidence undermines", v, "record:Case.withdraw", (F, "test_a_new_fact_reopens_a_finished_answer_and_the_conflict_goes_to_the_owner"), ""),
  ("Tell a local correction from a reusable fact and a skill", v, "discovered:keep", (L, "test_from_trials_on_a_rig_to_a_design_that_never_tears"), ""),
  ("Keep only what may be kept", p, "keeping:_keep", (F, "test_nothing_is_shared_without_the_owner"), "No retention limits"),
  ("Attach source, validity, dependencies, cost and review date", p, "keeping:_keep", None, "No cost or review date"),
  ("Qualify a change to a shared method before use", v, "keeping:_elsewhere", (F, "test_nothing_is_shared_without_the_owner"), ""),
  ("Save learning and rank open questions by future value", m, "", None, "Trials are ranked inside one task only"),
  ("Stay dormant until something authorized arrives", p, "loop:pursue", None, "It only runs when called. It has no triggers")],
 "CC Continuous control": [
  ("Schedule work under authority, time and effort", v, "loop:Control", (F, "test_stop_and_limits_are_obeyed"), ""),
  ("Freeze when a limit or stop order would be breached", v, "effects:Outside.make", (E, "test_stop_blocks_the_next_effect_and_keeps_the_duty"), ""),
  ("Order dependent tasks and keep workers apart", v, "work:Work._down", (P, "test_the_gap_is_found_the_ability_made_and_the_same_step_taken_again"), ""),
  ("Reserve capacity for finishing", v, "loop:Control.refuses", (F, "test_stop_and_limits_are_obeyed"), ""),
  ("End exploration before it uses the reserve", v, "loop:Control.part", (F, "test_stop_and_limits_are_obeyed"), "A single long look can overrun the time by some seconds"),
  ("Keep decisive sources when context is compressed", m, "", None, "Nothing is compressed"),
  ("Track uncertainty, errors, cost and delay", p, "loop:Control", None, "Effort and time"),
  ("Notice a stall and reduce effort", p, "loop:_once", None, "A step that changes nothing is not repeated"),
  ("Accept only fresh writes and drop repeated effects", v, "record:Record.together", (F, "test_a_write_on_an_old_reading_is_refused_whole"), ""),
  ("Send anything that touches the outside through CA", v, "effects:Outside.make", (O, "test_without_permission_nothing_moves_and_the_owner_is_asked"), "")],
 "CA Action and recovery": [
  ("Contain work and alert the owner on a stop or hard breach", p, "operate:operate", (O, "test_stopping_the_case_stops_the_steps"), "Contained. The alert is part of the result"),
  ("Validate identity, authority, target, scope and reversibility", p, "effects:Outside.grounds", (E, "test_without_a_live_grant_nothing_is_sent"), "No identity. Reversibility only as a fallback"),
  ("Wait for consent without committing", v, "effects:Outside.make", (F, "test_an_outside_step_waits_for_permission"), ""),
  ("Save forecast, fallback, time window and effect key", v, "effects:Outside.make", (E, "test_a_crash_between_intention_and_reply_is_found_later"), ""),
  ("Look outside before any retry", v, "effects:Outside.settle", (E, "test_a_lost_reply_is_settled_by_looking_and_not_by_sending_again"), ""),
  ("Commit the intent and send once under a live grant", v, "effects:Outside.make", (E, "test_made_once_however_often_it_is_asked"), ""),
  ("Record a fault with its effects so far", v, "effects:Outside.make", (E, "test_not_knowing_blocks_a_retry_and_anything_else_on_that_target"), ""),
  ("Reconcile by receipt and by reading back", v, "effects:Outside.settle", (E, "test_a_receipt_is_not_an_outcome"), ""),
  ("Block retries while the outcome is not known", v, "effects:Outside.make", (E, "test_not_knowing_blocks_a_retry_and_anything_else_on_that_target"), ""),
  ("Stop while a critical failure or stop is active", v, "effects:Outside.make", (E, "test_stop_blocks_the_next_effect_and_keeps_the_duty"), "")],
 "EV Reusable capabilities": [
  ("Separate the procedure from the answer", v, "shared:generalise", (G, "test_a_method_with_a_comparison_carries_over_to_other_names"), ""),
  ("Package inputs, transformations, dependencies and limits", v, "keeping:_keep", (F, "test_a_kept_method_serves_a_subject_it_never_saw_for_far_less"), ""),
  ("Link to a skill that does this already", v, "keeping:known", (P, "test_it_is_used_again_elsewhere_by_what_it_does_and_built_on"), ""),
  ("Try it on a related problem in a different setting", v, "keeping:_elsewhere", (F, "test_a_kept_method_serves_a_subject_it_never_saw_for_far_less"), "Often a relative EIC made from the first problem"),
  ("Compare with the same task without it", v, "keeping:_elsewhere", (F, "test_a_kept_method_serves_a_subject_it_never_saw_for_far_less"), "One trial can be enough. That is weak"),
  ("Keep out what gives no repeatable benefit", p, "keeping:_elsewhere", None, "Built. No test of a method being refused"),
  ("Attach conditions for use and a fallback", v, "keeping:_keep", (F, "test_nothing_is_shared_without_the_owner"), ""),
  ("See that it can be withdrawn without harm", p, "keeping:_undo", None, "Built, with no test of its own"),
  ("Stage a version with scope, origin and fallback", p, "keeping:_keep", None, "Scope and origin. No version numbers"),
  ("Share only with the owner's permission", v, "keeping:_keep", (F, "test_nothing_is_shared_without_the_owner"), "")],
 "RULES Cody's rules, December 22, 2026": [
  ("One loop of current state, underlying problem, desired state and route everywhere", p, "loop:pursue", (O, "test_from_a_request_to_a_design_to_the_live_system_and_back_when_the_world_differs"), "In the foundation. The numeric controller is not joined"),
  ("Causal reasoning in the search", v, "mechanics:blamed", (S, "test_changing_the_facts_shows_which_of_them_mattered"), ""),
  ("Expected information gain", p, "rivals:Rivals.step", (L, "test_each_trial_is_chosen_to_tell_explanations_apart_so_few_are_needed"), "Counts explanations ruled out per step; they are not weighted by how likely they are"),
  ("Rational metareasoning and moving effort to where it pays", p, "search:Way.draw", (S, "test_free_ways_never_use_bcso_or_the_past_and_always_get_effort"), "Between ways and aims. The starting values are the engineer's"),
  ("Synthesis guided by running it", v, "procedure:make", (P, "test_a_rule_is_made_from_cases_and_holds_on_new_ones"), ""),
  ("Quality-diversity exploration", p, "growth:Growth._unfinished", (G, "test_changes_that_only_work_together_are_found_only_when_unfinished_ones_are_kept"), "Unfinished designs are spread over behaviours. Finished ones are not archived"),
  ("Independent exploration is always kept", v, "search:FREE_SHARE", (S, "test_free_ways_never_use_bcso_or_the_past_and_always_get_effort"), ""),
  ("No permanently fixed weights", v, "search:learned", (S, "test_lessons_fade_and_mixes_come_and_go"), "Except for the free ways, on purpose"),
  ("Interacting causes and causes nobody described", v, "laws:learn", (L, "test_from_trials_on_a_rig_to_a_design_that_never_tears"), "Found on 4 practice systems. A rule may be only nearly right"),
  ("Future value of intermediate discoveries", p, "growth:Growth._unfinished", (G, "test_changes_that_only_work_together_are_found_only_when_unfinished_ones_are_kept"), "What a change newly makes possible. Not value for other tasks"),
  ("BCSO contributes mechanistic understanding", p, "mechanisms:proposals", (L, "test_the_mechanisms_come_from_the_graph_that_is_given"), "The mechanisms help on one practice system. Scrambled links did as well, so the links themselves are not shown to help"),
  ("Missing abilities without examples from engineers", p, "operate:Operation._develop", (L, "test_from_trials_on_a_rig_to_a_design_that_never_tears"), "For foreseeing what a move does. No other sort of ability yet"),
  ("Question and revise its own framing, with the reason, and take it back", p, "operate:Operation._reframed", (L, "test_from_trials_on_a_rig_to_a_design_that_never_tears"), "Question, evidence and description. It never proposes a change of the objective"),
  ("Operations beyond its vocabulary", p, "discovered:keep", (L, "test_what_bcso_states_is_told_apart_from_what_eic_put_together"), "New combinations of supplied operations only, and labelled so"),
  ("Verified discoveries feed solving and inventing", v, "__init__:EIC.build_on", (L, "test_it_holds_in_a_description_with_more_members_than_it_was_found_with"), "Refused when one member's past depends on another's moves"),
  ("Tell supplied foundations from EIC's own discoveries", v, "discovered:origin", (L, "test_what_bcso_states_is_told_apart_from_what_eic_put_together"), ""),
  ("Evaluation outside the search", v, "evaluate:verdict", (V, "test_nothing_in_eic_but_the_owners_runner_knows_the_evaluator"), "Same machine and same account. How a description is read is shared"),
  ("Works without an LLM at first", v, "__init__:EIC.pursue", (F, "test_each_request_ends_in_work_that_holds_by_two_separate_routes"), "")],
}


def rows():
    for stage, steps in ROWS.items():
        for n, (says, state, code, test, note) in enumerate(steps, 1):
            yield dict(id=f"{stage.split()[0]}-{n:02}", stage=stage, requirement=says, state=state, code=code and f"eic/foundation/{code}".replace(":", ".py:"),
                       test=f"tests/{test[0]}.py::{test[1]}" if test else "", note=note)


if __name__ == "__main__":
    with (Path(__file__).parent / "RUNTIME_MATRIX.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, ("id", "stage", "requirement", "state", "code", "test", "note"))
        w.writeheader()
        w.writerows(rows())
