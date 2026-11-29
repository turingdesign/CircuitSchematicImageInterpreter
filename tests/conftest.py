import os

import matplotlib

matplotlib.use('Agg')  # never open plot windows during tests

import pytest

from CircuitSchematicImageInterpreter import io as csii_io
from CircuitSchematicImageInterpreter import ocr
from CircuitSchematicImageInterpreter.actions import wireScanHough, objectDetection, junctionDetection

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEST_IMAGES = os.path.join(REPO_ROOT, 'Test Images')


@pytest.fixture
def export_dir(tmp_path, monkeypatch):
    """ Points every module's export folder at a temporary directory. """
    path = str(tmp_path / 'export')
    monkeypatch.setattr(csii_io.config, 'exportPath', path)
    monkeypatch.setattr(ocr.config, 'exportPath', path)
    return path


@pytest.fixture
def analyse():
    """ Runs the segmentation pipeline on a test image and returns everything it found. """

    def run(name):
        image = csii_io.importImage(os.path.join(TEST_IMAGES, name))
        horiz, vert = wireScanHough(image)
        components = objectDetection(horiz, vert)
        junctions = junctionDetection(horiz, vert)
        return image, horiz, vert, components, junctions

    return run


def label(components, types):
    """ Sets componentType by component id, everything not listed becomes a US resistor (stands in for OCR). """
    for component in components:
        component.componentType = types.get(component.id, 'Resistor (US)')
    return components
