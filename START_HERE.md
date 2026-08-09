# START HERE

1. Open this folder in VS Code.
2. Open Terminal.
3. Run:

```powershell
python -m venv .venv
.\.venv\Scripts\activate
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --reload
```

4. Open **http://127.0.0.1:8000/**
5. Upload a JPG/PNG/WEBP vehicle image.
6. Wait for the result cards to populate.

Swagger: http://127.0.0.1:8000/docs
