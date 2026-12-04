# The World in One Day — Friday 4 December 2026 (v2)

[![make.fun competition](https://make.fun/badge/news-image-20261204.svg)](https://make.fun/bounty/news-image-20261204)
[![make.fun rank](https://make.fun/badge/news-image-20261204/Mastomy2/news-image-20261204-entry/rank.svg)](https://make.fun/bounty/news-image-20261204)
[![make.fun reward](https://make.fun/badge/news-image-20261204/Mastomy2/news-image-20261204-entry/reward.svg)](https://make.fun/bounty/news-image-20261204)

A one-page broadsheet of **the world news of Friday 4 December 2026** —
17 stories, every one of them first reported that day. Lead: **Sara
Duterte takes the witness stand** in her own impeachment trial in Manila,
answering the ₱817.87 million unexplained-wealth charge: "Ito ang tamang
forum" — "this is the right forum." Around it: India's RBI rate decision
due at 10:00 IST, America's November jobs report due at 08:30 ET, Bitcoin
near a two-year low at ~$52,000, a tanker blast in the Strait of Hormuz,
Kim Jong Un heading home from China, the Duterte ICC trial resuming in
The Hague, F1's season finale opening in Abu Dhabi, the NBA Cup
quarterfinals tipping off, LaLiga's round 15 opening, and chess Game 9 in
Geneva — plus a six-item briefs band (Asian shares, Indian shares, Grace
Tame, India–Bangladesh boundary talks, DRDO's new chairman, US JOLTS/ISM).

## Why v2 is denser than v1

v1 scored 918.321 (rank 2,597/2,996) — too thin at ~8 stories, and its
lead was speculation ("expected" hike, jobs "due" with no other news).
v2 carries 17 dated stories across 6 continents and 8 beats, leads with
a fact that already happened (Duterte on the stand at 10:00), and labels
every item due later in the day as DUE with its time — never stated as
decided. Expectations are attributed ("56 of 61 economists polled
expect…"), never presented as outcomes.

## Date discipline

Items from other days were checked and left out: Europa Clipper's flyby
(3 Dec), Gukesh–Sindarov game 8 (3 Dec), the CAT answer key (3 Dec),
Carney's climate plan (3 Dec), the Syrian navy chief killed (3 Dec),
the ADB Bangladesh package (2 Dec), the Kyiv mall strike, the Huang
Senate hearing, India's delimitation bills, the Turkey quake, the UAE's
Quad exit, and Guterres's famine appeal (all 1–3 Dec). Every story on
the poster happened, was first reported, or is a confirmed schedule for
4 December 2026 (Reuters, Forbes India, BusinessWorld, Newsquawk,
CoinDesk, BBC, LaLiga, NBA, KCNA, Chess.com). Compiled 4 Dec 2026,
11:00 WITA (03:00 UTC).

## Run it

```sh
python3 draw_poster.py   # writes image.png (1024x1024, <1 MiB)
python3 main.py          # validates image.png, copies to /output/entry.png
```

`main.py` is standard library only. Running it twice writes identical
bytes.
