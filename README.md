# Comparative Image Retrieval on Kvasir v1 Using HSV Histograms, Frozen ResNet-50, and Feature Fusion

This repository evaluates content-based retrieval of gastrointestinal endoscopy images. The question is whether adding colour information improves a fixed ResNet-50 ranking, and whether the answer changes with the representation of colour.

[Research protocol](docs/METHODS.md) · [Executable notebook](Kvasir_Retrieval.ipynb)

## Principal finding

On the fixed Kvasir v1 partition, channel-wise HSV fusion improved mean average precision by **0.03401** over frozen ResNet-50. Joint HSV fusion reduced it by **0.01715**. The advantage depends on the descriptor and ranking depth. At K = 5, S3 retrieved 2,991 relevant items across all queries and S5 retrieved 2,990.

The table reports the [original Colab experiment](results/reference/retrieval_metrics.csv), rounded to five decimal places. Each row uses 800 queries and the same 3,200-image gallery.

| ID | Representation | Dimensions | P@5 | P@10 | P@20 | mAP |
|---|---|---:|---:|---:|---:|---:|
| S1 | Joint HSV | 1,024 | 0.57375 | 0.55600 | 0.53600 | 0.35870 |
| S2 | Channel-wise HSV | 32 | 0.61250 | 0.59100 | 0.57213 | 0.40314 |
| S3 | Frozen ResNet-50 | 2,048 | 0.74775 | 0.72388 | 0.69669 | 0.45159 |
| S4 | Joint HSV and ResNet-50 | 3,072 | 0.70225 | 0.68188 | 0.65325 | 0.43444 |
| S5 | Channel-wise HSV and ResNet-50 | 2,080 | 0.74750 | 0.72588 | 0.69813 | 0.48560 |

![Recomputed overall and class-specific retrieval performance](results/reproduced/comparison.png)

## Live app

Open the [public Streamlit demo](https://kvasir-medical-ir-rifkyrofiq.streamlit.app/). The [availability workflow](https://github.com/kayeprojects/kvasir-medical-image-retrieval/actions/workflows/streamlit-availability.yml) visits every six hours, uses Streamlit's public wake button if needed, and verifies that the ranked gallery renders. GitHub can delay a run or disable the schedule after 60 days of repository inactivity. Visitors can also wake the app from its Streamlit page.

## Run locally

On Windows, double-click **Start Image Lab.cmd** in the app folder. Keep its terminal open while using the browser. The launcher also detects an existing `kvasir-v1.zip` one directory above the app. If dependencies are missing, run the installation command printed by the launcher, then open it again.

Use a fresh Python 3.12 environment in the repository root. In **Retrieval**, select a class, query, feature representation and cutoff. Select **Compare** below any result to inspect it beside the query. **Evaluation** includes both the Colab and reproduced metrics. The **Dark mode** switch applies across all three views.

The app reads its rankings from the saved CPU evaluation. For display it uses a local original archive when `KVASIR_ARCHIVE` points to the Kvasir v1 ZIP, then locally generated contact sheets if present. A clean deployment fetches individual previews from the [MaTU-30 mirror](https://huggingface.co/datasets/Nousphera/MaTU-30). Its collection includes all 4,000 study images. The [preview manifest](results/reference/preview_manifest.csv) maps each original filename and SHA-256 digest to a mirror record. The app checks this identity before displaying the mirror’s resized copy. If the image service is unavailable, the local folder viewer can display extracted images in the browser.

```bash
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

The public repository excludes the feature archive, contact sheets and original images. For a new evaluation or notebook run, first follow [Feature reconstruction](docs/METHODS.md#feature-reconstruction) and place the generated features.npz under assets/. The private research package already contains these inputs. Run `python -m src.evaluation` to recompute all metrics. The notebook follows the same evaluation path.

## Evidence and verification

| File or directory | Interpretation |
|---|---|
| [results/reference](results/reference) | Colab exports, including the T4 environment, split and original measurements |
| assets/audit.json (local) | Independent descriptor extraction, checkpoint hash and duplicate audit |
| assets/features.npz (local) | Three normalized feature matrices, split mask, relative image keys and content hashes |
| [results/reproduced](results/reproduced) | New rankings, per-query scores, class summaries, comparison figure and run metadata |
| [Signed differences](results/reproduced/delta_retrieval_metrics.csv) | Reproduction minus the reference for every overall and class metric |
| [Top-ten decisions](results/reproduced/class_metrics_K10.csv) | Counts over query–gallery pairs, grouped by query class |
| [tests](tests) | Metric definitions, archive integrity and Streamlit interaction checks |

```bash
python -m unittest discover -s tests -v
python tests/check_app.py
# After local feature and preview reconstruction
python tests/check_release.py
```

The [run record](results/reproduced/run.json) reports the maximum absolute differences across the 45 metric rows. The archive check flags deviations of 0.005 or larger for investigation. This engineering check does not establish statistical equivalence.

## Dataset attribution and scope

K. Pogorelov et al., “KVASIR: A Multi-Class Image Dataset for Computer Aided Gastrointestinal Disease Detection,” *ACM MMSys*, 2017, pp. 164–169. [doi:10.1145/3083187.3083212](https://doi.org/10.1145/3083187.3083212).

[Simula's terms](https://datasets.simula.no//kvasir/) restrict Kvasir use to research and education. Other uses, including commercial use, require prior written permission. Local previews support inspection and are never used for extraction. The original image archive and model checkpoint are excluded. Folder labels provide a reproducible proxy for relevance. This project has no diagnostic application.
