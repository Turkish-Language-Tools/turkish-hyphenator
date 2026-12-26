#!/usr/bin/env python3
"""Test Turkish hyphenation pattern files using Liang's/libhyphen's algorithm."""

import argparse
import csv
import re
import sys
from collections import Counter
from pathlib import Path


def tr_lower(text):
    return text.replace("İ", "i").replace("I", "ı").lower()


def load_dic(path, strict=True):
    patterns = {}
    left_min = 2
    right_min = 2
    compound_left = None
    compound_right = None
    duplicates = []

    raw = Path(path).read_bytes()
    if strict:
        if raw.startswith(b"\xef\xbb\xbf"):
            raise ValueError(f"{path}: unexpected UTF-8 BOM")
        if b"\r\n" in raw:
            raise ValueError(f"{path}: unexpected CRLF line endings")

    text = raw.decode("utf-8")
    for lineno, line in enumerate(text.splitlines(), 1):
        if strict and line != line.rstrip(" \t"):
            raise ValueError(f"{path}:{lineno}: trailing whitespace")
        stripped = line.strip()
        if not stripped or stripped.startswith("%") or stripped == "UTF-8":
            continue
        if stripped.startswith("LEFTHYPHENMIN"):
            left_min = int(stripped.split()[1])
            continue
        if stripped.startswith("RIGHTHYPHENMIN"):
            right_min = int(stripped.split()[1])
            continue
        if stripped.startswith("COMPOUNDLEFTHYPHENMIN"):
            compound_left = int(stripped.split()[1])
            continue
        if stripped.startswith("COMPOUNDRIGHTHYPHENMIN"):
            compound_right = int(stripped.split()[1])
            continue

        letters = re.sub(r"[0-9]", "", stripped)
        digits = []
        i = 0
        while i < len(stripped):
            if stripped[i].isdigit():
                digits.append(int(stripped[i]))
                i += 2
            else:
                digits.append(0)
                i += 1
        if len(digits) == len(letters):
            digits.append(0)

        if letters in patterns:
            duplicates.append((lineno, stripped))
        patterns[letters] = digits

    return {
        "patterns": patterns,
        "left_min": left_min,
        "right_min": right_min,
        "compound_left": compound_left,
        "compound_right": compound_right,
        "duplicates": duplicates,
    }


def hyphenate(word, spec):
    w = "." + tr_lower(word) + "."
    vals = [0] * (len(w) + 1)
    patterns = spec["patterns"]
    n = len(w)
    for i in range(n):
        for j in range(i + 1, n + 1):
            sub = w[i:j]
            if sub in patterns:
                d = patterns[sub]
                for k, v in enumerate(d):
                    if v > vals[i + k]:
                        vals[i + k] = v

    lm = spec["left_min"]
    rm = spec["right_min"]
    out = []
    for p, ch in enumerate(word):
        if p >= lm and len(word) - p >= rm and (vals[p + 1] % 2 == 1):
            out.append("-")
        out.append(ch)
    return "".join(out)


def load_cases(path):
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def evaluate(cases, spec):
    passed = 0
    failures = []
    by_cat = Counter()
    pass_by_cat = Counter()
    for row in cases:
        cat = row["category"]
        by_cat[cat] += 1
        got = hyphenate(row["word"], spec)
        if got == row["expected"]:
            passed += 1
            pass_by_cat[cat] += 1
        else:
            failures.append((row["word"], row["expected"], got, cat, row.get("note", "")))
    return passed, failures, by_cat, pass_by_cat


def main():
    parser = argparse.ArgumentParser(description="Validate Turkish hyphenation patterns")
    parser.add_argument("--cases", type=Path, required=True)
    parser.add_argument("--candidate", type=Path, required=True)
    parser.add_argument("--baseline", type=Path, default=None)
    args = parser.parse_args()

    cases = load_cases(args.cases)
    cand = load_dic(args.candidate)
    if cand["duplicates"]:
        print(f"ERROR: duplicate patterns in {args.candidate}: {cand['duplicates']}")
        return 1

    c_pass, c_fail, by_cat, c_by_cat = evaluate(cases, cand)
    print(
        f"Candidate: {args.candidate} "
        f"({len(cand['patterns'])} patterns, LEFT={cand['left_min']}, RIGHT={cand['right_min']})"
    )
    print(f"  Result: {c_pass}/{len(cases)} passed ({100.0 * c_pass / len(cases):.1f}%)")

    if args.baseline and args.baseline.exists():
        base = load_dic(args.baseline, strict=False)
        b_pass, b_fail, _, b_by_cat = evaluate(cases, base)
        print(
            f"Baseline:  {args.baseline} "
            f"({len(base['patterns'])} patterns, LEFT={base['left_min']}, RIGHT={base['right_min']})"
        )
        print(f"  Result: {b_pass}/{len(cases)} passed ({100.0 * b_pass / len(cases):.1f}%)")
        print("\nBy category (baseline -> candidate):")
        for cat in sorted(by_cat):
            total = by_cat[cat]
            print(f"  {cat:15s} {b_by_cat[cat]:3d}/{total:<3d} -> {c_by_cat[cat]:3d}/{total:<3d}")

    if c_fail:
        print("\nFAILURES:")
        for word, exp, got, cat, note in c_fail:
            print(f"  [{cat}] {word}: expected {exp}, got {got}  ({note})")
        return 1

    print("\nAll hyphenation test cases passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
