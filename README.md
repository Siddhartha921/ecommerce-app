# E-commerce API and React Store

A full-stack online store built with Django REST Framework, PostgreSQL, JWT authentication, and React. It covers product browsing, a per-user shopping cart, simulated checkout, and order history.

This is a learning project. It demonstrates how the pieces of a real store fit together, but it does not process real payments.

## Features

- **Products and categories:** browse, search, filter by category, sort, and paginate
- **Authentication:** JWT login and token refresh
- **Shopping cart:** each user has a private cart with add, update, and remove actions
- **Checkout:** creates an order, saves the purchase price, reduces stock, and clears the cart in a single database transaction
- **Order history:** each user sees only their own orders
- **API documentation:** interactive Swagger UI generated from the code
- **Automated tests:** 23 tests covering catalog, cart, and checkout rules

## Tech stack

**Backend:** Python 3.10, Django 5.2, Django REST Framework, djangorestframework-simplejwt, drf-spectacular, PostgreSQL

**Frontend:** React, Vite, Axios, JavaScript

## Project structure

```
ecommerce-app/
├── config/          # Django settings and root URL configuration
├── catalog/         # Categories and products
├── cart/            # Shopping cart
├── orders/          # Checkout, orders, and order history
├── frontend/        # React application (Vite)
├── manage.py
├── requirements.txt
└── .env.example     # Template for environment variables
```

## Setup

### Prerequisites

- Python 3.10 or newer
- Node.js 20.19 or newer
- PostgreSQL, running on port 5432

### Backend

1. Create and activate a virtual environment:

   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

2. Install the dependencies:

   ```powershell
   pip install -r requirements.txt
   ```

3. Create a PostgreSQL database named `ecommerce_db`.

4. Copy `.env.example` to `.env` and fill in the values. Generate a secret key with:

   ```powershell
   python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
   ```

5. Apply the database migrations:

   ```powershell
   python manage.py migrate
   ```

6. Create an admin user, then add categories and products through the admin site:

   ```powershell
   python manage.py createsuperuser
   ```

7. Start the server:

   ```powershell
   python manage.py runserver
   ```

### Frontend

From the `frontend/` folder:

```powershell
npm install
npm run dev
```

Open `http://localhost:5173/` and log in with the admin user you created.

## Running the tests

```powershell
python manage.py test
```

Expected result: `Ran 23 tests` and `OK`.

## API overview

| Method | Endpoint | Purpose | Login required |
|---|---|---|---|
| POST | `/api/token/` | Get access and refresh tokens | No |
| POST | `/api/token/refresh/` | Get a new access token | No |
| GET | `/api/categories/` | List categories | No |
| GET | `/api/products/` | List active products (supports `search`, `category`, `ordering`, `page`) | No |
| GET | `/api/products/<id>/` | Get one active product | No |
| GET | `/api/cart/` | View your cart | Yes |
| POST | `/api/cart/items/` | Add a product to your cart | Yes |
| PATCH | `/api/cart/items/<id>/` | Change a quantity in your cart | Yes |
| DELETE | `/api/cart/items/<id>/` | Remove an item from your cart | Yes |
| POST | `/api/orders/checkout/` | Turn your cart into an order | Yes |
| GET | `/api/orders/` | List your orders | Yes |
| GET | `/api/orders/<id>/` | View one of your orders | Yes |

Interactive documentation is at `http://127.0.0.1:8000/api/docs/`.

## Design decisions

- **Prices are copied into orders.** Each order item stores the product name and price at the time of purchase, so later price changes don't alter past orders.
- **Stock is checked twice.** The API checks stock before checkout, and the database refuses negative stock values as a final safety net.
- **Checkout is atomic.** Order creation, stock reduction, and cart clearing either all succeed or all roll back.
- **Users only see their own data.** Cart and order queries filter by the logged-in user, so requesting another user's ID returns 404.
- **Products are hidden, not deleted.** Setting `is_active` to false removes a product from the store while keeping its history.

## Known limitations

- Checkout is simulated. No payment provider is connected.
- Access tokens expire after 5 minutes, and automatic token refresh is not yet implemented. Logging in again restores access.
- Tokens are stored in `localStorage`. This is simple to build, but a script injected into the page could read them. Production systems often use HTTP-only cookies instead.
- Product management is done through the Django admin. There is no admin screen in React.

## Security

- Secrets are kept in `.env`, which Git ignores. Never commit that file.
- `.env.example` shows the variables needed, with no real values.
- Every endpoint requires login unless it's explicitly marked public.