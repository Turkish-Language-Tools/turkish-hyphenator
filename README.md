# Turkish Hyphenator

TDK-aligned Turkish hyphenation patterns (`hyph_tr_TR.dic`) for Hunspell/libhyphen and LibreOffice, generated deterministically by `tools/generate_hyph.py`.

## Layout

```text
.
├── hyph_tr_TR.dic                         # Built libhyphen pattern file
├── README_hyph_tr_TR.txt                  # Credits & license notice
├── tests/hyphenation_cases.tsv            # TDK hyphenation regression suite
├── tools/                                 # Pattern generator & test runner
├── upstream/hunspell-hyphenation-turkish/ # Original 2015 baseline snapshot
├── Makefile
└── LICENSE.md                             # MPL-2.0
```

## Build & Test

```sh
make build   # Deterministically regenerate hyph_tr_TR.dic
make test    # Run TDK hyphenation regression suite against baseline
```

## Reporting problems

Please report problems in the [extension repository](https://github.com/Turkish-Language-Tools/libreoffice-turkish-extension/issues/new/choose), which collects reports for all components.

## Licensing

- This repository and `hyph_tr_TR.dic`: **Mozilla Public License v2.0 (MPL-2.0)** (relicensed from GPL-3.0 with permission of the author on 23.12.2026) — see [LICENSE.md](LICENSE.md).
- Original TeX patterns are also available from CTAN under **LPPL**.
