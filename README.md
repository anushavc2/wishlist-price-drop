# Price Drop Wishlist (Django + MySQL)

A minimal full‑stack example: add products to a wishlist and notify (console) when the price drops.

## Credentials (filled as provided)
- MySQL user: `root`
- MySQL password: `Anusha@2000`
- DB name expected: `wishlist_db` (create it if not already)

```sql
CREATE DATABASE wishlist_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

## 1) Setup

### Windows (PowerShell)
```powershell
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

### macOS / Linux
```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

> Ensure MySQL and its headers are installed (for `mysqlclient`).

## 2) Configure DB (already set in settings.py)
If you want to change credentials, edit `priceproject/settings.py`:

```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.mysql',
        'NAME': 'wishlist_db',
        'USER': 'root',
        'PASSWORD': 'Anusha@2000',
        'HOST': 'localhost',
        'PORT': '3306',
        'OPTIONS': {'charset': 'utf8mb4'}
    }
}
```

## 3) Initialize
```bash
python manage.py makemigrations
python manage.py migrate
python manage.py runserver
```

Open http://127.0.0.1:8000/

## 4) Try it
1. Add a product (name, price, optional URL, your email).
2. Update the product price to a **lower** value.
3. In a second terminal, run:
   ```bash
   python manage.py check_price_drops
   ```
   You’ll see a 🔔 console message if a drop is detected. The last_notified_price is updated to avoid duplicates.

## 5) Admin (optional)
```bash
python manage.py createsuperuser
# then visit /admin
```

## Notes
- This demo shows **global wishlist** for simplicity. Add auth later to scope per user.
- For automatic scheduling, add `django-crontab` or Celery Beat later.
- Change `SECRET_KEY` in `priceproject/settings.py` for production.
