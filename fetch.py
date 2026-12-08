import requests, json, re, datetime

GROUP = "БОМ21НГД"
URL = "https://dvgupstimetable.ru/api/schedule"
END = {"08:05":"09:35","09:50":"11:20","11:35":"13:05","13:35":"15:05","15:15":"16:45","16:55":"18:25"}

now = datetime.datetime.now()
monday = now - datetime.timedelta(days=now.weekday())  # неделя всегда с понедельника

r = requests.post(URL, json={"group": GROUP, "date": monday.strftime("%Y-%m-%d")},
                  headers={"User-Agent":"Mozilla/5.0","Content-Type":"application/json"}, timeout=30)
r.raise_for_status()
week = r.json().get("schedule", [])

out = []
for day in week:
    lessons = []
    for l in day:
        t = l.get("number","")[:5]
        m = re.match(r"^\((.+?)\)\s*(.*)$", l.get("name",""))
        typ, subj = (m.group(1), m.group(2)) if m else ("Занятие", l.get("name",""))
        lessons.append({"s":t, "e":END.get(t,t), "subj":subj, "type":typ,
                        "teacher":l.get("teacher",""), "room":l.get("classroom","")})
    out.append(lessons)
while len(out) < 7: out.append([])

data = {"updated": now.strftime("%d.%m.%Y %H:%M"), "week": out[:7]}
with open("data.js","w",encoding="utf-8") as f:
    f.write("window.SCHEDULE=" + json.dumps(data, ensure_ascii=False) + ";\n")
print("OK, запрошен понедельник:", monday.strftime("%d.%m.%Y"), "| дней с парами:", sum(1 for d in out if d))
NAMES = ["ПН","ВТ","СР","ЧТ","ПТ","СБ","ВС"]
ti = now.weekday()
lines = ["БОМ21НГД · " + NAMES[ti] + " " + now.strftime("%d.%m")]
day = out[ti] if ti < len(out) else []
if not day:
    lines.append("Сегодня пар нет")
for l in day:
    lines.append(l["s"] + "  " + l["subj"][:26] + "  " + l["room"])
with open("widget.txt","w",encoding="utf-8") as f:
    f.write("<br>".join(lines))
for i in range(5):
    with open("widget%d.txt" % i, "w", encoding="utf-8") as f:
        f.write(lines[i] if i < len(lines) else "")
print("widget.txt готов")
