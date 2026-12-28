# RealEstiMate-CI-CD 🏡

Machine-learning web app that estimates house prices from property details using a Decision Tree Regression model served with FastAPI.

Live demo: https://real-esti-mate-ci-cd.vercel.app

> Predictions are estimates based on historical sample data, not valuations or financial advice. No accuracy metric is claimed here until a reproducible evaluation is recorded.

## Features
- FastAPI + Jinja2 web form
- Decision Tree Regression model (`decision_tree_model.pkl`) with saved feature columns
- Input validation for category, binary, area and coordinate fields
- Docker support for local/container runs

## Run locally
Python 3.12 recommended.
```bash
pip install -r requirements.txt
uvicorn main:app --reload
```
Open http://127.0.0.1:8000

## Deployment notes
Deployed live on Vercel Python serverless (`api/index.py`, `.python-version` 3.12). Heavy training files (CSVs, notebook, logo, Dockerfile, Jenkinsfile) are excluded from the function bundle via `vercel.json`; model pickle and template are included.

## CI/CD honesty note
The existing `Jenkinsfile` currently clones another owner's repository and pushes to another DockerHub account. It is retained as a pipeline example only and must be rewritten to this repository/registry and actually run before claiming Jenkins CI/CD for this deployment. The live Vercel deployment is Git-based auto-deploy, not Jenkins.

## Inputs
POSTED_BY (Owner/Dealer/Builder), construction/RERA/ready-to-move/resale flags, BHK count, BHK/RK, square feet, latitude and longitude.
