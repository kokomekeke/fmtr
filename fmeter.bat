@echo on
venv\Scripts\activate.bat
python manage.py runserver -e=staging -w=hun_tarnok_khrh --logging-level=WARN
