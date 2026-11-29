""" Tests for SPICE netlist generation and ground-node selection. """
from types import SimpleNamespace

import pytest

from CircuitSchematicImageInterpreter.SPICE import createNetList, findGroundNode

from conftest import label


def part(id, componentType, nodes):
    return SimpleNamespace(id=id, componentType=componentType, nodes=nodes)


def netlist_body(path):
    with open(path) as f:
        return f.read().splitlines()[1:]  # drop the title line, it holds the path


def test_ground_is_second_node_of_first_cell():
    components = [part(0, 'Resistor (US)', ('A', 'B')), part(1, 'Cell', ('C', 'D')), part(2, 'Cell', ('E', 'F'))]
    assert findGroundNode(components) == 'D'


def test_ground_without_source_uses_most_connected_node():
    components = [part(0, 'Resistor (US)', ('A', 'B')), part(1, 'Capacitor', ('B', 'C')), part(2, 'Inductor', ('B', 'D'))]
    with pytest.warns(UserWarning, match='No source'):
        assert findGroundNode(components) == 'B'


def test_ground_ignores_unconnected_cell():
    components = [part(0, 'Cell', []), part(1, 'Cell', ('A', 'B'))]
    assert findGroundNode(components) == 'B'


def test_find_ground_does_not_modify_components():
    components = [part(0, 'Cell', ('A', 'B')), part(1, 'Resistor (US)', ('B', 'C'))]
    findGroundNode(components)
    assert [c.nodes for c in components] == [('A', 'B'), ('B', 'C')]


def test_netlist_single_cell(analyse, tmp_path):
    image, _, _, components, junctions = analyse('test_image2.tif')
    image.getNetworkGraph(junctions, label(components, {0: 'Cell'}))

    path = createNetList(image, components, outputPath=str(tmp_path / 'net.txt'))

    assert netlist_body(path) == [
        'V1 A 0 10V', 'R1 0 C 1kOhm', 'R2 D E 1kOhm', 'R3 E F 1kOhm', 'R4 A D 1kOhm', 'R5 D A 1kOhm',
        'R6 0 E 1kOhm', 'R7 C F 1kOhm', '.tran 0.1s 1s 0s', '.end',
    ]


def test_netlist_two_cells_has_one_ground(analyse, tmp_path):
    """ The second cell's negative node used to be grounded too, shorting it to the first cell's. """
    image, _, _, components, junctions = analyse('test_image2.tif')
    image.getNetworkGraph(junctions, label(components, {0: 'Cell', 3: 'Cell'}))

    body = netlist_body(createNetList(image, components, outputPath=str(tmp_path / 'net.txt')))

    assert 'V2 E F 10V' in body
    assert 'R6 C F 1kOhm' in body


def test_netlist_keeps_unsupported_components_as_comments(analyse, tmp_path):
    image, _, _, components, junctions = analyse('test_image2.tif')
    image.getNetworkGraph(junctions, label(components, {0: 'Cell', 1: 'Diode'}))

    body = netlist_body(createNetList(image, components, outputPath=str(tmp_path / 'net.txt')))

    assert '* skipped component 1: Diode has no SPICE element' in body
    assert sum(line.startswith('R') for line in body) == 6


def test_netlist_default_path_is_next_to_image(analyse, tmp_path):
    image, _, _, components, junctions = analyse('test_image2.tif')
    image.getNetworkGraph(junctions, label(components, {0: 'Cell'}))
    image.path = str(tmp_path / 'circuit.tif')

    assert createNetList(image, components) == str(tmp_path / 'circuit_netlist.txt')
