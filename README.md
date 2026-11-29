# FlipClone – Flipkart-inspired E-commerce (Django)

**Stack:** Python, Django, HTML/CSS/JavaScript, PostgreSQL, Elasticsearch

## Features
- Customer & seller registration, login, logout, profile
- Product listing, details, categories, sorting, pagination
- Elasticsearch search (fuzzy, weighted fields) with automatic PostgreSQL fallback
- Shopping cart (add / update / remove), buy-now, checkout (Cash on Delivery)
- Order history, cancellation, stock handling with row locking
- Seller panel: add/edit/delete products, dashboard stats, update order status
- Admin panel: Django admin for users, categories, products, orders

## Setup
```bash
python -m venv venv && source venv/bin/activate      # Windows: venv\Scripts\activate
pip install -r requirements.txt

# PostgreSQL: create the DB first
#   psql -U postgres -c "CREATE DATABASE flipkart_clone;"
# set env vars (see .env.example). For a quick run without Postgres: export USE_SQLITE=1

python manage.py migrate
python manage.py createsuperuser        # admin panel at /admin/
python manage.py seed_demo              # optional demo data
python manage.py reindex_products       # push products into Elasticsearch
python manage.py runserver
```

Run Elasticsearch locally (optional):
```bash
docker run -d -p 9200:9200 -e "discovery.type=single-node" -e "xpack.security.enabled=false" docker.elastic.co/elasticsearch/elasticsearch:8.13.4
```

Demo logins (after `seed_demo`): `seller1 / seller@123`, `customer1 / customer@123`

## Project structure
```
config/     settings, urls, wsgi
accounts/   registration, login, profile (customer / seller roles)
catalog/    categories, products, search.py (Elasticsearch), seller panel
cart/       cart items, context processor
orders/     checkout, orders, seller order management
templates/  HTML templates     static/  CSS + JS
```
