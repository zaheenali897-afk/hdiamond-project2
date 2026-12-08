"""Gunicorn settings for the live server (Linux). Start with:  gunicorn config.wsgi:application
Every value can be changed with an environment variable, without editing this file."""
import multiprocessing
import os

bind = os.getenv("GUNICORN_BIND", "127.0.0.1:8000")          # Nginx forwards requests here
workers = int(os.getenv("GUNICORN_WORKERS", min(multiprocessing.cpu_count() * 2 + 1, 5)))
timeout = int(os.getenv("GUNICORN_TIMEOUT", "60"))           # image uploads can take a while
accesslog = os.getenv("GUNICORN_ACCESS_LOG", "-")            # "-" = to the terminal / systemd journal
errorlog = os.getenv("GUNICORN_ERROR_LOG", "-")
forwarded_allow_ips = os.getenv("GUNICORN_FORWARDED_ALLOW_IPS", "127.0.0.1")
