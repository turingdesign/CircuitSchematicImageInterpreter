""" Tests for the cross-platform configuration defaults. """
import os

from CircuitSchematicImageInterpreter import config as config_module
from CircuitSchematicImageInterpreter.config import Config, findTesseract


def test_bundled_symbol_model_exists():
    assert os.path.isfile(os.path.join(Config().tessdataDirSymbols, 'model_project_final.traineddata'))


def test_export_path_defaults_to_working_directory(monkeypatch, tmp_path):
    monkeypatch.delenv('CSII_EXPORT_PATH', raising=False)
    monkeypatch.chdir(tmp_path)
    assert Config().exportPath == os.path.join(str(tmp_path), 'csii_output')


def test_export_path_env_override(monkeypatch, tmp_path):
    monkeypatch.setenv('CSII_EXPORT_PATH', str(tmp_path))
    assert Config().exportPath == str(tmp_path)


def test_tessdata_env_override(monkeypatch, tmp_path):
    monkeypatch.setenv('TESSDATA_DIR', str(tmp_path))
    assert Config().tessdataDirSymbols == str(tmp_path)


def test_find_tesseract_env_override(monkeypatch):
    monkeypatch.setenv('TESSERACT_CMD', '/opt/tess/bin/tesseract')
    assert findTesseract() == '/opt/tess/bin/tesseract'


def test_find_tesseract_uses_path(monkeypatch):
    monkeypatch.delenv('TESSERACT_CMD', raising=False)
    monkeypatch.setattr(config_module.shutil, 'which', lambda name: '/usr/bin/tesseract')
    assert findTesseract() == '/usr/bin/tesseract'


def test_find_tesseract_falls_back_to_bare_name(monkeypatch):
    monkeypatch.delenv('TESSERACT_CMD', raising=False)
    monkeypatch.setattr(config_module.shutil, 'which', lambda name: None)
    monkeypatch.setattr(config_module.os.path, 'isfile', lambda path: False)
    assert findTesseract() == 'tesseract'
