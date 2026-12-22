"""Every setting EIC has about a user or a request, as data. The screen draws what is here and knows no setting itself.

`section` says where a setting lives. The first six belong to a request, or to a project when they hold for all of it. The
other sixteen are the permanent settings. Any setting can be answered at any level, and the nearer level wins. Nobody
has to answer these before asking for something: `mind.py` fills in what it can and asks only when it matters.

A setting says what it changes: `now` means EIC acts on it today, `ready` means EIC acts on it once something it needs is
there, and `saved` means it is kept and handed on but nothing in EIC reads it yet. Every `now` and `ready` names the test
that shows the answer changing what EIC does; `tests/test_setup.py` checks that it exists.

`when` decides from the other answers whether a setting applies. Every choice also offers "something else" and "not sure
yet". Neither is ever turned into a default.
"""
from dataclasses import dataclass, replace

NOW, READY, SAVED = "now", "ready", "saved"
REQUEST = (
    ("intent", "What is wanted", "What should exist when EIC is done."),
    ("purpose", "Why", "The reason behind it, who gets it and what they do with it."),
    ("objectives", "What it has to achieve", "The goals, in order."),
    ("use", "Where it will be used", "The real place, people and conditions the result has to survive."),
    ("limits", "What it must respect", "Rules, time, money and what a mistake would cost."),
    ("success", "How you will know it worked", "What counts as success."),
)
PROFILE = (
    ("identity", "Identity", "Your profession, roles and background."),
    ("knowledge", "Knowledge", "What you know well, so EIC can explain through it."),
    ("cognition", "How you think", "How you like to take in something new."),
    ("communication", "Communication", "Words, tone and detail."),
    ("environment", "Work environment", "Where you work and with whom."),
    ("aims", "Your goals", "What you are working towards over the years."),
    ("technical", "Technology", "The devices, software and systems you use."),
    ("resources", "Resources", "Time, money, equipment and people you can call on."),
    ("decisions", "Decisions", "How much proof you want and how much risk you accept."),
    ("innovation", "New ideas", "How far from the known EIC may go."),
    ("collaboration", "Working together", "When EIC asks you and when it carries on."),
    ("quality", "Quality", "What good work means to you."),
    ("accessibility", "Accessibility", "Language and how you need things presented."),
    ("privacy", "Privacy", "How private your work is and what EIC may remember."),
    ("authority", "Permissions", "What EIC may do on its own. Only you can change these."),
    ("history", "Experience", "What EIC has learned from working with you."),
)
SECTIONS = REQUEST + PROFILE

# Fields of knowledge follow the OECD's Fields of Research and Development, fields of work the United Nations' ISIC Rev. 5.
# Titles are shortened to everyday words, and each list's own "other" entries are left to "something else".
FIELDS = {
    "Natural sciences": ("Mathematics", "Computing and information science", "Physics and astronomy", "Chemistry", "Earth, climate and environment",
                         "Biology"),
    "Engineering": ("Civil and structural engineering", "Electrical, electronic and information engineering", "Mechanical engineering",
                    "Chemical engineering", "Materials", "Medical engineering", "Environmental engineering", "Environmental biotechnology",
                    "Industrial biotechnology", "Nanotechnology"),
    "Medicine and health sciences": ("Basic medicine", "Clinical medicine", "Health sciences", "Medical biotechnology"),
    "Agricultural sciences": ("Crop, forest and fishery science", "Animal and dairy science", "Veterinary science", "Agricultural biotechnology"),
    "Social sciences": ("Psychology and cognition", "Economics and business", "Education research", "Sociology", "Law", "Politics and government",
                        "Geography and planning", "Media and communication"),
    "Humanities and arts": ("History and archaeology", "Languages and literature", "Philosophy, ethics and religion", "Arts, music and design"),
    "Kinds of work": ("Farming, forestry and fishing", "Mining", "Manufacturing", "Energy supply", "Water, waste and clean-up", "Construction",
                      "Shops and trade", "Transport and storage", "Hotels, food and drink", "Publishing and broadcasting",
                      "Telecoms, software and IT services", "Banking, finance and insurance", "Property",
                      "Professional and technical services", "Office and support services", "Public services and defence", "Teaching and training",
                      "Health and social care", "Sport, arts and recreation", "Personal and community services", "Home and family life",
                      "International organizations"),
}


@dataclass(frozen=True)
class Question:
    id: str
    section: str
    kind: str                     # text, choice, many, pick, scale, number, date, items, or one that needs a description
    ask: str
    short: str                    # its name in the summary
    help: str = ""
    options: tuple = ()           # (value, label) pairs; for `scale` the labels of its steps
    core: bool = False
    when: object = None           # (answers) -> bool
    effect: str = SAVED
    changes: str = ""             # what the answer changes, in words
    test: str = ""                # what shows that it does
    columns: tuple = ()           # for `items`: (name, label, options, needed) for each column beside the text
    ordered: bool = False
    low: float | None = None
    high: float | None = None
    unit: str = ""
    example: str = ""
    other: bool = True            # offers "something else"


def picked(answers, id, *values):
    """Whether an answer is, or contains, one of these values."""
    a = answers.get(id)
    return any(x in values for x in (a if isinstance(a, list) else [a]) if isinstance(x, str))


def when(id, *values):
    return lambda answers: picked(answers, id, *values)


LIVING = ("health", "living", "people")
HARM = ("injury", "many")
Q = Question
QUESTIONS = (
    # ---- what you want
    Q("want", "intent", "text", "What do you want from EIC?", "Request", "Say it your way. EIC keeps your exact words.", core=True,
      changes="Kept word for word with the work. EIC reads what kind of request it is, its reason, rules, dates and receiver from it.",
      example="Find a way for two clinics to share one ultrasound machine without double bookings, even when the network is down."),
    Q("outcome", "intent", "choice", "What should exist when this is done?", "Outcome", core=True, options=(
        ("answer", "An answer to a question"), ("explain", "An explanation of how or why something works"), ("decide", "A decision between options"),
        ("plan", "A plan or strategy"), ("make", "A new thing, such as a product, document, tool or piece of art"),
        ("invent", "Something that does not exist anywhere yet"), ("fix", "Something broken that works again"),
        ("improve", "Something that works better than now"), ("predict", "A forecast"), ("prevent", "Protection against something bad"),
        ("run", "A task or system carried out and looked after"), ("learn", "People who know or can do something new"),
        ("discover", "New knowledge about the world"), ("agree", "People who agree"))),
    Q("form", "intent", "many", "What form should it take?", "Form",
      effect=NOW, test="test_each_setting_that_shapes_the_result_does", changes="Something to read needs less than something to run.", when=when("outcome", "make", "invent", "improve"), options=(
        ("software", "Software"), ("document", "Document or text"), ("object", "Physical object or device"), ("place", "Building or place"),
        ("process", "Process or way of working"), ("rules", "Rules, policy or agreement"), ("substance", "Material, food or medicine"),
        ("media", "Image, sound or video"), ("service", "Service people receive"), ("theory", "Method, model or theory"))),
    Q("new", "innovation", "scale", "How new may it be?", "Novelty", when=when("outcome", "make", "invent", "improve", "fix", "plan"),
      options=("Only proven ways", "Mostly proven", "A mix", "Mostly new", "Something nobody has tried")),
    Q("options", "intent", "items", "Which options are you choosing between?", "Options", "Leave it empty if finding the options is part of the job.",
      when=when("outcome", "decide")),
    Q("wrong", "intent", "text", "What goes wrong, and when does it happen?", "Fault", when=when("outcome", "fix")),
    Q("since", "intent", "choice", "When did it start?", "Started", when=when("outcome", "fix"), options=(
        ("always", "It never worked"), ("change", "After something was changed"), ("gradual", "It got worse over time"),
        ("sudden", "Suddenly, for no clear reason"), ("sometimes", "It comes and goes"))),
    Q("now", "intent", "text", "How good is it now, and how good should it be?", "Now and wanted", when=when("outcome", "improve"),
      example="Takes 40 minutes now. Should take under 10."),
    Q("ahead", "intent", "choice", "How far ahead should the forecast reach?", "Forecast reach", when=when("outcome", "predict"), options=(
        ("hours", "Hours"), ("days", "Days"), ("months", "Months"), ("years", "Years"), ("decades", "Decades or more"))),
    Q("threat", "intent", "text", "What must not happen?", "Threat", when=when("outcome", "prevent")),
    Q("learner", "intent", "text", "Who should learn it, and what can they do already?", "Learners", when=when("outcome", "learn")),
    Q("against", "intent", "text", "What finding would show that your idea is wrong?", "Would disprove it",
      when=when("outcome", "discover", "explain")),
    Q("sides", "intent", "text", "Who has to agree, and what does each side want?", "Sides", when=when("outcome", "agree")),

    Q("kind", "intent", "choice", "What kind of message is this?", "Kind of message", other=False, effect=NOW, test="test_a_correction_changes_the_open_request",
      changes="Decides whether EIC starts something new or changes what is open.", options=(
          ("instruct", "A request to do something"), ("ask", "A question"), ("propose", "An idea"), ("explore", "Thinking out loud"),
          ("correct", "A correction"), ("inform", "Something to know"), ("approve", "A yes"))),
    Q("about", "intent", "text", "What does it refer to?", "Refers to"),
    Q("asker", "purpose", "text", "In what role are you asking?", "Asking as"),
    Q("receiver", "purpose", "text", "Who gets the result?", "Goes to", effect=NOW, test="test_each_setting_that_shapes_the_result_does",
      changes="A result for someone else has to stand on its own."),
    Q("level", "purpose", "choice", "How much do they know about the subject?", "They know", other=False, effect=NOW,
      test="test_each_setting_that_shapes_the_result_does", changes="Sets the wording of the result.",
      options=(("new", "Little or nothing"), ("some", "The basics"), ("expert", "They are experts"))),

    # ---- why
    Q("why", "purpose", "text", "Why does this matter?", "Reason", "The reason often matters more than the request.",
      effect=NOW, test="test_a_draft_is_held_against_what_was_asked", changes="EIC checks whether a written result speaks to it.", core=True,
      example="Patients wait twice when a slot is given away by mistake."),
    Q("trigger", "purpose", "choice", "What made you ask now?", "Prompted by", options=(
        ("problem", "Something is wrong right now"), ("risk", "Something could go wrong"), ("chance", "I see an opportunity"),
        ("duty", "Someone requires it"), ("routine", "It is part of regular work"), ("curious", "I am curious"), ("dream", "It is a long-held goal"))),
    Q("use", "purpose", "choice", "What will you do with the result?", "Use of the result",
      effect=NOW, test="test_each_setting_that_shapes_the_result_does", changes="Decides how ready to use the result has to be.", core=True, options=(
        ("act", "Use it directly"), ("decide", "Base a decision on it"), ("build", "Build something on it"), ("give", "Hand it to someone else"),
        ("convince", "Show or convince others"), ("publish", "Publish it"), ("know", "Understand something better"))),
    Q("served", "purpose", "many", "Who is it for?", "For", options=(
        ("me", "Me"), ("family", "Family or friends"), ("team", "My team or organization"), ("customers", "Customers or users"),
        ("care", "People in my care"), ("public", "The public"), ("future", "Future generations"), ("nature", "Animals or nature"),
        ("machine", "Another system or machine"))),
    Q("change", "purpose", "text", "If it works perfectly, what is different a year from now?", "A year from now"),
    Q("swap", "purpose", "choice", "If something else served the same reason better, would you want that?", "Open to another route", options=(
        ("yes", "Yes, any route that gets there"), ("ask", "Maybe, show me first"), ("no", "No, I want exactly what I asked for"))),

    # ---- objectives
    Q("goals", "objectives", "items", "What does it have to achieve?", "Goals", "Put the most important first.",
      effect=NOW, test="test_a_draft_is_held_against_what_was_asked", changes="EIC checks whether a written result speaks to each goal.", core=True, ordered=True,
      columns=(("weight", "Importance", (("must", "Has to happen"), ("should", "Important"), ("could", "Nice to have")), True),),
      example="Either clinic can always make a booking"),
    Q("purposes", "objectives", "purposes", "Which of these could give way if not all are possible?", "What may give way",
      "These come from the system you attached.", core=True, effect=NOW, test="test_the_least_important_purpose_gives_way_only_when_the_owner_allows_it",
      changes="When not everything is possible, EIC gives up the lowest one you marked, and never one that has to happen."),
    Q("clash", "collaboration", "choice", "If not everything is possible, what should EIC do?", "When goals clash", core=True, other=False, effect=NOW,
      test="test_the_least_important_purpose_gives_way_only_when_the_owner_allows_it",
      changes="Decides whether EIC goes on without the least important goal or stops and asks. Not sure counts as ask.",
      options=(("ask", "Stop and ask me"), ("least", "Give up the least important goal and tell me"))),
    Q("keep", "objectives", "moves", "What must people still be able to do afterwards?", "Must stay possible", "These come from the system you attached.",
      effect=NOW, test="test_what_must_stay_possible_reaches_the_design",
      changes="EIC refuses any design that takes one of these away."),
    Q("speed", "quality", "scale", "Quick to have, or built to last?", "Quick or lasting",
      options=("As soon as possible", "Leaning quick", "Balanced", "Leaning lasting", "Built to last")),
    Q("price", "quality", "scale", "Low cost, or best performance?", "Cost or performance",
      options=("Lowest cost", "Leaning low cost", "Balanced", "Leaning performance", "Best performance")),
    Q("simple", "quality", "scale", "Simple, or able to do more?", "Simple or capable",
      options=("As simple as possible", "Leaning simple", "Balanced", "Leaning capable", "Able to do the most")),

    # ---- real use
    Q("field", "use", "pick", "Which fields does it belong to?", "Fields", "Pick as many as fit.", core=True, options=tuple(FIELDS.items())),
    Q("touches", "use", "many", "What does it affect in the real world?", "Affects", core=True, options=(
        ("ideas", "Only ideas or information"), ("software", "Software and data"), ("machines", "Machines and devices"),
        ("places", "Buildings and places"), ("matter", "Materials and substances"), ("health", "People's health or safety"),
        ("people", "People's rights, money or relationships"), ("groups", "Organizations and how they work"), ("living", "Animals, plants or microbes"),
        ("nature", "Land, water, air or climate"), ("culture", "Culture, language or art"), ("space", "Space or the deep sea"))),
    Q("setting", "use", "many", "Where will it be used?", "Setting", options=(
        ("home", "At home"), ("work", "In a workplace"), ("care", "In a hospital or care setting"), ("school", "In a school or lab"),
        ("outside", "Outdoors"), ("moving", "On the move"), ("online", "Online"), ("remote", "Far from help or supplies"),
        ("harsh", "In heat, cold, pressure or radiation"), ("anywhere", "Anywhere"))),
    Q("events", "use", "many", "What will go wrong or differ in real use?", "Will happen in use", core=True, effect=NOW,
      test="test_an_answer_that_fails_in_the_stated_real_use_is_not_called_finished",
      changes="If you pick copies or interruptions, EIC does not call a design finished that fails when they happen. The others add a safeguard to the result.",
      options=(("copies", "Data gets copied or restored from a backup"), ("halfway", "Something stops halfway"), ("offline", "The connection drops"),
               ("parts", "Parts wear out or fail"), ("mistakes", "People make mistakes"), ("attack", "Someone tries to abuse it"),
               ("rush", "Many use it at once"), ("late", "Information is late or wrong"), ("shortage", "Money, staff or supplies run short"),
               ("weather", "Extreme weather or disaster"), ("change", "Rules or needs change"))),
    Q("counts", "use", "counts", "How many of each will there really be?", "Real numbers", "These come from the system you attached.", effect=NOW,
      test="test_the_real_numbers_decide_what_is_checked_and_what_is_said",
      changes="EIC checks exactly your numbers when they are small, and says so when yours are larger than what it checked."),
    Q("scale", "use", "choice", "How many people or things will it serve?", "Scale", options=(
        ("one", "One"), ("tens", "Up to a hundred"), ("thousands", "Thousands"), ("millions", "Millions"), ("all", "Everyone"))),
    Q("operator", "use", "choice", "Who will run it day to day?", "Run by",
      effect=NOW, test="test_each_setting_that_shapes_the_result_does", changes="Someone without training gets instructions.", options=(
        ("expert", "Experts"), ("trained", "People with some training"), ("anyone", "Anyone, with no training"), ("itself", "It has to run by itself"))),
    Q("lasts", "use", "choice", "How long does it have to keep working?", "Has to last",
      effect=NOW, test="test_each_setting_that_shapes_the_result_does", changes="A result that has to last comes with a way to keep it working.", options=(
        ("once", "Just once"), ("weeks", "Weeks"), ("years", "Years"), ("decades", "Decades"), ("centuries", "Longer than a lifetime"))),
    Q("fits", "use", "text", "What does it have to fit with?", "Has to fit with", "Existing tools, people, habits, buildings or data.",
      effect=NOW, test="test_each_setting_that_shapes_the_result_does", changes="EIC plans how a result connects to these.",),
    Q("access", "use", "many", "What do the people using it need?", "People need",
      effect=NOW, test="test_each_setting_that_shapes_the_result_does", changes="The result has to work for these needs.", when=lambda a: not picked(a, "operator", "itself"), options=(
        ("languages", "Several languages"), ("sight", "Works with low or no vision"), ("hearing", "Works with low or no hearing"),
        ("movement", "Works with limited movement"), ("reading", "Easy reading"), ("children", "Suits children"), ("offline", "Works without internet"))),

    # ---- limits
    Q("worst", "limits", "choice", "What is the worst that could happen if the result is wrong?", "If it is wrong", core=True, other=False, effect=NOW,
      test="test_a_dangerous_mistake_always_brings_in_the_separate_check",
      changes="If someone could be hurt, or the harm is large, EIC always has the finished work judged by its separate checker.",
      options=(("little", "Nothing much"), ("waste", "Wasted time or money"), ("loss", "A serious loss"), ("injury", "Someone is hurt"),
               ("many", "Many are hurt, or it can never be undone"))),
    Q("rules", "limits", "items", "What must it respect?", "Rules",
      effect=NOW, test="test_a_draft_is_held_against_what_was_asked", core=True, columns=(("strength", "Strength", (
        ("never", "Must never be broken"), ("avoid", "Avoid if possible"), ("assumed", "I assume so, please check")), True),),
      changes="Kept with its strength, so a hard rule is never mixed up with a wish. EIC holds the rules of an attached system in every situation it checks.",
      example="A machine is never booked twice at the same time"),
    Q("fragile", "limits", "many", "Who or what needs extra protection?", "Extra protection",
      when=lambda a: picked(a, "touches", *LIVING, "nature") or picked(a, "worst", *HARM), options=(
          ("children", "Children"), ("patients", "Sick or injured people"), ("older", "Older people"), ("disabled", "People with disabilities"),
          ("workers", "The people doing the work"), ("consent", "People who cannot agree for themselves"), ("bystanders", "People nearby who did not choose this"),
          ("animals", "Animals"), ("habitat", "Protected land or species"))),
    Q("bound", "limits", "many", "What else applies to it?", "Also applies", options=(
        ("law", "Laws or regulations"), ("standard", "Technical or professional standards"), ("contract", "A contract or license"),
        ("ethics", "Ethics approval"), ("privacy", "Personal data rules"), ("faith", "Customs or beliefs"), ("policy", "My organization's rules"))),
    Q("where", "limits", "text", "In which countries or regions?", "Applies in", when=when("bound", "law", "privacy", "standard")),
    Q("act", "authority", "choice", "What may EIC do outside this workspace?", "May act outside", core=True, other=False, effect=READY,
      test="test_nothing_is_allowed_outside_unless_the_owner_said_so",
      changes="Sets the permissions EIC needs before each step in a live system. No live system is connected yet. Not sure counts as nothing.",
      options=(("nothing", "Nothing, only prepare the work"), ("ask", "Each step, after I approve it"), ("allowed", "The steps I allow in advance"))),
    Q("steps", "authority", "number", "How many times may it take each allowed step?", "Times allowed", when=when("act", "allowed"), low=1, high=1000,
      effect=READY, test="test_nothing_is_allowed_outside_unless_the_owner_said_so", changes="A permission ends after this many uses. Empty means once."),
    Q("minutes", "authority", "number", "How long does that permission last?", "Permission lasts", when=when("act", "allowed"), low=1, high=10080,
      unit="minutes", effect=READY, test="test_nothing_is_allowed_outside_unless_the_owner_said_so",
      changes="A permission ends after this time. Empty means 10 minutes."),
    Q("undo", "limits", "choice", "Could a mistake be undone?", "Can be undone", when=when("worst", "loss", "injury", "many"), options=(
        ("yes", "Yes, easily"), ("hard", "Yes, with effort or cost"), ("no", "No"))),
    Q("safe", "limits", "text", "If EIC is unsure or loses contact, what is the safe thing to do?", "Safe fallback",
      when=lambda a: picked(a, "act", "ask", "allowed") and picked(a, "worst", "loss", *HARM)),
    Q("private", "privacy", "choice", "How private is this?", "Privacy", options=(
        ("open", "Anyone may see it"), ("inside", "Only people I choose"), ("closed", "It may not leave this computer")),
      changes="Kept with the work. EIC's own runs send nothing out, whatever you choose."),
    Q("deadline", "limits", "date", "When do you need it?", "Needed by", effect=NOW, test="test_after_the_deadline_nothing_starts",
      changes="After this date EIC does not start until you change it."),
    Q("money", "limits", "text", "What may it cost?", "Cost limit", example="Up to $2,000 to build and $50 a month to run"),
    Q("means", "limits", "text", "What do you have to work with?", "Available", "People, tools, materials, data or skills."),
    Q("tried", "limits", "items", "What has been tried or ruled out?", "Tried or ruled out"),

    # ---- success
    Q("done", "success", "items", "How will you know it worked?", "Success signs", "Something you could see, count or test.",
      effect=NOW, test="test_a_draft_is_held_against_what_was_asked", changes="EIC checks whether a written result speaks to each sign.", core=True, columns=(
        ("by", "Checked by", (("measure", "Measuring a number"), ("test", "Trying it out"), ("people", "Asking the people who use it"),
                              ("expert", "An expert's opinion"), ("me", "My own judgment")), True),
        ("target", "Target", (), False)), example="Double bookings in a month"),
    Q("reject", "success", "text", "What would make you reject it, even if it meets the goals?", "Would reject it if"),
    Q("sure", "decisions", "choice", "How should EIC check its work?", "Checking", core=True, other=False, effect=NOW,
      test="test_the_separate_check_runs_when_it_is_asked_for",
      changes="Adds a separate checker that sees only your request and the result. Its verdict can stop the work from counting as finished.",
      options=(("own", "EIC's own two checks"), ("separate", "Also a separate checker"))),
    Q("accept", "collaboration", "choice", "Who says it is finished?", "Finished when", core=True, other=False, effect=NOW,
      test="test_the_owner_has_the_last_word_when_asked_for", changes="If it is you or someone else, EIC waits for that yes before it calls the work finished.",
      options=(("eic", "EIC, when the checks pass"), ("me", "I do"), ("person", "Someone else"))),
    Q("judge", "collaboration", "text", "Who is that?", "Decided by", when=when("accept", "person")),
    Q("review", "success", "choice", "When should it be looked at again?", "Look again", options=(
        ("never", "Not needed"), ("event", "When something changes"), ("month", "Every month"), ("year", "Every year"))),

    # ---- the permanent settings: who the user is and how they work
    Q("role", "identity", "text", "What do you do?", "Role", "Your profession and the roles you carry.", example="Emergency nurse and paramedic. I also build software."),
    Q("duties", "identity", "text", "What are you responsible for?", "Responsibilities"),
    Q("expert", "knowledge", "pick", "Which fields do you know well?", "Knows well", options=tuple(FIELDS.items()), effect=NOW,
      test="test_what_the_user_knows_sets_the_wording",
      changes="When the result is for you and lies in one of these fields, EIC plans it at an expert's level."),
    Q("grasp", "cognition", "choice", "How do you like to take in something new?", "Learns best by", options=(
        ("why", "How it works first, then the terms"), ("example", "An example first"), ("whole", "The big picture first"), ("steps", "Step by step"))),
    Q("tone", "communication", "choice", "How should EIC sound?", "Tone", options=(
        ("direct", "Direct and brief"), ("warm", "Warm and patient"), ("formal", "Formal"))),
    Q("workplace", "environment", "text", "Where and with whom do you work?", "Works in"),
    Q("ambitions", "aims", "items", "What are you working towards over the years?", "Long-term goals", ordered=True),
    Q("tools", "technical", "text", "What do you use that results have to work with?", "Uses", "Devices, software, services and data.", effect=NOW,
      test="test_each_setting_that_shapes_the_result_does", changes="EIC plans how a result connects to these."),
    Q("equipment", "resources", "text", "What can you call on?", "Can call on", "People, equipment and money for most projects."),
    Q("risk", "decisions", "scale", "How much risk do you accept?", "Risk accepted", effect=NOW, test="test_each_setting_that_shapes_the_result_does",
      changes="With less risk accepted, EIC adds a safeguard for less likely problems.",
      options=("As little as possible", "A little", "A fair amount", "A lot", "Whatever it takes")),
    Q("proof", "decisions", "choice", "What proof do you want?", "Proof", effect=NOW, test="test_each_setting_that_shapes_the_result_does",
      changes="Decides whether the result has to name its sources, be tried out, or be repeatable by others.", options=(
          ("none", "Good judgment is enough"), ("sources", "Name the sources"), ("tested", "Show that it was tried"), ("repeat", "Others must be able to repeat it"))),
    Q("asking", "collaboration", "choice", "When may EIC ask you something?", "Questions", other=False, effect=NOW, test="test_how_often_it_asks_is_up_to_the_user",
      changes="Sets how much an answer has to matter before EIC asks.", options=(
          ("matters", "Only when it would change the result"), ("often", "Also about smaller things"), ("never", "Never, carry on and tell me what you assumed"))),
    Q("standards", "quality", "text", "Which standards does your work have to meet?", "Standards"),
    Q("language", "accessibility", "text", "Which language should results be in?", "Language", effect=NOW, test="test_each_setting_that_shapes_the_result_does",
      changes="EIC plans the result in this language."),
    Q("present", "accessibility", "many", "How do you need things presented?", "Presented", options=(
        ("reader", "Works with a screen reader"), ("large", "Large text"), ("contrast", "High contrast"), ("captions", "Captions or text for sound"),
        ("short", "Short pieces"), ("motion", "No motion"))),
    Q("forbid", "authority", "items", "What may EIC never do?", "Never", effect=NOW, test="test_what_is_forbidden_holds_for_every_request",
      changes="Holds as a hard rule for every request."),
    Q("effort", "resources", "scale", "How long may EIC work on it?", "Working time", effect=NOW, test="test_the_working_time_is_what_the_owner_set",
      changes="The most time one run may take. It ends sooner when it is done. Not set means 2 minutes.",
      options=("30 seconds", "2 minutes", "5 minutes", "15 minutes", "1 hour")),
    Q("memory", "privacy", "choice", "May EIC keep what it learns from this?", "Learning", other=False, effect=NOW, test="test_it_learns_only_when_allowed",
      changes="Decides whether a method found here is kept for later work in the same project. Not sure counts as no.",
      options=(("yes", "Yes, for this project"), ("no", "No, forget it afterwards"))),
    Q("detail", "communication", "choice", "How much should EIC tell you?", "Detail", other=False, effect=NOW, test="test_the_report_is_as_long_as_the_owner_wants",
      changes="Sets how much of the result is shown. Everything is always saved.",
      options=(("short", "Just the outcome"), ("some", "The outcome and what changed"), ("full", "Everything, with the checks"))),
    Q("words", "communication", "choice", "How should EIC explain things?", "Wording", options=(
        ("plain", "In everyday words"), ("mine", "In the terms of my own field"), ("exact", "In exact technical terms"))),
    Q("know", "knowledge", "text", "What do you know well?", "You know well", "New ideas can then be explained through it.",
      example="Emergency nursing"),
)
# What each of these changes. The first group moves the reading or the rehearsal, the second is a line that a result has to
# speak to and that a draft is checked for (terms.py). EIC does not write texts itself, so what it does with an answer is to
# say what the result must have, and to say what a draft still lacks.
MOVES = dict(
    want="EIC reads the outcome, the reason, the receiver, the dates and the rules from it.",
    outcome="Decides what EIC expects the result to be used for, and so what it needs.",
    swap="When your reason points to another outcome than the one you asked for, EIC names it and you decide. No turns that off.",
    new="The result has to show where its ways have worked, or what is new in it.",
    since="Decides where EIC says to look first for the cause.",
    ahead="The forecast has to reach that far and say how sure it is.",
    trigger="Moves what comes first in the result, such as what helps right now.",
    served="Tells EIC who the result is really for when you name no receiver.",
    speed="Quick means fewer extras and less testing. Lasting means more upkeep and trials.",
    price="The result has to name its cost, or how well it performs.",
    simple="Simple leaves only the parts that matter most. Capable lets more in.",
    field="Shows EIC which sides of reality to look at, and which of your habits of work belong here.",
    touches="Makes the harm or trouble that goes with it likelier in the rehearsal.",
    setting="Makes what happens in such a place likelier in the rehearsal, such as a lost connection.",
    scale="Many people at once makes a rush likelier in the rehearsal.",
    fragile="A mistake weighs more, and the result has to say what protects them.",
    bound="The result has to show that it keeps to it.",
    undo="What cannot be undone gets a second look and a safe way out sooner.",
    private="The result has to say who may see it. EIC's own runs send nothing out, whatever you choose.",
    review="The result has to say when it is looked at again.",
    grasp="Sets the order in which things are explained to you.",
    tone="Goes with every result that is for you.",
    present="Goes with every result that is for you.",
    words="Goes with every result that is for you.",
    about="EIC reads the request together with it.",
    asker="Shows EIC which of your habits of work belong to this request.",
    role="Shows EIC which of your habits of work belong to a request.",
    duties="Shows EIC which of your habits of work belong to a request.",
    workplace="Shows EIC which of your habits of work belong to a request.",
    know="Shows EIC which of your habits of work belong to a request.",
)
LINES = dict(
    options="Each option has to be weighed in the result.",
    wrong="The result has to answer it, and EIC takes it as how things are now.",
    now="EIC takes it as how things are now, and the result is held against it.",
    threat="The result has to show how it is prevented.",
    learner="The result has to start from them.",
    against="The result has to say what would show it wrong.",
    sides="Every side has to have its say in the result.",
    change="The result has to lead there.",
    where="The result has to fit the laws and customs there.",
    safe="The result has to do this when it is unsure.",
    money="The result has to stay within it.",
    means="The result has to work with it.",
    tried="The result has to stay away from it.",
    reject="The result has to stay away from it.",
    judge="The result has to go past them, for requests that belong to your work.",
    standards="The result has to meet them, for requests that belong to your work.",
    ambitions="Weighed for requests that belong to your work.",
    equipment="The result can use it, for requests that belong to your work.",
)
SHOWN_BY = dict(want="test_reason_receiver_date_and_rules_come_with_the_words_they_rest_on", swap="test_a_reason_that_is_trouble_names_another_route",
                **{k: "test_a_habit_of_work_counts_in_its_field_and_not_for_a_birthday" for k in ("role", "duties", "workplace", "know", "asker")})
QUESTIONS = tuple(replace(q, effect=NOW, changes=(MOVES | LINES)[q.id], test=SHOWN_BY.get(q.id, "test_an_answer_in_words_is_a_line_the_result_is_held_against" if q.id in LINES else "test_every_option_changes_something"))
                  if q.id in MOVES or q.id in LINES else q for q in QUESTIONS)
BY_ID = {q.id: q for q in QUESTIONS}
SECONDS = (30, 120, 300, 900, 3600)          # what the steps of `effort` stand for
