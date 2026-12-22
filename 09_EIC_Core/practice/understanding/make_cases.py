"""The practice and held-back requests for the understanding mechanism, written by the engineer (an AI) before the reader was.

`develop` was used while building. `held` was scored after the reader was finished and is not to be tuned on. Neither is
an outside test: one author wrote the requests, the labels and the reader.

Labels: kind of message, outcome wanted, deadline said or not, a rule said or not, a reason said or not, who receives it said
or not, and the dimensions of reality a careful reader would look at first (any two of these found among EIC's first five count).
"""
import json
from pathlib import Path

HELD = [
 ("Can you find out why our greenhouse tomatoes keep splitting after heavy rain? I need to know before we replant on March 3.", "ask", "explain", 1, 0, 0, 0, "Biological Environmental Temporal"),
 ("Write a one-page letter to my landlord asking to fix the boiler, because my mother is 82 and the flat drops to 12 degrees at night.", "instruct", "make", 0, 0, 1, 1, "Physical Legal Human Biological Safety"),
 ("No, I meant the second version, not the first.", "correct", None, 0, 0, 0, 0, ""),
 ("What if we let the drones charge each other in the air instead of landing?", "propose", "invent", 0, 0, 0, 0, "Physical Engineering Technological Spatial"),
 ("Compare these three savings accounts and tell me which one is best for my daughter. The money must never be locked for more than a year.", "instruct", "decide", 0, 1, 0, 1, "Economic Temporal Mathematical"),
 ("Just so you know, the council approved the bridge budget yesterday.", "inform", None, 0, 0, 0, 0, "Economic Organizational Legal"),
 ("Predict how many patients will arrive at the emergency department next weekend so that we can schedule enough nurses.", "instruct", "predict", 0, 0, 1, 0, "Temporal Human Operational Biological Mathematical Resource"),
 ("How do I translate this contract into Portuguese without changing its legal meaning?", "ask", "plan", 0, 1, 0, 0, "Legal Cultural Informational"),
 ("Yes, go ahead with that.", "approve", None, 0, 0, 0, 0, ""),
 ("The login page crashes whenever someone uses an emoji in their password. Fix it by Friday.", "instruct", "fix", 1, 0, 0, 0, "Computational Technological Security Informational"),
 ("I've been wondering whether grief changes how people remember music.", "explore", "discover", 0, 0, 0, 0, "Psychological Cultural Scientific Human"),
 ("Design a playground for children in wheelchairs. It has to survive salt air and must not cost more than 90,000 euros.", "instruct", "make", 0, 1, 0, 1, "Physical Economic Human Environmental Engineering Safety Spatial Biological"),
 ("Is it safe to store lithium batteries in a wooden shed?", "ask", "answer", 0, 0, 0, 0, "Safety Physical Engineering Technological"),
 ("Reduce the time it takes to load our trucks, since drivers are quitting over the long shifts.", "instruct", "improve", 0, 0, 1, 0, "Temporal Operational Human Physical Organizational"),
 ("Prepare a lesson about volcanoes for ten-year-olds with no reading homework.", "instruct", "make", 0, 1, 0, 1, "Informational Human Psychological Environmental Scientific"),
 ("Our two clubs both claim the field on Sundays. Help us reach an agreement everyone can live with.", "instruct", "agree", 0, 0, 0, 0, "Social Temporal Spatial Organizational"),
 ("Should I take the job in Oslo or stay near my parents?", "ask", "decide", 0, 0, 0, 0, "Social Spatial Economic Human"),
 ("Stop the irrigation pump tonight if the tank falls below 20 percent.", "instruct", "run", 1, 0, 0, 0, "Physical Temporal Resource Engineering Technological Environmental"),
 ("Invent a way to purify water with nothing but sunlight and waste plastic, so villages without power can use it.", "instruct", "invent", 0, 1, 1, 0, "Physical Environmental Scientific Resource Engineering"),
 ("Actually the deadline moved to June 12.", "correct", None, 1, 0, 0, 0, "Temporal"),
 ("Teach me enough statistics to read medical papers. I'm a paramedic.", "instruct", "learn", 0, 0, 0, 1, "Mathematical Scientific Informational Biological Human"),
 ("How can we keep teenagers from vaping at school without punishing them?", "ask", "prevent", 0, 1, 0, 0, "Psychological Social Biological Human Organizational"),
 ("I think the museum should lend its duplicates to small towns.", "propose", None, 0, 0, 0, 0, "Cultural Social Organizational Spatial"),
 ("Draft the evacuation plan for the hospital for the fire marshal by next Tuesday. Nobody on a ventilator may be moved by elevator.", "instruct", "plan", 1, 1, 0, 1, "Safety Biological Spatial Temporal Legal Operational"),
 ("What does \"dew point\" mean?", "ask", "answer", 0, 0, 0, 0, "Physical Environmental Scientific Informational"),
 ("Make our checkout faster but never store the card number.", "instruct", "improve", 0, 1, 0, 0, "Security Computational Economic Temporal Technological"),
 ("My tractor won't start in the cold. It was fine until I changed the filter.", "inform", "fix", 0, 0, 0, 0, "Physical Causal Engineering Technological Environmental Historical"),
 ("Let's explore how a city could run on tidal power.", "explore", "discover", 0, 0, 0, 0, "Physical Environmental Engineering Resource Systemic"),
 ("Give the nurses a checklist for hanging blood that works when the scanner is down.", "instruct", "make", 0, 0, 0, 1, "Safety Biological Technological Operational Human"),
 ("Prove or disprove that every even number above two is the sum of two primes.", "instruct", "discover", 0, 0, 0, 0, "Mathematical"),
]
DEVELOP = [
 ("Find a way for two clinics to share one ultrasound machine without double bookings, even when the network is down.", "instruct", "invent", 0, 1, 0, 0, "Temporal Technological Operational Biological Organizational"),
 ("Why does bread go stale faster in the fridge?", "ask", "explain", 0, 0, 0, 0, "Physical Biological Scientific"),
 ("Write release notes for the engineers. Keep them under 200 words.", "instruct", "make", 0, 1, 0, 1, "Informational Technological"),
 ("Not that file, the other one.", "correct", None, 0, 0, 0, 0, ""),
 ("FYI, the supplier raised prices by 8 percent.", "inform", None, 0, 0, 0, 0, "Economic"),
 ("We could rent out the roof for solar panels.", "propose", None, 0, 0, 0, 0, "Economic Physical Engineering Technological"),
 ("Fix the leak under the sink before the guests arrive tonight.", "instruct", "fix", 1, 0, 0, 0, "Physical Temporal Engineering"),
 ("Which of these two vaccines should we stock, given that our freezer only reaches minus 20?", "ask", "decide", 0, 0, 1, 0, "Biological Physical Technological Resource"),
 ("Forecast next year's rainfall for the farmers' cooperative so they can choose their crops.", "instruct", "predict", 0, 0, 1, 1, "Environmental Biological Temporal"),
 ("Plan a funeral that respects both Hindu and Catholic customs.", "instruct", "plan", 0, 1, 0, 0, "Cultural Social"),
 ("Cut the energy use of the data center by a third. Uptime must stay above 99.9 percent.", "instruct", "improve", 0, 1, 0, 0, "Physical Computational Technological Resource Mathematical"),
 ("I wonder if octopuses dream.", "explore", "discover", 0, 0, 0, 0, "Biological Psychological"),
 ("How can I prevent falls in the nursing home bathroom?", "ask", "prevent", 0, 0, 0, 0, "Safety Biological Physical Spatial Human"),
 ("Sounds good, do it.", "approve", None, 0, 0, 0, 0, ""),
 ("Explain inflation to my grandmother, because she thinks the bank is stealing from her.", "instruct", "explain", 0, 0, 1, 1, "Economic Psychological Social Human"),
 ("Send the invoice to the client on the first of each month.", "instruct", "run", 1, 0, 0, 1, "Economic Temporal Operational"),
 ("Is it legal to record phone calls in Texas?", "ask", "answer", 0, 0, 0, 0, "Legal Social Technological"),
 ("Teach the volunteers to use the defibrillator by Saturday.", "instruct", "learn", 1, 0, 0, 1, "Biological Safety Temporal Human"),
 ("Actually, use kilograms.", "correct", None, 0, 0, 0, 0, "Physical Mathematical"),
 ("Build an app that helps blind people cross the street. It should never tell anyone to walk when a car is coming.", "instruct", "make", 0, 1, 0, 0, "Safety Technological Biological Human Spatial Computational"),
 ("Help my brother and me agree on who keeps the house.", "instruct", "agree", 0, 0, 0, 0, "Social Economic Legal"),
 ("How much paint do I need for a wall of 4 by 3 meters?", "ask", "answer", 0, 0, 0, 0, "Physical Mathematical Spatial"),
 ("Investigate whether the new shift schedule causes more medication errors.", "instruct", "discover", 0, 0, 0, 0, "Safety Biological Causal Temporal Human Organizational"),
 ("Compose a lullaby in Welsh for my newborn niece.", "instruct", "make", 0, 0, 0, 1, "Cultural Human Psychological"),
 ("What if patients scored their own triage nurses?", "propose", None, 0, 0, 0, 0, "Social Biological Psychological Organizational"),
 ("The report is too long and too technical for the board. Shorten it.", "instruct", "improve", 0, 0, 1, 1, "Informational Organizational Psychological"),
]
FIELDS = ("text", "kind", "outcome", "deadline", "rule", "reason", "receiver", "dimensions")
if __name__ == "__main__":
    for name, rows in dict(held=HELD, develop=DEVELOP).items():
        Path(__file__).with_name(name + ".json").write_text(json.dumps([dict(zip(FIELDS, r)) for r in rows], indent=1, ensure_ascii=False) + "\n")
