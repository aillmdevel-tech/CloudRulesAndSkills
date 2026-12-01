#!/usr/bin/env python3
"""Проверка playable для Unity Ads: статика по network_specs.json и запуск с подменой API сети. validate_unity_playable.py <путь> [--shots DIR] [--out report.json]"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from lib.playable_checks import cli
if __name__ == '__main__':
    cli('unity_ads', 'Unity Ads', 'Unity Ads Testing app / Grow dashboard')
