# Domain Dataset Pipeline (Preview Edition)

![Terminal capture of dataset-pipeline-preview on the fictional samples: run --all prints per-stage counts and split sizes for the legal and cybersecurity domains, stats summarizes the exported datasets, and the output folder lists the gzipped JSONL splits and manifests](docs/images/pipeline-run.png)

> **Preview edition — core logic not included; sample data is fictional.**
> This repository shows the structure, configuration and command-line
> interface of a modular pipeline that builds labeled training datasets for
> specific domains. The production source connectors, near-duplicate
> detection, labeling prompts and quality heuristics are kept in a private
> repository. All records in `samples/` are invented.

The pipeline turns raw public documents into clean, de-duplicated, labeled
JSONL datasets with reproducible train/validation/test splits. Each domain is
configured and run independently. This preview covers two domains:

- **Legal**: court opinions and similar public legal text
- **Cybersecurity**: vulnerability advisories and threat descriptions

## Pipeline stages

```
ingest -> clean -> de-duplicate -> label -> export (+ manifest)
```

| Stage | Full version | This preview |
|---|---|---|
| Ingest | Connectors for public legal and security data sources | Reads the fictional JSONL files in `samples/` |
| Clean | Normalization, HTML stripping, length filters, chunking | HTML stripping, whitespace normalization, length filter |
| De-duplicate | Near-duplicate detection (MinHash/LSH) with a report | Exact duplicates only (hash of normalized text) |
| Label | Local LLM labeling through Ollama with per-domain schemas | `Labeler` interface + a placeholder labeler |
| Export | JSONL / Parquet / Hugging Face datasets, splits, manifest | Gzipped JSONL splits + manifest |
| Dashboard | Streamlit run monitor and dataset explorer | `stats` command |

## Quick start

```bash
python -m venv .venv && . .venv/bin/activate
pip install -e ".[dev]"
dataset-pipeline-preview run --domain legal
dataset-pipeline-preview run --all --dry-run
dataset-pipeline-preview stats --out output
python -m pytest -q
```

Example output (fictional data):

```
legal: ingested=5 cleaned=4 deduplicated=3 labeled=3 -> train=3 val=0 test=0
cybersecurity: ingested=4 cleaned=4 deduplicated=3 labeled=3 -> train=1 val=2 test=0
```

## Output

Each domain writes to `output/<domain>/`:

```
output/legal/
├── train.jsonl.gz
├── val.jsonl.gz
├── test.jsonl.gz
└── manifest.json
```

Record shape:

```json
{
  "id": "DEMO-VULN-0001",
  "domain": "cybersecurity",
  "source": "sample_advisories",
  "title": "Buffer overflow in ExampleHTTPd request parser",
  "text": "A heap buffer overflow in ...",
  "date": "2025-03-15",
  "labels": {"category": "placeholder", "labeler": "placeholder", "confidence": 0.0}
}
```

Splits are assigned from a hash of each record ID, so re-running the pipeline
on the same input gives the same split.

## Configuration

Config, input and output paths are resolved and must stay inside the project
folder (`--root`); paths that escape it, including through symlinks, are rejected.

Each domain has a JSON file in `config/` with its sample input, cleaning
thresholds, label schema (names only in the preview) and split ratios.

## What it leaves out

- Source connectors, API handling and rate limiting
- Near-duplicate detection and its tuning
- Labeling prompts, label schemas' decision rules and the Ollama client
- Quality scoring heuristics and the Streamlit dashboard

## License

MIT — see [LICENSE](LICENSE).
