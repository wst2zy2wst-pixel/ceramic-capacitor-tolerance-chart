"""Calculate nominal capacitor tolerance limits. Python standard library only."""
import argparse
from decimal import Decimal, InvalidOperation, localcontext
import json
from pathlib import Path
import re


TABLE = json.loads(Path(__file__).with_name("tolerances.json").read_text(encoding="utf-8"),
                   parse_float=Decimal)
PF_PER_UNIT = {"pf": 1, "nf": 1000, "uf": 1000000}


def limits(value, unit, letter):
    """Return (minimum, maximum) as Decimals in the supplied unit."""
    key = str(unit).strip().lower().replace("µ", "u").replace("μ", "u")
    code = str(letter).strip().upper()
    if key not in PF_PER_UNIT:
        raise ValueError("unit must be pF, nF or uF")
    if code not in TABLE:
        raise ValueError("choose a tolerance letter from " + ", ".join(TABLE))
    try:
        nominal = Decimal(str(value))
    except InvalidOperation as exc:
        raise ValueError("invalid nominal capacitance") from exc
    if not nominal.is_finite() or not Decimal("1e-12") <= nominal <= Decimal("1e12"):
        raise ValueError("nominal value must be between 1e-12 and 1e12 in the selected unit")
    rule = TABLE[code]
    with localcontext() as ctx:
        ctx.prec = max(40, len(nominal.as_tuple().digits) + 20)
        step = nominal / 100 if rule["unit"] == "%" else Decimal(1) / PF_PER_UNIT[key]
        lower = nominal + rule["lower"] * step
        upper = nominal + rule["upper"] * step
        return max(Decimal(0), lower), upper


def from_marking(marking):
    """Read a three- or four-digit marking with a required tolerance suffix, in pF."""
    match = re.fullmatch(r"([0-9]{2,3})([0-9])([a-zA-Z])", str(marking).strip())
    if not match:
        raise ValueError("expected three or four digits followed by a letter, e.g. 104K")
    digits, last, letter = match.groups()
    exponent = int(last)
    if exponent >= 8:
        exponent -= 10
    nominal = Decimal(digits + "e" + str(exponent))
    low, high = limits(nominal, "pF", letter)
    return nominal, low, high


def _plain(number):
    text = format(number, "f")
    return text.rstrip("0").rstrip(".") if "." in text else text


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", nargs="+", help="104K or 100 nF K")
    parser.add_argument("--json", action="store_true", help="write exact decimal strings as JSON")
    args = parser.parse_args()
    try:
        if len(args.input) == 1:
            marking = args.input[0].strip()
            nominal, low, high = from_marking(marking)
            unit, code = "pF", marking[-1]
        elif len(args.input) == 3:
            value, unit, code = args.input
            low, high = limits(value, unit, code)
            nominal = Decimal(value)
        else:
            parser.error("use a marking (104K) or three fields (100 nF K)")
    except ValueError as exc:
        parser.error(str(exc))
    code = code.strip().upper()
    unit = unit.strip().replace("µ", "u").replace("μ", "u").lower()[0] + "F"
    if args.json:
        print(json.dumps(dict(nominal=_plain(nominal), unit=unit, code=code,
                              minimum=_plain(low), maximum=_plain(high))))
    else:
        print(f"{_plain(nominal)} {unit} ({code}): {_plain(low)} to {_plain(high)} {unit}")


if __name__ == "__main__":
    main()
