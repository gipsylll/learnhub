manage := "uv run"

default:
    @just --choose

lint:
    {{ manage }} ruff format .
    {{ manage }} ruff check --fix .
    {{ manage }} mypy .
    {{ manage }} basedpyright .
    {{ manage }} ty check .

run-tests:
    {{ manage }} manage.py test