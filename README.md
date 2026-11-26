# Marketing Creator LLM

> ✍️ **Marketing copy from a local LLM** - ad headlines, slogans, product descriptions and social posts from typed product facts or a product photo, for one product, a campaign of variants or a whole catalogue, with automatic quality checks and no paid API

A Python application for a small online shop that needs copy fast. You give it a product (name, features, audience, a keyword) or just a photo of it, choose the formats, a brand voice (**formal**, **casual** or **playful**) and the language (**Polish** or **English**), and a local model writes the copy. Every piece is checked automatically: length limits of its format, the required keyword, phrases the shop must never use ("best in the world", "guaranteed success"…), the language and, for posts, the hashtags. A whole CSV catalogue becomes a CSV, a Markdown catalogue, a report and a chart in one run.

Everything runs locally: `qwen2.5:7b` writes, `gemma3:4b` looks at product photos, both served by Ollama. It is a team project for the *Introduction to Large Language Models* course at the University of Rzeszów, aimed at grade **4.0**, so the README maps every feature to the grading thresholds and every number below comes from a real run.

![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)
![Ollama](https://img.shields.io/badge/Ollama-0.32-000000?logo=ollama&logoColor=white)
![Qwen](https://img.shields.io/badge/Qwen2.5-7B-615CED)
![Gemma](https://img.shields.io/badge/Gemma3-4B-4285F4)
![Gradio](https://img.shields.io/badge/Gradio-6.32-F97316?logo=gradio&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?logo=docker&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green)

---

## 🎯 Key Features

- 📝 **Four formats, three voices, two languages** — ad headline, slogan, product description and social post; formal, casual or playful; Polish or English, from one prompt template per format.
- 🧱 **Structured answers** — a JSON schema passed to Ollama's `format` makes the model return a `text` field (and `hashtags` for a post); an unreadable answer is retried once and then reported, never crashes a batch.
- ✅ **Automatic quality checks** — length limits per format, the required keyword (matched by word stems, so *kubek termiczny* is found in *kubka termicznego*), forbidden phrases, language and hashtag count, shown as chips on every card.
- 🖼️ **Copy from a photo** — `gemma3:4b` describes the product (name, category, colours, features, use) as JSON, then `qwen2.5:7b` writes the copy from that description.
- 📦 **Catalogue automation** — every format for every product of a CSV file, with a progress bar, then a CSV, a Markdown catalogue grouped by product, a text report and an SVG chart of the pass rates.
- 🎯 **Campaign variants** — six variants of one format (three voices × two temperatures), passing ones first.
- 🎛️ **Parameter lab** — the same request repeated without a fixed seed for two values of temperature, top_p, top_k or repeat_penalty, with style measures (TTR, distinct-2, exclamation marks, different outputs) side by side.
- 🖥️ **Two interfaces, one core** — a `marketer` CLI (Typer + Rich) and a Gradio web app with five tabs, a Polish / English interface and a light / dark theme, both built on the same `Creator` class.
- 🐳 **One-command start** — Docker Compose starts Ollama, pulls the models and serves the app.

---

## 🎓 Grading Thresholds

| Grade | Requirement | Where it is done |
|---|---|---|
| **3.0** | An existing tool for the basic task, setup steps, what the parameters mean, usage examples | Ollama with `qwen2.5:7b`; [docs/setup.md](docs/setup.md); [docs/parameters.md](docs/parameters.md) with a [real experiment](examples/parameters/README.md); `marketer write`, `marketer compare` and the *Parameters* tab |
| **3.5** | Multimodal input | `marketer image` and the *From a photo* tab: `gemma3:4b` describes a product photo, `qwen2.5:7b` writes the copy |
| **4.0** | A Python app that automates work | `marketer batch` and the *Catalogue* tab: a CSV of products → CSV, Markdown catalogue, report and chart; `marketer campaign` for variants |
| 4.5 / 5.0 | Conversation with files, RAG | **Not part of this project** (no chat and no document retrieval); the team's other projects cover them |

The write-up for the course (in Polish) is in [docs/Sprawozdanie_Projekt_LLM.pdf](docs/Sprawozdanie_Projekt_LLM.pdf) and [docs/Sprawozdanie_Projekt_LLM.docx](docs/Sprawozdanie_Projekt_LLM.docx); its LaTeX sources are in [docs/report/](docs/report/) and `docs/report/build.sh` rebuilds both files. `scripts/package.sh` packs the submission zip.

---

## 📊 Results & Screenshots

### Web app

[<img src="docs/screenshots/01_write.png" alt="Write copy tab: a headline, a slogan, a product description and a social post for wireless headphones, each card with green or red quality-check chips" width="100%"/>](docs/screenshots/01_write.png)

| From a photo | Catalogue |
|---|---|
| [<img src="docs/screenshots/02_photo.png" alt="From a photo tab: what gemma3:4b saw on a drawn running shoe and the description written from it" width="100%"/>](docs/screenshots/02_photo.png) | [<img src="docs/screenshots/03_catalogue.png" alt="Catalogue tab: tiles with products, pieces and pass rate, the chart of pass rates and the table of generated copy" width="100%"/>](docs/screenshots/03_catalogue.png) |
| **Campaign** | **Parameters** |
| [<img src="docs/screenshots/04_campaign.png" alt="Campaign tab: six slogan variants for one product across three voices and two temperatures" width="100%"/>](docs/screenshots/04_campaign.png) | [<img src="docs/screenshots/05_parameters.png" alt="Parameters tab: temperature 0.2 against 1.3 with style measures and the outputs side by side, above the parameter table" width="100%"/>](docs/screenshots/05_parameters.png) |

### Catalogue run

`marketer batch` on all 20 products (10 Polish, 10 English) and all four formats, casual voice, `qwen2.5:7b`: **80 pieces in about 4 minutes (2.9 s each)**, files in [examples/batch/](examples/batch/).

| Format | Polish | English | All |
|---|---|---|---|
| Headline | 90% | 80% | 85% |
| Slogan | 100% | 90% | 95% |
| Description | 70% | 70% | 70% |
| Post | 70% | 90% | 80% |
| **All** | 82.5% | 82.5% | **82.5% (66 of 80)** |

![Pass rate per format and the checks that failed](examples/batch/copy_chart.svg)

- **Length** caused 10 of the 14 failures, and all eight failing descriptions and posts were **too short** for their word range; two English headlines were 3 and 5 characters over 70.
- **Keyword** 3, **hashtags** 1, and one false alarm of the simple language check on a six-word English slogan. **No forbidden phrase** appeared.
- The run found two bugs that are now fixed: hashtags left at the end of a post's text are moved into their own field, and a retry after an unreadable answer uses the next seed (with the same seed it only repeated the same truncated JSON). After the fix no piece ended with an unreadable answer.

### Parameter experiment

[examples/parameters/README.md](examples/parameters/README.md), seed off, 5 runs per setting:

| Test | Result |
|---|---|
| `top_k` 1 / 100, slogan at temperature 1.0 | 1 / 5 different slogans |
| `top_p` 0.2 / 1.0, slogan at temperature 1.0 | 2 / 5 different slogans |
| `temperature` 0.1 / 0.8 / 1.5, Polish post | 5 / 5 / 5 different posts: without a seed even 0.1 varies a long text |
| `repeat_penalty` 1.0 / 1.6, English description | 42.8 → 31.5 words, TTR 0.90 → 0.99 |
| `seed` 42 / none, 3 slogans at 0.9 | 1 / 3 different |
| `format` none / `"json"` / schema, 5 slogans | 0 / 0 / 5 readable answers (without the schema the model used a `slogan` field instead of `text`) |
| `num_predict` 20 on a post | truncated JSON, reported as an error |

### From photos

[examples/images/README.md](examples/images/README.md): all six drawn products recognised with their colours; 5 of 6 pieces pass every check. The vision model also describes the drawing itself ("a clear shadow suggesting depth") and sometimes invents details (zippers and leather on the sneaker), which the copy then repeats.

---

## 🏗️ How It Works

```
 product facts ─────────────────────────────┐
                                             ▼
 product photo ──► gemma3:4b ──► JSON ──► Product ──► prompt ──► qwen2.5:7b ──► JSON ──► checks ──► card / CSV
                   describes      name,              system:      format=        text,     length, keyword,
                   what it sees   colours,           copywriter   Draft schema   hashtags  forbidden, language,
                                  features, use      + format rule                         hashtags
                                                     + voice + language + keyword
```

1. **Describe** (photos only) — the vision model answers with JSON that matches a schema: name, category, colours, features, use.
2. **Prompt** — one system prompt (a copywriter who uses only the given facts and never the forbidden phrases) and a user message with the product facts, the format rule with its length limits, the voice, the language and the keyword.
3. **Write** — the text model answers with JSON for the `Draft` schema; hashtags it leaves at the end of a post are moved into their own field.
4. **Check** — five simple rules, each with a reason when it fails; a person still decides whether the copy is good.

---

## 🛠️ Technology Stack

| Layer | Technology |
|---|---|
| Model server | Ollama 0.32 (natively with Metal on macOS, or the `ollama/ollama` container) |
| Text model | `qwen2.5:7b` (4.7 GB) |
| Vision model | `gemma3:4b` (3.3 GB) |
| Validation | Pydantic 2 (the `Draft` schema is also the `format` sent to Ollama) |
| Interfaces | Typer + Rich (CLI), Gradio 6.32 (web) |
| Reports | pandas, matplotlib (SVG) |
| Sample images | Pillow (drawn by `scripts/make_product_images.py`) |
| Tests | pytest with a fake model instead of Ollama, ruff |

---

## 🚀 Getting Started

### Prerequisites

- **Docker** with Compose v2 — for the one-command path (about 10 GB of disk for the models)
- or **Python 3.11+** and **[Ollama](https://ollama.com/download)** — for running on the host

### Run with Docker (recommended)

The same Compose file runs on every system. It starts Ollama, pulls the two models on the first run (about 8 GB) and serves the app at **http://localhost:7870**.

**Windows** (PowerShell or cmd, Docker Desktop running):

```powershell
git clone https://github.com/dawidolko/MarketingCreator-LLM-Python.git
cd MarketingCreator-LLM-Python
docker compose -f .tools/docker/docker-compose.yml up --build
```

or run `start.bat`, which starts the stack in the background and waits until the app answers.

**Linux**:

```bash
git clone https://github.com/dawidolko/MarketingCreator-LLM-Python.git
cd MarketingCreator-LLM-Python
docker compose -f .tools/docker/docker-compose.yml up --build
```

or `./start.sh`. Ollama in the container runs on the CPU, so one piece of copy takes tens of seconds instead of a few.

**macOS**: Docker on a Mac cannot use the Apple GPU, so with [Ollama](https://ollama.com/download) installed natively the app container should use it:

```bash
git clone https://github.com/dawidolko/MarketingCreator-LLM-Python.git
cd MarketingCreator-LLM-Python
./start.sh
```

`start.sh` pulls the models into the native Ollama if needed and runs only the app container, the same as:

```bash
OLLAMA_HOST=http://host.docker.internal:11434 \
  docker compose -f .tools/docker/docker-compose.yml up --build --no-deps app
```

The web app has no login, so Docker publishes it on `127.0.0.1` only. To reach it from another machine set `APP_BIND=0.0.0.0`, and only behind a reverse proxy that asks for a password; Ollama itself is never published outside the Compose network.

**Every system**, the CLI inside the running container and stopping the stack:

```bash
docker compose -f .tools/docker/docker-compose.yml exec app marketer check
docker compose -f .tools/docker/docker-compose.yml exec app marketer write --id 4
docker compose -f .tools/docker/docker-compose.yml down
```

### Run on the host

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt && pip install -e .
ollama pull qwen2.5:7b && ollama pull gemma3:4b
marketer check
```

Step-by-step instructions and every configuration variable are in [docs/setup.md](docs/setup.md).

### Commands

| Command | What it does |
|---|---|
| `marketer check` | Checks the connection to Ollama and that the models are pulled |
| `marketer write --id 4 [--format post] [--voice playful] [--lang en]` | Copy for a product from `data/products.csv` (all four formats by default) |
| `marketer write --name "..." --features "a;b" --keyword "..."` | Copy for a product typed on the command line |
| `marketer image data/images/sneaker.png --format post` | Describes the photo, then writes the copy |
| `marketer batch data/products.csv -o out/batch [--limit 5]` | A whole catalogue → CSV, catalogue, report, chart |
| `marketer campaign --id 6 --format slogan` | Six variants across voices and temperatures |
| `marketer compare temperature --low 0.1 --high 1.5` | The same copy repeated with two values of one parameter |
| `marketer web` | The Gradio app on port 7870 |
| `python scripts/parameter_experiment.py` | The parameter experiment for [docs/parameters.md](docs/parameters.md) |
| `python scripts/make_product_images.py` | Draws the six sample product photos |
| `pytest` | Unit tests, no Ollama needed |

### Web app

| Tab | Content |
|---|---|
| **Write copy** | A product typed in or filled from a sample, formats, voice and language; one card per format appears as soon as it is written |
| **From a photo** | Upload a product photo (or click a sample), see what the vision model saw and the copy written from it |
| **Catalogue** | A CSV of products → tiles, a chart, the generated copy and four files to download |
| **Campaign** | Six variants of one format for one product, passing ones first |
| **Parameters** | Two values of one parameter compared on repeated runs, under a table that explains every Ollama option |

The toolbar above the header switches the interface between **English and Polish** and between the **light and dark** theme; both choices are remembered in the browser.

---

## 📁 Project Structure

```
MarketingCreator-LLM-Python/
├── 🐍 src/marketer/
│   ├── config.py              # config.yaml + .env
│   ├── llm.py                 # Ollama client: chat with a schema, request with an image
│   ├── schema.py              # Product, Draft (also sent as Ollama's format), Generation, checks
│   ├── prompts.py             # copywriter system prompt, format rules, voices, image prompt
│   ├── generate.py            # one piece of copy with one retry
│   ├── quality.py             # length, keyword, forbidden phrases, language, hashtags
│   ├── metrics.py             # TTR, distinct-2, exclamations, repeated triples
│   ├── vision.py              # photo → description → copy
│   ├── products.py            # products CSV
│   ├── batch.py               # catalogue automation
│   ├── campaign.py            # variants across voices and temperatures
│   ├── report.py              # CSV, Markdown catalogue, report.txt, chart.svg
│   ├── service.py             # Creator: one entry point for the CLI and the web app
│   ├── cli/                   # Typer commands split by area, Rich views
│   └── web/                   # Gradio app, one file per tab in web/tabs/, i18n, styles
├── 📊 data/
│   ├── products.csv           # 20 synthetic products, 10 Polish and 10 English
│   └── images/                # 6 product photos drawn with Pillow
├── 📈 examples/               # results of real runs: batch, campaign, image, parameters
├── 📚 docs/
│   ├── setup.md               # setup on every system
│   ├── parameters.md          # Ollama parameters explained
│   ├── screenshots/           # the web app
│   ├── Sprawozdanie_Projekt_LLM.pdf / .docx   # the course report (Polish)
│   └── report/                # its LaTeX sources, one file per section, and build.sh
├── 📜 scripts/                # sample images, parameter experiment, report screenshots, package.sh
├── 🧪 tests/                  # pytest with a fake model
├── 🐳 .tools/docker/          # Dockerfile and docker-compose.yml
├── ⚙️ config.yaml             # models, options, length limits, forbidden phrases
├── 🚀 start.sh / start.bat
└── 📦 requirements.txt / pyproject.toml
```

---

## ⚠️ Limitations

- 20 synthetic products and 6 simple drawings show the pipeline and its weak spots; real product photos and real shop data would be harder.
- `qwen2.5:7b` writes usable drafts, but its Polish sometimes has wrong inflection or odd phrases, and the casual voice likes emoji; a bigger model or the Polish Bielik would likely do better.
- The checks are simple rules: they catch a missing keyword or a too-short description, not whether the copy is good. The language check can be wrong on very short texts (once in 80).
- The model tends to write shorter than the requested range; a target word count in the prompt would probably help.
- On a CPU (Docker on macOS, or a machine without a GPU) one piece takes tens of seconds instead of about three.
- No conversation with files and no RAG: the project stops at grade 4.0 on purpose.

---

## 📄 License

This project is open source and available under the terms described in the [LICENSE](LICENSE) file.

---

## 👨‍💻 Authors

Created by **Maksymilian Przypek** and **[Dawid Olko](https://github.com/dawidolko)** as a team project.

- **Website** — [dawidolko.pl](https://dawidolko.pl/)
- **LinkedIn** — [@dawidolko](https://www.linkedin.com/in/dawidolko/)
