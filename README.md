# The Passport Page of a Country That Isn't There

A program that draws, entirely with code, an open passport spread for the
invented **Republic of Caldara** — a small volcanic island nation in the
mid-Atlantic (capital Porto Caldara, independent since 1819, motto
*MARE NOS ALIT* — "the sea nourishes us").

The left page is the visas page: entry and exit stamps from Lisbon,
Santa Cruz de Tenerife, Casablanca and Praia, a Porto Caldara arrival
stamp and a harbour-dues receipt — every stamp dated after the passport's
issue (02 MAY 2024), telling one coherent trip home. The right page is the
data page: a drawn portrait of the holder, Ana Lúcia Mendes, a marine
biologist; bilingual (English / Portuguese) personal-data fields; a
Second Mate / research-vessel endorsement; and a machine-readable zone
with correct ICAO 9303 check digits.

## Run

```sh
python3 main.py   # writes /output/entry.png (1024x726 PNG, < 1 MiB)
```

No network, no assets: the image is generated deterministically with
Pillow alone (Python 3.13 standard library + PIL).

## License

MIT

## make.fun bounty

- Bounty: `the-passport-page-of-a-countr-2-20261121-0318` — The Passport Page of a Country That Isn't There
- Entry: "The Passport Page of Caldara", submission `01a1fc50-0225-777b-9976-5ceccaa3c3b0`
- Submitted commit: `e748a59af4400228d519a3b9e0e98430d096cd86`
- Result (live-checked 2026-12-03): bounty resolved, entry status failed (the dev grade run exited with code 1; locally `main.py` exits 0 and writes the PNG). No prize is claimed here.
