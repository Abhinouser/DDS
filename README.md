# Digital Deception Shield

An educational Django application for probabilistic phishing URL and synthetic speech risk assessment. It provides user accounts, a private analysis history, real database backed dashboard statistics, model setup status, training pipelines, and evaluation metrics. The application never opens submitted links. Audio is written to a temporary file and deleted after processing.

## Project status

The repository starts without datasets or trained model artifacts. This is intentional: the detectors show a setup message until you provide licensed, labeled data and train the corresponding models. No prediction, dashboard count, or metric is fabricated. `requirements.txt` installs Django and the ML/audio dependencies. MP3 decoding may additionally need FFmpeg on Windows.

## Features

- Django registration, login, logout, profile editing, password change, CSRF protection, and validated duplicate email prevention.
- User scoped detector pages, history, record details, deletion, filtering, search, and pagination.
- URL feature pipeline shared by training and inference; URL risk predictions only after a trained artifact is present.
- Librosa acoustic feature extraction and speaker-group split training pipeline for audio.
- Django ORM/SQLite statistics and Chart.js visualizations from actual analysis records.
- Model performance page reads evaluation metrics saved by training.
- WAV/MP3 extension, content type, and 10 MB upload checks; 30 second analysis cap; uploaded audio is not retained.

## Structure

```text
config/                 Django settings and entry points
accounts/               Authentication and profile forms/views
dashboard/              ORM statistics and model performance page
url_detector/           URL detector form and view
audio_detector/         Audio upload validation and view
analysis_history/       Per-user analysis model and history views
core/                   Landing, about, and settings pages
ml/url_detector/         URL feature extraction, training, prediction
ml/audio_detector/       Audio feature extraction, training, prediction
ml/saved_models/         Locally trained Joblib artifacts (ignored by git)
datasets/                User-provided datasets (ignored by git)
templates/               Shared and page templates
static/                  CSS and JavaScript
```

## Setup on Windows

Use an installed Python version. This project has been checked with Python 3.14; the command below uses the `python` interpreter on your `PATH`, so it does not require a separately installed 3.12 runtime. From PowerShell:

```powershell
python --version
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
```

If `python --version` does not show an installed Python, run `py -0p` to list interpreters. Install Python 3.12 only if you specifically want that version, then create the environment with `py -3.12 -m venv .venv`.

Set a private `DJANGO_SECRET_KEY` in `.env` before deployment. Local development has a fallback key for convenience; set `DJANGO_DEBUG=0` and configure `DJANGO_ALLOWED_HOSTS` in deployment. `python-dotenv` is installed; export the values in your shell or use a dotenv loader in your launch setup.

## Dataset setup and licenses

### Phishing URLs

Download the [LegitPhish Dataset](https://data.mendeley.com/datasets/hx4m73v2sf/2) from Mendeley Data. It includes full URLs and both classes; the dataset record states CC BY 4.0. Labels are `0=phishing, 1=legitimate`, while this trainer expects `1=phishing, 0=legitimate`, so convert the labels and retain attribution. UCI's Phishing Websites dataset is also CC BY 4.0, but its published records are precomputed features rather than raw URLs. Do not visit URLs in downloaded datasets.

After downloading and extracting the CSV, adapt the `URL` and `ClassLabel` columns:

```powershell
python -c "import pandas as pd; d=pd.read_csv(r'path\to\LegitPhish.csv'); d=d.rename(columns={'URL':'url','ClassLabel':'source_label'}); d['label']=(d['source_label']==0).astype(int); d[['url','label']].to_csv(r'datasets\url\urls.csv',index=False)"
```

Replace `path\to\LegitPhish.csv` with the extracted file path. If its columns use different names, inspect them first with `python -c "import pandas as pd; print(pd.read_csv(r'path\to\LegitPhish.csv', nrows=1).columns.tolist())"` and adjust the two names.

Train from the repository root:

```powershell
python -m ml.url_detector.train
```

Or pass a CSV path: `python -m ml.url_detector.train path\to\urls.csv`. Training holds out entire URL hostnames so URLs from the same host do not appear in both training and test partitions. It writes `ml/saved_models/url_model.joblib` with feature order and evaluation metrics. The artifact is ignored by git and should be regenerated from your documented data.

### Natural and synthetic speech

The [ASVspoof 2019 dataset](https://datashare.ed.ac.uk/items/31074a11-b6f6-4e92-a4ad-07093f8c0c45) provides bona fide and spoofed speech with speaker-disjoint partitions; its dataset page provides a license file. The ASVspoof 2019 data is distributed under the Open Data Commons Attribution License (ODC-By); read the included license and cite the dataset. Keep its official train/development/test split and speaker metadata. For this project's binary demo, map bona fide to label `0` and synthetic/converted speech to `1`; exclude replay attacks if the goal is generated voice specifically. The trainer expects `datasets/audio/features.csv` with `speaker_id,label` plus the 19 feature names in `ml/audio_detector/feature_extraction.py`. Extract features using the provided `extract_features(path)` function. Do not redistribute source audio unless its license permits it. Record the dataset version, license, speakers excluded, and preprocessing in the report. The grouped split keeps each speaker in one partition.

Prepare a metadata CSV with `filepath,speaker_id,label` (relative or absolute audio paths; label `0`=natural and `1`=synthetic), then extract the exact inference features:

```powershell
python -m ml.audio_detector.preprocess path\to\metadata.csv --audio-root path\to\audio --output datasets\audio\features.csv
```

For MP3, install FFmpeg and make it available on `PATH`. Train after feature extraction:

```powershell
python -m ml.audio_detector.train
```

Or pass a CSV path. The trainer writes `ml/saved_models/audio_model.joblib`. Until that artifact exists, the upload page reports that the model must be set up. Audio is capped at 30 seconds for extraction and 10 MB for upload.

## Database and application

```powershell
python manage.py makemigrations analysis_history
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Open <http://127.0.0.1:8000/>. Create an account, then use Dashboard, URL Detector, Audio Detector, History, Model Performance, About, Profile, and Settings in the sidebar. Dashboard counts and charts start empty and use only the signed-in user's saved analyses.

## Testing

```powershell
python manage.py test
python manage.py check
```

The tests cover registration, duplicate email handling, URL validation/feature shape, unavailable-model behavior, invalid audio extension, history privacy, delete method restrictions, and user scoped dashboard counts. A full prediction integration check requires installing the ML dependencies and supplying licensed datasets before training. Audio decoding is separately dependent on supported codec libraries.

## Evaluation and limitations

Training saves accuracy, precision, recall, F1, confusion matrix, and false positive rate from held-out data. The performance screen displays these values only when a trained artifact exists. Audio training uses separate speaker-grouped train, validation, and test partitions; it selects a decision threshold on validation speakers targeting at most 5% false positives, then reports the measured test false positive rate. These measurements depend on the chosen dataset and split and do not imply real-world accuracy. The URL detector uses lexical URL characteristics and cannot establish site reputation. Audio results may change with compression, noise, recording quality, and generators not represented in training. Class probabilities are not displayed as confidence because calibration has not been evaluated. Verify sensitive requests through another trusted channel.

## Future work

- Add calibration evaluation, temporal/domain-aware validation, and model/data version tracking.
- Add asynchronous audio processing and additional verified datasets with speaker-level metadata.
- Add account deletion, rate limiting, deployment security settings, and privacy-preserving audit controls.
