# Ollama parameters

Every call to Ollama takes an `options` object. The values the app uses are in `config.yaml`: `generation` for the
copy and `vision` for describing photos (lower temperature, because a description should be faithful, not creative).

| Parameter | App value | What it does | When to change it |
|---|---|---|---|
| `temperature` | 0.8 (vision 0.2) | Divides the logits before sampling. Low values make the most likely word win almost every time; high values flatten the distribution, so wording gets bolder and less predictable. | Lower for product facts and formal copy, higher for slogans and playful posts. |
| `top_p` | 0.9 | Nucleus sampling: samples only from the smallest set of words whose probabilities add up to `top_p`. | Lower it to cut off odd words at a high temperature. |
| `top_k` | 40 | Samples only from the `top_k` most likely words. `top_k = 1` is greedy decoding. | Lower for stable output, higher for variety. |
| `repeat_penalty` | 1.1 | Lowers the probability of words that already appeared, against repetitive slogans and loops. | Raise if the copy repeats itself; too high makes the model avoid the product name. |
| `seed` | 42 | Fixes the random generator, so the same request gives the same copy. | Remove it to get a new variant on every click (the Parameters view and the experiment do). |
| `num_ctx` | 4096 | Context window in tokens: system prompt, product facts and the answer must fit. | Raise only for very long product data. |
| `num_predict` | 400 (vision 400) | Maximum number of generated tokens. Too low cuts a post, and its JSON, in the middle. | Lower for headlines only to save time. |
| `stop` | none | Generation stops when one of these strings appears. | Cut free-text answers at a marker; not used with a JSON schema. |
| `format` | JSON schema | Constrains generation to valid JSON that matches the `Draft` schema (`text`, plus `hashtags` for a post). | Always for answers that code reads. |
| `keep_alive` | 30m | How long the model stays loaded after the last call (a request parameter, not an option). | Shorter on a machine with little memory. |

## Experiment

`python scripts/parameter_experiment.py` sends the same requests with different options to `qwen2.5:7b` and writes
[examples/parameters/parameters.json](../examples/parameters/parameters.json) and a summary with the numbers of the
run, [examples/parameters/README.md](../examples/parameters/README.md). The *Parameters* view of the web app and
`marketer compare` run the same comparison for any product and format.
