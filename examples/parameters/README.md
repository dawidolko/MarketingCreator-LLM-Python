# Parameter experiment

Output of `python scripts/parameter_experiment.py` with `qwen2.5:7b`; raw answers in [parameters.json](parameters.json). The seed is off except in the seed test. Temperature uses a Polish post for Słuchawki bezprzewodowe Echo Air, top_p and top_k a Polish slogan, repeat_penalty an English description for Wireless headphones Echo Air.

| Test | Setting | Different outputs | Words | TTR | Distinct-2 | ! per text | Repeated triples |
| --- | --- | --- | --- | --- | --- | --- | --- |
| temperature | 0.1 | 5/5 | 55.8 | 0.9 | 1.0 | 2.0 | 0.0 |
| temperature | 0.8 | 5/5 | 46.6 | 0.92 | 1.0 | 2.6 | 0.0 |
| temperature | 1.5 | 5/5 | 50.0 | 0.93 | 1.0 | 2.0 | 0.0 |
| top_p | 0.2 | 2/5 | 7.4 | 1.0 | 1.0 | 0.0 | 0.0 |
| top_p | 1.0 | 5/5 | 7.0 | 1.0 | 1.0 | 0.0 | 0.0 |
| top_k | 1 | 1/5 | 7.0 | 1.0 | 1.0 | 0.0 | 0.0 |
| top_k | 100 | 5/5 | 6.4 | 1.0 | 1.0 | 0.4 | 0.0 |
| repeat_penalty | 1.0 | 4/4 | 42.75 | 0.9 | 1.0 | 0.0 | 0.0 |
| repeat_penalty | 1.6 | 4/4 | 31.5 | 0.99 | 1.0 | 0.75 | 0.0 |

| Other test | Result |
| --- | --- |
| seed, 3 slogans at temperature 0.9 | with seed 42: 1 different of 3; without seed: 3 of 3 |
| num_predict 20 on a post | error: invalid JSON after 2 attempts: Unterminated string starting at: line 2 column 11 (char 12) |
| num_ctx 2048 / 8192, short prompt, second call | 0.79 s / 0.78 s |
| stop ['!'] on a free-text slogan | without: 'Blast Off with Echo Air!'; with: 'Blast Off with Echo Air' |
| format none / json / schema, 5 slogans | readable answers: 0 / 0 / 5 of 5 |
