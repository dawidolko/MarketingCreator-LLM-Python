<p align="center">
  <img src="docs/screenshots/banner.png" alt="Marketing Creator: the Write view with four colourful copy cards, the Catalogue view with pass-rate tiles and the Polish interface in the dark theme" width="100%"/>
</p>

<p align="center">
  <img src="docs/assets/logo.svg" width="96" alt="Marketing Creator LLM logo">
</p>

<h1 align="center">Marketing Creator</h1>

<p align="center"><b>Give it a product or a photo of one. Get headlines, slogans, descriptions and posts in Polish or English, each checked, written by a model on your own machine.</b></p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.11%2B-1d1d1f" alt="Python 3.11+"/>
  <img src="https://img.shields.io/badge/Ollama-qwen2.5%3A7b%20%C2%B7%20gemma3%3A4b-7c5cff" alt="Ollama with qwen2.5:7b and gemma3:4b"/>
  <img src="https://img.shields.io/badge/Gradio-6.32-ff5a5f" alt="Gradio 6.32"/>
  <img src="https://img.shields.io/badge/batch%20pass%20rate-82.5%25-1d7f54" alt="Batch pass rate 82.5%"/>
  <img src="https://img.shields.io/badge/license-MIT-1d1d1f" alt="MIT license"/>
</p>

A small online shop needs copy for every product, in two languages, in the shop's voice, without the phrases its lawyer has banned. Marketing Creator writes that copy with a local model through Ollama and checks every piece before a person reads it. It is a team project for the *Introduction to Large Language Models* course at the University of Rzeszów, aimed at grade **4.0**. Every output and number on this page comes from a real run.

## Try it in 60 seconds

You need Docker. The first start also pulls the two models (about 8 GB), which takes longer than a minute; every later start takes about a minute.

```bash
git clone https://github.com/dawidolko/MarketingCreator-LLM-Python.git
cd MarketingCreator-LLM-Python
docker compose -f .tools/docker/docker-compose.yml up --build
```

Open **http://localhost:7870**, pick *4. Słuchawki bezprzewodowe Echo Air* in step 1 and press **Write copy**.

On Windows, `start.bat` does the same and waits until the app answers. On a Mac, `./start.sh` uses a natively installed [Ollama](https://ollama.com/download) instead, because Docker on macOS cannot use the Apple GPU. All three systems are covered step by step in [docs/setup.md](docs/setup.md).

## What it writes

The same product, every format, both languages, casual voice, straight from [examples/batch/copy.csv](examples/batch/copy.csv) (`marketer batch`, `qwen2.5:7b`):

| Format | Polish: *Słuchawki bezprzewodowe Echo Air* | English: *Wireless headphones Echo Air* |
|---|---|---|
| Ad headline | Słuchawki bezprzewodowe Echo Air - idealne dla podróżujących 🎧 | Wireless headphones Echo Air for long trips & podcasts 🎧 |
| Slogan | Słuchawki bezprzewodowe Echo Air - słuchaj wolno! | Wireless headphones for long trips 🎧 |
| Description | Słuchawki bezprzewodowe Echo Air oferują 30 godzin pracy na baterii i aktywną redukcję szumów, idealne dla podróżujących lub osób słuchających podcastów! (…) | Travel light with the Echo Air wireless headphones - 30-hour battery life, active noise cancelling for those long flights or podcasts (…) **fails length: too short** |
| Social post | Czyżbyś szukał słuchawek idealnych do podróżowania i słuchać podcastów? Echo Air – to twoje rozwiązanie! (…) **fails keyword and hashtags** | Never miss a beat on your travels or podcast sessions with our Echo Air wireless headphones 🎧 (…) #wirelessheadphones #travelaudio |

From other runs:

| Input | Output | Source |
|---|---|---|
| A drawn photo of headphones, slogan, playful, English | Circle your sound. Over-ear fun. 🎶 | [examples/images/](examples/images/README.md) |
| *Buty do biegania Zryw 2*, slogan, playful at temperature 1.0 | Zryw 2 - twoje nogi uciekną! 🏃‍♂️ | [examples/campaign/](examples/campaign/running_shoes_slogan.csv) |
| *Buty do biegania Zryw 2*, slogan, formal at temperature 0.4 | Buty do biegania Zryw 2 - lekkość i stabilizacja. | [examples/campaign/](examples/campaign/running_shoes_slogan.csv) |

The drafts are usable but not finished: "słuchaj wolno" and "słuchać podcastów" show the Polish errors a 7B model still makes, which is why the checks exist and why a person still reads the copy.

## How it works

1. **Read the input.** A product comes from a form, the command line or a row of `data/products.csv`: name, features, audience, a keyword and the language. A photo goes to `gemma3:4b` first, which answers with JSON (name, category, colours, features, use) that becomes the product.
2. **Build the prompt.** One system prompt describes a copywriter who uses only the given facts and never the forbidden phrases. The user message adds the product, the rule of the format with its length limits, the voice (formal, casual or playful), the language and the keyword.
3. **Write with a schema.** `qwen2.5:7b` answers through Ollama with a JSON schema in `format`, so the answer always has a `text` field and, for a post, `hashtags`. Hashtags the model leaves at the end of a post's text are moved into their own field. An unreadable answer is retried once with the next seed and is then reported, never crashing a batch.
4. **Check.** Five rules run on every piece: length, keyword (matched by word stems, so *kubek termiczny* is found in *kubka termicznego*), forbidden phrases, language and, for posts, the hashtag count. Each failure comes with a reason.
5. **Deliver.** One card per piece in the web app or a Rich panel in the terminal. A catalogue run also writes a CSV, a Markdown catalogue grouped by product, a text report and an SVG chart.

```
 product facts ──────────────────────────┐
 product photo ──► gemma3:4b ──► JSON ───┴──► prompt ──► qwen2.5:7b ──► JSON ──► 5 checks ──► card / CSV / report
```

## Quality checks

`marketer batch data/products.csv` on all 20 products (10 Polish, 10 English) in all four formats, casual voice: **80 pieces, 66 passed every check (82.5%), 2.91 s per piece** on an Apple GPU. The files are in [examples/batch/](examples/batch/).

| Format | Polish | English | All | Limit checked |
|---|---|---|---|---|
| Ad headline | 90% | 80% | 85% | 15–70 characters |
| Slogan | 100% | 90% | 95% | 2–10 words |
| Description | 70% | 70% | 70% | 35–90 words |
| Social post | 70% | 90% | 80% | 30–130 words, 2–5 hashtags |
| **All** | 82.5% | 82.5% | **82.5%** | |

| Check | Failed | What went wrong |
|---|---|---|
| length | 10 | 8 descriptions and posts too short; 2 English headlines at 73 and 75 characters |
| keyword | 3 | the required phrase missing from two Polish posts and one Polish headline |
| hashtags | 1 | 6 hashtags in a post, the limit is 5 |
| language | 1 | a false alarm on a six-word English slogan |
| forbidden | 0 | no banned phrase appeared |

![Pass rate per format and the checks that failed](examples/batch/copy_chart.svg)

The parameter experiment ([examples/parameters/](examples/parameters/README.md), seed off, 5 runs per setting) shows what each setting changes:

| Setting | Result |
|---|---|
| `top_k` 1 vs 100 | 1 vs 5 different slogans |
| `top_p` 0.2 vs 1.0 | 2 vs 5 different slogans |
| `repeat_penalty` 1.0 vs 1.6 | descriptions 42.8 → 31.5 words, TTR 0.90 → 0.99 |
| `seed` 42 vs none | 1 vs 3 different slogans |
| `format`: none, `"json"`, schema | 0, 0 and 5 of 5 answers readable |
| `num_predict` 20 | a truncated JSON, reported as an error |

From the six drawn product photos, all products were recognised with their colours and 5 of 6 pieces passed every check ([examples/images/](examples/images/README.md)).

## The web app

| Write | From a photo |
|---|---|
| [<img src="docs/screenshots/01_write.png" alt="Write view: the numbered brief on the left and four copy cards, one colour per format, with counts, check dots and copy buttons" width="100%"/>](docs/screenshots/01_write.png) | [<img src="docs/screenshots/02_photo.png" alt="From a photo view: a drawn product, what gemma3:4b saw in it and the copy written from that" width="100%"/>](docs/screenshots/02_photo.png) |
| **Catalogue** | **Campaign** |
| [<img src="docs/screenshots/03_catalogue.png" alt="Catalogue view: tiles with products, pieces, pass rate and seconds per piece, the chart and the table of copy" width="100%"/>](docs/screenshots/03_catalogue.png) | [<img src="docs/screenshots/04_campaign.png" alt="Campaign view: six slogan variants across three voices and two temperatures" width="100%"/>](docs/screenshots/04_campaign.png) |
| **Parameters** | **Polish, dark** |
| [<img src="docs/screenshots/05_parameters.png" alt="Parameters view: two temperatures compared side by side with style measures, above the table of every Ollama parameter" width="100%"/>](docs/screenshots/05_parameters.png) | [<img src="docs/screenshots/06_polish_dark.png" alt="The Write view with the Polish interface in the dark theme" width="100%"/>](docs/screenshots/06_polish_dark.png) |

The pills in the top bar switch between the five views without reloading. The bar also switches the interface between Polish and English and between the light and dark theme; the browser remembers all three choices. Every card shows its character and word count, a dot per check (hover for the reason) and a button that copies the text with its hashtags.

## CLI cheat-sheet

| Command | What it does |
|---|---|
| `marketer check` | Is Ollama up and are both models pulled? |
| `marketer write --id 4` | All four formats for product 4 of `data/products.csv` |
| `marketer write --id 14 --format post --voice playful --lang en` | One format, voice and language |
| `marketer write --name "..." --features "a;b" --keyword "..."` | A product typed on the command line |
| `marketer image data/images/sneaker.png --format post` | Describe a photo, then write from it |
| `marketer batch data/products.csv -o out/batch --limit 5` | A catalogue: CSV, Markdown, report and chart |
| `marketer campaign --id 6 --format slogan` | Six variants across voices and temperatures |
| `marketer compare temperature --low 0.1 --high 1.5` | The same request with two values of one parameter |
| `marketer web` | The web app on http://127.0.0.1:7870 |
| `python scripts/parameter_experiment.py` | Rerun the experiment in [docs/parameters.md](docs/parameters.md) |
| `pytest` | 21 tests with a fake model, no Ollama needed |

Without Docker: `python3 -m venv .venv`, `pip install -r requirements.txt && pip install -e .`, `ollama pull qwen2.5:7b && ollama pull gemma3:4b`, then `marketer check`. Models, sampling options, length limits and forbidden phrases live in [config.yaml](config.yaml); the Ollama address and model names can be overridden in `.env` (see [.env.example](.env.example)). Every parameter is explained in [docs/parameters.md](docs/parameters.md).

## Grade mapping

| Grade | Requirement | Where it is done |
|---|---|---|
| **3.0** | An existing tool for the task, setup steps, the parameters explained, examples | Ollama with `qwen2.5:7b`, [docs/setup.md](docs/setup.md), [docs/parameters.md](docs/parameters.md) with a real experiment, `marketer write` and `compare`, the *Parameters* view |
| **3.5** | Multimodal input | `marketer image` and the *From a photo* view: `gemma3:4b` describes the photo, `qwen2.5:7b` writes the copy |
| **4.0** | A Python application that automates work | `marketer batch` and the *Catalogue* view: a CSV of products into a CSV, catalogue, report and chart; `marketer campaign` for variants |
| 4.5 / 5.0 | Conversation with files, RAG | **Not part of this project.** There is no chat and no document retrieval. |

The course report (in Polish) is [docs/Sprawozdanie_Projekt_LLM.pdf](docs/Sprawozdanie_Projekt_LLM.pdf), also as [.docx](docs/Sprawozdanie_Projekt_LLM.docx); its LaTeX sources are in [docs/report/](docs/report/) and `docs/report/build.sh` rebuilds both. `scripts/package.sh` packs the submission zip.

## Limitations

- 20 synthetic products and 6 simple drawings show the pipeline and its weak spots; real product photos and real shop data would be harder.
- `qwen2.5:7b` writes usable drafts, but its Polish sometimes has wrong inflection or odd phrases, and the casual voice likes emoji. A larger model or the Polish Bielik would likely do better.
- The checks are simple rules. They catch a missing keyword or a too-short description, not whether the copy is good, and the language check can be wrong on very short texts (once in 80).
- The model tends to write shorter than the requested range; a target word count in the prompt would probably help.
- On a CPU (Docker on macOS, or a machine without a GPU) one piece takes tens of seconds instead of about three.
- No conversation with files and no RAG: the project stops at grade 4.0 on purpose.

## FAQ

**Does it send anything to a paid API?**
No. Both models run in Ollama on your machine or in the Compose stack; nothing leaves it.

**Can I put the web app on a server?**
It has no login, so Docker publishes it on `127.0.0.1` only. Set `APP_BIND=0.0.0.0` only behind a reverse proxy that asks for a password; Ollama itself is never published outside the Compose network.

**A card is red but the copy reads fine. Why?**
The checks are strict rules, not a judgement. Hover a red dot to see the reason, for example "length: 34 words, allowed 35-90".

**How do I add a phrase the shop must never use?**
Add it to `forbidden_words` in [config.yaml](config.yaml); the prompt and the check both use that list.

**Can I use another model?**
Yes: set `TEXT_MODEL` or `VISION_MODEL` in `.env` and pull the model with `ollama pull`. The numbers on this page are for `qwen2.5:7b` and `gemma3:4b` only.

**Why are the sample photos drawings?**
They are drawn by `scripts/make_product_images.py`, so the repository needs no real product photos. The vision model sometimes describes the drawing itself, which is one of the limitations above.

## Team

- **Maksymilian Przypek**
- **[Dawid Olko](https://github.com/dawidolko)** ([dawidolko.pl](https://dawidolko.pl/))

## License

MIT, see [LICENSE](LICENSE).
