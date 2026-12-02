# Scripts — AD101

| Script | Purpose |
|--------|---------|
| `check_env.py` | Preflight: Python, numpy, matplotlib, GUI backend, `adsig` smoke |
| `check_site.py` | Check every local link and anchor in the rendered site, and that every page has the navbar's link to https://edu.uoftasic.com/; `site.yml` runs it on `docs/_site` |
| `build_figures.py` | Draw the explorer figures that the site shows into `docs/assets/img/` (seeded RNG), from each lab's `src/export_figures.py` |
| `hello.py` | Tiny sanity print (template leftover) |
| `init-template.py` | Already run; don't re-bootstrap |
| `figures/` | The scripts that draw the diagrams in `docs/assets/img/` with schemdraw. `pip install -r scripts/figures/requirements.txt`, then `python3 scripts/figures/<name>.py` rewrites that figure's SVG |

```bash
python3 scripts/check_env.py
python3 scripts/check_site.py docs/_site    # after a quarto render
python3 scripts/build_figures.py
```
