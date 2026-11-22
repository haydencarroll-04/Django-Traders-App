# The Marketplace at Carroll Trading Company — Module 4

A Django application for ISM 672 (Application Design and Programming), built
against the classic Northwind-style "DjangoTraders" PostgreSQL database.

This is **Module 4**: the instructor's M4 code base (machine learning and an AI
assistant, below) merged with my earlier work. Module 3 was the instructor's M3 code base (supplier portal, employee
and customer dashboards, autocomplete cart) merged with my Module 2 additions
(see `MERGE_NOTES.md`). Module 2 features carried forward:

- **Logins** — separate employee login (pick a name; PIN is the birth year)
  and customer login (pick a company; password from the `customers` table),
  built on plain sessions rather than `django.contrib.auth`. The navbar shows
  who is logged in, and the project home page offers "start a new session".
- **Self-service access** — a logged-in customer only sees their own record;
  employees can view and act on any customer.
- **Customer edit / create / deactivate** — a crispy-forms `ModelForm` edit
  page with browser, server, and jQuery validation, employee-only "New
  Customer" with a generated 5-letter ID, and a soft delete that sets
  `inactive_date`.
- **Employee detail page** — landing page after an employee logs in.
- **Ordering** — a session-backed shopping cart with AJAX "Add to Cart"
  and editable line quantities, committed as one `Order` plus its
  `OrderDetail` rows in a single
  transaction. Same-day orders can be cancelled.
- **Order detail** — Shipping Info card, Supplier column, and product names
  linking to the Module 1 Product Detail page.

### Module 1 (carried forward)

- **Customer search** — added Contact Name and City (free-text, case-insensitive
  partial match) and Contact Title (dropdown, exact match); all three also
  appear as result columns and stay filled in after a search.
- **Product search** — added a Supplier dropdown (exact match) and a Supplier
  company-name column in the results.
- **Product Detail page** — new view, URL, and template: Product Info,
  Supplier, and Revenue cards plus a full order history (each order links to
  its Order Detail page). Product names in the list now link here.
- **UI/UX** — Low Stock / Out of Stock status badges driven by real stock
  levels, and Font Awesome icons on the detail-page cards, extending the
  shared `static/common/css/DjangoTraders.css` design system.

## Module 4: machine learning and the AI assistant

- **Recommendations tab** (customer page) — "customers like you" (k-means
  segments and nearest neighbours), "bought together" (association rules with
  lift), buy-again timing, and a "you might also like" list.
- **Trend lines on the dashboard charts** — revenue by year/month can draw a
  straight line, a random-forest fit or a 3-month average (`djtraders/ml.py`).
- **Ask tab** — an assistant (`djtraders/agent/`) that plans a tool call,
  runs it with our own code, and (optionally) has a language model word the
  answer; changes to data only happen after the user clicks Confirm.
- **Language model setup** — copy `DjangoTraders/agent_settings.example.py` to
  `DjangoTraders/agent_settings.py` and paste your Cohere key in. `settings.py`
  copies those values into the environment at startup. `agent_settings.py` is
  git-ignored, so the key is never committed. Without a working key the
  assistant still answers using its built-in matching.
- Also from the instructor's update: `/customers/me/`, `/employees/me/` and
  `/suppliers/me/` open the logged-in person's own page.

## Running it locally

1. Create and activate a virtual environment, then install dependencies:

   ```bash
   python -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```

   Module 3 added `pandas` and `plotly` (dashboard charts) and Module 4 adds
   `scikit-learn`, `scipy` and `joblib` (machine learning), so re-run
   `pip install -r requirements.txt` if upgrading.

2. Provide your local database credentials. Copy the example file and edit it:

   ```bash
   cp DjangoTraders/local_settings.example.py DjangoTraders/local_settings.py
   ```

   `local_settings.py` is git-ignored, so your password never gets committed.
   (Alternatively, set the `DJANGO_DB_PASSWORD` / `DJANGO_SECRET_KEY`
   environment variables — `settings.py` reads those as a fallback.)

3. (Optional, for the AI assistant's language model) set up the Cohere key:

   ```bash
   cp DjangoTraders/agent_settings.example.py DjangoTraders/agent_settings.py
   ```

   then edit `agent_settings.py` and replace the placeholder key.

4. Run the development server:

   ```bash
   python manage.py runserver
   ```

## Notes

- The models use `managed = False` — Django reads the existing database and
  does not migrate it.
- `SECRET_KEY` and database credentials are kept out of version control; see
  `DjangoTraders/local_settings.example.py`; the Cohere key lives in the
  git-ignored `DjangoTraders/agent_settings.py`.
