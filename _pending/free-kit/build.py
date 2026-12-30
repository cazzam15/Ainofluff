"""Build the free family downloads in /free.

    python3 -I _pending/free-kit/build.py

Bank holidays: https://www.gov.uk/bank-holidays.json, saved 30 December 2026.
Clock changes: https://www.gov.uk/when-do-the-clocks-change, checked 30 December 2026.
Other days are worked out from the date of Easter or are fixed dates.
"""
import calendar, html, json, subprocess, tempfile
from collections import defaultdict
from datetime import date, timedelta
from pathlib import Path

KIT = Path(__file__).resolve().parent
ROOT = KIT.parent.parent
OUT = ROOT / "free"
YEAR = 2027
FONTS = (ROOT / "_hero-video/fonts").as_uri()

BASE = f"""
@font-face{{font-family:Inter;src:url({FONTS}/Inter-Variable.ttf);font-weight:100 900}}
@font-face{{font-family:SG;src:url({FONTS}/SpaceGrotesk-Variable.ttf);font-weight:300 700}}
*{{box-sizing:border-box;margin:0;padding:0}}
body{{font:10.5pt/1.45 Inter,sans-serif;color:#2C2C2A}}
h1,h2,h3{{font-family:SG;color:#0F1117;line-height:1.1}}
.page{{break-after:page;display:flex;flex-direction:column;position:relative}}
.page:last-child{{break-after:auto}}
.foot{{font-size:8pt;color:#5F5E58;display:flex;justify-content:space-between;margin-top:3mm}}
.foot b{{color:#0F1117}}
"""


def easter(y):
    a, b, c = y % 19, y // 100, y % 100
    d, e = b // 4, b % 4
    g = (8 * b + 13) // 25
    h = (19 * a + b - d - g + 15) % 30
    i, k = c // 4, c % 4
    l = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l) // 451
    n = h + l - 7 * m + 114
    return date(y, n // 31, n % 31 + 1)


def days():
    feed = json.loads((KIT / "bank-holidays-govuk-2026-12-30.json").read_text())
    where = defaultdict(set)
    for nation, data in feed.items():
        for ev in data["events"]:
            d = date.fromisoformat(ev["date"])
            if d.year == YEAR:
                sub = ev["notes"] == "Substitute day"
                where[(d, ev["title"], sub)].add(nation)
    label = {
        frozenset(["scotland", "england-and-wales", "northern-ireland"]): "UK",
        frozenset(["england-and-wales", "northern-ireland"]): "Eng, Wales, NI",
        frozenset(["england-and-wales"]): "Eng, Wales",
        frozenset(["scotland"]): "Scotland",
        frozenset(["northern-ireland"]): "NI",
    }
    out = defaultdict(list)
    short = {"Battle of the Boyne (Orangemen’s Day)": "Orangemen’s Day",
             "Early May bank holiday": "Early May holiday",
             "Spring bank holiday": "Spring holiday", "Summer bank holiday": "Summer holiday"}
    for (d, title, sub), nations in sorted(where.items()):
        name = short.get(title, title)
        out[d].append(("bank", f"{name}{' (day off)' if sub else ''}", label[frozenset(nations)]))
    e = easter(YEAR)
    assert any(t == "Good Friday" and d == e - timedelta(2) for (d, t, _) in where)
    june1 = date(YEAR, 6, 1)
    fathers = june1 + timedelta((6 - june1.weekday()) % 7 + 14)
    for d, n in [(date(YEAR, 1, 25), "Burns Night"), (e - timedelta(47), "Pancake Day"),
                 (date(YEAR, 2, 14), "Valentine’s Day"), (e - timedelta(21), "Mother’s Day"),
                 (date(YEAR, 3, 28), "Clocks go forward"), (e, "Easter Sunday"),
                 (fathers, "Father’s Day"), (date(YEAR, 10, 31), "Clocks go back"),
                 (date(YEAR, 10, 31), "Halloween"), (date(YEAR, 11, 5), "Bonfire Night"),
                 (date(YEAR, 12, 24), "Christmas Eve"), (date(YEAR, 12, 25), "Christmas Day"),
                 (date(YEAR, 12, 26), "Boxing Day"), (date(YEAR, 12, 31), "New Year’s Eve")]:
        out[d].append(("day", n, ""))
    return out


def calendar_html():
    ev = days()
    cal = calendar.Calendar(0)
    css = BASE + """
@page{size:A4 landscape;margin:9mm}
.page{height:191mm}
.year h1{font-size:34pt;letter-spacing:-.03em}.year .sub{margin:1.5mm 0 5mm}
.minis{display:grid;grid-template-columns:repeat(4,1fr);gap:4mm 8mm;flex:1}
.mini h3{font-size:11.5pt;margin-bottom:1mm;color:#0B6B4E}
.mini table{width:100%;border-collapse:collapse;font-size:10pt;text-align:center;font-variant-numeric:tabular-nums}
.mini th{font-weight:500;color:#5F5E58}.mini td{height:5.9mm}
.mini .b span{display:inline-block;min-width:6mm;border:1px solid #1D9E75;border-radius:2mm;font-weight:700}
.head{display:flex;align-items:baseline;justify-content:space-between;margin-bottom:3mm}
.head h1{font-size:30pt;letter-spacing:-.03em}.head span{font:600 16pt SG;color:#0B6B4E}
.grid{flex:1;width:100%;border-collapse:collapse;table-layout:fixed}
.grid th{font:600 9.5pt SG;text-align:left;padding:1mm 2mm;border-bottom:1.6pt solid #1D9E75;height:7mm}
.grid{border-right:.7pt solid #B9B7AD}
.grid td{border:.7pt solid #B9B7AD;vertical-align:top;padding:1mm 1.6mm}
.grid .out{background:#F1EFE8}
.grid .n{font:600 12pt SG;color:#0F1117}
.grid p{font-size:8.6pt;line-height:1.25;margin-top:.5mm}
.grid .bank{font-weight:600;color:#085041}.grid .bank i{font-style:normal;font-weight:400;display:block;color:#3F4A45}
.notes{border:.7pt solid #B9B7AD;border-radius:2mm;height:19mm;margin-top:3mm;padding:1.5mm 2.5mm;font-size:8.5pt;color:#5F5E58}
"""
    p = ['<section class="page year"><h1>2027 family calendar</h1><p class="sub">Outlined dates are bank holidays '
         'somewhere in the UK. The month pages show which nations get the day.</p><div class="minis">']
    for m in range(1, 13):
        rows = ""
        for wk in cal.monthdatescalendar(YEAR, m):
            rows += "<tr>" + "".join(
                "<td></td>" if d.month != m else
                f'<td{" class=b" if any(k == "bank" for k, _, _ in ev.get(d, [])) else ""}><span>{d.day}</span></td>'
                for d in wk) + "</tr>"
        p.append(f'<div class="mini"><h3>{calendar.month_name[m]}</h3><table><tr>'
                 + "".join(f"<th>{x}</th>" for x in "MTWTFSS") + f"</tr>{rows}</table></div>")
    foot = ('<div class="foot"><span>{}</span><span>Free from <b>ainofluff.co.uk</b></span></div>')
    p.append("</div>" + foot.format("Bank holidays from GOV.UK, checked 30 December 2026. School holidays vary, so add your council’s dates.") + "</section>")
    for m in range(1, 13):
        weeks = cal.monthdatescalendar(YEAR, m)
        rows = ""
        for wk in weeks:
            rows += f'<tr style="height:{134 / len(weeks):.2f}mm">'
            for d in wk:
                if d.month != m:
                    rows += '<td class="out"></td>'
                    continue
                notes = "".join(f'<p class="{k}">{html.escape(n)}{f"<i>{w}</i>" if w else ""}</p>' for k, n, w in ev.get(d, []))
                rows += f'<td><span class="n">{d.day}</span>{notes}</td>'
            rows += "</tr>"
        p.append(f'<section class="page"><div class="head"><h1>{calendar.month_name[m]}</h1><span>{YEAR}</span></div>'
                 '<table class="grid"><thead><tr>' + "".join(f"<th>{x}</th>" for x in calendar.day_name)
                 + f"</tr></thead><tbody>{rows}</tbody></table>"
                 '<div class="notes">Birthdays, school dates and things to remember</div>'
                 + foot.format("NI = Northern Ireland. “Day off” marks a weekday given in place of a weekend bank holiday.") + "</section>")
    return f"<!doctype html><html lang=en-GB><meta charset=utf-8><title>2027 UK family calendar</title><style>{css}</style>{''.join(p)}</html>"


PROMPT = """Plan 7 family dinners for next week, Monday to Sunday.
People: [2 adults, 2 children aged 8 and 12]
Allergies and foods to avoid: [none]
Meals we like: [spaghetti bolognese, fajitas, fish fingers]
Busy nights that need a 20-minute meal: [Tuesday and Thursday]
Food to use up: [half a bag of carrots, 4 eggs]
Weekly dinner budget: [£50]
Use ingredients from an ordinary UK supermarket. Use leftovers once.
Give me a table with the day, the meal and the cooking time. Then write one shopping list grouped by fruit and veg, meat and fish, dairy, cupboard and freezer, with amounts.
Mark any price as an estimate. Ask me if anything is unclear."""


def planner_html():
    css = BASE + """
@page{size:A4 portrait;margin:11mm}
.page{height:274mm}
h1{font-size:27pt;letter-spacing:-.03em}.sub{margin:1.5mm 0 4mm}
.wk{float:right;font-size:10pt;margin-top:4mm}
table{width:100%;border-collapse:collapse;flex:1;table-layout:fixed;border-right:.7pt solid #B9B7AD}
th{font:600 10pt SG;text-align:left;padding:1.5mm 2mm;border-bottom:1.6pt solid #1D9E75;height:8mm}
td{border:.7pt solid #B9B7AD;padding:2mm;vertical-align:top}
td:first-child,th:first-child{width:27mm;font:600 11pt SG}
.lists{display:grid;grid-template-columns:1fr 1fr;gap:5mm 7mm;flex:1}
.list{display:flex;flex-direction:column}.list h2{font-size:12.5pt;border-bottom:1.6pt solid #1D9E75;padding-bottom:1.2mm}
.ln{flex:1;border-bottom:.7pt solid #B9B7AD;display:flex;align-items:flex-end;padding-bottom:1.2mm}
.ln::before{content:"";width:3.6mm;height:3.6mm;border:.9pt solid #5F5E58;border-radius:.8mm}
ol{padding-left:6mm}li{margin-bottom:2.2mm;padding-left:1mm}
.prompt{border:1.2pt solid #1D9E75;border-radius:3mm;padding:5mm 6mm;margin:4mm 0 7mm;white-space:pre-line;line-height:1.65}
h2{font-size:15pt;margin-bottom:2.5mm}ul{padding-left:5mm}
.fill{flex:1}
"""
    foot = '<div class="foot"><span>{}</span><span>Free from <b>ainofluff.co.uk</b></span></div>'
    days_ = "".join(f"<tr><td>{d}</td><td></td><td></td><td></td></tr>" for d in calendar.day_name)
    lists = "".join(f'<div class="list"><h2>{n}</h2>' + '<div class="ln"></div>' * 9 + "</div>"
                    for n in ["Fruit and veg", "Meat and fish", "Dairy and eggs", "Cupboard", "Freezer", "Bread, snacks and other"])
    return f"""<!doctype html><html lang=en-GB><meta charset=utf-8><title>Weekly meal planner and shopping list</title><style>{css}</style>
<section class="page"><div><span class="wk">Week starting ______________</span><h1>Our meals this week</h1></div>
<p class="sub">Fill in the busy nights first, then give those nights the quickest meals.</p>
<table><thead><tr><th>Day</th><th>Lunch</th><th>Dinner</th><th>Who’s out, and when</th></tr></thead><tbody>{days_}</tbody></table>
{foot.format("Page 1 of 3")}</section>
<section class="page"><h1>Shopping list</h1><p class="sub">Check the cupboards and freezer before you write anything down.</p>
<div class="lists">{lists}</div>{foot.format("Page 2 of 3")}</section>
<section class="page"><h1>Let AI draft the week</h1>
<p class="sub">Free versions of ChatGPT, Claude and Gemini can all do this. You stay in charge of the menu.</p>
<h2>How to do it</h2><ol><li>Type the prompt below into the app. A copy you can fill in on your phone is on the free page at ainofluff.co.uk.</li>
<li>Change the parts in [brackets] to suit your family.</li><li>Swap any meal you don’t fancy. Try: “Change Wednesday to something with chicken.”</li>
<li>Copy the meals you want onto page 1 and the shopping onto page 2.</li></ol>
<h2 style="margin-top:5mm">The prompt</h2><div class="prompt" style="margin-top:0">{html.escape(PROMPT)}</div>
<h2>Check before you cook</h2><ul><li>AI can miss an allergen. Read every food label yourself, and don’t rely on AI for a serious allergy.</li>
<li>Follow the cooking times on the packet.</li><li>Prices are guesses until you see them in the shop.</li>
<li>Leave out names, addresses and medical details.</li></ul><div class="fill"></div>{foot.format("Page 3 of 3")}</section></html>"""


KID_RULES = [
    "I ask a grown-up before I try a new AI app.",
    "I keep my full name, school, address, phone number and passwords out of it.",
    "I ask before I share a photo of anyone, including me.",
    "For homework, I ask AI to explain. I write the answer in my own words.",
    "I check important facts somewhere else, because AI gets things wrong.",
    "I talk to someone I trust about my worries. AI is a computer program.",
    "If AI says something upsetting or strange, I stop and show a grown-up.",
]
ADULT_RULES = [
    "I check the age limit and settings before I say yes to an app.",
    "I listen first. Nobody gets into trouble for telling me.",
    "I follow the privacy and photo rules too.",
]


def rules_html():
    css = BASE + """
@page{size:A4 portrait;margin:11mm}
.page{height:274mm}
h1{font-size:31pt;letter-spacing:-.03em}.sub{margin:1.5mm 0 5mm;font-size:11.5pt}
h2{font-size:14pt;margin:0 0 1.5mm}
.rule{display:flex;gap:4mm;align-items:center;font-size:12.5pt;line-height:1.3;padding:2.5mm 0;border-bottom:.7pt solid #B9B7AD}
.rule::before{content:"";flex:none;width:6mm;height:6mm;border:1.2pt solid #1D9E75;border-radius:1.5mm}
.own{color:#5F5E58;font-size:10pt;height:11.5mm}
.sec{margin-bottom:5.5mm}
table{width:100%;border-collapse:collapse;table-layout:fixed}
th{font:600 10pt SG;text-align:left;padding:1mm 2mm;border-bottom:1.6pt solid #1D9E75}
td{border:.7pt solid #B9B7AD;height:9mm}
.help{background:#E4F4EC;border-radius:3mm;padding:3.5mm 5mm;font-size:10.5pt}
.sign{display:grid;grid-template-columns:1fr 1fr;gap:4mm 8mm;flex:1;align-content:end}
.sign div{border-bottom:.9pt solid #5F5E58;height:9mm;font-size:9pt;color:#5F5E58}
"""
    li = lambda rs: "".join(f'<div class="rule">{html.escape(x)}</div>' for x in rs)
    return f"""<!doctype html><html lang=en-GB><meta charset=utf-8><title>Our family AI rules</title><style>{css}</style>
<section class="page"><h1>Our family AI rules</h1>
<p class="sub">Read each one together, change what doesn’t suit you, and tick what you agree.</p>
<div class="sec"><h2>Kids and teens</h2>{li(KID_RULES)}</div>
<div class="sec"><h2>Grown-ups</h2>{li(ADULT_RULES)}<div class="rule own">Our own rule:</div></div>
<div class="sec"><h2>AI apps we’ve agreed on</h2><table><thead><tr><th>App</th><th>Who can use it</th><th>When and where</th></tr></thead>
<tbody>{"<tr><td></td><td></td><td></td></tr>" * 3}</tbody></table></div>
<p class="help"><b>Need to talk?</b> Under-19s in the UK can call Childline free on <b>0800 1111</b>. In an emergency, call 999.</p>
<div class="sign"><div>Signed</div><div>Signed</div><div>Signed</div><div>We’ll look at this again on</div></div>
<div class="foot"><span>You can print this page as often as you like.</span><span>Free from <b>ainofluff.co.uk</b></span></div></section></html>"""


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    jobs = []
    tmp = Path(tempfile.mkdtemp())
    for name, src in [("2027-uk-family-calendar", calendar_html()), ("weekly-meal-planner", planner_html()),
                      ("family-ai-rules", rules_html())]:
        f = tmp / f"{name}.html"
        f.write_text(src, encoding="utf8")
        jobs.append(subprocess.Popen(["chromium", "--headless", "--disable-gpu", f"--user-data-dir={tmp / name}",
                                      "--allow-file-access-from-files", "--no-pdf-header-footer",
                                      f"--print-to-pdf={OUT / (name + '.pdf')}", f.as_uri()],
                                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL))
    assert all(j.wait(60) == 0 for j in jobs)
    print("built", [p.name for p in OUT.glob("*.pdf")])
