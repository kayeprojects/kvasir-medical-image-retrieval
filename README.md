# Hasil eksperimen image retrieval Kvasir v1

## Ringkasan
Eksperimen benar-benar dijalankan pada Kvasir v1 resmi, bukan angka simulasi. Audit menemukan 4.000 gambar, 8 kelas dengan 500 gambar per kelas. Split tetap menggunakan seed 42, 100 query dan 400 gallery per kelas (800 query, 3.200 gallery). Gambar identik biner dideteksi menggunakan SHA-256; empat kelompok duplikat (8 file) dijaga tetap di sisi split yang sama, sehingga tidak ada kelompok duplikat melintasi query-gallery.

Relevansi ditetapkan sebagai label kelas/folder yang sama. P@K = jumlah gambar relevan di K hasil teratas dibagi K. R@K menggunakan jumlah gambar relevan di gallery sebagai denominator. AP dihitung dari seluruh urutan gallery, kemudian dirata-ratakan atas semua query menjadi mAP.

## Skenario
- S1: histogram warna HSV 16×8×8; cosine similarity.
- S2: fitur pooled 2.048 dimensi ResNet-50 pretrained ImageNet-1K V2, bobot dibekukan; cosine similarity. Tidak ada fine-tuning atau kepala klasifikasi yang dilatih.
- S3: konkatenasi berbobot sama dari histogram HSV dan fitur ResNet-50 yang masing-masing dinormalisasi L2, lalu normalisasi ulang; cosine similarity.

## Skor keseluruhan
| Skenario | P@5 | P@10 | P@20 | R@5 | R@10 | R@20 | mAP |
|---|---:|---:|---:|---:|---:|---:|---:|
| S1 HSV | 0.5738 | 0.5560 | 0.5360 | 0.0072 | 0.0139 | 0.0268 | 0.3587 |
| S2 ResNet-50 | 0.7478 | 0.7239 | 0.6967 | 0.0093 | 0.0181 | 0.0348 | 0.4516 |
| S3 Fusi | 0.7022 | 0.6819 | 0.6533 | 0.0088 | 0.0170 | 0.0327 | 0.4344 |

S2 mendapatkan nilai terbaik pada semua metrik agregat. Fusi S3 lebih baik daripada HSV S1, tetapi tidak mengungguli S2.

## Kondisi komputasi dan batas klaim
Dijalankan pada Windows 11 dengan CPU saja (8 thread), Python 3.14.2, PyTorch 2.15.0+cpu, torchvision 0.29.2+cpu, batch size 32; GPU tidak digunakan. Ini hasil satu split tetap dan relevansi berbasis kelas, sehingga bukan klaim performa klinis atau generalisasi lintas institusi. Hasil paper lain tidak dibandingkan langsung karena split, protokol, dan definisi relevansinya mungkin berbeda.

## Berkas
- `retrieval_metrics.csv` / `.json`: metrik agregat dan per kelas beserta konfigurasi runtime.
- `dataset_audit.json`: hitungan gambar dan audit duplikat.
- `split_manifest.csv`: penetapan query/gallery setiap berkas; kolom path menunjuk lokasi dataset saat eksperimen dijalankan.
- `retrieval_examples.csv`: 5 hasil teratas dari sampel query untuk setiap skenario; path juga menunjuk lokasi dataset saat eksperimen.
- `run_kvasir_retrieval.py`: skrip evaluasi, membutuhkan arsip dataset resmi serta dependensi Python/PyTorch yang tercatat di JSON.

Dataset resmi dan sitasi dataset: [Kvasir v1 – Simula](https://datasets.simula.no/kvasir/); Pogorelov et al., “KVASIR: A Multi-Class Image Dataset for Computer Aided Gastrointestinal Disease Detection,” MMSys 2017, DOI [10.1145/3083187.3083212](https://doi.org/10.1145/3083187.3083212).
