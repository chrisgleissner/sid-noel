PYTHON ?= python3

.PHONY: install lint test coverage render preview package ci clean

install lint test coverage render preview package ci clean:
	./build.sh $@ --python $(PYTHON)
