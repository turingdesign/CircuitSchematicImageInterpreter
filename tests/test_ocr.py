""" Tests for component export and OCR identification. """
import os
import shutil

import pytest

from CircuitSchematicImageInterpreter import ocr
from CircuitSchematicImageInterpreter.component_map import getComponents
from CircuitSchematicImageInterpreter.config import Config
from CircuitSchematicImageInterpreter.io import exportComponent


def test_ocr_character_lookup():
    assert ocr.OCR('@') == ('Cell', '@', 2)
    assert ocr.OCR('A') == ('NPN Transistor', 'A', 3)
    assert ocr.OCR('?')[2] == 0


def test_export_component_writes_into_export_dir(analyse, export_dir):
    image, _, _, components, _ = analyse('test_image2.tif')

    exportComponent(image, components)

    for component in components:
        assert os.path.dirname(component.path) == os.path.join(export_dir, 'test_image2', 'Components')
        assert os.path.isfile(component.path)


def test_ocr_components_assigns_types_and_terminals(analyse, export_dir, monkeypatch):
    """ Runs the OCR plumbing with Tesseract replaced, so it works without Tesseract installed. """
    image, _, _, components, _ = analyse('test_image2.tif')
    exportComponent(image, components)

    calls = {}

    def fake_image_to_string(img, lang, config):
        calls['lang'], calls['config'] = lang, config
        return '@+A+)+0+\n'

    monkeypatch.setattr(ocr.pyt, 'image_to_string', fake_image_to_string)

    ocr.OCRComponents(components, Display=False)

    assert [c.componentType for c in components] == [
        'Cell', 'Resistor (US)', 'NPN Transistor', 'Resistor (US)', 'Inductor', 'Resistor (US)', 'Capacitor', 'Resistor (US)']
    assert [c.terminalNo for c in components] == [2, 2, 3, 2, 2, 2, 2, 2]
    assert os.path.isfile(os.path.join(export_dir, 'ALL_COMPONENTS' + ocr.config.extension))
    # the bundled symbol model is passed to tesseract
    assert calls['lang'] == 'model_project_final'
    assert '--tessdata-dir "' + Config().tessdataDirSymbols + '"' in calls['config']


@pytest.mark.skipif(shutil.which('tesseract') is None, reason='Tesseract is not installed')
def test_ocr_with_real_tesseract(analyse, export_dir):
    image, _, _, components, _ = analyse('test_image.tif')
    exportComponent(image, components)

    ocr.OCRComponents(components, Display=False)

    known = {entry[0] for entry in getComponents()}
    assert all(c.componentType in known for c in components)
