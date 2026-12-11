.PHONY: test lint format check api ui
test:   ; uv run pytest
lint:   ; uv run ruff check .
format: ; uv run ruff format .
check:  lint test
api:    ; uv run uvicorn app.api:app --reload
ui:     ; uv run streamlit run ui/streamlit_app.py
