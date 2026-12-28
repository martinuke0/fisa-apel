.PHONY: test run

test:
	@PYTHONPATH=src python -m unittest discover -s tests

run:
	@PYTHONPATH=src python -m fisa_apel examples/sample.json
