# Life-Event Triggered Product Advisor — POC

Detects recurring education-fee debit patterns in transaction narrations and
surfaces a confidence-scored product recommendation. Synthetic data only —
no real customer information.

## How it works

- `data/transactions.csv` — synthetic transactions for 20 customers, 6 of
  whom carry a deliberate recurring "school fee" pattern.
- `app.py` — detection logic: scans narrations for education-related
  keywords, scores confidence based on how many distinct months the pattern
  appears in and how consistent the amount is.
- `templates/index.html` — dashboard showing every customer, whether a
  signal was detected, confidence %, and the recommended product.

## Run locally

```bash
pip install -r requirements.txt
python app.py
# open http://localhost:5000
```

## Deploy to Render

1. Push this folder to a new GitHub repository.
2. In Render: **New +** → **Web Service** → connect the repo.
3. Settings:
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `gunicorn app:app`
   - **Environment:** Python 3
4. Deploy — Render will give you a public URL to include in your submission.

No environment variables are required for this app.
