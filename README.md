# Web-based Visual Analytics Framework for EEG Motor Imagery Signals

A lightweight, browser-based visual analytics platform for exploring Electroencephalography (EEG) Motor Imagery (MI) data. The system processes neuroimaging volumes into an interactive 3D brain model with anatomical region segmentation and EEG electrode mapping, all rendered in real-time using WebGL.

This repository publishes the software and LaTeX manuscript from the final submission of Elias Lehner's bachelor's thesis at TU Wien. Its Git history begins with the submission snapshot. [Read the submitted thesis (PDF)](https://drive.google.com/file/d/1_g8gAhzQPrUiFBp0oRyYCE09QJaOjcni/view) · [LaTeX source](bsc/main.tex)

---

## Table of Contents

- [Overview](#overview)
- [Screenshot](#screenshot)
- [Features](#features)
- [Architecture](#architecture)
- [Technology Stack](#technology-stack)
- [Project Structure](#project-structure)
- [Prerequisites](#prerequisites)
- [Installation](#installation)
- [Configuration](#configuration)
- [Usage](#usage)
- [Dataset](#dataset)
- [License](#license)

---

## Overview

Interpreting raw EEG signals for Motor Imagery Brain-Computer Interfaces (BCI) remains a significant challenge due to the high dimensionality and abstract nature of the data. Traditional analysis tools are often desktop-bound, resource-intensive, and lack intuitive spatial visualisation.

This project provides a web-based alternative: a pipeline that converts structural MRI data (NIfTI volumes) into a region-segmented 3D brain mesh, maps EEG electrodes from the international 10-20 system onto the cortical surface, and renders the result as an interactive 3D viewer in any modern web browser. The system is designed around the [BCI Competition IV-2a dataset](https://www.bbci.de/competition/iv/) (22-channel EEG, 9 subjects, 4 motor imagery classes) and the Destrieux 2009 cortical atlas.

### Reproducing the thesis examples

The dashboard opens with the processed A03 training session and the full-resolution mesh (240,040 vertices and 477,984 faces). The [frontend setup](#3-set-up-the-frontend) and [start command](#start-the-frontend) are sufficient to explore the examples.

- **Hand lateralisation.** Select the Mu band, all six runs and left-hand imagery. In the **Curves** tab, choose C3 and C4 in turn from the channel menu. At 0.75 s after the cue (pre-cue baseline window `[-0.5, 0.0) s`, 10 bins from `-0.50 s` to `-0.05 s`), C3 reads −58.3% and C4 reads −66.5%. Section 4.2 of the thesis gives the calculation used for these results: the backend scales each trial's band power by a per-class, per-channel grand baseline, and the browser averages the selected trials before computing the Pfurtscheller ratio of means `(mean_power(t) - baseline) / baseline * 100`. For comparison, averaging per-trial percentages as described on p. 22 over the same 69 clean trials and `[-0.5, 0.0) s` baseline yields C3 = +1.0% and C4 = −22.5%, because individual trials with near-zero pre-cue power skew the mean upward (Section 4.2 explains why the ratio of means is used instead).
- **Two-class contrast.** Selecting two classes makes the **Contrast Mode** button available. Turn it on and choose ERD or ERS to see which class has the stronger response in each region. With contrast off, the cortex shows the mean of the selected classes, as in the two-class example on p. 47.
- **Thresholding.** In the right-hand Mu example on p. 52, entering 44 hides regions with an absolute ERD/ERS value below 44 percentage points. At 0.75 s this hides the C4 response (−42.3%) and retains C3 (−82.5%). The threshold is expressed in the same units as the signal.

---

## Screenshot

![Multi-view screenshot of the interactive 3D brain viewer](data/img/brainviewer.png)

---

## Features

- **3D Brain Mesh Generation** -- Isosurface extraction from T1-weighted MRI volumes using Marching Cubes, with optional mesh decimation for performance tuning.
- **Destrieux Atlas Segmentation** -- Automated region labelling of every mesh vertex against the Destrieux 2009 cortical atlas, with volumetric gap-filling and mesh-adjacency propagation for unlabelled vertices.
- **EEG Electrode Mapping** -- Projection of 22 standard 10-20 electrode positions onto the cortical surface via MNI-to-voxel coordinate transformation and inward ray-casting.
- **Interactive 3D Viewer** -- WebGL brain model with orbit controls and left, top and right views. Hover over the cortex to see the region name and its ERD/ERS value when available.
- **SSAO Post-Processing** -- Screen-Space Ambient Occlusion to enhance the visual depth of cortical sulci and gyri.
- **EEG controls and timeline** -- Select runs, motor imagery classes and frequency bands. Click the timeline to inspect the cortical response at a particular time.
- **Configurable Pipeline** -- Set input and output paths, mesh resolution and registration options in `backend/.env`.

---

## Architecture

The project follows a two-stage architecture:

1. **Backend (Python)** -- An offline processing pipeline that reads NIfTI neuroimaging volumes, generates a region-coloured brain mesh (PLY), maps EEG electrodes to cortical regions, and exports all data as static assets (PLY mesh + JSON metadata) for the frontend.

2. **Frontend (Next.js / Three.js)** -- A client-side web application that loads the pre-processed PLY mesh and JSON metadata, then renders an interactive 3D brain viewer with region tooltips, an ERD/ERS overlay and a timeline of EEG responses.

The backend does not serve data at runtime. All processing is done ahead of time, and the frontend consumes the resulting static files.

```
NIfTI Volumes ──> [Backend Pipeline] ──> PLY Mesh + JSON ──> [Frontend Viewer]
  (T1w, Mask)      (Python / MNE)        (Static Assets)     (Next.js / Three.js)
```

---

## Technology Stack

### Backend

| Component | Purpose |
|---|---|
| Python 3.10+ | Pipeline runtime |
| MNE-Python | EEG montage and electrode coordinate retrieval |
| nibabel | NIfTI file I/O |
| nilearn | Destrieux atlas fetching and resampling |
| scikit-image | Marching Cubes isosurface extraction |
| Open3D | Mesh processing, decimation, PLY export, optional viewer |
| PyTorch | Device detection and tensor-loading helpers |
| NumPy / SciPy | Array operations, distance transforms |

### Frontend

| Component | Version | Purpose |
|---|---|---|
| Next.js | 16.1.6 | React framework (App Router) |
| React | 19.2.3 | UI component model |
| Three.js | 0.183.1 | WebGL 3D rendering, SSAO post-processing |
| Vanilla CSS | -- | Styling (no UI framework dependencies) |

---

## Project Structure

```
EEG/
|-- backend/
|   |-- main.py                         Pipeline entry point
|   |-- config.py                       Centralised configuration (dataclass + .env)
|   |-- .env.example                    Example environment variables
|   |-- model/
|   |   |-- loader.py                   NIfTI loading, masking, normalisation
|   |   `-- pointcloud.py               Marching Cubes mesh generation + region mapping
|   |-- regions/
|   |   |-- atlas.py                    Destrieux atlas fetching, resampling, gap-fill
|   |   |-- palette.py                  Region colour palette generation
|   |   `-- mapping.py                  Legacy PLY vertex-to-region mapping
|   |-- electrode/
|   |   `-- mapping.py                  Electrode-to-region mapping + JSON export
|   |-- eeg/
|   |   |-- loader.py                   GDF loading and event decoding
|   |   |-- processing.py               EEG epoching, filtering, and features
|   |   `-- export.py                   Browser-ready EEG JSON export
|   |-- viewer/
|   |   `-- viewer.py                   Interactive Open3D desktop viewer
|   `-- testing/
|-- frontend/
|   |-- app/
|   |   |-- layout.js                   Root layout and metadata
|   |   |-- page.js                     Main page with state management
|   |   |-- globals.css                 Full CSS design system
|   |   |-- lib/
|   |   |   `-- eeg.js                  EEG data helpers
|   |   `-- components/
|   |       |-- BrainViewer.jsx         Three.js renderer + SSAO + hover + highlight
|   |       |-- DatasetPanel.jsx        Dataset controls and metadata panel
|   |       |-- ElectrodeSidebar.jsx    Legacy electrode list
|   |       |-- InfoPopup.jsx           Help for dashboard controls
|   |       |-- Timeline.jsx            EEG timeline container
|   |       |-- TimelineCurves.jsx      EEG curve visualisation
|   |       `-- TimelineHeatmap.jsx     EEG heatmap visualisation
|   |-- public/data/                    Static assets served to the browser
|   |   |-- brain_mesh_destrieux_mapped.ply
|   |   |-- region_metadata.json
|   |   `-- eeg_data.json
|   `-- package.json
|-- data/
|   |-- eeg/
|   |   `-- README.md                  Instructions for obtaining the raw recordings
|   |-- img/
|   |   |-- brainviewer.png            Frontend screenshot used in this README
|   |   |-- Placement_Electrodes.png
|   |   |-- 3D Electrodes Mapping.png
|   |   `-- model-types.png
|   |-- model/
|   |   `-- mapped/brainmapping_exports/
|   |       `-- brain_mesh_destrieux_mapped.ply
|   `-- nfbs/
|       |-- A00063008_NFB3_T1w.nii
|       |-- A00063008_NFB3_T1w_brain.nii
|       `-- A00063008_NFB3_T1w_brainmask.nii
|-- doc/
|   |-- Dataset_Desc_2a.md
|   `-- Dataset_Desc_2a.pdf
|-- bsc/                               Submitted Overleaf project
|   |-- main.tex                       Thesis entry point
|   |-- text/                          Chapters and bibliography
|   `-- graphics/                      Figures and tables
|-- requirements.txt
|-- README.md
`-- .gitignore
```

---

## Prerequisites

- **Dashboard:** Node.js 20.9 or later with npm, and a WebGL 2-capable browser.
- **Offline data processing:** Python 3.10 or later.

---

## Installation

### 1. Get the project

On GitHub, choose **Code → Download ZIP** and extract the archive, or clone the HTTPS URL shown under **Code**. Open a terminal in the directory containing this README.

To run the submitted dashboard, go directly to [frontend setup](#3-set-up-the-frontend) and [start the frontend](#start-the-frontend). The Python environment is needed to regenerate the data offline.

### 2. Set up the Python environment

```bash
python -m venv venv
```

Activate the virtual environment:

Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

macOS or Linux:

```bash
source venv/bin/activate
```

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

### 3. Set up the Frontend

```bash
cd frontend
npm ci
cd ..
```

### 4. Prepare the inputs for the offline pipeline

The repository includes the sample NIfTI volumes used by the backend pipeline in `data/nfbs/`. These files are from the Neurofeedback Skull-stripped (NFBS) repository, collected as part of the Enhanced Rockland Sample Neurofeedback Study. The pipeline expects three files:

- `A00063008_NFB3_T1w.nii` -- Full T1-weighted MRI volume
- `A00063008_NFB3_T1w_brain.nii` -- Skull-stripped brain volume
- `A00063008_NFB3_T1w_brainmask.nii` -- Binary brain mask

To regenerate the EEG export used in the thesis, obtain the A03 training session and save it locally as `data/eeg/A03T.gdf`. Without that input the pipeline generates synthetic demo data. The browser can display the committed A03 export without the raw recording. [GDF download instructions](data/eeg/README.md) · [Subject-selection benchmark](bsc/graphics/figure-3-subject-selection.png)

To process another subject, place their labelled training GDF in `data/eeg/`, set `EEG_SUBJECT` to the subject code and use `EEG_SESSION=T` in `backend/.env`. Original competition evaluation files contain unknown cues, so the pipeline falls back to demo data for those files.

---

## Configuration

To configure the offline pipeline, copy the [example configuration](backend/.env.example) to `backend/.env` from the project root:

```bash
cp backend/.env.example backend/.env
```

Key configuration options:

| Variable | Description | Default |
|---|---|---|
| `BRAIN_NII_PATH` | Path to skull-stripped brain NIfTI | `./data/nfbs/A00063008_NFB3_T1w_brain.nii` |
| `BRAIN_T1W_NII_PATH` | Path to full T1w volume | `./data/nfbs/A00063008_NFB3_T1w.nii` |
| `BRAIN_MASK_NII_PATH` | Path to brain mask | `./data/nfbs/A00063008_NFB3_T1w_brainmask.nii` |
| `MESH_TARGET_FACES` | Decimation target (0 = full resolution) | `0` in the thesis configuration and `.env.example`, `300000` when unset |
| `MC_LEVEL` | Marching Cubes isosurface intensity level | `0.15` |
| `DEVICE` | PyTorch device setting (`auto`, `cpu`, `cuda`, `mps`) | `auto` |
| `SHOW_VIEWER` | Launch Open3D viewer after pipeline | `true` in `.env.example`, `false` when unset |
| `COPY_MAPPED_MESH_TO_FRONTEND` | Copy the generated PLY to the frontend | `true` in `.env.example`, `false` when unset |
| `EEG_CHANNELS` | Comma-separated list of 10-20 channel names | 22-channel standard set |
| `EEG_SUBJECT` | BCI IV-2a subject ID; default is the A03 exemplar | `A03` |
| `EEG_REFERENCE` | EEG spatial reference: `csd` (surface Laplacian) or `car` | `csd` |
| `REGISTRATION_TRANSFORM` | Atlas→subject registration: `SyN` (nonlinear) or `Affine` | `SyN` |

The [backend configuration](backend/config.py) defines all settings and their defaults.

---

## Usage

### Run the backend pipeline

From the project root:

```bash
python -m backend.main
```

This executes the full processing pipeline:

1. Load NIfTI volumes (T1w + brain mask)
2. Fetch and resample the Destrieux 2009 atlas
3. Gap-fill unlabelled brain voxels
4. Generate the brain mesh via Marching Cubes
5. Assign region IDs per vertex (forward-carry from atlas)
6. Map EEG electrodes to cortical regions
7. Write `region_metadata.json` and `eeg_data.json` to `frontend/public/data/`. With `COPY_MAPPED_MESH_TO_FRONTEND=true`, the pipeline also copies `brain_mesh_destrieux_mapped.ply` there.

### Start the frontend

```bash
cd frontend
npm run dev
```

Open [http://localhost:3000](http://localhost:3000) in a browser to view the interactive 3D brain model.

---

## Dataset

The repository uses two external data sources: NFBS neuroimaging data for the structural brain model and BCI Competition IV-2a EEG data for motor imagery signals.

### NFBS / Enhanced NKI-RS Neurofeedback Data

The included NIfTI files in `data/nfbs/` are sourced from the **Neurofeedback Skull-stripped (NFBS) repository**:

- `A00063008_NFB3_T1w.nii`
- `A00063008_NFB3_T1w_brain.nii`
- `A00063008_NFB3_T1w_brainmask.nii`

NFBS is a database of 125 manually skull-stripped T1-weighted anatomical MRI scans. It provides gold-standard training and testing data for skull-stripping and related machine-learning workflows, and was collected as part of the Enhanced Rockland Sample Neurofeedback Study.

Source pages:

- [NFBS dataset and downloads on GigaDB](https://gigadb.org/dataset/100241)
- [NFBS GigaScience data note (full text)](https://pmc.ncbi.nlm.nih.gov/articles/PMC5080782/)
- [NKI-RS About page](https://rocklandsample.org/about)

### BCI Competition IV-2a EEG Data

The visualisation framework is designed around the **BCI Competition IV-2a dataset**, listed by BNCI Horizon 2020 as **Four class motor imagery (001-2014)**, a standard benchmark for motor imagery EEG research:

- **Subjects**: 9
- **Motor imagery classes**: Left Hand, Right Hand, Feet, Tongue
- **Electrodes**: 22 Ag/AgCl channels (international 10-20 system)
- **Sampling rate**: 250 Hz
- **Bandpass filter**: 0.5--100 Hz (recording), 8--30 Hz (Mu/Beta isolation for MI analysis)
- **Source recording for the thesis examples**: `data/eeg/A03T.gdf` (subject A03, training session, downloaded separately)
- **License**: [Creative Commons Attribution No Derivatives 4.0 International (CC BY-ND 4.0)](https://creativecommons.org/licenses/by-nd/4.0/)
- **Licensor**: Institute for Knowledge Discovery, Graz University of Technology

For full details on the dataset structure, event types, and evaluation criteria, see the [dataset description](doc/Dataset_Desc_2a.md).

**Reference**: C. Brunner, R. Leeb, G. R. Mueller-Putz, A. Schloegl, and G. Pfurtscheller, "BCI Competition 2008 -- Graz data set A," Institute for Knowledge Discovery, Graz University of Technology, Austria, 2008.

Source page: [BNCI Horizon 2020 data sets - Four class motor imagery (001-2014)](https://bnci-horizon-2020.eu/database/data-sets)

---

## License

This project is developed as part of a Bachelor Thesis at TU Wien. Please contact the author for licensing information about the project code and original project materials.

Third-party data remains governed by its original source terms:

- NFBS neuroimaging data: cite the NFBS data note by Puccio et al. (2016). The GigaScience article is distributed under CC BY 4.0, and the article states that the CC0 public-domain waiver applies to data made available in the article unless otherwise stated.
- BCI Competition IV-2a / BNCI Horizon 2020 dataset 001-2014: licensed as CC BY-ND 4.0, with attribution to the Institute for Knowledge Discovery, Graz University of Technology.
