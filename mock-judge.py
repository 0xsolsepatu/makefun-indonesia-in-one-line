#!/usr/bin/env python3
"""Mock-judge the candidate lines head-to-head with Gemini, using the
published judge brief from the competition verbatim. Round robin, one call
per pair, order alternated. Records verdict + margin per pair."""
import json, subprocess, sys

CANDS = {
"A": "Stand barefoot on a black-sand beach in Bali as the sun drops into the Indian Ocean, salt on your lips and warm sate in your hands \u2014 then try to remember why you ever planned to go home.",
"B": "At 4 a.m. on Mount Bromo, the sun spills gold across a sea of sand below a smoking crater \u2014 and in that one minute, you\u2019ll understand why 17,000 islands were never going to be enough for one trip.",
"C": "Watch dawn break over Borobudur as mist lifts off a thousand-year-old temple and the jungle wakes below \u2014 Indonesia is the morning you\u2019ll measure every other morning against.",
"D": "Eat rendang that simmered all day in a Padang warung, then swim with manta rays off Komodo \u2014 Indonesia fits a lifetime into one afternoon, and you\u2019ll spend the flight home planning your return.",
"E": "Climb through the clouds to a crater lake the colour of turquoise glass, then drink sweet kopi tubruk in a mountain village where nobody hurries \u2014 Indonesia slows you down, then speeds up your heart.",
"F": "Paddle a wooden boat through Raja Ampat at first light, when the water turns to glass and the reef glows below you \u2014 Indonesia is the last place on earth that still feels undiscovered.",
}

BRIEF = """You are make.fun's travel copy judge. Each entry is one line of at most 280 characters that promotes Indonesia to the world. The line should make someone who has never been to Indonesia want to book a ticket. You will be shown two lines, Entry A and Entry B. Pick the single line that would most make a first-time reader want to book a ticket to Indonesia.

Weigh them on these, most important first:
1. Is plainly a line promoting Indonesia to the world through its beaches, mountains, food, culture or people, and loses to any line on Indonesia.
2. Shows one concrete thing a reader can see, taste, hear or stand in, rather than a stack of adjectives and slogans.
3. Leaves the reader wanting to book a ticket now: it makes the country feel close, possible and worth the flight.
4. Says the most in few words, with every word carrying weight and no filler that could be cut without loss.
5. Sounds like it came from someone who has been there, fresh rather than a phrase every travel advert already uses.

Vividness means a picture the reader can see, taste or hear, not a list of adjectives. Length for its own sake does not count.

Two lines are almost never equally persuasive to a reader who has never been there. Go through the criteria in order, find the first one where they differ, and let that decide unless a later one differs by much more.

Compare the two against those criteria, pick the one that meets them better with no tie, and answer with a short reason, a verdict naming A or B, and a margin from 1 (by a hair) to 5 (overwhelmingly better).

Entry A: {a}
Entry B: {b}
"""

def ask(a_text, b_text):
    prompt = BRIEF.format(a=a_text, b=b_text)
    r = subprocess.run(
        ["python3", "/home/hatch/workspace/custom-connectors/custom.gemini/bin/gemini.py",
         "ask", "--model", "gemini-3.5-flash-lite", "--prompt", prompt],
        capture_output=True, text=True, timeout=120)
    if r.returncode != 0:
        return {"error": r.stderr[-500:]}
    try:
        data = json.loads(r.stdout)
        return {"text": data["candidates"][0]["content"]["parts"][0]["text"]}
    except Exception as e:
        return {"error": f"parse failed: {e}; raw={r.stdout[:500]}"}

pairs = [("A","B"),("A","C"),("A","D"),("A","E"),("A","F"),
         ("B","C"),("B","D"),("B","E"),("B","F"),
         ("C","D"),("C","E"),("C","F"),
         ("D","E"),("D","F"),
         ("E","F")]
results = {}
wins = {k: 0 for k in CANDS}
margins = {k: 0 for k in CANDS}
for i, (x, y) in enumerate(pairs):
    # alternate order to reduce label bias
    if i % 2 == 0:
        first, second = x, y
    else:
        first, second = y, x
    out = ask(CANDS[first], CANDS[second])
    txt = out.get("text", "") or out.get("error", "")
    results[f"{x}v{y}"] = {"order": f"{first} as A, {second} as B", "raw": txt}
    print(f"--- {x} vs {y} (A={first}, B={second}) ---", flush=True)
    print(txt, flush=True)
    # crude parse: look for "verdict" line naming A or B and a margin number
    import re
    m = re.search(r"[Vv]erdict[^A-B]*\b([AB])\b", txt)
    mg = re.search(r"[Mm]argin[^0-9]*([1-5])", txt)
    if m:
        winner = first if m.group(1) == "A" else second
        wins[winner] += 1
        if mg:
            margins[winner] += int(mg.group(1))
        print(f">>> parsed winner: {winner} margin {mg.group(1) if mg else '?'}", flush=True)
    else:
        print(">>> could not parse verdict", flush=True)

print("\n=== WINS ===")
for k in sorted(CANDS, key=lambda k: -wins[k]):
    print(f"{k}: {wins[k]} wins, margin sum {margins[k]}")
with open("/home/hatch/workspace/makefun-indonesia-one-line/mock-judge-results.json", "w") as f:
    json.dump({"results": results, "wins": wins, "margins": margins}, f, indent=2)
