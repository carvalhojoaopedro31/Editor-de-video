"""Testes dos scripts da youtube-dark (dados sintéticos). Rodar da pasta scripts: python3 -m unittest tests"""
import os


def load_tests(loader, standard_tests, pattern):
    here = os.path.dirname(os.path.abspath(__file__))
    standard_tests.addTests(loader.discover(start_dir=here, pattern=pattern or "test*.py", top_level_dir=os.path.dirname(here)))
    return standard_tests
