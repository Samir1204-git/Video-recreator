.PHONY: install run clean test

install:
	python3 -m pip install -e .

run:
	python3 run.py $(VIDEO)

clean:
	rm -rf output/ build/ dist/ *.egg-info
	find . -type d -name __pycache__ -exec rm -rf {} +

test:
	python3 -m compileall src run.py
