#!/usr/bin/env python3
"""Проверка playable для Google Ads HTML5: статика по network_specs.json и запуск с подменой API сети. validate_google_playable.py <путь> [--shots DIR] [--out report.json]"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from lib.playable_checks import cli
if __name__ == '__main__':
    cli('google_ads_app', 'Google Ads HTML5', 'https://h5validator.appspot.com (Google Ads → App campaign asset)')
