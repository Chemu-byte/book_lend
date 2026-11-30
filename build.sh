#!/usr/bin/env bash
set -o errexit

pip install -r requirements.txt
python manage.py collectstatic --n0-input
python manage.py migrate
python manage.py createsuperuser --noinput || true