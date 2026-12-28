import json
from pathlib import Path


def load_config(explicit=None):
    candidates = []
    if explicit:
        candidates.append(Path(explicit))
    candidates.append(Path.cwd() / "config" / "default.json")
    candidates.append(Path(__file__).resolve().parents[2] / "config" / "default.json")
    for path in candidates:
        if path.is_file():
            return json.loads(path.read_text(encoding="utf-8"))
    raise SystemExit("Lipsește config/default.json")

def run(data, config):
    bill = float(data.get("monthly_bill") or 0)
    if not data.get("owner"):
        return _band("nu", "Nu te deplasa", "Nu e proprietarul. Fără el nu semnezi dosarul și nu intri în curte cu scara.", "Cere numărul proprietarului. Închide apelul politicos.")
    if data.get("roof") == "eternit":
        return _band("nu", "Acoperiș din eternit", "Nu călca pe el și nu prinde șine. E risc de șantier, nu un detaliu.", "Spune clar că trebuie schimbat acoperișul înainte de panouri.")
    if data.get("has_pv") and data.get("wants_battery"):
        return _band("mergi", "Are deja panouri, vrea baterie", "Nu e un lead de kit nou. E o modernizare: verifică dacă invertorul e hibrid.", "Întreabă marca invertorului înainte de drum. Dacă e doar on-grid, oferta e de înlocuire, nu de «mai punem o baterie».")
    if data.get("has_pv"):
        return _band("whatsapp", "Are deja sistem", "Greu de vândut un al doilea kit. Merită doar dacă factura a rămas mare.", "Trimite un mesaj scurt: verificare de producție sau baterie. Nu bloca o dimineață.")
    if bill < config["min_monthly_bill"] and not data.get("wants_battery"):
        return _band("whatsapp", "Factură prea mică pentru un drum", "Sub pragul din config, recuperarea e lungă și clientul se răzgândește.", "Răspunde pe WhatsApp cu o cifră orientativă. Mergi doar dacă e pe traseu.")
    if data.get("shade") == "high":
        nxt = "Cere 3 poze: sud, est, vest, la prânz. Apoi decizi dacă mergi." if bill >= config["shade_visit_bill"] else "Nu merge încă. Cere pozele și o factură."
        return _band("whatsapp", "Umbră multă", "Fără poze la prânz, nu promite producție. Drumul se justifică doar la factură mare.", nxt)
    if data.get("when") == "looking" and bill < config["looking_max_bill"]:
        return _band("whatsapp", "Se uită, nu cumpără", "Politicos, dar nu-ți umple calendarul cu vizite de curiozitate.", "Trimite oferta orientativă și întreabă când vrea montajul, nu «ce părere are».")
    return _band("mergi", "Merită vizita", "Proprietar, factură care justifică sistemul, umbră care nu omoară producția.", "Programează 20 de minute. Ia factura, o poză la tablou și una la acoperișul sud.")


def _band(band, title, line, nxt):
    return {"band": band, "title": title, "line": line, "next": nxt}
