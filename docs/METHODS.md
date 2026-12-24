# Retrieval protocol and interpretation

## Research question

Does a global colour descriptor add information to a fixed deep representation for ranking Kvasir v1 images? S1 versus S2 compares two colour representations. S3 provides the deep baseline. S4 versus S5 changes the colour branch while keeping the backbone, fusion rule and split fixed.

## Corpus and partition

The experiment retains all 4,000 images in eight classes. The original notebook used seed 42 and sampled 100 queries per class, leaving 400 gallery items per class. The manifest fixes those exact memberships for reproduction. Reusing a seed alone would leave the result dependent on file ordering and sampling software.

The four pairs of byte-identical files remain within a single partition per pair. SHA-256 comparisons detect identical files. They cannot establish independence between patients, videos or visually similar frames. The analysis does not assume access to patient identifiers.

## Feature construction

1. Convert each image to RGB and resize directly to 224 × 224 pixels using bilinear interpolation. This follows the study protocol and differs from the default resize and centre crop packaged with the [Torchvision V2 weights](https://docs.pytorch.org/vision/stable/models/generated/torchvision.models.resnet50.html).
2. Convert the resized image to Pillow HSV. Each channel spans the half-open range [0, 256). S1 counts joint occupancy in a 16 × 8 × 8 grid. S2 concatenates the 16, 8 and 8 marginal frequencies. Apply L1 and then L2 normalization to each complete descriptor.
3. For S3, rescale RGB values to [0, 1] and standardize with means (0.485, 0.456, 0.406) and standard deviations (0.229, 0.224, 0.225). Freeze ResNet-50 in evaluation mode, replace the final classifier with the identity and normalize the pooled 2,048-dimensional vector. The experiment includes no fine-tuning, ROI segmentation or learned metric.
4. Concatenate one unit colour vector and the unit deep vector. Normalize the concatenation again. Its norm before the final normalization is √2. Thus the fused cosine equals one half of each branch cosine, regardless of the number of bins. S4 uses joint HSV and S5 uses channel-wise HSV.

A smaller descriptor changes the information retained. The marginal representation discards associations between channels while preserving their individual distributions. Its performance here cannot be attributed to dimensionality alone. A separate ablation would need to vary bin counts while holding the histogram type fixed.

## Ranking and measures

Each query is compared by cosine similarity with all 3,200 gallery items. The implementation sorts descending using NumPy's argsort on negated similarities, following the Colab procedure. Nearly tied scores can swap order across numerical libraries and hardware.

Let r(i) be 1 if the item at rank i shares the query label and 0 otherwise. Let H(k) be the sum of r(i) through rank k. There are 400 relevant gallery items for every query.

- P@K = H(K) / K and R@K = H(K) / 400 for K in {5, 10, 20}. The maximum possible R@10 is 0.025.
- AP = Σᵢ r(i) × H(i) / i / 400, summed across the full gallery. mAP averages AP over queries. Equal support means the average of the eight class means equals the overall mean.
- At K = 10 each class contributes 100 × 3,200 decisions. TP counts selected relevant items, FP counts selected irrelevant items, FN counts unselected relevant items and TN counts unselected irrelevant items. F1 = 2TP / (2TP + FP + FN). Specificity = TN / (TN + FP). A high specificity is expected when only ten positions are selected.

In per_query.csv, AP describes one query. In retrieval_metrics.csv, mAP describes a group. The query and gallery identifiers in top20.csv are zero-based row positions in split_manifest.csv, excluding its header. File paths in the manifest refer to the original Colab environment. Only the class and basename are needed locally.

## Interpretation and limits

S5 increased class mAP relative to S3 in six classes in the original run. Normal pylorus rose from 0.52677 to 0.63402. Normal cecum fell from 0.64692 to 0.60076 and normal Z-line fell from 0.48325 to 0.46699. The difference across classes warrants further study. Neither illumination nor equipment effects were measured.

This is a descriptive comparison on one split. The alternative descriptor was explored after inspecting earlier results. Any further search over bins or weights should use an internal validation partition and reserve independent data for confirmation. Cross-paper comparisons require the same gallery, relevance criteria and ranking depth.

## Feature reconstruction

Obtain [Kvasir version 1](https://datasets.simula.no//kvasir/) and the [official ImageNet-1K V2 checkpoint](https://download.pytorch.org/models/resnet50-11ad3fa6.pth). Place both outside the repository. The archive must contain kvasir-dataset followed by class directories. Run from the repository root.

```bash
python -m pip install -r requirements.txt
python -m pip install torch torchvision
python -m src.features ../kvasir-v1.zip ../resnet50-11ad3fa6.pth ../rebuilt --previews ../private_previews
python -m src.evaluation --features ../rebuilt/features.npz --output ../new-results
python -m src.previews ../private_previews ../rebuilt/sheets
```

For local app and notebook use, copy the contents of ../rebuilt into the repository's ignored assets directory. Install nbformat and ipykernel if you need to execute the notebook. PyTorch and Torchvision are required only for image feature extraction. The Streamlit app uses the recorded rankings with the packages in requirements.txt. The extractor checks the checkpoint SHA-256 digest and image membership before inference. The optional previews are for visual inspection. Use a matched torch and torchvision pair for the selected platform. Record the hardware, package versions and extraction time separately for each run.

## References

1. K. Pogorelov et al., “KVASIR: A Multi-Class Image Dataset for Computer Aided Gastrointestinal Disease Detection,” *ACM MMSys*, 2017, pp. 164–169. [DOI](https://doi.org/10.1145/3083187.3083212). Kvasir is restricted to research and education. Other uses require prior written permission.
2. K. He, X. Zhang, S. Ren and J. Sun, “Deep Residual Learning for Image Recognition,” *CVPR*, 2016, pp. 770–778. [DOI](https://doi.org/10.1109/CVPR.2016.90).
3. C. D. Manning, P. Raghavan and H. Schütze, *Introduction to Information Retrieval*, Cambridge University Press, 2008, sec. 8.4. [Evaluation of ranked retrieval results](https://nlp.stanford.edu/IR-book/html/htmledition/evaluation-of-ranked-retrieval-results-1.html).
