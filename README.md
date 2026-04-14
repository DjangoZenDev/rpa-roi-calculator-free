# Django RPA ROI Calculator — Free Edition

![RPA ROI Calculator](docs/screenshots/hero.png)

**Interactive RPA Return-on-Investment Calculator & Dashboard**

A free, fully functional Django application for calculating Return on Investment for Robotic Process Automation (RPA) initiatives. Enter your process details and instantly see monthly savings, annual ROI, payback period, and 36-month projections.

**By [DjangoZen](https://djangozen.com)** | Django 5.2 LTS | Python 3.12+

---

## What's Included (Free)

- Real-time ROI calculation with instant live preview
- 6 key metrics: Monthly Savings, Annual Savings, ROI %, Time Saved, Payback Period, Break-Even Month
- 36-month projection charts (Savings vs. Cost + Net Benefit)
- CSV export
- User authentication (register, login, profile)
- Dark mode
- Help Center (3 pages)
- 1 project, 2 scenarios per project

## Want More?

The **Premium Edition** on [DjangoZen](https://djangozen.com) adds:

- Unlimited projects and scenarios
- FTE Savings Calculator
- Net Present Value (NPV) with multi-year projections (1-5 years)
- Sensitivity Analysis with interactive sliders and tornado charts
- 10 pre-built Process Templates
- Scenario Comparison (side-by-side)
- PDF and Excel reports
- Multi-currency support (EUR, USD, GBP)
- Implementation Complexity ratings
- Report download history
- Docker support
- License key system
- 8-page Help Center

Visit [djangozen.com](https://djangozen.com) to upgrade.

---

## Quick Start

```bash
cd RPA-ROI-Calculator-Free

python -m venv .venv
source .venv/bin/activate  # or .venv\Scripts\activate on Windows

pip install -r requirements.txt

cp .env.example .env

python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Open http://127.0.0.1:8000

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | Django 5.2 LTS, Python 3.12+ |
| Frontend | Tailwind CSS 3, HTMX 2, Alpine.js 3 |
| Charts | Chart.js 4 |
| Database | SQLite (default) |

---

## Support

- **Help Center**: In-app at `/help/`
- **Website**: [djangozen.com](https://djangozen.com)
- **Support**: [djangozen.com/support](https://djangozen.com/support)

---

Built with Django. By **DjangoZen**.
