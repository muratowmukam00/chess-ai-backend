# Chess AI Backend

FastAPI backend skeleton for Chess AI project.

## Run locally
source .venv/bin/activate
pip install -r requirements.txt
pip install -r dev-requirements.txt
python -m uvicorn app.main:app --reload --port 8000

##Run test
pytest