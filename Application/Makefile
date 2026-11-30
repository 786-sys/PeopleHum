.PHONY: run test eval clean

run:
	cd backend && python -m app

test:
	cd backend && python -m pytest -q tests

eval:
	python eval/run_eval.py

clean:
	rm -f data/game.db data/turns.jsonl
	rm -rf backend/.pytest_cache backend/app/__pycache__ backend/tests/__pycache__ eval/__pycache__
