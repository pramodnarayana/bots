"""
Bots EDI Translator __init__.py
"""
# pylint: disable=invalid-name

import django

if django.VERSION[0] < 4:
    default_app_config = 'bots.apps.Config'
