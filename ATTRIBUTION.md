# Attribution

## Project authors and responsibilities

Paul Hletko developed the initial baseline compression, fine-tuning, and comparison notebooks, selected SmolLM2-135M, and sourced books for validation. The initial notebooks established the model-based arithmetic codec, round-trip recovery, domain-training workflow, and compression comparison.

Marcus McFadden rebuilt fine-tuning for the CUDA GPU learning-rate study, ran the experiments, and updated comparison with explicit input-file selection and automatic loading of validation-selected checkpoints. Marcus also worked on environment/reproducibility issues and maintained setup and project documentation. See README.md for the contribution table and recorded results.

## AI assistance

All three working notebooks disclose that their implementation and explanatory text were generated with OpenAI ChatGPT/Codex for CS372 Project. Codex also assisted with the fine-tuning rebuild, comparison settings changes, diagnosis of missing checkpoint weights, interpretation of saved results, the edge-case analysis, and README and attribution updates. Codex also extracted the unchanged notebook codec into `src/codec.py`, implemented the local Python job server and launcher, connected the React UI to uploads/status/downloads, and added real-model HTTP integration checks. The UI concept was supplied by Marcus. Human authors directed the work and ran the recorded training and comparison experiments. AI assistance does not replace the authors' responsibility to review and understand the implementation.

This record is based on notebook disclosures, local project artifacts, and the authors' account of their work. It does not claim a complete prompt history or independently verified line-by-line authorship.

## Model, datasets, and source text

The following references are recorded in the project's notebooks; license labels here reflect those notebook disclosures, rather than a new licensing review.

- **Base model and tokenizer:** Hugging Face SmolLM team's [SmolLM2-135M](https://huggingface.co/HuggingFaceTB/SmolLM2-135M). The notebooks identify Apache 2.0. Base weights and full fine-tuned weights remain local and are excluded from Git.
- **Science corpus:** Allen Institute for AI's [peS2o](https://huggingface.co/datasets/allenai/peS2o), Soldaini and Lo (2023); v2 `s2ag` title/abstract records. The notebook records ODC-By and notes that underlying-content terms also apply. Local source revisions and split manifests are stored with the experiment data.
- **Books corpus:** DeepMind's [PG-19](https://github.com/google-deepmind/pg19), associated with Rae et al., *Compressive Transformers for Long-Range Sequence Modelling* (2019). The notebook records Apache 2.0 for the dataset. PG-19 contains fiction and nonfiction; dataset labels do not establish the redistribution status of every source text.
- **Default compression input:** Rudyard Kipling, *The Bronckhorst Divorce-Case*, stored as `data/inputs/Bronckhorst.txt`. The file identifies its original publication as the *Civil and Military Gazette*, 26 September 1884. Paul Hletko contributed the local copy in commit `3312ec4`; the download location and edition are not recorded. No claim is made that this work was excluded from fine-tuning or base-model pretraining.
- **Additional input:** J. K. Rowling, *Harry Potter and the Sorcerer's Stone*, stored as `data/inputs/Harry Potter and the Sorcerer's Stone.txt`. Paul Hletko contributed the local copy in commit `3312ec4`. Its download location, edition, and permission to redistribute the supplied copy are not recorded. The project contributors are not the authors of either input text.

## Visual assets and course materials

- **Character credit:** Hatsune Miku, © Crypton Future Media, Inc. 2007. The app's mascot and icon depict this character. Crypton's [official creator guidelines](https://piapro.net/intl/en_for_creators.html) distinguish its original illustrations from artwork created by other artists; those guidelines do not establish a license for the particular GIF or icon files included here.
- **Loading animation:** `videos/assets/miku.gif` and `project_ui/loading.gif` are identical copies of [this downloaded GIF](https://i.pinimg.com/originals/92/d2/9d/92d29da89e87dc736e4f386e1004b0c0.gif). The source URL was recovered from both files' Windows `Zone.Identifier` download metadata. SHA-256: `2104fece5ef46712a5b6f19d6df8909e4788b2c2c1a8c482573170f6e40d6bc1`. The download host is Pinterest's image CDN; the metadata does not identify the artist, animator, or reuse terms.
- **App and archive icons:** The character artwork comes from [*Miku Leek!!* by epicthemusicalfan on DinoPixel](https://dinopixel.com/miku-leek-pixel-art-66091), published 13 December 2025. Marcus McFadden created the text-file background behind the character in Pixilart. Marcus supplied the source link and background credit for this attribution record. The resulting artwork is used in `project_ui/favicon.png`, `project_ui/public/favicon.png`, and `project_ui/leek.ico`; the two PNG files are identical copies. The DinoPixel source page does not state an explicit reuse license for the character artwork.
- **Course checklists:** `videos/assets/Final_Project_Checklist_and_Points.txt` and `videos/assets/Self_Assessment_Essentials_and_Points.txt` summarize the ECE386/CS372 final-project handout and self-assessment template identified in their contents. They are project reference notes derived from course materials.

## Algorithms and research inspiration

- Witten, Neal, and Cleary (1987), [*Arithmetic Coding for Data Compression*](https://doi.org/10.1145/214762.214771). The baseline notebook describes its coder as a newly AI-generated implementation of standard interval coding, rather than code copied from the paper or an external repository. Comparison reuses the project's earlier coder.
- [*Language Modeling Is Compression*](https://arxiv.org/abs/2309.10668), cited in the baseline notebook as research context.
- [3Blue1Brown video](https://www.youtube.com/watch?v=qbsb9DpdZ6s), identified by the baseline notebook as project inspiration.

## Software

The notebooks use [PyTorch](https://pytorch.org/), [Transformers](https://github.com/huggingface/transformers), Hugging Face [Tokenizers](https://github.com/huggingface/tokenizers) and [Hub](https://huggingface.co/docs/huggingface_hub/), [NumPy](https://numpy.org/), [Requests](https://requests.readthedocs.io/), [Matplotlib](https://matplotlib.org/), and [tqdm](https://github.com/tqdm/tqdm), plus Python's standard library. The frontend uses React, React DOM, and Vite, with dependencies recorded in `project_ui/package.json` and its lockfile. Python dependency specifications are in `requirements.txt` and `environment.yml`; saved reports record runtime versions. Dependencies retain their respective upstream licenses.

## Project license and attribution status

No project-wide license has been adopted in this repository: there is no `LICENSE` file. This attribution document does not assign an open-source license to the team's code or grant rights to third-party text, artwork, models, datasets, or software. The authors can add a license for their original work separately.

The credits above distinguish verified local evidence and contributor-provided credits from facts not supplied with the files. The remaining facts needed for complete attribution are the two input texts' acquisition sources/editions and redistribution permissions, the loading animation's creator and reuse terms, and the reuse terms for the third-party character artwork used in the icons. The supplied source link establishes the icon artwork's artist and source; no reuse permission is inferred from that credit.

## Shared model distribution update

Codex assisted with `notebooks/download_models.ipynb`, `src/shared_models.py`, the shared Hugging Face release configuration, server/comparison integration, and offline integrity tests. The shared checkpoints are hosted at [CS372Project/textleek_books](https://huggingface.co/CS372Project/textleek_books) and [CS372Project/textleek_science](https://huggingface.co/CS372Project/textleek_science). Codex verified the repository commit IDs and file lists and updated the release configuration; no upload or new training was performed by this update. Shared releases pin full commit revisions and verify local file hashes. Original experiment exports remain historical evidence, separate from the released app checkpoints.
