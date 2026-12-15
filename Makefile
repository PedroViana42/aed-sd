run-emissor:
	python emissor.py

run-receptor:
	python receptor.py

demo:
	python demo.py

test:
	python -m unittest discover -s tests -v

benchmark:
	python tests/benchmark_streaming.py
