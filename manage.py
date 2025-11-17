#!/usr/bin/env python
"""Django's command-line utility for administrative tasks."""
import os
import sys
import webbrowser
import threading
import time


browser_opened = False

def open_browser():
    global browser_opened
    if not browser_opened:
        time.sleep(2)
        webbrowser.open("http://127.0.0.1:8000/")
        browser_opened = True

def main():
    """Run administrative tasks."""
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'dboro_plus.settings')
    try:
        from django.core.management import execute_from_command_line
    except ImportError as exc:
        raise ImportError(
            "Couldn't import Django. Are you sure it's installed and "
            "available on your PYTHONPATH environment variable? Did you "
            "forget to activate a virtual environment?"
        ) from exc
    
    # Открываем браузер только при запуске сервера
    if len(sys.argv) > 1 and sys.argv[1] == 'runserver':
        if os.environ.get('RUN_MAIN') != 'true':
            threading.Thread(target=open_browser).start()
    
    execute_from_command_line(sys.argv)

if __name__ == "__main__":
    main()
    