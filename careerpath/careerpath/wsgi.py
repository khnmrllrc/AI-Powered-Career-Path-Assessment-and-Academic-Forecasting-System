"""
WSGI config for careerpath project.

It exposes the WSGI callable as a module-level variable named ``application``.

For more information on this file, see
https://docs.djangoproject.com/en/5.2/howto/deployment/wsgi/
"""

import os
import sys

path = '/home/khnmrllrc/AI-Powered-Career-Path-Assessment-and-Academic-Forecasting-System/careerpath'

if path not in sys.path:
    sys.path.insert(0, path)

os.environ['DJANGO_SETTINGS_MODULE'] = 'careerpath.settings'

os.environ['DEBUG'] = 'False'
os.environ['ALLOWED_HOSTS'] = 'khnmrllrc.pythonanywhere.com'
os.environ['QR_PUBLIC_BASE_URL'] = 'https://khnmrllrc.pythonanywhere.com'

from django.core.wsgi import get_wsgi_application

application = get_wsgi_application()
