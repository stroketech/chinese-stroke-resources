# Offline bilingual source lookup
Python 3, standard library only; no network, model, logs, database, or analytics. The tool lists catalog records by literal query and category. It does **not** interpret symptoms or provide advice; never pass medical records or identifiers, including in command-line arguments.
```bash
python3 tools/find_sources.py --check
python3 tools/find_sources.py --category hospital 深圳
python3 tools/find_sources.py --category benefits insurance
python3 tools/find_sources.py --category rehab --json
python3 -m unittest discover -s tests -v
```
For changes to the catalog, check exact link targets and region manually. The offline validation checks format and uniqueness, not current clinical accuracy. Future app or AI integration is a proposal: [education guardrails](../guides/education-ai.md).
