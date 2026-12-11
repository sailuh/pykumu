# Pykumu

*Pykumu* is a Python port of [Kumu](https://github.com/sailuh/kumu). *Kumu* (n.) — reason, cause, goal, justification, motive, grounds, purpose, object, why.

## Overview

Pykumu is a Python package to facilitate data transformations and causal modeling. It exposes the [Tetrad](https://github.com/cmu-phil/tetrad) causal discovery library in Python via [JPype](https://github.com/jpype-project/jpype), plus a command-line interface for scripted use.

Pykumu is forked from [cmu-phil/py-tetrad](https://github.com/cmu-phil/py-tetrad).

## Repository layout

| Folder | What it holds |
|---|---|
| `api/` | The Python API: data conversion, scores, tests, bootstrapping, knowledge, algorithms, graph checks (`graph.py`), table transformations (`transform.py`) and plots (`visualize.py`) |
| `notebook/` | The FGES and BOSS causal analysis notebooks, and their `.py` exports |
| `notebook/resources/` | Input data, knowledge files and the Tetrad JAR |
| `conf/` | One config file per dataset (`openssl.yml`, `sentiment.yml`) |
| `exec/` | Command-line interface (`causal.py`) |
| `tools.yml` | Path to the Tetrad JAR |

## Installation

Pykumu has been tested on macOS and Windows.

### 1. Prerequisites

- **Install Miniconda** — [docs.conda.io/en/latest/miniconda.html](https://docs.conda.io/en/latest/miniconda.html)
- **Install JDK 21** (Amazon Corretto 21 recommended) — [aws.amazon.com/corretto/](https://aws.amazon.com/corretto/)
- **Verify the Tetrad JAR** — confirm that `notebook/resources/tetrad-current.jar` is the latest version. The current JAR can be downloaded from [cmu-phil/py-tetrad](https://github.com/cmu-phil/py-tetrad/tree/main/pytetrad/resources); replace the file in `notebook/resources/` if it is out of date.

Verify that `java -version` prints `21.x` and that `JAVA_HOME` points to the JDK 21 install.

### 2. Clone and enter the repo

```bash
git clone https://github.com/sailuh/pykumu.git
cd pykumu
```

### 3. Create the conda environment and install Pykumu

From the repo root:

```bash
conda env create -f env.yml
conda activate pykumu
pip install -e .
```

This installs every runtime dependency listed in `pyproject.toml` (`numpy`, `pandas`, `scipy`, `JPype1`, `pyyaml`, `igraph`, `pyvis`, `matplotlib`, `ipython`, `docopt`).

### 4. Check `tools.yml`

`tools.yml` in the repo root tells Pykumu where the Tetrad JAR is. It already points to `notebook/resources/tetrad-current.jar`, so you only need to change it if your JAR is somewhere else. Paths are relative to the `notebook/` folder.

```yaml
tetrad: resources/tetrad-current.jar
```

### 5. Get the data

| Config | Data file (in `notebook/resources/`) | Where to get it |
|---|---|---|
| `conf/sentiment.yml` | `sentiment_and_radio_silence_by_window.csv`, `sentiment_knowledge.txt` | Included in the repo |
| `conf/openssl.yml` | `1_openssl_social_smells_timeline.csv`, `knowledge_box.txt` | Download from [GitHub](https://github.com/sailuh/pykumu/pull/16) and place in `notebook/resources/` |

## Running the notebooks

The end-to-end causal discovery workflow is in two notebooks, one per algorithm:

- [notebook/issue_causal_analysis_fges.ipynb](notebook/issue_causal_analysis_fges.ipynb)
- [notebook/issue_causal_analysis_boss.ipynb](notebook/issue_causal_analysis_boss.ipynb)

1. Open a notebook in Jupyter or VS Code and select the `pykumu` kernel.
2. In the first cell, set `conf_path` to the config for your data:
   ```python
   conf_path = "../conf/sentiment.yml"   # or "../conf/openssl.yml"
   ```
3. Run all cells (Restart & Run All).

Outputs are written inside `notebook/`: intermediate tables in `pykumu_outputs/`, search graphs (`.json`) in `null_search/` and `domain_binarized_search/`, and the interactive graphs (`.html`) in `causal_graph/`.

## Using your own data

The notebooks run on any table with one row per time window, without changing the notebook code:

1. Put your CSV in `notebook/resources/`. It needs a column with the start of each window (rename it to `start` in the config) and one numeric column per variable. Leave windows with no data as blank (NA) rather than removing them.
2. Copy `conf/sentiment.yml` to a new file, e.g. `conf/myproject.yml`, and fill in the fields:
   - `project`: `data_filepath`, `knowledge_filepath`
   - `search`: `penalty_discount`, `number_resampling`, `seed`, `fges_percent_resample_size`, `boss_percent_resample_size`
   - `markov_check`: `alpha`
   - `columns`: `fill_missing_with_zero`, `rename`, `lag`, `drop`, `max_short_periods`, `group`
   - `graph`: `nodes_of_interest`, `node_colors`, `prefix_colors`
3. Write a knowledge file that puts `start` in tier 1, your variables in tier 2 and their next-window copies (`<name>2`) in tier 3. See `notebook/resources/sentiment_knowledge.txt`.
4. Set `conf_path = "../conf/myproject.yml"` in the first cell and run all cells.

If a text column is left in the table, the NPN step stops with an error that names the column; add it to `columns: drop` in your config.

## Known issues

- **BOSS results change between runs**, even with a fixed seed. FGES results are the same every run. Setting the BOSS threads and the bootstrap threads (`BOOTSTRAPPING_NUM_THREADS`) to 1 did not fix it. Next step: check how Tetrad's BOSS and bootstrap use random numbers.

## Rebuild the documentation

```bash
make docs
```

Regenerates `docs/api/` (via `pdoc`) and `docs/notebook/` (via `jupyter nbconvert`).

## Stay up-to-date

- Issues and feature requests: [github.com/sailuh/pykumu/issues](https://github.com/sailuh/pykumu/issues)
- API documentation: [phuong808.github.io/pykumu](https://phuong808.github.io/pykumu)

## Citation

Pykumu is a Python port of the R package [sailuh/kumu](https://github.com/sailuh/kumu); if you use it in research, please cite the upstream Kumu work and Tetrad per their project guidance.
