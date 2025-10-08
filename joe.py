import requests
from dateutil import parser
from collections import defaultdict
from datetime import datetime, date, timedelta
import csv
from icalendar import Calendar, Event

from config import BEARER_TOKEN, API_URL, TIMELONN

headers = {
    "Authorization": f"Bearer {BEARER_TOKEN}",
    "Accept": "application/json"
}

response = requests.get(API_URL, headers=headers)

if response.status_code == 200:
    data = response.json()
    shifts = data.get("data", [])

    vakter = []
    lønningsperioder = defaultdict(float)  # summert lønn per lønningsperiode

    for shift in shifts:
        planned = shift.get("planned_period", {})
        start = parser.isoparse(planned.get("from"))
        end = parser.isoparse(planned.get("to"))
        workplace = shift.get("workplace", {}).get("name", "Ukjent")
        varighet = (end - start).total_seconds() / 3600  # timer
        inntjening = varighet * TIMELONN

        # Beregn hvilken lønningsperiode vakten tilhører
        dag = start.day
        if dag >= 20:
            lønn_start = date(start.year, start.month, 20)
            if start.month == 12:
                lønn_slutt = date(start.year + 1, 1, 19)
            else:
                lønn_slutt = date(start.year, start.month + 1, 19)
        else:
            if start.month == 1:
                lønn_start = date(start.year - 1, 12, 20)
            else:
                lønn_start = date(start.year, start.month - 1, 20)
            lønn_slutt = date(start.year, start.month, 19)

        periode_key = f"{lønn_start} til {lønn_slutt}"
        lønningsperioder[periode_key] += inntjening

        vakter.append({
            "dato": start.date(),
            "start": start.time(),
            "slutt": end.time(),
            "sted": workplace,
            "varighet": round(varighet, 2),
            "inntjening": round(inntjening, 2),
            "lønningsperiode": periode_key
        })

    # Sorter vaktene etter dato
    vakter.sort(key=lambda x: x["dato"])

    # Skriv til CSV
    with open("mine_skift.csv", "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["Dato", "Start", "Slutt", "Sted", "Timer", "Inntjening (kr)", "Lønningsperiode"])
        for v in vakter:
            writer.writerow([v['dato'], v['start'], v['slutt'], v['sted'], v['varighet'], v['inntjening'], v['lønningsperiode']])

    # Print strukturert
    print(f"{'Dato':<12} {'Start':<10} {'Slutt':<10} {'Sted':<25} {'Timer':<6} {'Inntjening (kr)':<15} {'Lønningsperiode'}")
    print("-" * 100)
    for v in vakter:
        print(f"{v['dato']:<12} {v['start']:<10} {v['slutt']:<10} {v['sted']:<25} {v['varighet']:<6} {v['inntjening']:<15} {v['lønningsperiode']}")

    # Totalsum per lønningsperiode (sortert kronologisk)
    print("\n✅ Totalsum per lønningsperiode:")
    for periode in sorted(lønningsperioder.keys(), key=lambda x: parser.parse(x.split(" til ")[0])):
        total = lønningsperioder[periode]
        print(f"{periode}: {round(total,2)} kr")

        # Opprett kalender
    cal = Calendar()
    cal.add('prodid', '-//Mine vakter//mxm.dk//')
    cal.add('version', '2.0')

    for v in vakter:
        event = Event()
        start_dt = datetime.combine(v['dato'], v['start'])
        end_dt = datetime.combine(v['dato'], v['slutt'])
        
        event.add('summary', f"Vakt på {v['sted']} - tjener {v['inntjening']} kr")
        event.add('dtstart', start_dt)
        event.add('dtend', end_dt)
        event.add('description', f"Varighet: {v['varighet']} timer\nLønningsperiode: {v['lønningsperiode']}")
        
        cal.add_component(event)

    # Skriv til .ics-fil
    with open('mine_vakter.ics', 'wb') as f:
        f.write(cal.to_ical())

    print("✅ Kalenderfil 'mine_vakter.ics' laget. Kan importeres i Google Calendar.")

    
else:
    print("❌ Feil:", response.status_code, response.text)
