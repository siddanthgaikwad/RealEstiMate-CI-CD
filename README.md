# RealEstiMate-CI-CD 🏡

Machine-learning web app that estimates house prices from property details using a Decision Tree Regression model served with FastAPI.

Live demo: https://realestimate.vercel.app

> Predictions are estimates based on historical sample data, not valuations or financial advice. No accuracy metric is claimed here until a reproducible evaluation is recorded.

## Features
- FastAPI + Jinja2 web form
- Decision Tree Regression model (`decision_tree_model.pkl`) with saved feature columns
- Input validation for category, binary, area and coordinate fields
- `/health` endpoint (reports whether the model loaded)
- Docker support for local/container runs

## Run locally
Python 3.12 recommended.
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload
```
Open http://127.0.0.1:8000 and check http://127.0.0.1:8000/health

## Tests
```bash
pip install -r requirements-dev.txt
python -m unittest discover -s tests -v
```

## Docker (local)
```bash
docker build -t realestimate:local .
docker run -d --name realestimate --restart unless-stopped -p 8000:8000 realestimate:local
curl http://127.0.0.1:8000/health
```

## Deployment notes
Deployed live on Vercel Python serverless (`api/index.py`, `.python-version` 3.12). Heavy training files (CSVs, notebook, logo, Dockerfile, Jenkinsfile) are excluded from the function bundle via `vercel.json`; model pickle and template are included.

## CI/CD honesty note
The `Jenkinsfile` is a **legacy example only — do not run it as-is and do not claim Jenkins CI/CD**. It is not configured on any Jenkins server for this project and has not been run for this deployment. The previous version cloned another owner's repository and pushed to another DockerHub account with a fake test stage; those references have been removed, but the file would still need to be rewritten/verified against this repository and actually run before claiming Jenkins CI/CD. The live Vercel deployment is Git-based auto-deploy, not Jenkins.

## Inputs
POSTED_BY (Owner/Dealer/Builder), construction/RERA/ready-to-move/resale flags, BHK count, BHK/RK, square feet, latitude and longitude.

## Architecture
FastAPI app (`main.py`, Jinja2 form in `templates/form.html`) loads the pre-trained Decision Tree (`decision_tree_model.pkl` + `model_columns.pkl`, already in this repository) at startup and serves predictions + `/health`. Vercel Python serverless entry is `api/index.py`; Docker runs the same app with Uvicorn. Training data/notebook (`Train.csv`, `Test.csv`, `HousePricePrediction.ipynb`) are reference material, not needed to serve.

## Environment
No environment variables or secrets are required to run the app.

## Limitations
- Output is an **estimate only** from historical sample data — not a valuation, appraisal or financial advice. No accuracy metric is claimed without a reproducible held-out evaluation.
- A single Decision Tree can overfit and extrapolates poorly outside the training data's cities/price ranges; unusual inputs may give implausible estimates.
- `joblib.load` executes pickle code: only run with this repository's own model files.
- Jenkinsfile is a legacy example only (see CI/CD honesty note above) — **no Jenkins CI/CD is claimed**; live deployment is Vercel Git-based auto-deploy.

## Author
Gaikwad Siddanth — https://github.com/siddanthgaikwad · https://www.linkedin.com/in/siddanthgaikwad
