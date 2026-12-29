# Drawing the profile images

These scripts draw everything in [`assets/`](../assets) that the profile README shows. Run them from the repository root with Python 3.12 or newer.

```sh
npm install --prefix source
python3 -m venv source/.venv
source/.venv/bin/pip install -r source/requirements.txt
source/.venv/bin/python source/covers.py
source/.venv/bin/python source/violets.py
```

Both scripts write to `assets/`; pass another folder to try a change first.

| File | What it draws | What to change |
| --- | --- | --- |
| `covers.py` | `cover-*.svg`, one per project | Each project has its own function: colours, mark, name and line of text. The list at the end sets the order; three covers make a row. |
| `violets.py`, `violets.html` | `violets-*.webp`, the animated header and its stills | The `fl[...]` list in the shader places the flowers: position, size, turn and colour (0 violet, 1 white, 2 black with gold). |

`covers.py` needs a network connection: it reads the GPT-2 validation loss from the [training report's data](https://github.com/Sumire-no-kai/GPT2-from-scratch/tree/master/reports/stage6-baseline/data). The two numbers printed on that cover, 3.075 and 3.300, are text in the `gpt2` function, so update them together with the README's alt text.

`violets.py` needs Google Chrome or Chromium, plus `img2webp` and `cwebp` from libwebp (`brew install webp`).
The fonts come from npm under the SIL Open Font License 1.1 and are not stored here. Their versions are pinned so that the lettering stays the same. The published SkyLink cover used another build of Manrope, so drawing it again moves its letters by up to 0.1 units.
