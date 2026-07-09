#!/bin/sh
set -e

if [ -n "$DB_HOST" ]; then
    echo "Waiting for MySQL at $DB_HOST:$DB_PORT..."
    while ! nc -z "$DB_HOST" "$DB_PORT"; do
        sleep 1
    done
    echo "MySQL is ready."
fi

python manage.py migrate --noinput
python manage.py seed_data
python manage.py createsuperuser --username admin --email admin@example.com --noinput 2>/dev/null || true

exec "$@"
