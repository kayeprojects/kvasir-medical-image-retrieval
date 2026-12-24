# Code Ocean reproduction guide

## Capsule title

Comparative Image Retrieval on Kvasir v1 Using HSV Histograms, Frozen ResNet-50, and Feature Fusion

## Abstract for the capsule record

This capsule evaluates five feature representations for content-based retrieval of gastrointestinal endoscopy images from Kvasir v1. It recomputes cosine rankings for 800 queries against 3,200 gallery images using archived joint HSV, channel-wise HSV and frozen ResNet-50 descriptors. It derives two equal-weight fusions, evaluates precision and recall at three cutoffs, and measures average precision over the full gallery. It reports per-class results and signed differences from the reference experiment. The original experiment achieved its highest mean average precision with channel-wise HSV fusion. The results describe visual retrieval under class-based relevance and have no diagnostic interpretation.

**Keywords**  
Content-based image retrieval, endoscopy, Kvasir, colour histogram, ResNet-50, feature fusion, reproducibility.

## Capsule setup

1. Sign in through the [Code Ocean Open Science Library](https://codeocean.com/). Creation and execution require [eligible account access](https://docs.codeocean.com/osl-guide/getting-started/who-can-use-the-open-science-library).
2. Create a blank compute capsule. Extract the supplied capsule ZIP locally. Copy the **contents** of code into /code and the **contents** of data into /data. Preserve the reference subdirectory. Leave /results empty. Avoid nesting a second code directory. To build from the public repository, reconstruct the local assets as described in the methods guide and then run `python codeocean/build.py ../Kvasir_CodeOcean` from the repository root.
3. Select Python 3.12 on a CPU environment. In the environment editor, add the two pip packages from code/requirements.txt, numpy==2.2.6 and matplotlib==3.10.3. Install them at build time. No GPU, secrets, external download or live service is required at run time.
4. Set /code/run as the file to run. Execute a reproducible run. This script uses paths relative to /code, reads /data/features.npz and /data/reference, and writes to /results. In an extracted local copy, `bash code/run` uses the same layout.
5. Inspect the outputs below. Retain the run identifier, timestamp, console output and capsule link for the submission record. Record a DOI only when the platform has assigned one.
6. Complete the author and affiliation fields, obtain co-author agreement and check licensing with the institution before requesting public review. Do not assign an unrestricted licence to Kvasir material. Follow the [publication guide](https://docs.codeocean.com/osl-guide/publishing-on-code-ocean/publishing-on-code-ocean-an-overview). A successful run does not establish curator approval.

## What this run establishes

The offline capsule starts from the archived descriptors. It performs ranking and evaluation for all five scenarios. It does not repeat CNN inference. For image-level reconstruction, use the [full source repository](https://github.com/kayeprojects/kvasir-medical-image-retrieval) and its feature reconstruction instructions.

| Output under /results | Expected evidence |
|---|---|
| retrieval_metrics.csv | 45 rows, five overall and forty class-specific |
| class_metrics_K10.csv | 40 rows with counts and support |
| per_query.csv | 4,000 query–scenario records |
| top20.csv | 80,000 query–gallery results |
| delta_retrieval_metrics.csv and delta_class_metrics_K10.csv | Signed differences from the Colab exports |
| run.json | Feature digest, runtime, duplicate checks and maximum differences |
| comparison.png | Overall scores and a class mAP matrix |

Reference mAP values for S1 through S5 are 0.35870, 0.40314, 0.45159, 0.43444 and 0.48560. Inspect the signed differences before interpreting small discrepancies. Original T4 extraction time belongs to the reference experiment only.

## Data acknowledgement

K. Pogorelov et al., “KVASIR: A Multi-Class Image Dataset for Computer Aided Gastrointestinal Disease Detection,” *ACM MMSys*, 2017, pp. 164–169. [DOI](https://doi.org/10.1145/3083187.3083212). [Dataset conditions](https://datasets.simula.no//kvasir/) restrict use to research and education. Other uses require prior written permission.
