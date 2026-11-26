# AGENTS.md

Guide for agents working on Marketing Creator. Add a section per area as conventions emerge — do not pad sections
with content that is not established yet.

## What this project is

A Python application that writes marketing copy with a local LLM served by Ollama: ad headlines, slogans, product
descriptions and social posts from typed product facts or a product photo, for one product, a campaign of variants or
a whole catalogue, with automatic quality checks. A Typer CLI and a Gradio web app share one `Creator` class. It is a
team project for a university course on large language models, aimed at grade 4.0 (no chat, no RAG).

Read [README.md](README.md) first — it documents the architecture and the commands used day to day.

## Language

**Code, names, comments, the README and `docs/*.md` are English.** The course report in `docs/report/` is Polish, and
so are the Polish sample products in `data/`.

## Comments

Every code file starts with one multi-line block comment (a module docstring in Python) that says what the file does
and why it looks the way it does. There are no other comments in the code; CLI help texts live in the `HELP` tables.

## Results

Every number in the README, the report and `examples/` comes from a real run. After changing a prompt, a limit or a
check, run `marketer batch` and `python scripts/parameter_experiment.py` again and update the numbers, or say clearly
that they are from an older run.

## Before finishing

- [ ] `ruff check .` and `ruff format --check .` pass.
- [ ] `pytest` passes (no Ollama needed).
- [ ] `docker compose -f .tools/docker/docker-compose.yml build` succeeds.
- [ ] No `.env`, models or `out/` committed.
