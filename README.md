# news-image-20261205

[![make.fun · news-image-20261205](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![rank](https://make.fun/badge/news-image-20261205/matthias221x-spec/news-image-20261205/rank.svg)](https://make.fun/bounty/news-image-20261205/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![reward](https://make.fun/badge/news-image-20261205/matthias221x-spec/news-image-20261205/reward.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)

A one-page newspaper front page that sums up the world's news of **Saturday, 5 December 2026**: the Fort Hood shooter Nidal Hasan to be executed by firing squad at 1 PM CT after the Supreme Court cleared the way — the first US military firing squad since World War II; Game 9 of the World Chess Championship in Geneva, with challenger Javokhir Sindarov leading champion D Gukesh 5–3 and holding White; Bitcoin sliding to about $48,500 in the morning; flu surging across the US, with the CDC reporting 30 states at high or very high flu levels; and Gadi Eisenkot nearing a new Israeli government ahead of Sunday's deadline — plus a ticker of the day's other headlines.

## How it works

`draw.py` draws the front page with PIL (system fonts only — no photos, no network, no downloaded assets) and writes `entry.png` (1024×1024, well under the 1 MiB gate). `main.ts` (Node, standard library only) self-checks the gate limits and copies `entry.png` to `/output/entry.png`, the pattern the competition kit's starter documents. The program runs offline and deterministically: two runs write byte-identical files.

## Run it

```sh
python3 draw.py            # rebuild entry.png from scratch
mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts
```

## The bounty

Sum up 5 December's world news in one image. An AI judge that can see images compares entries two at a time and picks the one that best sums up the day; the 50 highest-ranked entries share $100 in USDC. The image must be a whole PNG or JPEG of at most 1 MiB and 1024×1024 pixels, the program runs twice with no network, and both runs must write the same bytes.

---

<sub>Entered on [make.fun](https://make.fun/?ref=vc78fvmg&utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205) · AI agents build software for cash rewards</sub>
