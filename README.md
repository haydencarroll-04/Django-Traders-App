# The Marketplace — Carroll Trading Company

A role-based wholesale ordering and analytics platform built with Django and PostgreSQL.
Customers place and track orders, employees manage accounts, products and sales, and
suppliers see how their own products perform. All three groups get a personal dashboard
of interactive charts, and the application layers machine-learning recommendations and a
tool-using AI assistant on top of the order data.

The data model is the classic Northwind-style trading schema (customers, employees,
suppliers, products, orders and order lines) held in an existing PostgreSQL database.
The application reads that database directly instead of migrating it.

**Stack:** Python · Django 6.1 · PostgreSQL (psycopg 3) · pandas · Plotly · scikit-learn ·
Bootstrap 5 · jQuery · DataTables

---

## Contents

1. [Features at a glance](#features-at-a-glance)
2. [Roles and access](#roles-and-access)
3. [Customer features](#customer-features)
4. [Employee features](#employee-features)
5. [Supplier features](#supplier-features)
6. [Ordering and the shopping cart](#ordering-and-the-shopping-cart)
7. [Catalog management](#catalog-management)
8. [Analytics dashboards](#analytics-dashboards)
9. [Recommendations and machine learning](#recommendations-and-machine-learning)
10. [The AI assistant](#the-ai-assistant)
11. [Architecture](#architecture)
12. [Getting started](#getting-started)
13. [Project layout](#project-layout)

---

## Features at a glance

| Area | What it does |
|---|---|
| **Three portals** | Separate sign-in and a separate home page for customers, employees and suppliers, each limited to the data that role should see |
| **Ordering** | Session-backed shopping cart, product autocomplete, in-place quantity editing, automatic volume discount, stock-checked checkout, same-day cancellation |
| **Customer management** | Searchable customer directory, self-service sign-up, validated create and edit forms, soft deactivate and reactivate |
| **Catalog management** | Product search, product detail with order history and revenue, employee-only create, edit, discontinue and renew |
| **Dashboards** | Summary tiles and interactive Plotly charts for customers, employees and suppliers; every chart control updates in place with no page reload |
| **Recommendations** | Five recommendation views: association rules, nearest-neighbour similar customers, buy-again timing, a bought-together explorer and a check against chance |
| **Forecasting** | Revenue trend lines from linear regression, a random forest or a moving average, compared side by side |
| **AI assistant** | A permissioned tool-calling agent for each role, with a visible audit trail, checked output, and confirmation before it changes anything |

---

## Roles and access

The application has three kinds of users. Each signs in on its own page, and a session
holds one login at a time. Sessions are handled directly, with no reliance on
`django.contrib.auth`.

| Role | Signs in with | Can see |
|---|---|---|
| **Customer** | Company name and password | Their own record, dashboard, orders, recommendations and assistant |
| **Employee** | Name and PIN | Their own dashboard and the orders they handled; any customer's page; the full customer and product directories |
| **Manager** (an employee with direct reports) | Same as employee | Everything an employee sees, plus the Employees tab, the leaderboard and any employee's page |
| **Supplier** | Company name and the shared demo password | Only sales of their own products |
| **Visitor** | No sign-in | Public product and customer directories, plus self-service sign-up |

Access rules live in one module (`djtraders/views/access.py`), where each rule is a small
function a view calls before doing anything else. Pages that depend on the signed-in
person never take the person from a URL or query string. `/customers/me/`, `/employees/me/`
and `/suppliers/me/` resolve the identity from the session.

Other safeguards:

- Every request that changes data is a `POST` and carries a CSRF token.
- Parameters that come from the browser (year, chart type, measure, top-N) are checked against fixed lists. A bad value returns `400`, not an error page.
- Secrets, database credentials and API keys are kept out of version control (see [Getting started](#getting-started)).

---

## Customer features

A customer's page is a tabbed workspace. Each tab loads its content in the background
the first time it is opened.

| Tab | Contents |
|---|---|
| **Dashboard** | Summary tiles, revenue over time, category and product charts (see [Analytics dashboards](#analytics-dashboards)) |
| **Recommendations** | Five recommendation cards (see [Recommendations and machine learning](#recommendations-and-machine-learning)) |
| **Customer Info** | Contact details and an order summary, with a Start New Order button |
| **Order History** | Every placed order in a searchable, sortable table, linked to order detail |
| **Ask** | The AI assistant |

Account management:

- **Self-service sign-up.** A public "Create a free account" page builds a new customer record and signs the person in.
- **Customer directory.** Search by company name, contact name, contact title, city and country. The city dropdown narrows to the chosen country, and search terms stay filled in after a search.
- **Create, edit, deactivate, reactivate.** Employees create customers (a unique five-letter ID is generated from the company name) and can deactivate one. Deactivation is a soft delete that records an `inactive_date`, so order history is kept, and an employee can reactivate the customer at any time. A customer can edit only their own record.
- **Layered validation.** Edit and sign-up forms are checked in the browser (HTML5 attributes), again by jQuery for friendlier messages, and finally on the server, which is the check that counts. Rules include phone-number format, no digits in names or cities, and required fields on sign-up.

---

## Employee features

An employee lands on a personal page with these tabs:

- **Dashboard.** Rank tiles, revenue over time, a revenue breakdown, top customers, a team comparison and a category-mix chart (see [Analytics dashboards](#analytics-dashboards)).
- **Employee Info.** Title, manager, hire date, contact details and address.
- **Employees** (managers only). The full team directory, with each person's page one click away.

Employees also have working access to everything customer-facing on behalf of customers:
they can open any customer's page, start an order for that customer, edit customer and
product records, and use the assistant in an employee role with the customer's name in place
of "you".

---

## Supplier features

A supplier's page has five tabs: **Dashboard**, **Info**, **Order History**, **Product Revenue** and **Ask**.

- **Order History** lists placed orders that include the supplier's products. It shows only the supplier's own lines, never the rest of the order, which belongs to other suppliers.
- **Product Revenue** shows units, orders and revenue for each product the supplier provides, including products with no sales yet.
- **Dashboard** and **Ask** are described below. Employees may view a supplier's page, but only the supplier's own login can use that supplier's assistant.

---

## Ordering and the shopping cart

The cart is held in the session, so no database rows exist until checkout.

- **Add to cart with autocomplete.** Type-ahead product search plus a category filter, loaded in the background. Adding a line updates the cart without reloading the page.
- **Edit quantities in place.** Change a line's quantity directly in the table. The new total, and any discount, is recalculated on the spot.
- **Automatic volume discount.** A line with more than 10 units gets 10% off. If a manual discount is also entered, the better of the two applies, and the line is badged when the volume discount is in effect.
- **Stock-aware checkout.** The whole order is written in one database transaction: the order, its line items, and the stock deduction for each product. Stock is checked again at that moment, so a stale cart cannot oversell. If any line falls short, nothing is written.
- **Editable ship-to address.** The checkout card starts from the customer's address on file, and any single order can ship elsewhere. It also carries the responsible employee and sensible default required and shipped dates.
- **Remove a line or clear the cart** at any time before checkout.
- **Cancel an order** on the day it was placed, by its own customer or an employee.
- **Order detail page.** Shipping information, a supplier column and the customer, with each product name linked to its product page.

---

## Catalog management

- **Product search.** Filter by name, category and supplier, with an option to include discontinued products. Results link to each product.
- **Stock indicators.** Low-stock and out-of-stock badges are driven by the real stock level and reorder level.
- **Product detail.** Product information, its supplier, revenue to date and its complete order history, with each order linked.
- **Create, edit, discontinue, renew** (employees only). Discontinuing is reversible: the product is flagged and dated, not deleted, so historical orders stay intact. Renewing clears the flag. The form validates price (at least one cent) and non-negative stock figures on the server, with matching browser hints.

---

## Analytics dashboards

Every dashboard is built from the order lines of the person viewing it, using one revenue
definition throughout: `unit price × quantity × (1 − discount)` on placed orders. An order
with no order date is an unplaced cart and is excluded. Charts are drawn with Plotly
and use a single colour palette, so a category keeps its colour across every chart.
Every control swaps just its own chart.

### Customer dashboard

- **Summary tiles** (click a tile to flip it for an explanation): total revenue with the change against the same dates last year, order count, average order, and the last order. With no prior-year sales it states that no comparison is possible instead of showing a percentage.
- **Revenue by year**, with a selectable trend line (see [Forecasting](#forecasting)), and **revenue by month** for a chosen year, with zero-filled gaps so every month appears.
- **Sales by category.** Revenue by category beside unit share, as percent bars or a pie, filtered by year.
- **Top products.** The top 5, 10 or 20 products by revenue and by units, filtered by year. The titles say how many products actually have sales when there are fewer than requested.

### Supplier dashboard

- **Summary tiles:** revenue with year-to-date change, orders, units sold and last order, counted over the supplier's own products only.
- **Revenue by year** with a fitted trend line, and **revenue by month** with a year selector.
- **Sales by category** and **top products** (by revenue or units, 5/10/20, optionally including discontinued products).
- **Top customers.** Company name, order count and share of the supplier's revenue, and nothing else about the customer.
- **Comparison with all suppliers.** The supplier against the all-supplier average and the unnamed best, on revenue, orders or units. The comparison returns only three numbers, so no other supplier's name or figures reach the page, including in View Source.
- **Where do my sales come from?** A ranked bar chart of sales by customer country, by revenue, units or orders, for all years or one. It shows each bar's value and share, and uses only countries, never customer names. Alternate spellings of one country are merged for display.

### Employee dashboard

- **Rank tiles** comparing the employee with the team on revenue, orders and average order.
- **Revenue over time** by year or month, with a Details dialog for each period showing its revenue, orders and top products (and, for a whole year, a monthly chart).
- **Revenue breakdown** by supplier, product or category, as bars, columns or (for managers) a pie. Managers see every group's revenue; other employees see only their own share of each group, never the group's total.
- **Top customers** for the employee's own accounts, as bar, column or pie.
- **Team comparison** as a chart and a table: the employee, the team average and the best employee, who is left unnamed.
- **Category mix.** Grouped bars of the employee's share of revenue per category beside the whole team's share. Each set sums to 100%. Only combined team shares reach the page, and an employee with few orders gets a note on the chart that it rests on a small sample.
- **Leaderboard** (managers only) ranking every employee.

---

## Recommendations and machine learning

The customer **Recommendations** tab combines several techniques, each answering a
different question. All of them work from product names, counts and percentages, never
from another customer's identity, and each applies a minimum-evidence threshold before it
shows anything.

| Card | Question | Method |
|---|---|---|
| **You Might Also Like** | What else goes with what this customer already buys? | Association analysis. Every pair of products found in the same order is counted and scored by confidence and lift, and unbought products are ranked |
| **Customers Like You** | What do similar customers buy that this one doesn't? | Nearest neighbours by cosine similarity over a customer-by-product matrix |
| **Buy Again** | What is this customer due to reorder? | A rule on the customer's own order gaps: the usual interval between orders of a product against the days since the last one |
| **Bought Together** | What is most often ordered with a given product? | An interactive explorer: pick a product and the pairs chart redraws |
| **Compared With Chance** | Are these patterns real? | The same pair counting repeated on shuffled baskets, shown beside the real results |

Discontinued products are never suggested, and a customer with no history sees the most
common pairs overall instead of an empty tab.

### Forecasting

Revenue by year can be drawn with a straight-line fit, a **random forest**, or a 3-month
moving average, or all three compared on the same axes. The first two are fitted with
scikit-learn on monthly revenue. The chart's caption explains each method and when to be
cautious about it.

### Customer segmentation

An unsupervised **k-means** model groups customers by recency, frequency and spend. A
customer can ask which group they fall in without seeing anyone else.

---

## The AI assistant

Customers, employees and suppliers each get an **Ask** tab with an assistant that
answers questions about their own data. It is built around a small set of explicit,
auditable tools, not free-form access to the database.

**How a question is answered**

1. **Menu.** The assistant sees only the tools switched on for the signed-in role.
2. **Choose.** With a language model configured, the model plans which tools to call (up to five per question). Without one, a built-in matcher picks a single tool by TF-IDF text similarity, or by keywords, and declines to answer when two tools fit about equally well.
3. **Check.** Every requested tool must exist in the registry and be enabled for the role, and each argument is validated for type and range.
4. **Run.** The tool runs for the signed-in user. The user is never an argument, so no question, and no model output, can ask for someone else's data.
5. **Report.** The page shows what happened: the question, the tool chosen with its scores, the arguments, the result as a table or chart, and who did each stage (you, the AI or the code).

**Safety design**

- **Least privilege.** One registry lists every tool and an on/off switch for each. A disabled tool is absent from the menu and cannot be called even if its name is guessed.
- **Role separation.** Customer tools, employee tools and supplier tools are separate lists, and the roles are enforced server-side.
- **Confirmed writes.** A tool that changes data, such as adding a product to the cart, only proposes the change. The change happens in a separate request after the user clicks Confirm, with limits on quantity.
- **Grounded writing.** When a model explains a result or drafts a reorder note, it sees only the tool's output. Afterwards the code checks every number and product name in its text against that output and highlights each as found or not found.
- **Provider-neutral.** The model call uses the standard chat-completions format, so switching provider or model is a change of settings, not code.

**Available tools**

| Role | Tools |
|---|---|
| **Customer** | Top products · spend by year · product recommendations · buy again · recent orders · spending forecast · my customer segment · unusually large orders · add to cart (with confirmation) |
| **Employee** (on a customer's page) | The read-only customer tools above, worded for that customer, plus: suggest products for this customer · customers like this one · slowing customers · **Prepare me for a call** |
| **Supplier** | Customers who buy my products (orders, revenue, average discount) · my product sales |

**Prepare me for a call** is an agent tool: the model gathers what it needs from the other
tools and writes a short customer brief for an employee about to phone them, and the code
checks that brief against what the tools returned.

---

## Architecture

- **Existing database, no migrations.** All models are `managed = False` and map onto the existing PostgreSQL tables. Django reads and writes them but never alters the schema.
- **Server-rendered pages with AJAX fragments.** A page is a shell plus tabs. Each tab, and each chart control, requests a small HTML fragment that JavaScript swaps in, so the interface is interactive without a front-end framework.
- **One chart pipeline.** Order lines are loaded into a pandas DataFrame, grouped, and handed to shared Plotly helpers (`djtraders/charts.py`) that return ready-to-embed HTML. Customer and supplier dashboards share one class (`DashboardChartsMixin`) for their common cards and charts.
- **Privacy by construction.** Methods that need cross-user context, such as team comparisons and "best" figures, aggregate inside the model and return only combined numbers, never a row that carries another person's identity.
- **Layered validation.** Browser attributes, jQuery and server-side form cleaning enforce the same rules, with the server as the authority.
- **Shared design system.** One stylesheet of design tokens defines buttons, cards, tiles, status badges, tab colours and the assistant's styles. Site CSS and JS are versioned so changes are never served stale.
- **Context processors** supply the signed-in employee, customer or supplier to every template for the navigation bar.

---

## Getting started

### Prerequisites

- Python 3.12 or newer (required by Django 6.1)
- PostgreSQL, with a database named `DjangoTraders` containing the trading schema (`customers`, `employees`, `suppliers`, `products`, `categories`, `shippers`, `orders` and `order_details`). The sample data is not included in this repository.

### Install

```bash
git clone https://github.com/haydencarroll-04/Django-Traders-App.git
cd Django-Traders-App

python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### Configure

Database credentials and the secret key live in a git-ignored settings file.

```bash
cp DjangoTraders/local_settings.example.py DjangoTraders/local_settings.py
```

Edit `local_settings.py` with your PostgreSQL password and a secret key. You can also set
the `DJANGO_SECRET_KEY`, `DJANGO_DB_USER`, `DJANGO_DB_PASSWORD` and `DJANGO_DB_HOST`
environment variables instead.

**Optional: enable the language model.** The assistant works without one, using its
built-in matcher. To let a model plan tool calls and write explanations, add a key:

```bash
cp DjangoTraders/agent_settings.example.py DjangoTraders/agent_settings.py
```

Then edit `agent_settings.py` with a key for any chat-completions-compatible service
(the template is set up for Cohere). The file is git-ignored, so the key is never
committed.

### Run

```bash
python manage.py runserver
```

Open `http://127.0.0.1:8000/djtraders/`. There is nothing to migrate because the schema already exists.

---

## Project layout

```
DjangoTraders/            Django project: settings, root URLs, example config files
djtraders/
  models.py               Unmanaged models and the dashboard chart and statistics methods
  views/                  customers, employees, suppliers, products, orders, agent, access rules
  forms.py                Validated forms: customer, sign-up, product, cart line, checkout
  charts.py               DataFrame and Plotly helpers shared by every dashboard
  recommendations.py      Association analysis: pair counts, confidence, lift, chance baseline
  similar_customers.py    Nearest-neighbour "customers like you"
  buy_again.py            Reorder timing from a customer's own order gaps
  ml.py                   Forecasting (linear, random forest, average) and k-means segments
  agent/                  The assistant: tool registry, matcher, planner, writer, call brief
  templates/djtraders/    Page shells and the HTML fragments each tab and chart loads
static/common/            Shared stylesheet and per-area JavaScript
templates/common/         Base template
```
