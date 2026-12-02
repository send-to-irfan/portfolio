# Portfolio: Irfan Ullah

Live site (GitHub Pages, source = `/docs`): https://send-to-irfan.github.io/portfolio/

Ten independent projects, one repository each:

- [Skin Cancer Detection (Benign vs Malignant)](https://github.com/send-to-irfan/maia-skin-cancer): Dermoscopy
- [Pneumonia Detection from Chest X-rays](https://github.com/send-to-irfan/maia-pneumonia-xray): Chest X-ray
- [Brain Tumour MRI Classification (4 classes)](https://github.com/send-to-irfan/maia-brain-tumor-mri): MRI
- [COVID-19 Radiography (4-class chest X-ray)](https://github.com/send-to-irfan/maia-covid-radiography): Chest X-ray
- [Malaria Parasite Detection in Blood Smears](https://github.com/send-to-irfan/maia-malaria-cells): Microscopy
- [Breast Ultrasound Lesion Classification](https://github.com/send-to-irfan/maia-breast-ultrasound): Ultrasound
- [Lung and Colon Cancer Histopathology (LC25000)](https://github.com/send-to-irfan/maia-lung-colon-histopathology): Histopathology
- [Alzheimer's Disease Staging from MRI](https://github.com/send-to-irfan/maia-alzheimer-mri): MRI
- [Brain MRI Lesion Segmentation (LGG, U-Net)](https://github.com/send-to-irfan/maia-lgg-mri-segmentation): MRI (segmentation)
- [Diabetic Retinopathy Grading (APTOS 2019, QWK)](https://github.com/send-to-irfan/maia-aptos-diabetic-retinopathy): Retinal fundus

## Update after training a project
Clone the project repos next to this one (`../maia-skin-cancer`, ...), then:
```bash
python tools/build_portfolio.py        # reads ../<repo>/results/*/metrics.json, fills the project cards in docs/index.html + docs/img/
git add -A && git commit -m "Update results" && git push
```
The page itself is `docs/index.html` (hand-designed); only the section between `MI-PROJECTS:START/END` is generated.
