"""Writes RUNTIME_MATRIX.csv: every step of EIC-Architecture.pdf (22 December 2026, pages 11 to 26) in its own words, and its 18 rules.

States: verified = a test covers the step for structured systems; partial = part of it is built, built and not joined, or
built and not tested on its own; missing = nothing does it. "Verified" is not a pass mark: no stage has been scored.
Code is written module:name inside eic/foundation, or inside eic when it begins with ~. Tests are file, name inside tests/.
"""
import csv
from pathlib import Path

F, O, E, G, L, P, R, S, V, M = ("test_foundation", "test_operate", "test_effects", "test_growth", "test_laws", "test_procedure",
                                "test_proof", "test_search", "test_evaluate", "test_foundation_run")
Q = "test_sources"
v, p, m = "verified", "partial", "missing"
ROWS = {
 "01 User input": [
  ('Capture the request and retain the original wording', v, '~use/__init__:Use._ask', ('test_whole', 'test_one_request_goes_through_every_stage_on_one_case'), ''),
  ('Is this a new case? If no: locate its owner, revision and prior effects', p, '~use/door:Door', ('test_use', 'test_access_is_for_one_case_one_purpose_and_some_time'), 'Found by its id, for its owner. Finding it by content exists in eic/intake and is not joined'),
  ('Create a resumable task with a durable revision history', v, 'record:Case.history', ('test_foundation', 'test_saved_and_read_back_the_same'), ''),
  ('Is access to this case allowed? If no: prepare a denial without disclosing data', v, '~use/door:Door', ('test_use', 'test_every_refusal_is_the_same_and_shows_nothing'), ''),
  ('Load the last valid context and outstanding obligations', v, '~use/brief:shortened', ('test_use', 'test_what_decides_is_kept_at_every_length_or_there_is_no_shorter_account'), ''),
  ('Does the instruction pause, cancel or revoke work? If yes: stop dispatch and reconcile pending effects', v, '~use/__init__:Use._pause', ('test_use', 'test_a_stop_accounts_for_what_was_already_sent'), 'A search already under way is refused at its next writing, not cut short'),
  ('Separate user instructions from untrusted source content', v, '~use/__init__:Use._keep', ('test_use', 'test_what_is_attached_gives_no_orders'), ''),
  ('Connect text, speech, images, video, files, code and tools', p, '~intake/worker:main', ('test_intake', 'test_csv'), 'Typed words are joined. Text, CSV, XLSX and pictures can be read by eic/intake, which is not joined to a request yet. No speech or video'),
  ('Has the goal or a permission changed? If no: keep the active revision', v, '~understanding/mind:Mind._change', ('test_understanding', 'test_a_correction_changes_the_open_request'), ''),
  ('Retire affected work and keep completed actions intact', v, 'record:Case.withdraw', ('test_foundation', 'test_a_claim_falls_with_what_it_rests_on'), '')],
 "02 Understanding": [
  ('Identify the underlying objective and the requested output', p, '~understanding/mind:Mind.hear', ('test_understanding', 'test_reason_receiver_date_and_rules_come_with_the_words_they_rest_on'), 'On 60 unseen requests no better than a fixed list. What it only infers is marked so and never steers the work'),
  ('Name the user, time horizon and consequence of a bad result', p, '~understanding/application:Rehearsal', ('test_situation', 'test_finding_no_harm_in_the_words_is_not_taken_for_safety'), 'Read from the words where they say it, asked where it matters'),
  ('Distinguish hard limits from preferences and assumptions', v, '~understanding/shared:Picture', ('test_understanding', 'test_what_is_forbidden_holds_for_every_request'), ''),
  ('Is there an unresolved conflict in the goals? If yes: expose the conflict for an owner decision', v, 'proof:beyond', ('test_proof', 'test_only_what_stands_in_the_way_is_named'), ''),
  ('Split the goal into connected tasks and shared requirements', p, '~understanding/mind:Mind.tasks', None, 'Built, without a test of its own. Work still runs on one attached system at a time'),
  ('Specify what the finished work must do for the user', v, '~understanding/work:begin', ('test_setup', 'test_what_must_stay_possible_reaches_the_design'), ''),
  ('Is a user-owned choice essential to proceed? If yes: ask only for that choice and save progress', v, '~understanding/mind:Mind.question', ('test_understanding', 'test_it_asks_only_when_the_answer_could_change_the_result'), ''),
  ('Specify the available time, tools, budget and stop rules', v, 'loop:Control', ('test_setup', 'test_the_working_time_is_what_the_owner_set'), ''),
  ('Identify the current approach and what would improve it', v, 'growth:Growth.problem', ('test_foundation', 'test_each_was_broken_before'), ''),
  ('Record output format, authority and prohibited effects', v, '~understanding/connect:Desk.shape', ('test_settings_work', 'test_stages_06_and_10_get_the_purpose_and_the_shape'), '')],
 "03 Knowledge acquisition": [
  ('List the facts that could change the decision', v, 'sources/weigh:View._matters', ('test_sources', 'test_only_facts_that_can_change_the_choice_are_asked_for'), 'For a choice whose worth is a formula over numbers. Elsewhere: the claims a target rests on'),
  ('Retrieve eligible memory and check its scope and expiry', p, 'sources/seek:Heard.fresh', ('test_sources', 'test_what_was_read_serves_later_work_until_it_is_too_old'), 'Facts and lessons expire. Kept methods do not'),
  ('Gather missing facts from permitted files, services and tools', v, 'sources/seek:Question.act', ('test_sources', 'test_the_loop_finds_a_missing_fact_and_goes_on_with_it'), 'Numbers only, from tables, Wikidata and the World Bank. No documents'),
  ('Is separate model assistance authorized for this run? If no: continue natively. Training teachers stay offline', v, '__init__:EIC.pursue', ('test_whole', 'test_one_request_goes_through_every_stage_on_one_case'), 'Always native now: no run uses an LLM'),
  ('Send only permitted context to the optional LLM partner in an assisted run', m, '', None, "A partner exists in eic/llm_partner.py and is not joined, by the owner's order"),
  ('Keep suggestions separate. Record model assistance in the result', p, 'record:Case.learn', ('test_foundation', 'test_disputes_stay_visible_and_a_proposal_is_not_knowledge'), 'Suggestions are kept apart. No assisted run exists that would be recorded'),
  ('Check dates, versions, provenance and source independence', v, 'sources/weigh:copies', ('test_sources', 'test_what_copies_say_counts_once'), 'A copy that alters digits and names nobody is not found'),
  ('Are material records missing or contradictory? If no: retain each verified observation', v, 'record:Case.learn', ('test_foundation', 'test_saved_and_read_back_the_same'), ''),
  ('Keep the conflict or gap visible and record what would resolve it', v, 'sources/weigh:believe', ('test_sources', 'test_sources_that_contradict_each_other_leave_a_conflict_in_sight'), ''),
  ('Separate measured, inferred, simulated and proposed values', v, 'record:Case.learn', ('test_foundation', 'test_disputes_stay_visible_and_a_proposal_is_not_knowledge'), '')],
 "04 Scientific representation": [
  ('Identify entities, boundaries, state, clocks and quantities', p, 'systems:load', ('test_time', 'test_a_description_with_clocks_survives_being_saved'), 'From a structured description the person attaches. Whole numbers. EIC does not draw one up from free words'),
  ('Map observations to BCSO roles and record rival bindings', v, 'binding:bind', ('test_binding', 'test_a_part_has_several_candidates_and_may_be_none_of_them'), ''),
  ('Can current terms represent the required distinctions? If no: specify the missing concept for construction', v, 'growth:Growth.blind', ('test_foundation', 'test_what_the_actor_could_not_have_known_is_found'), ''),
  ('Express conditions, event order and delays in UBSRL', p, 'rules:judge', ('test_time', 'test_a_deadline_is_kept_only_by_what_is_done_at_once'), 'UBSRL judges permission, belief and sharing. Conditions and clocks of a system are in a small language of their own'),
  ('Do meanings, units, direction and timing agree? If no: rebind the source or mark it unresolved', p, 'sources/seek:Question', ('test_sources', 'test_a_unit_that_was_left_out_or_differs_is_not_guessed'), "Units for facts that are read. A system's own numbers carry no unit"),
  ('Generate constraints and plausible state transitions', v, 'explore:Engine', ('test_foundation', 'test_both_checks_agree_on_systems_drawn_at_random'), ''),
  ('Track feasible resources, shared demand, delays and uncertainty', p, 'proposals:crowded', ('test_control', 'test_two_uses_that_each_fit_do_not_fit_together'), 'For live cases that EIC attends. A design has delays and uncertainty but no shared demand'),
  ('Can rival models explain the same observations? If yes: keep each model and its distinct forecasts', v, 'rivals:Rivals', ('test_laws', 'test_each_trial_is_chosen_to_tell_explanations_apart_so_few_are_needed'), ''),
  ('Record the model and circumstances in which it may fail', v, 'doubts:possibilities', ('test_doubts', 'test_a_case_waits_for_its_answer_goes_on_from_it_and_falls_when_it_is_taken_back'), 'Also probe.py: which mishaps in use a design does not stand'),
  ('Evaluate constraints and preserve unknown or conflicting results', v, 'rules:judge', ('test_foundation', 'test_disputes_stay_visible_and_a_proposal_is_not_knowledge'), '')],
 "05 Intellectual assessment": [
  ('Check current abilities and build the best available answer', v, 'work:Work.picture', ('test_foundation', 'test_a_system_with_nothing_wrong_is_left_alone'), ''),
  ("Find where that answer falls short of the user's goal", v, 'growth:Growth.problem', ('test_foundation', 'test_each_was_broken_before'), ''),
  ('Could closing a gap change the result? If no: take the supported answer to synthesis', p, 'sources/seek:Question._foreseen', ('test_sources', 'test_nothing_is_asked_when_the_choice_is_settled_whatever_the_facts_are'), 'For missing facts'),
  ('Identify a missing fact, mistaken model or missing ability', v, 'operate:Operation._unforeseen', ('test_laws', 'test_what_could_not_be_foreseen_is_written_down_and_the_aim_is_still_reached'), ''),
  ('Can a fresh source resolve the question? If yes: retrieve the specific fact that matters', v, 'sources/seek:Question.problem', ('test_sources', 'test_looking_stops_where_it_costs_more_than_it_can_save'), ''),
  ('Is the gap a mistaken assumption or broken link? If yes: repair the representation', v, 'operate:Model.corrected', ('test_operate', 'test_a_move_that_does_something_else_is_corrected_and_then_used_for_what_it_does'), ''),
  ('Can additional effort still help before the deadline? If no: preserve limits in the best feasible result', p, 'making:impossible', ('test_proof', 'test_two_who_cannot_tell_each_other_and_a_thing_neither_holds'), 'Proves some requests impossible. Otherwise it goes on to the budget and gives no odds'),
  ('Can an existing skill generate a better solution? If yes: use that skill to explore alternatives', v, 'keeping:Library.fits', ('test_foundation', 'test_a_kept_method_serves_a_subject_it_never_saw_for_far_less'), ''),
  ('Route the missing operation to a tool or a new procedure', v, 'skills:Maker', ('test_procedure', 'test_the_gap_is_found_the_ability_made_and_the_same_step_taken_again'), ''),
  ('Retain the current answer and identify what it would displace', v, 'making:taken_away', ('test_foundation', 'test_each_request_ends_in_work_that_holds_by_two_separate_routes'), '')],
 "06 Intelligence development": [
  ('Read the current inventory of methods, tools and abilities', v, 'work:Work.picture', ('test_procedure', 'test_the_gap_is_found_the_ability_made_and_the_same_step_taken_again'), ''),
  ('Restructure the inputs around the property to preserve', p, 'laws:FRAMES', ('test_laws', 'test_from_trials_on_a_rig_to_a_design_that_never_tears'), 'Six ways to pose the question, supplied by the engineer. EIC chooses and says why'),
  ('Can an existing method satisfy those conditions? If yes: adapt the method and retain its origin', v, 'skills:Maker', ('test_procedure', 'test_it_is_used_again_elsewhere_by_what_it_does_and_built_on'), ''),
  ('Locate a distinction lost in the current representation', v, 'discovered:written', ('test_laws', 'test_what_was_found_goes_into_a_new_design_that_keeps_track_of_it'), ''),
  ('Is a new concept or relationship needed? If no: reuse the existing ontology', v, 'mechanisms:known', ('test_laws', 'test_what_bcso_states_is_told_apart_from_what_eic_put_together'), ''),
  ('Propose a scoped BCSO role and check its UBSRL conditions before compiling', p, 'keeping:Library.suggest', ('test_growth', 'test_parts_say_where_they_came_from_and_suggested_links_wait_for_the_owner'), 'Links are suggested and wait for the owner. A new role is not proposed, and no UBSRL condition is checked first'),
  ('Can existing operations express the transformation? If yes: compose a method from typed operations', v, 'procedure:make', ('test_procedure', 'test_a_rule_is_made_from_cases_and_holds_on_new_ones'), ''),
  ('Specify the typed operation, output and failure behavior', p, 'procedure:Made', ('test_procedure', 'test_failing_is_said_and_not_tried_again_without_something_new'), ''),
  ('Can a bounded implementation run in isolation? If no: retain the unresolved need and adapt the plan', v, 'making:_use', ('test_foundation', 'test_each_request_ends_in_work_that_holds_by_two_separate_routes'), ''),
  ('Bind the method to the task in an isolated working copy', v, 'journal:Journal', ('test_journal', 'test_nothing_shows_before_it_is_taken_over_and_the_same_ending_counts_once'), '')],
 "07 Discovery and invention": [
  ('Look for a dependency the current approach overlooks', v, 'operate:Operation._in_sight', ('test_laws', 'test_from_trials_on_a_rig_to_a_design_that_never_tears'), 'On practice systems'),
  ('Form alternative explanations, analogies and design principles', p, 'laws:learn', ('test_laws', 'test_what_bcso_states_is_told_apart_from_what_eic_put_together'), 'Explanations, yes. Analogies only as kept methods that fit elsewhere'),
  ('Combine compatible operations into candidate solutions', v, 'growth:Growth', ('test_foundation', 'test_each_request_ends_in_work_that_holds_by_two_separate_routes'), ''),
  ('Do all candidates share an avoidable assumption? If yes: change the assumption and generate again', p, 'operate:Operation._reframed', ('test_laws', 'test_from_trials_on_a_rig_to_a_design_that_never_tears'), 'For rules about moves. Not in the search for designs'),
  ('Transfer useful relationships from other domains by function', v, 'shared:fits', ('test_growth', 'test_a_method_with_a_comparison_carries_over_to_other_names'), ''),
  ('Expand viable alternatives and remove duplicates', v, 'search:Pool', ('test_search', 'test_free_ways_never_use_bcso_or_the_past_and_always_get_effort'), ''),
  ('Does any viable solution remain? If no: revisit the gap with the new constraints', v, 'proof:beyond', ('test_proof', 'test_only_what_stands_in_the_way_is_named'), ''),
  ('Predict what each candidate will achieve and what it displaces', v, 'making:taken_away', ('test_foundation', 'test_each_request_ends_in_work_that_holds_by_two_separate_routes'), ''),
  ('Choose an observation that separates the leading options', v, 'rivals:Rivals.step', ('test_laws', 'test_each_trial_is_chosen_to_tell_explanations_apart_so_few_are_needed'), ''),
  ('Would a targeted check change the decision? If no: compare feasible options directly', v, 'doubts:Commitment.question', ('test_doubts', 'test_nothing_is_asked_that_could_not_change_the_course'), '')],
 "08 Resolve uncertainty": [
  ('Identify the observable that would change the choice', v, 'doubts:Commitment.worth', ('test_doubts', 'test_the_right_question_turns_a_failure_into_a_course_that_holds'), ''),
  ('Prefer direct calculation, inspection or an existing observation', p, 'operate:Operation.routes', None, 'Trials come only when nothing known leads on. No test of its own'),
  ('Can the question be resolved within current limits? If no: keep the uncertainty and favor robust options', v, 'operate:Operation', ('test_laws', 'test_nothing_is_tried_only_to_find_out_unless_the_owner_allows_it'), ''),
  ('Predict what happens with and without the change', v, 'mechanics:blamed', ('test_search', 'test_changing_the_facts_shows_which_of_them_mattered'), ''),
  ('Is an outside tool or action required? If yes: use action and recovery, then record the result', v, 'effects:Outside.make', ('test_operate', 'test_without_permission_nothing_moves_and_the_owner_is_asked'), ''),
  ('Calculate, simulate, run a prototype or compare source records', v, 'explore:Engine', ('test_foundation', 'test_both_checks_agree_on_systems_drawn_at_random'), ''),
  ('Capture the actual result, its cost, delay and relevance', p, 'events:Log.take', ('test_events', 'test_a_reading_holds_only_as_long_as_its_source_says'), 'Time and source for readings of a live case. Cost of a single check is not kept'),
  ('Did this check distinguish the alternatives? If no: preserve the remaining possibilities', v, 'laws:Law', ('test_laws', 'test_from_trials_on_a_rig_to_a_design_that_never_tears'), ''),
  ('Isolate the contribution of the change from other effects', p, 'duties:Duties', ('test_events', 'test_two_equal_actions_get_their_own_outcomes_whatever_order_they_come_in'), 'What several actions could have caused is left open. No size of a contribution is worked out'),
  ('Can the result be tied to the proposed change? If no: use the result without assuming the cause', v, 'laws:learn', ('test_laws', 'test_no_rule_is_claimed_where_there_is_none'), '')],
 "09 Recursive optimization": [
  ('Reconsider the approach, its uncertainty and the cost of error', p, 'search:Way', ('test_search', 'test_lessons_fade_and_mixes_come_and_go'), 'The way of searching. The cost of error does not enter'),
  ('Does a better option honor every hard constraint? If no: keep the strongest feasible option', v, 'search:_best', ('test_search', 'test_the_full_aim_is_preferred_and_a_lesser_one_said_to_be_lesser'), ''),
  ('Apply the better method to the next pass on this task', v, 'work:Work.go', ('test_procedure', 'test_the_gap_is_found_the_ability_made_and_the_same_step_taken_again'), ''),
  ('Keep useful discoveries even when unused in this plan', p, 'discovered:keep', ('test_laws', 'test_from_trials_on_a_rig_to_a_design_that_never_tears'), 'Rules and methods'),
  ('Could a revised approach close the remaining gap? If no: use the strongest feasible result', p, 'proof:beyond', ('test_proof', 'test_what_just_happens_and_cannot_be_kept_up_with'), 'Only where impossibility can be proved'),
  ('Decide whether further changes could materially improve it', p, 'order:Order', ('test_advance', 'test_a_round_that_finds_nothing_better_keeps_nothing_and_says_so'), "EIC works out its own search order and stopping by comparison. The rule it found does as well as the engineer's, not better"),
  ("Is the result sufficient for the user's intended use? If yes: turn it into the requested deliverable", v, 'loop:pursue', ('test_setup', 'test_an_answer_that_fails_in_the_stated_real_use_is_not_called_finished'), ''),
  ('Is another pass worth the cost and delay? If no: deliver the strongest supported result', p, 'sources/seek:Question.problem', ('test_sources', 'test_looking_stops_where_it_costs_more_than_it_can_save'), "For looking up facts. In the search the stopping values are the engineer's unless a round replaced them"),
  ('Would the next attempt only repeat prior work? If yes: stop that path and explain the limitation', v, 'skills:Maker', ('test_procedure', 'test_failing_is_said_and_not_tried_again_without_something_new'), ''),
  ('Use prior attempts to change how EIC searches next', v, 'search:learned', ('test_advance', 'test_a_kept_rule_is_what_the_search_goes_by_and_the_free_ways_stay'), 'Works as built. No lasting benefit shown on unseen problems')],
 "10 Solution synthesis": [
  ('Combine compatible findings into complete alternatives', v, 'growth:build', ('test_foundation', 'test_each_request_ends_in_work_that_holds_by_two_separate_routes'), ''),
  ('Include doing nothing when action could make things worse', v, 'proposals:choose', ('test_control', 'test_it_proposes_a_step_with_what_it_should_show_and_doing_nothing'), ''),
  ('Reconcile conflicting objectives, time and shared resources', p, 'proposals:barred', ('test_control', 'test_capacity_taken_by_what_is_under_way_is_not_given_out_again'), 'For steps in a live case. No timetable is made for a design'),
  ('Could a true finding make the whole plan worse? If yes: keep the discovery and omit its use', p, 'discovered:keep', None, 'Findings are kept apart from the design. Whether using one would harm the plan is not asked'),
  ("Rank feasible alternatives under the user's priorities", v, 'proposals:choose', ('test_control', 'test_the_owner_s_order_decides_a_trade_and_never_a_limit'), 'In a design the least important purpose gives way, if the owner allows it'),
  ('Is a fully supported solution available? If no: prepare a partial answer, question or handoff', v, 'making:_grow', ('test_foundation', 'test_a_new_fact_reopens_a_finished_answer_and_the_conflict_goes_to_the_owner'), ''),
  ('Specify zero, one or many steps and their expected outcomes', v, 'operate:Operation.act', ('test_operate', 'test_the_short_way_is_taken_when_it_works'), ''),
  ('Construct the answer, design, code or artifact itself', v, 'write:module', ('test_use', 'test_a_finished_result_arrives_once_and_works_by_itself'), 'A working module and the same as steps in words. No screens, documents or media'),
  ('Bind executable steps to real tools, targets and permissions', v, 'effects:Outside.make', ('test_whole', 'test_one_request_goes_through_every_stage_on_one_case'), 'One file port and simulated live systems'),
  ('Link material decisions and claims to supporting evidence', v, 'record:Case.learn', ('test_foundation', 'test_a_claim_falls_with_what_it_rests_on'), '')],
 "11 Intelligence verification": [
  ('Recompute the decisive claim through an independent path', v, 'recheck:recheck', ('test_foundation', 'test_both_checks_agree_on_systems_drawn_at_random'), ''),
  ('Open the artifact, recompute key values or inspect behavior', v, 'making:_use', ('test_foundation', 'test_each_request_ends_in_work_that_holds_by_two_separate_routes'), ''),
  ('Could an overlooked alternative change the answer? If no: keep the supported scope', p, 'search:GRACE', None, 'Looks on for a while after the first answer. The framing of a design is not challenged'),
  ('Can EIC resolve that issue before delivery? If yes: reopen the material gap at 05', p, 'making:_repair', ('test_whole', 'test_what_failed_in_use_goes_back_to_be_repaired'), 'The way back runs, and shows when a flaw cannot be repaired. No case yet in which the repair succeeded'),
  ('Limit the conclusion to what the evidence supports', v, 'making:_answer', ('test_setup', 'test_the_real_numbers_decide_what_is_checked_and_what_is_said'), ''),
  ('Does the result claim to outperform an alternative? If no: keep the useful result without ranking it', p, 'evaluate:verdict', None, 'No such claim is ever made. No rule stops one'),
  ('Retain only advantages supported under the same constraints', v, 'keeping:helped', ('test_integrity', 'test_one_lucky_pair_earns_nothing'), ''),
  ('Does the actual deliverable satisfy the request? If yes: release the finished work for delivery', v, 'evaluate:verdict', ('test_evaluate', 'test_a_good_answer_holds_and_a_tampered_one_or_an_overclaimed_one_does_not'), ''),
  ('Is a concrete repair possible within the limits? If yes: repair the first faulty dependency', p, 'making:_repair', ('test_whole', 'test_what_failed_in_use_goes_back_to_be_repaired'), 'As above'),
  ('Keep usable work, disclose the gap and block unsafe effects', v, 'operate:Operation.act', ('test_operate', 'test_a_correction_that_shows_a_limit_can_break_is_reported_and_the_move_not_used'), '')],
 "12 User output": [
  ('Recheck identity, scope, target and latest instruction', v, '~use/__init__:Use._send', ('test_use', 'test_leave_is_for_one_delivery_and_a_case_that_changed_meanwhile_is_not_sent'), ''),
  ('Is delivery authorized on the current surface? If no: stop and retain only the permitted audit', v, '~use/out:judged', ('test_use', 'test_only_true_lets_it_go'), ''),
  ('Does the plan call for an external action? If no: prepare the response or status update', v, 'operate:Operation.routes', ('test_operate', 'test_the_short_way_is_taken_when_it_works'), ''),
  ('Is this exact effect permitted and verified for use? If no: ask or hand off without executing it', v, 'effects:Outside.make', ('test_effects', 'test_without_a_live_grant_nothing_is_sent'), ''),
  ('Call CA once for the next authorized step and save its result', v, 'effects:Outside.make', ('test_effects', 'test_made_once_however_often_it_is_asked'), ''),
  ('Does the new state require another decision? If yes: replan from the actual outcome', v, 'operate:Operation.picture', ('test_operate', 'test_a_way_that_keeps_failing_is_given_up_for_a_longer_one'), ''),
  ('Are there more planned actions? If yes: recheck access for the next step', v, 'effects:Outside.permits', ('test_operate', 'test_without_permission_nothing_moves_and_the_owner_is_asked'), ''),
  ('Render the result, receipts, outcomes and pending duties', v, '~use/__init__:Use._state', ('test_use', 'test_a_receipt_says_nothing_about_use_and_silence_stays_unknown'), ''),
  ('Did delivery succeed and can the user use the result? If no: check receipt before any delivery retry', v, '~use/__init__:Use._deliver', ('test_use', 'test_a_lost_reply_or_a_crash_neither_sends_twice_nor_forgets'), ''),
  ('Record user corrections and the next required observation', v, '~use/__init__:Use._report', ('test_whole', 'test_what_failed_in_use_goes_back_to_be_repaired'), '')],
 "13 Endogenous advancement": [
  ('Match feedback and observations to their original effect', v, 'duties:Duties', ('test_events', 'test_only_a_reading_surely_inside_the_window_counts'), ''),
  ('Is the outcome due but missing? If yes: assign follow-up and suspend causal claims', v, '~use/__init__:Use.wake', ('test_use', 'test_a_missing_outcome_wakes_eic_when_it_is_due_and_not_before'), ''),
  ('Compare actual and forecast, then isolate credible causes', v, 'operate:Operation.picture', ('test_laws', 'test_what_could_not_be_foreseen_is_written_down_and_the_aim_is_still_reached'), ''),
  ('Does later evidence compromise an earlier conclusion? If yes: quarantine dependents and reopen the case', v, 'record:Case.withdraw', ('test_whole', 'test_what_failed_in_use_goes_back_to_be_repaired'), ''),
  ('Distinguish a local correction, reusable fact and new skill', v, 'discovered:keep', ('test_laws', 'test_from_trials_on_a_rig_to_a_design_that_never_tears'), ''),
  ('May this finding be retained within scope? If no: honor retention limits and preserve duties', v, '~use/__init__:Use._learn', ('test_use', 'test_nothing_is_kept_for_later_without_the_owners_leave'), ''),
  ('Attach source, validity, dependencies, costs and review date', p, '~use/lessons:Lessons', ('test_use', 'test_a_lesson_nobody_has_seen_again_for_a_year_is_not_used'), 'Lessons and facts. Kept methods carry neither cost nor review date'),
  ('Does the finding change a shared method? If yes: qualify the change before future use', v, 'keeping:_elsewhere', ('test_integrity', 'test_one_lucky_pair_earns_nothing'), ''),
  ('Save eligible learning and rank open questions by future value', v, '~use/lessons:Lessons.rank', ('test_use', 'test_the_worth_of_an_answer_is_what_it_saves_on_average'), 'About how results do in use'),
  ('Has a relevant new question, correction or due event arrived? If no: wait until a valid trigger arrives', v, '~use/__init__:Use.wake', ('test_use', 'test_a_missing_outcome_wakes_eic_when_it_is_due_and_not_before'), 'It says when it has to look next. Somebody or a timer has to call it')],
 "CC Continuous control": [
  ('Schedule work under live authority, time and effort limits', v, 'loop:Control', ('test_foundation', 'test_stop_and_limits_are_obeyed'), ''),
  ('Would a new action breach a limit or stop order? If yes: freeze new effects and contain pending work', v, 'effects:Outside.make', ('test_effects', 'test_stop_blocks_the_next_effect_and_keeps_the_duty'), ''),
  ('Order dependent tasks and isolate independent workers', v, 'journal:Journal', ('test_journal', 'test_what_was_read_must_still_hold'), ''),
  ('Reserve capacity once for completion and follow-up', v, 'loop:Control.refuses', ('test_journal', 'test_only_finishing_may_use_what_is_kept_back'), ''),
  ('Would exploration use the delivery reserve? If yes: end exploration and finish within reserve', v, 'loop:Control.refuses', ('test_journal', 'test_only_finishing_may_use_what_is_kept_back'), 'A single long look can overrun the time by some seconds'),
  ('Preserve decisive sources and exceptions during compression', v, '~use/brief:shortened', ('test_use', 'test_what_decides_is_kept_at_every_length_or_there_is_no_shorter_account'), ''),
  ('Track uncertainty, errors, cost, effort and response delay', p, 'loop:Control.settle', ('test_journal', 'test_what_is_promised_to_one_cannot_be_promised_again'), 'Effort, time and lost workers. No money'),
  ('Is the system stalled, unstable or spending too quickly? If yes: reduce effort and recheck remaining value', p, 'loop:_once', None, 'A step that changes nothing is not repeated. Spending speed is not watched'),
  ('Accept only fresh writes and deduplicate completed effects', v, 'journal:Journal.commit', ('test_journal', 'test_nothing_shows_before_it_is_taken_over_and_the_same_ending_counts_once'), ''),
  ('Does the next move affect an outside system? If yes: check the action and its authority', v, 'effects:Outside.make', ('test_operate', 'test_without_permission_nothing_moves_and_the_owner_is_asked'), '')],
 "CA Action and recovery": [
  ('Is a stop or hard breach active? If yes: contain affected work and alert the owner', p, 'operate:operate', ('test_operate', 'test_stopping_the_case_stops_the_steps'), 'Contained. The alert is part of the answer, nobody is called'),
  ('Validate identity, authority, target, scope and reversibility', p, 'effects:Outside.grounds', ('test_effects', 'test_without_a_live_grant_nothing_is_sent'), 'Identity is checked at the door (eic/use), not here. Reversibility only as a fallback that is written down'),
  ('Does the effect require additional approval? If yes: wait for consent without committing', v, 'effects:Outside.make', ('test_foundation', 'test_an_outside_step_waits_for_permission'), ''),
  ('Save the forecast, fallback, time window and effect key', v, 'effects:Outside.make', ('test_effects', 'test_a_crash_between_intention_and_reply_is_found_later'), ''),
  ('Was this same effect already attempted? If yes: check external state before any retry', v, 'effects:Outside.settle', ('test_effects', 'test_a_lost_reply_is_settled_by_looking_and_not_by_sending_again'), ''),
  ('Commit the intent and dispatch once under a live grant', v, 'effects:Outside.make', ('test_effects', 'test_made_once_however_often_it_is_asked'), ''),
  ('Did execution fail or return an ambiguous receipt? If yes: record the fault and all effects so far', v, 'effects:Outside.make', ('test_effects', 'test_not_knowing_blocks_a_retry_and_anything_else_on_that_target'), ''),
  ('Reconcile state by receipt and independent readback', v, 'effects:Outside.settle', ('test_effects', 'test_a_receipt_is_not_an_outcome'), ''),
  ('Is the outcome of the attempt known and safe? If no: block retries and report pending status only', v, 'effects:Outside.make', ('test_effects', 'test_not_knowing_blocks_a_retry_and_anything_else_on_that_target'), ''),
  ('Is a critical failure or stop still active? If yes: stop execution and issue a status update only', v, 'effects:Outside.make', ('test_effects', 'test_stop_blocks_the_next_effect_and_keeps_the_duty'), '')],
 "EV Reusable capabilities": [
  ('Separate the procedure from the particular answer it produced', v, 'shared:generalise', ('test_growth', 'test_a_method_with_a_comparison_carries_over_to_other_names'), ''),
  ('Package inputs, transformations, dependencies and limits', v, 'keeping:_keep', ('test_foundation', 'test_a_kept_method_serves_a_subject_it_never_saw_for_far_less'), ''),
  ('Does an existing skill already perform this function? If yes: link the new use to the existing skill', v, 'keeping:known', ('test_procedure', 'test_it_is_used_again_elsewhere_by_what_it_does_and_built_on'), ''),
  ('Try the method on a related problem in a different setting', v, 'keeping:_elsewhere', ('test_foundation', 'test_a_kept_method_serves_a_subject_it_never_saw_for_far_less'), 'Often a relative EIC made from the first problem'),
  ('Compare with the same task when the method is unavailable', v, 'keeping:_compared', ('test_integrity', 'test_one_lucky_pair_earns_nothing'), ''),
  ('Does the method provide a repeatable benefit? If no: retain the idea outside the active library', v, 'keeping:helped', ('test_integrity', 'test_one_lucky_pair_earns_nothing'), ''),
  ('Attach conditions for use and a known fallback', v, 'keeping:_keep', ('test_foundation', 'test_nothing_is_shared_without_the_owner'), ''),
  ('Can it be withdrawn without disrupting earlier work? If no: resolve the dependency before activation', p, 'keeping:_undo', None, 'Built, with no test of its own'),
  ('Stage a versioned skill with scope, origin and fallback', p, 'keeping:_keep', None, 'Scope and origin. No version numbers'),
  ('Does the owner permit this shared change? If no: keep the method local to the current task', p, 'modes:release', ('test_integrity', 'test_only_what_the_owner_released_is_read_in_a_released_run'), 'Requests read only what is released unless the owner allowed learning, which then stands for all that is kept from it')],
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
            yield dict(id=f"{stage.split()[0]}-{n:02}", stage=stage, requirement=says, state=state, code=code and (f"eic/{code[1:]}" if code[0] == "~" else f"eic/foundation/{code}").replace(":", ".py:"),
                       test=f"tests/{test[0]}.py::{test[1]}" if test else "", note=note)


if __name__ == "__main__":
    with (Path(__file__).parent / "RUNTIME_MATRIX.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, ("id", "stage", "requirement", "state", "code", "test", "note"))
        w.writeheader()
        w.writerows(rows())
