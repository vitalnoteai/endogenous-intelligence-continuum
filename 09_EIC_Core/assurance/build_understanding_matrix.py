"""Writes UNDERSTANDING_MATRIX.csv: every requirement of Cody's understanding design, where it lives and how it is verified.

Sources: A = the adaptive understanding design, B = its integration across all 13 stages, C = language learned from events,
D = the EIC architecture (EIC-Architecture.pdf), with the page after the letter and the step in the text (all December 22, 2026).
Where they differ, D counts. States: built = a test covers it, which is no proof that it helps; partial; planned = nothing does it.
"Helps" is only shown by `check`, on cases neither author wrote. Two were run, see UNDERSTANDING.md.
"""
import csv
from pathlib import Path

X = "test_architecture"
U, L, T, S, V, W = "test_understanding", "test_language", "test_training", "test_setup", "test_situation", "test_settings_work"
b, p, n = "built", "partial", "planned"
ME, BUILD, BOTH = "understanding", "build thread", "both"
OUT, OP, SEALED = "outside set of requests", "live runs with and without", "sealed description set with and without"
ROWS = [
 # source, stages, requirement, owner, state, code, test, how it is verified, note
 ("A1", "02", "Permanent settings in 16 categories, changed only by the user", ME, b, "questions:PROFILE", (S, "test_the_bank_is_whole"), "", "Experience is the 16th and is learned, not asked"),
 ("A1", "02 13", "Settings evolve through confirmed experience", ME, b, "experience:Experience.lasting", (U, "test_a_repeated_answer_is_offered_as_permanent_and_only_the_user_makes_it_so"), "", "Offered after the same answer in three requests"),
 ("A2", "01 02", "Request understood without a questionnaire first", ME, b, "mind:Mind.hear", (U, "test_a_message_is_enough_and_its_words_stay_exact"), OUT, ""),
 ("A2a", "01", "Kind of message: request, question, idea, thinking, correction, information, yes", ME, b, "reader:act", (U, "test_what_a_message_does_is_told_apart"), OUT, ""),
 ("A2b", "02", "Underlying objective, reason and deeper purpose", ME, p, "reader:aim", (U, "test_reason_receiver_date_and_rules_come_with_the_words_they_rest_on"), OUT, "Reads a reason that is said. A purpose that is only implied is missed"),
 ("A2c", "02 10", "Application: who receives it, how it is used, what it depends on", ME, p, "application:Rehearsal", (U, "test_each_setting_that_shapes_the_result_does"), OUT, "Receiver is read; use and conditions mostly come from the user or starting chances"),
 ("A2d", "02", "The situation behind the words: who, what they know, use, how long, what can happen, what a mistake costs", ME, p, "situation:Situation.read", (V, "test_what_is_only_implied_is_assumed_and_never_called_stated"), OUT, "By kinds of words. Much of what is implied is still missed, on the engineer's own requests"),
 ("A2d", "02 10", "The situation decides what matters, and a habit counts less where it does not fit", ME, p, "application:suits", (V, "test_a_habit_of_work_counts_in_its_field_and_not_for_a_birthday"), OUT, "In the second outside test settings helped. Too many parts were named, which was changed since"),
 ("A1", "all", "Every setting changes something, and none is only kept", ME, b, "terms:terms", (W, "test_none_is_only_saved"), OUT, "The three about acting outside wait for a live system. Whether each effect is a good one is not shown"),
 ("A7", "01", "Words quoted from someone else are no order of the user's", ME, b, "reader:own_words", (W, "test_words_quoted_from_someone_else_are_no_order"), "", ""),
 ("A7", "01", "A few words are enough to change what they name", ME, b, "situation:amended", (W, "test_a_few_words_change_what_they_name"), OUT, "15 of 21 facts on new cases by the engineer"),
 ("A2d", "02 11", "No sign of harm is never taken for safety", ME, b, "situation:Situation._worst", (V, "test_finding_no_harm_in_the_words_is_not_taken_for_safety"), OUT, ""),
 ("A3", "02 03", "Which dimensions of reality matter, found and not fixed", ME, b, "reality:Reality.assess", (U, "test_it_picks_what_the_words_point_to_and_names_the_rest"), OUT, ""),
 ("A3", "02 13", "Dimensions nobody listed are recognized and added", ME, b, "reality:Reality.discover", (U, "test_failures_nobody_foresaw_become_a_dimension_of_their_own"), OP, "Needs two alike failures. Seen only in a made-up case"),
 ("A4", "02", "Every entry has value, origin, confidence, scope and expiry", ME, b, "shared:Picture.say", (U, "test_every_entry_says_where_it_comes_from_and_how_far_it_holds"), "", ""),
 ("A4", "02", "Sources reconciled; the current explicit word wins", ME, b, "shared:Picture.entries", (U, "test_the_nearest_and_most_direct_word_counts"), "", ""),
 ("A4", "02 CA", "An inference never makes a permission", ME, b, "shared:AUTHORITY", (U, "test_only_the_user_can_give_permission"), "", ""),
 ("A4", "02", "An inference never changes the objective", ME, b, "shared:Picture.settle", (U, "test_a_change_of_the_objective_is_only_offered"), "", ""),
 ("A4", "03", "Connected resources feed the understanding", BUILD, n, "", None, OUT, "Intake of files and text is being built in eic/intake; it writes entries as found"),
 ("A5", "02 10", "Settings established before a result: intent, purpose, use, receiver, level, depth, limits, proof, form, success", ME, b, "mind:Mind.view", (W, "test_what_is_open_is_filled_with_a_guess_and_its_chance"), OUT, "What nobody said is shown as a guess with its chance"),
 ("A6", "10 11", "The result is rehearsed in use before it is made", ME, b, "application:Rehearsal.run", (U, "test_a_need_that_cannot_arise_takes_no_place"), OUT, "Costs and chances are the engineer's starting values"),
 ("A6", "11", "A written draft is rehearsed and sent back to the right step", ME, p, "application:review", (U, "test_a_draft_is_held_against_what_was_asked"), OUT, "Looks for signs in the words. It cannot judge whether the content is right"),
 ("A6", "10 11", "A design is tried against what the user expects in use, and made to stand it or shown impossible", ME, b, "work:copied", (S, "test_an_answer_that_fails_in_the_stated_real_use_is_not_called_finished"), SEALED, "For copied records and interruptions"),
 ("A6", "10", "Whether another way would serve the purpose better", BOTH, p, "models:route", (W, "test_a_reason_that_is_trouble_names_another_route"), SEALED, "Named when the reason is trouble. EIC does not know whether it is better, so the user decides"),
 ("A7", "01 12", "Submit normally, with an expandable Understanding panel", ME, b, "../07_Workspace/live/ask.js:draw", ("../07_Workspace/tests/test_understanding_api.py", "test_a_request_is_understood_corrected_rehearsed_and_learned_from"), "Use by Cody", ""),
 ("A7", "02 12", "Every reading can be corrected", ME, b, "mind:Mind.correct", (U, "test_the_users_word_stands_over_a_reading_and_teaches_it"), "", ""),
 ("A7", "02", "A question only when the likely answers lead to results that do not fit each other", ME, b, "mind:Mind.question", (U, "test_it_asks_only_when_the_answer_could_change_the_result"), OUT, "Rests on starting values, so it asks the wrong thing at times"),
 ("A8", "02 13", "User, reality and application models are compared and revised", ME, b, "models:challenges", (W, "test_reality_speaks_against_an_assumption_and_weakens_it"), OP, "A challenge weakens a guess and is only shown beside the user's word"),
 ("B1", "01 to 13", "One representation every mechanism reads, adds to and revises", ME, b, "shared:Picture", (U, "test_a_stage_can_see_what_changed_since_it_looked"), "", "The contract. Stages join one by one below"),
 ("B1", "02", "Settings, reading and panel are only interfaces to it", ME, b, "../07_Workspace/bridge/understanding.py:mind", ("../07_Workspace/tests/test_understanding_api.py", "test_settings_hold_for_every_request_and_are_refused_when_they_do_not_fit"), "", ""),
 ("B2", "01", "Stage 01 keeps the request and tells a correction from a new one", ME, b, "mind:Mind.hear", (U, "test_a_correction_changes_the_open_request"), OUT, ""),
 ("B2", "03", "Stage 03 looks first for what the understanding is missing", BUILD, p, "connect:Desk.missing", (W, "test_stage_03_learns_what_is_missing_and_brings_it_with_its_source"), SEALED, "The connection works. Stage 03 has to use it"),
 ("B3", "04", "BCSO grounding of the user's reality", BOTH, p, "connect:Desk.bind", (W, "test_stage_04_keeps_odds_and_never_a_fact"), OUT, "Takes possible classes with their odds. The matching itself is still weak, so nothing rests on it"),
 ("B3", "04", "UBSRL states for every entry", ME, b, "shared:Picture.status", (U, "test_its_state_can_be_reasoned_about_as_ubsrl_does"), "", ""),
 ("B3", "05", "Stage 05 compares the present with the desired reality", BUILD, p, "connect:Desk.gap", (W, "test_stage_05_gets_how_it_is_and_how_it_should_be"), SEALED, "The connection works. Stage 05 has to use it"),
 ("B4", "06 07 09", "Search and invention serve the stated purposes in the user's order", BOTH, p, "work:next_to_go", (S, "test_the_least_important_purpose_gives_way_only_when_the_owner_allows_it"), SEALED, "Which purpose may give way is used. The search itself is not steered, and its free ways never will be"),
 ("B4", "06", "Missing abilities are developed for the user's purpose", BUILD, p, "connect:Desk.purpose", (W, "test_stages_06_and_10_get_the_purpose_and_the_shape"), SEALED, "The connection works. Stage 06 has to use it"),
 ("B4", "08", "Uncertainty about the request is resolved like any other", BOTH, p, "application:Rehearsal.worth_asking", (U, "test_it_asks_only_when_the_answer_could_change_the_result"), OUT, "By asking the user. Not yet by trials"),
 ("B5", "10", "The result is shaped by what it needs in use", BUILD, p, "connect:Desk.shape", (W, "test_stages_06_and_10_get_the_purpose_and_the_shape"), OUT, "The connection works, and a draft can be held against it. EIC does not write the result"),
 ("B5", "11", "The checker stays outside the shared picture", BOTH, b, "../practice/understanding/outside.py:run", (U, "test_the_search_and_the_evaluator_never_read_it"), "", ""),
 ("B5", "12 CA", "Execution keeps to what the user allowed", ME, b, "work:allow", (S, "test_nothing_is_allowed_outside_unless_the_owner_said_so"), OP, "No live system is connected"),
 ("B6", "13 EV", "Outcomes correct the understanding", ME, b, "experience:Experience.outcome", (U, "test_a_failure_nobody_had_a_need_for_becomes_one"), OP, "The user reports them. Outcomes of live runs come with the build thread's events"),
 ("B6", "13", "What the user saw is kept apart from what they believe was the cause", ME, b, "mind:Mind.outcome", (U, "test_what_was_seen_teaches_more_than_what_was_believed"), OP, "The user connects the system to reality"),
 ("B6", "13", "Whether its understanding is correct is itself measured", ME, b, "experience:Experience.trust", (U, "test_the_users_word_stands_over_a_reading_and_teaches_it"), OUT, "Per reading rule, from the user's corrections"),
 ("B7", "all", "No judgment hard-coded where it can be learned; what is supplied is listed", ME, p, "experience:Experience.start", (W, "test_starting_chances_move_to_what_this_user_confirms"), "", "Starting chances, the weight of parts and how many are named now move with the user. The rules for reading and what each answer asks for are still supplied, see UNDERSTANDING.md"),
 ("B7", "all", "Works without a language model", ME, b, "language:disconnected", (L, "test_while_disconnected_nothing_can_reach_a_model"), "", ""),
 ("B8", "11", "Each integration independently shown to improve outcomes", BOTH, p, "../practice/understanding/outside.py:run", None, OUT, "Run twice. On 2a4a47b knowing the user helped (0.18 to 0.29) and the whole was level with a fixed list (0.24 and 0.23). What changed since has not met outside requests"),
 ("C1", "03 13", "Language experiences tied to observable events", ME, b, "language:observed", (L, "test_meanings_carry_over_to_systems_never_seen_only_through_bcso_relations"), "", "From descriptions. Events of live runs are coming"),
 ("C2", "04", "Word meanings found by prediction, with no mapping given", ME, b, "language:Lexicon.learn", (L, "test_meanings_are_found_from_nothing_and_empty_words_get_none"), "outside language, never seen", "Shown in made-up languages only"),
 ("C3", "13", "Meanings are kept, revised or dropped by how they predict", ME, b, "language:Lexicon._judge", (L, "test_a_word_that_changes_its_meaning_is_started_over_with_the_old_one_on_record"), "", ""),
 ("C4", "03", "Several sources, each aimed at a named part, with its own license record and share set aside", ME, b, "training:gather", (T, "test_several_sources_train_their_own_parts_and_no_line_set_aside_is_learned_elsewhere"), "", ""),
 ("C4", "03", "A source is checked for license, private data, events, repeats and given-away answers", ME, b, "training:check", (T, "test_lines_that_may_not_be_used_are_left_out_and_counted"), "", ""),
 ("C5", "11", "Whole systems set aside before any lesson", ME, b, "training:split", (T, "test_what_is_set_aside_is_whole_systems_and_always_the_same"), "", ""),
 ("C6", "13", "EIC picks its next lesson and learns which way of picking pays", ME, b, "training:Chooser", (T, "test_what_is_learned_holds_on_systems_never_seen_and_untrained_it_does_not"), "", "So far no better than picking by lot"),
 ("C7", "11", "Final test with every connection blocked", ME, b, "training:final", (T, "test_what_is_learned_holds_on_systems_never_seen_and_untrained_it_does_not"), "outside language, never seen", ""),
 ("C8", "02", "Learned meanings read real requests", BOTH, n, "", None, OUT, "The hypertraining thread reports words for household steps learned from ALFRED. They are not joined to the reading of requests"),
 ("C9", "02 04", "Who does what to whom, from word order", ME, b, "clauses:roles", (W, "test_the_order_of_words_says_who_acts"), "outside language, never seen", "By rules and in English. 19 of 20 new sentences by the engineer, which is no evidence"),
 ("D4", "01 to 13", "The 28 dimensions, each looked at when the request touches it", ME, b, "chart:inspect", (X, "test_only_what_the_request_touches_is_looked_at"), "", "Every setting has its place in one of them. A dimension that no word points to is shown as not touched"),
 ("D4", "02", "Asks only when likely readings lead to results that do not fit each other", ME, b, "application:Rehearsal.split", (X, "test_it_carries_on_when_one_result_serves_both_readings"), "", "Replaces the older rule that weighed any gain. On the engineer's own requests it still asks in more than half"),
 ("D4", "02 13", "A change reopens only what it touches, and finished work stays", ME, p, "mind:Mind._reopen", (X, "test_a_change_reopens_only_what_it_touches"), "", "For the understanding, a rehearsed draft and a design. Not yet for the single tasks of a request"),
 ("D11", "01", "01, 03 The original words and a history of revisions are kept", ME, b, "mind:Mind.hear", (U, "test_a_message_is_enough_and_its_words_stay_exact"), "", ""),
 ("D11", "01", "02, 05 New case or an open one, with its context", ME, b, "situation:follows", (W, "test_a_few_words_change_what_they_name"), "", "Goes by the last request, or the one that is open on the page. It does not look for an older one"),
 ("D11", "01 12", "04 Whether access to the case is allowed", "results into use thread", n, "", None, OUT, "One sign-in for the whole workspace is being built there"),
 ("D11", "01 CA", "06 A word pauses, stops or takes up work, or takes a permission back", ME, p, "tasks:halt", (X, "test_stopped_work_does_not_start_and_keeps_what_was_made"), "", "Ends the permissions and starts nothing new. A design run that is already going finishes its time"),
 ("D11", "01", "07 The user's instructions are told apart from other text", ME, b, "reader:own_words", (W, "test_words_quoted_from_someone_else_are_no_order"), "", "Quotes and forwarded lines. Attached files are read by eic/intake"),
 ("D11", "01", "08 Speech, images and video join the text", BUILD, n, "", None, OUT, "Text and files only"),
 ("D11", "01", "09, 10 A changed goal or permission retires what rested on it", ME, b, "work:standing", (U, "test_a_correction_changes_the_open_request"), "", ""),
 ("D12", "02", "01 to 03 Objective, user, horizon, consequence, hard limits apart from preferences and assumptions", ME, p, "reader:Grammar", (U, "test_reason_receiver_date_and_rules_come_with_the_words_they_rest_on"), "", "What is only implied is often missed"),
 ("D12", "02", "04 A conflict in the goals is put before the owner", ME, b, "mind:Mind._clashes", (U, "test_what_is_forbidden_holds_for_every_request"), "", "Conflicts between answers. Two goals in free words that cannot both hold are not found"),
 ("D12", "02", "05 The request is split into connected tasks with what they share", ME, p, "tasks:split", (X, "test_a_request_is_split_into_connected_tasks"), "", "From the orders in the words. A task that nobody names is not found, and the stages do not work through them yet"),
 ("D12", "02", "06 What the finished work must do", ME, b, "application:Rehearsal.parts", (U, "test_each_setting_that_shapes_the_result_does"), "", ""),
 ("D12", "02", "07 Only an essential choice is asked, and the work is kept", ME, b, "mind:Mind.question", (X, "test_it_names_the_readings_that_do_not_fit"), "", ""),
 ("D12", "02", "08 Time, tools, budget and when to stop", ME, p, "work:begin", (S, "test_the_working_time_is_what_the_owner_set"), "", "Working time and deadline steer EIC's own work. Money and tools are only asked of the result"),
 ("D12", "02", "09 How it is done now, and what would improve it", ME, p, "reader:Grammar", (X, "test_how_it_is_now_is_read_and_forbids_nothing"), "", "Reads what is said about now and what was tried. What would improve it is left to stage 05"),
 ("D12", "02 12", "10 Form, authority and prohibited effects", ME, b, "shared:AUTHORITY", (U, "test_only_the_user_can_give_permission"), "", ""),
 ("D35", "02 13", "Predicts the next correction, and is tried on the same words with another purpose", BOTH, n, "", None, OUT, "Belongs with the learned reader of the hypertraining thread"),
]


def rows():
    count, out = {}, []
    for source, stages, what, owner, state, code, test, check, note in ROWS:
        count[source] = count.get(source, 0) + 1
        path = code and (code if "/" in code.split(":")[0] else f"eic/understanding/{code.split(':')[0]}.py:{code.split(':')[1]}")
        out.append(dict(id=f"{source}-{count[source]:02}", stages=stages, requirement=what, owner=owner, state=state, code=path.replace("../practice", "practice"),
                        test=(test[0] if "/" in test[0] else f"tests/{test[0]}.py") + "::" + test[1] if test else "", check=check, note=note))
    return out


if __name__ == "__main__":
    data = rows()
    with (Path(__file__).parent / "UNDERSTANDING_MATRIX.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, list(data[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(data)
    print({s: sum(r["state"] == s for r in data) for s in (b, p, n)}, len(data))
