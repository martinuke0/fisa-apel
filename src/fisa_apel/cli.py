import json
import sys
from pathlib import Path

from fisa_apel.core import load_config, run

REQUIRED = ("owner", "monthly_bill", "shade", "has_pv", "wants_battery", "when", "roof")


def _fail(message: str) -> int:
    sys.stderr.write(json.dumps({"error": message}, ensure_ascii=False) + "\n")
    return 2


def main(argv=None) -> int:
    import argparse

    parser = argparse.ArgumentParser(prog="fisa-apel")
    parser.add_argument("input", nargs="?", default="-")
    parser.add_argument("--config")
    args = parser.parse_args(argv)
    if args.input == "-":
        raw = sys.stdin.read()
    else:
        path = Path(args.input)
        if not path.is_file():
            return _fail(f"Fișierul nu există: {args.input}")
        try:
            raw = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            return _fail("Fișierul nu este text UTF-8.")
        except OSError as exc:
            return _fail(f"Nu pot citi fișierul: {exc.strerror or exc}")
    try:
        payload = json.loads(raw)
    except json.JSONDecodeError as exc:
        return _fail(f"JSON invalid: {exc.msg}")
    if not isinstance(payload, dict):
        return _fail("JSON-ul trebuie să fie un obiect cu câmpurile cerute.")
    missing = [key for key in REQUIRED if key not in payload or payload[key] is None]
    if missing:
        return _fail("Lipsesc câmpurile obligatorii: " + ", ".join(missing))
    result = run(payload, load_config(args.config))
    json.dump(result, sys.stdout, ensure_ascii=False, indent=2)
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
