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
