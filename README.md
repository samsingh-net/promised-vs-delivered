# Promised vs Delivered

Did the AI data centers open when they were promised? This site takes 26 of them and shows what was said, what happened and the sources.

**[Open it](https://promisedvsdelivered.samsingh.net/)** · [![tests](https://github.com/samsingh-net/promised-vs-delivered/actions/workflows/tests.yml/badge.svg)](https://github.com/samsingh-net/promised-vs-delivered/actions/workflows/tests.yml)

![26 buildings: 6 opened on time, 6 opened late, 10 are not there yet, 4 were dropped or paused](src/share.png)

## Result

Checked December 30, 2026:

| Opened on time | Opened late | Not there yet | Dropped or paused |
|---|---|---|---|
| 6 | 6 | 10 | 4 |

Six of the ten that are not there yet had until December 31, 2026, so the counts can change. The next check is in early January 2027.

## How each one was judged

The first public date counts, and later dates do not replace it. A delay is counted from the end of the period promised: "mid-2026" gets until July 31. The full rules are on [How I checked](https://promisedvsdelivered.samsingh.net/how).

The list holds the promises I could find. It is not a sample, so 6 of 26 is not a rate for the industry. Claude, an AI model, searched for the promises and read the sources. Every row links to them.

## Run it

You need Python 3 and nothing else.

```
python3 src/build.py
python3 -m http.server -d site
```

Then open http://localhost:8000. To add or change a promise, edit `src/data.py` and build again. The build stops if the counts no longer match the text on the page, so change the counts in the check inside `build.py` and any sentence that uses them.

To run the checks (dates, sources, counts, and that the saved site matches the data):

```
python3 -m unittest discover -s tests
```

The data is also a spreadsheet file: [`site/promises.csv`](site/promises.csv).

## How it was made

Made by [Sam Singh](https://samsingh.net/) with a lot of AI help: Claude did the searching and reading and wrote most of the code under my direction. No person has checked every reading against its source, which is why every row links to it.

## License and credits

- The code is under the [MIT license](LICENSE).
- Some opening dates are estimates from [Epoch AI's data on AI data centers](https://epoch.ai/data/ai-data-centers), used under CC BY 4.0. Each is marked in its row.
- The font is [Outfit](https://github.com/Outfitio/Outfit-Fonts), under the SIL Open Font License (`src/OUTFIT-LICENSE.txt`).
