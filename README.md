# Ikimina Savings

> Project #68 - [Manzi's 100 GitHub Projects Roadmap](https://github.com/Manzi-ol)

A digital ikimina: members save together, request loans against their savings, and track repayments. All balances are derived from the ledger.

## Features

- Member directory with savings totals
- Contribution ledger per member
- Loan requests capped at 3x the member's savings
- Approval and repayment workflow
- Group dashboard with savings and outstanding loans

## Run

```bash
python -m venv .venv
.venv\Scripts\activate        # Windows
source .venv/bin/activate      # macOS / Linux
pip install -r requirements.txt
python app.py
```

Open http://127.0.0.1:5000. Data is stored in `app.db` (SQLite) next to the code.

## Routes

| Method | Path | Purpose |
|--------|------|---------|
| GET | `/` | Dashboard |
| GET | `/t/members/` | List Members |
| GET/POST | `/t/members/new` | Create Member |
| GET/POST | `/t/members/<id>/edit` | Edit Member |
| POST | `/t/members/<id>/delete` | Delete Member |
| GET | `/t/contributions/` | List Contributions |
| GET/POST | `/t/contributions/new` | Create Contribution |
| GET/POST | `/t/contributions/<id>/edit` | Edit Contribution |
| POST | `/t/contributions/<id>/delete` | Delete Contribution |
| GET | `/t/loans/` | List Loans |
| GET/POST | `/t/loans/new` | Create Loan |
| GET/POST | `/t/loans/<id>/edit` | Edit Loan |
| POST | `/t/loans/<id>/delete` | Delete Loan |
| GET | `/t/repayments/` | List Repayments |
| GET/POST | `/t/repayments/new` | Create Repayment |
| GET/POST | `/t/repayments/<id>/edit` | Edit Repayment |
| POST | `/t/repayments/<id>/delete` | Delete Repayment |
| GET | `/members/<id>` | Member ledger |
| POST | `/contribute` | Add savings |
| POST | `/loans/request` | Request loan |
| POST | `/loans/<id>/approve` | Approve |
| POST | `/loans/<id>/repay` | Record repayment |

## Test

```bash
python -m unittest -v
```

## Layout

| File | Purpose |
|------|---------|
| `app.py` | App spec, custom routes and business rules |
| `kit.py` | Shared dashboard, CRUD screens, validation and UI |
| `test_app.py` | Tests |
| `requirements.txt` | Flask |

## How it works

Balances are never edited directly. Contributions, approved loans and repayments are rows, and the dashboard sums them. That keeps the books auditable and makes the tests easy to reason about.

---

Built by [Manzi](https://github.com/Manzi-ol) - Phase 4: Full Stack & Impact.

## Deploy

[![Deploy to Render](https://render.com/images/deploy-to-render-button.svg)](https://render.com/deploy?repo=https://github.com/Manzi-ol/ikimina-savings)

The repo ships a `render.yaml` blueprint, a `Procfile`, and a `Dockerfile`, so it can run on any container host:

```bash
docker build -t ikimina-savings .
docker run -p 8000:8000 -e PORT=8000 ikimina-savings
```
