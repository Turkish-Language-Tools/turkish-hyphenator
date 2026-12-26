PYTHON ?= $(shell command -v python3 >/dev/null 2>&1 && python3 -c "print('ok')" >/dev/null 2>&1 && echo python3 || echo /Library/Developer/CommandLineTools/usr/bin/python3)

.PHONY: all build test

all: build test

build:
	$(PYTHON) tools/generate_hyph.py --output hyph_tr_TR.dic

test: build
	$(PYTHON) tools/test_hyphenation.py \
		--cases tests/hyphenation_cases.tsv \
		--candidate hyph_tr_TR.dic \
		--baseline upstream/hunspell-hyphenation-turkish/hyph_tr.dic
