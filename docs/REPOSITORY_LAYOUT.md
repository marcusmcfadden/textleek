# Repository layout

- `src/`: reusable notebook codec and the local Python web/job server.
- `data/inputs/`: text files used as compression inputs.
- `data/<RUN_NAME>/`: dataset manifests, cached documents, split summaries, and source records.
- `models/`: baseline and trained checkpoints, tokenizer/configuration files, and training summaries.
- `project_ui/`: React interface, Vite configuration, and local-app instructions.
- `tests/`: real-model local HTTP integration checks.
- `notebooks/`: shared frozen-model download, baseline compression, GPU fine-tuning study, and model comparison notebooks.
- `videos/`: the demo (`project_demo.mp4`) and technical walkthrough (`tech_walkthrough.mp4`) recordings, plus supporting assets.
- `docs/experiments/<RUN_NAME>/`: experiment settings, training histories, learning curves, and learning-rate search results.
- `docs/comparisons/`: comparison tables, charts, compressed archives, and recovered text.
- `docs/outputs/`: baseline demonstration archives and recovered text.

Launch notebooks from the repository root or `notebooks/`. In a temporary browser runtime, set `PROJECT_ROOT` in the settings cell to a persistent project folder. Run the installation cell, restart the kernel, then run from the top.

The website and default comparison use `models/shared_models.json`: pinned Hugging Face revisions downloaded by `notebooks/download_models.ipynb` into `models/frozen_baseline`, `models/frozen_books` and `models/frozen_science`. Downloaded files and receipts remain local; the shared source configuration is versioned. Default shared comparisons export under `docs/comparisons/frozen_shared/` so historical experiments are preserved. Training selection manifests are used only by the comparison notebook's explicit historical mode, never by the website.

Existing saved JSON results retain the original absolute paths as historical run metadata. The files have moved; use the layout above to locate them. Original executed notebooks are preserved in `docs/notebook_backups/before_repository_layout/`. Working notebooks have cleared outputs to avoid displaying outdated paths or results.
