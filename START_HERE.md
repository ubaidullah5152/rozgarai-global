# RozgarAI
- `backend/`  Python server and agent
- `frontend/` web page

## Run
    cd backend
    pip install -r requirements.txt
    python server.py
Before running, copy `backend/.env.example` to `backend/.env` and add your Groq and Tavily keys.
Open http://localhost:8000. The backend serves the frontend, so only one terminal is needed.

Old Streamlit version (from inside `backend`): `streamlit run app.py`
