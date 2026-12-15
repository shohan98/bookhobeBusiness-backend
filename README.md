# BookHobe Business API

Runs a second Django entry point against the same provider, user, booking and session tables as the customer API. The companion repository contains shared auth, moderator permissions, staff scheduling, requests, claim links, plan limits and migrations. This service adds owner-only monthly reporting and operator plan provisioning.

## Local setup

Use Python 3.12 and clone both private repositories into sibling directories. Run these commands from this directory.

```sh
git clone https://github.com/shohan98/bookhobe-backend.git ../bookhobe-backend
git -C ../bookhobe-backend checkout --detach a4eabef9aba893ead7e500a9be67ee9a24bb2687
python -m venv .venv
source .venv/bin/activate
python -m pip install -r ../bookhobe-backend/requirements.txt
python manage.py migrate
python manage.py test
python manage.py runserver 8001
```

Set BOOKHOBE_CORE to the absolute path of the companion repository if your workspace uses a different directory layout. For production, pin the companion checkout and deploy both APIs with the same PostgreSQL DATABASE_URL, DJANGO_SECRET_KEY and GOOGLE_CLIENT_IDS. Set DJANGO_ALLOWED_HOSTS and CLIENT_ORIGINS for the deployment. Run migrations once across the two services. The WSGI entry point is wsgi:application.

## Owner reports and subscriptions

GET /api/business/summary uses the same bearer token as /api/business. Booking totals reflect confirmed appointments taking place this month. Plan usage reflects confirmations made this month, including cancellations and passenger allowances.

An operator can run `python set_plan.py PROVIDER_UUID starter` to provision a verified purchase. Choices are free, starter, growth and business. The script rejects downgrades if the business must reduce its moderator count or remove extra branches first. Plan changes are manual until a merchant integration and renewal events are configured.
