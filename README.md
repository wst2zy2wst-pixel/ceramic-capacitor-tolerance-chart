**[Live capacitor calculator](https://capacitorcode.com/) · [Tolerance letter guide](https://capacitorcode.com/guides/capacitor-tolerance-letters/) · [Printable capacitance chart (PDF)](https://capacitorcode.com/capacitor-chart.pdf)**

# Ceramic capacitor tolerance chart

A ceramic capacitor marked **104K** has a nominal capacitance of **100 nF** under the convention used here. The K suffix allows ±10%, giving a range of **90 to 110 nF**. A 104Z part has the same nominal value but an asymmetric range of **80 to 180 nF**.

Use the [JSON table](tolerances.json) on its own or calculate limits offline with [tolerance.py](tolerance.py). Python 3.9+ is sufficient. No packages or network access are needed.

## Letter lookup

| Code | Lower offset | Upper offset | Example nominal | Minimum | Maximum |
| --- | ---: | ---: | ---: | ---: | ---: |
| B | −0.1 pF | +0.1 pF | 4.7 pF | 4.6 pF | 4.8 pF |
| C | −0.25 pF | +0.25 pF | 4.7 pF | 4.45 pF | 4.95 pF |
| D | −0.5 pF | +0.5 pF | 4.7 pF | 4.2 pF | 5.2 pF |
| F | −1% | +1% | 100 nF | 99 nF | 101 nF |
| G | −2% | +2% | 100 nF | 98 nF | 102 nF |
| J | −5% | +5% | 100 nF | 95 nF | 105 nF |
| K | −10% | +10% | 100 nF | 90 nF | 110 nF |
| M | −20% | +20% | 100 nF | 80 nF | 120 nF |
| Z | −20% | +80% | 100 nF | 80 nF | 180 nF |

Both JSON offsets are signed. For a percentage, multiply the nominal value by `1 + offset / 100` for each endpoint. For a pF offset, convert it to the nominal unit and add it directly. The calculator floors a negative minimum at zero.

## Command line

Keep the Python script and JSON file in the same directory. Pass a marking, or enter the nominal value, unit and tolerance letter separately.

```sh
python3 tolerance.py 104K
python3 tolerance.py 100 nF K
python3 tolerance.py 4.7 pF C
python3 tolerance.py 0.1 uF Z --json
```

The first two commands return the same limits in different units. Markings produce pF. Explicit values retain the chosen unit. JSON output uses decimal strings to preserve precision.

```json
{"nominal": "0.1", "unit": "uF", "code": "Z", "minimum": "0.08", "maximum": "0.18"}
```

## Python

```python
from tolerance import from_marking, limits

minimum, maximum = limits("4.7", "pF", "C")
print(minimum, maximum)  # 4.45 4.95
nominal, low, high = from_marking("1002F")
assert (nominal, low, high) == (10000, 9900, 10100)  # pF
```

Both functions return Python Decimal values and raise ValueError for invalid inputs. Accepted units are pF, nF and µF (uF also works). Explicit nominal values range from 1e-12 to 1e12 in the selected unit.

A marking must contain three or four digits followed by a supported letter. The last digit gives the power of ten in pF, with 8 and 9 interpreted as −2 and −1. A marking without a tolerance letter, such as `104`, does not specify the limits. Use the [capacitor code calculator](https://github.com/wst2zy2wst-pixel/capacitor-code-calculator) for nominal values alone.

## Scope and verification

Check the manufacturer's datasheet for the specific series and marking scheme. These limits describe the stated capacitance tolerance. They do not predict changes from temperature, DC bias or aging. A dielectric designation such as X7R is a different field.

The letter conventions are documented in the [KYOCERA AVX multilayer ceramic capacitor cross-reference guide, page 8](https://kyocera-avx.com/docs/techinfo/CrossReferenceGuides/mlcxref.pdf#page=8). Availability varies by series.

Run `python3 -m unittest -v` to check all nine letters, the two multiplier exceptions, unit conversions, invalid input and CLI output.

The [MIT license](LICENSE) covers the code and data in this repository. Linked sites, their implementations and third-party documents are outside its scope.
