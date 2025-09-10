PY=python
VENV=.venv

setup:
	$(PY) -m venv $(VENV)
	. $(VENV)/bin/activate && pip install -r requirements.txt

run-all:
	. $(VENV)/bin/activate && $(PY) run_audit.py rng --config configs/rng_config.json || true
	. $(VENV)/bin/activate && $(PY) run_audit.py sky --config configs/sky_config.json || true
	. $(VENV)/bin/activate && $(PY) run_audit.py metrology --config configs/metrology_config.json || true
	. $(VENV)/bin/activate && $(PY) run_audit.py glitches --config configs/glitch_config.json || true

clean:
	rm -rf reports
