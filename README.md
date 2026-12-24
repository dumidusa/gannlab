# gannlab

Free, open source software for W. D. Gann's methods: planetary timing, birth charts and the Square of Nine, in one app.

![The app showing Moon cycles for February 2026](docs/app.png)

- **12 timing tools:** Moon declination, void of course, aspects, nodes, stations, Ascendant times and more
- **Astrology chart:** standard symbols, Placidus houses, degrees, retrogrades and aspect lines
- **Birth charts:** four common gold charts included, or enter your own, shown as a double wheel
- **Square of Nine:** exact levels for gold, crypto, indexes and forex
- **Study:** test any tool on your own price file
- **Export:** CSV and Excel, with times in your time zone

Planet positions come from NASA JPL's DE421 ephemeris, read with [Skyfield](https://rhodesmill.org/skyfield/).

> This is a research and learning project. It calculates times and price levels. It does not give trading advice or buy and sell signals, and [our own test on gold](#what-the-study-found) found no trading edge.

## Why I built it

I use a Mac, and I couldn't find good free astrology software for it. Every time I wanted to check a chart, I had to start a virtual machine and use a Windows program. It was slow and boring, so I wrote my own.

I built the first version in early 2026 and forgot to upload it. In December 2026 I rebuilt it with AI help as one clean app, with fixes and tests. It opens in your browser, so you don't need a virtual machine.

## Screenshots

**Birth chart:** moving planets against a gold birth chart

![Birth chart times for February 2026 as a double wheel](docs/birth-chart.png)

**Square of Nine:** levels around a price

![Square of Nine levels around 4,500](docs/square-of-nine.png)

## Install

Python 3.10 or newer.

```bash
git clone https://github.com/YOUR-USERNAME/gannlab.git
cd gannlab
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -e ".[app]"
gannlab app
```

The app opens in your browser and runs only on your computer. The first run downloads the NASA file `de421.bsp` (about 17 MB). If you already have it, put it in a folder named `data`.

## Tools

| Name | What it finds |
|---|---|
| `declination` | The Moon farthest north or south, and crossing the equator |
| `parallels` | The Moon at the same declination as a planet, or the mirror one |
| `void-moon` | Void of course periods, marked Trending, Range or Exhaustion |
| `moon-cycles` | The Moon 0, 90, 180 and 270 degrees ahead of each planet |
| `moon-signs` | The Moon entering a new sign |
| `nodes` | The Moon at 0, 90 and 180 degrees to its true node |
| `stations` | Planets that stop and turn around |
| `aspects` | Exact angles between moving bodies |
| `birth-chart` | Moving bodies against a birth chart, with four common gold charts included |
| `asc-points` | The Ascendant at 0, 45, 90 ... 315 degrees |
| `asc-signs` | The Ascendant entering a new sign |
| `asc-moon` | The Ascendant together with the Moon, or opposite it |

## Command line

```bash
# Exact times, shown in New York time
gannlab events declination --from 2026-02-01 --to 2026-03-01

# Birth chart times, saved for Excel (needs: pip install -e ".[excel]")
gannlab events birth-chart --birth "US gold futures start, 1974" --from 2026-02-01 --to 2026-03-01 --out feb.xlsx

# Square of Nine levels around a price
gannlab square 4500
gannlab square 1.1052 --scale 10000 --digits 5

# Test every tool on a price file from MetaTrader or TradingView
gannlab study gold_m5.csv --file-zone Europe/Athens

# Add the events to each candle, for your own research
gannlab label gold_m5.csv --tools void-moon nodes --out labelled.csv
```

## Square of Nine

One full turn on the square adds 2 to the square root of the price:

```
level = (sqrt(price) + degrees / 180) ** 2
```

So the distance between levels depends on the price. At 4,500, a full turn is 272 points. At 2,000 it is 183.

## How the study works

Prices turn often, so any list of times will sit close to many turns. To be fair, the study does this:

1. It finds the exact times of a tool and measures the price around each one.
2. It moves the whole list by a random number of days, 400 times, and measures those lists the same way.
3. It reports how often the random lists did as well as the real one. That number is `p`.

When you test many things, some look special by luck. About 1 in 20 checks will have a `p` under 0.05 with no real effect, so the study also tells you how many to expect.

The tests include a check with a real, planted effect, to prove that the study can find one.

## What the study found

Gold, 5-minute candles, January 2007 to August 2026, 1.16 million candles. "Turned" means the high or low of the 12 hours around the event was within 30 minutes of it.

| Tool | Events | Turned, real times | Turned, random times | p |
|---|---:|---:|---:|---:|
| `declination` | 452 | 13.5% | 12.4% | 0.22 |
| `parallels` | 2,332 | 12.7% | 12.3% | 0.27 |
| `void-moon` | 1,366 | 14.6% | 12.3% | 0.01 |
| `moon-cycles` | 2,614 | 12.3% | 12.2% | 0.45 |
| `moon-signs` | 1,352 | 12.9% | 12.3% | 0.22 |
| `nodes` | 468 | 13.0% | 12.5% | 0.37 |
| `stations` | 151 | 17.9% | 12.8% | 0.04 |
| `aspects` | 10,806 | 12.4% | 12.4% | 0.40 |
| `birth-chart` | 16,779 | 12.2% | 12.4% | 0.76 |
| `asc-points` | 25,134 | 12.6% | 12.4% | 0.12 |
| `asc-signs` | 37,616 | 12.2% | 12.4% | 0.85 |
| `asc-moon` | 6,050 | 12.4% | 12.4% | 0.51 |

Counting all three measures: 3 of 36 checks look special. Luck alone gives about 2. So there is no evidence here that these times matter. The void of course result was the most interesting one. An earlier version of this test, run on EUR/USD, GBP/USD, USD/CHF, silver and Bitcoin, did not show it again.

The price data came from [EPSOFT/Database-Currency-Pair](https://github.com/EPSOFT/Database-Currency-Pair) (Dukascopy, to April 2017) and [sherwynjoel/xauusd-historical-data](https://github.com/sherwynjoel/xauusd-historical-data). It is not included here.

## Project layout

```
src/gannlab/
  sky.py          positions, houses and exact crossings (the only file that uses the astronomy library)
  tools/          one file per family of timing tools
  square9.py      Square of Nine levels
  prices.py       reads MetaTrader and TradingView files
  study.py        tests the tools against random times
  cli.py          the gannlab command
  web/            the local app
tests/
```

Planet positions were compared with the Swiss Ephemeris library in its built-in Moshier mode, and agree to about 3 arcseconds. The true node agrees to about 1 arcminute.

## Tests

```bash
pip install -e ".[dev]"
pytest
```

## Limits

- Dates from 1901 to 2049.
- The Ascendant is not available above 66 degrees latitude.
- The study needs candles of 30 minutes or less.

## License

MIT. Positions come from [Skyfield](https://rhodesmill.org/skyfield/) and NASA's DE421.
