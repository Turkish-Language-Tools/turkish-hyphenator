#!/usr/bin/env python3
"""Deterministically generate TDK-aligned Turkish libhyphen patterns (hyph_tr_TR.dic).

Fixes compared to the 2015 TeX hyph-tr.tex conversion:
  1. RIGHTHYPHENMIN / COMPOUNDRIGHTHYPHENMIN lowered from 3 to 2 per TDK rules
     (forbid single-letter orphans at line start or end; allow 2-letter syllables).
  2. Removed legacy 2e2cek. / e1c1 / ec2e1 / ece1k1 hack that broke -ecek words
     (e.g. gelecek -> ge-lecek instead of ge-le-cek).
  3. Removed trailing `2` from vowel-hiatus patterns (V3V2 -> V3V) so vowel-vowel-
     consonant sequences break cleanly (e.g. kooperatif -> ko-o-pe-ra-tif,
     saati -> sa-a-ti, teori -> te-o-ri, müdafaası -> mü-da-fa-a-sı).
  4. Removed tu4r4k1 / t2u1 / tu1r1 exception that broke words like turkuaz
     (turku-az instead of tur-ku-az).
  5. Added word-initial 3-consonant onset guards (.st4r, .sp4r, .sk4r, .sp4l,
     .sk4l, .şt4r) so loanwords do not split their onset (strateji -> stra-te-ji,
     stres -> stres).
  6. Protected ASCII (') and typographic (’) apostrophes so words never emit an
     orphan '-'- or split the preceding consonant onto the suffix (İstanbul'u ->
     İs-tan-bul'u, Türkiye'nin -> Tür-ki-ye'nin).
"""

import argparse
from pathlib import Path

VOWELS = ("a", "â", "e", "ı", "i", "î", "o", "ö", "u", "ü", "û")
CONSONANTS = (
    "b", "c", "ç", "d", "f", "g", "ğ", "h", "j", "k",
    "l", "m", "n", "p", "r", "s", "ş", "t", "v", "y", "z",
)
APOSTROPHES = ("'", "\u2019")

# Word-initial 3-consonant onsets in Turkish loanwords (no break between C2 and C3).
INITIAL_ONSET_CLUSTERS = (
    ".st4r",
    ".sp4r",
    ".sk4r",
    ".sp4l",
    ".sk4l",
    ".şt4r",
)

# -mtrak suffix rule (e.g., sarımtrak -> sa-rım-trak, yeşilimtrak -> ye-şi-lim-trak).
# Replaces legacy m1t4ra1k1 / m2t1r1 / mtr2a1 where m2t1r1 blocked the m-t break.
EXTRA_PATTERNS = (
    "m3t4ra",
)

HEADER = """UTF-8
LEFTHYPHENMIN 2
RIGHTHYPHENMIN 2
COMPOUNDLEFTHYPHENMIN 2
COMPOUNDRIGHTHYPHENMIN 2
%
% Turkish hyphenation dictionary (hyph_tr_TR.dic)
% Generated deterministically by tools/generate_hyph.py
%
% Original pattern algorithm: P. A. MacKay (Ottoman Texts Project, 1987).
% Modern Turkish rules: H. Turgut Uyar <uyar at itu.edu.tr>.
% Improvement initiative: S. Ekin Kocabas <kocabas at stanford.edu>.
% Pattern script: Mojca Miklavec (2008).
% Hunspell/libhyphen conversion: Muratcan Simsek (2015).
% TDK-alignment fixes: LibreOffice Turkish Language Tools (2026).
%
% License: MPL-2.0 (relicensed with the permission of the author from GPL-3.0,
%   23.12.2026). Original TeX patterns also available on CTAN under LPPL:
%   http://mirrors.ctan.org/language/hyph-utf8/tex/generic/hyph-utf8/patterns/tex/hyph-tr.tex)
%
"""


def build_patterns():
    patterns = []

    # 1. Base vowel rules: block break before vowel (2), allow break after vowel (1).
    for v in VOWELS:
        patterns.append(f"2{v}1")

    # 2. Base consonant rules: allow break before/after single consonant (V-CV).
    for c in CONSONANTS:
        patterns.append(f"1{c}1")

    # 3. Consonant pairs: break between two consonants (VC-CV / VCC-CV / VCCC-CV).
    for c1 in CONSONANTS:
        for c2 in CONSONANTS:
            patterns.append(f"2{c1}1{c2}1")

    # 4. Vowel hiatus pairs: allow break between adjacent vowels without blocking
    #    the break after the second vowel (fixes V-V-CV words like ko-o-pe-ra-tif).
    for v1 in VOWELS:
        for v2 in VOWELS:
            patterns.append(f"{v1}3{v2}")

    # 5. Word-initial 3-consonant onset guards for loanwords.
    patterns.extend(INITIAL_ONSET_CLUSTERS)

    # 6. Apostrophe guards (ASCII ' and typographic ’): prevent orphan apostrophes
    #    and keep the consonant before the apostrophe with its syllable.
    for ap in APOSTROPHES:
        patterns.append(f"2{ap}2")
        for c in CONSONANTS:
            patterns.append(f"2{c}{ap}")

    # 7. Special suffix patterns.
    patterns.extend(EXTRA_PATTERNS)

    # Deduplicate while preserving deterministic order.
    seen = set()
    unique = []
    for p in patterns:
        if p not in seen:
            seen.add(p)
            unique.append(p)
    return unique


def main():
    parser = argparse.ArgumentParser(description="Generate hyph_tr_TR.dic")
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("hyph_tr_TR.dic"),
        help="Destination path for hyph_tr_TR.dic",
    )
    args = parser.parse_args()

    patterns = build_patterns()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    content = HEADER + "\n".join(patterns) + "\n"
    with open(args.output, "w", encoding="utf-8", newline="\n") as f:
        f.write(content)
    print(f"Wrote {len(patterns)} patterns to {args.output}")


if __name__ == "__main__":
    main()
