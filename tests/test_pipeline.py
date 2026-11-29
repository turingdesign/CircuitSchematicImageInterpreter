""" Regression tests for segmentation, network graph and circuit equations on the bundled test images. """
import warnings

import pytest

from CircuitSchematicImageInterpreter.classes import Component, WireHoriz

from conftest import label

EXPECTED = {
    'test_image.tif': {
        'shape': (219, 219),
        'wires': (9, 9),
        'components': 12,
        'junctions': 9,
        'nodes': ['A', 'B', 'C', 'D', 'E', 'F', 'G', 'H', 'I'],
        'edges': [('A', 'B', 0), ('A', 'D', 6), ('B', 'C', 1), ('B', 'E', 8), ('C', 'F', 10), ('D', 'E', 2),
                  ('D', 'G', 7), ('E', 'F', 3), ('E', 'H', 9), ('F', 'I', 11), ('G', 'H', 4), ('H', 'I', 5)],
    },
    'test_image2.tif': {
        'shape': (127, 311),
        'wires': (6, 8),
        'components': 8,
        'junctions': 8,
        'nodes': ['A', 'B', 'C', 'D', 'E', 'F'],
        'edges': [('A', 'B', 0), ('A', 'D', 4), ('B', 'C', 1), ('B', 'E', 6), ('C', 'F', 7), ('D', 'A', 5),
                  ('D', 'E', 2), ('E', 'F', 3)],
    },
}


@pytest.mark.parametrize('name', sorted(EXPECTED))
def test_segmentation(analyse, name):
    expected = EXPECTED[name]
    image, horiz, vert, components, junctions = analyse(name)

    assert image.image.shape == expected['shape']
    assert (len(horiz), len(vert)) == expected['wires']
    assert len(components) == expected['components']
    assert len(junctions) == expected['junctions']
    assert [c.id for c in components] == list(range(len(components)))
    for component in components:
        wires = component.associatedVWires if component.isVert else component.associatedHWires
        assert len(wires) == 2


@pytest.mark.parametrize('name', sorted(EXPECTED))
def test_network_graph(analyse, name):
    expected = EXPECTED[name]
    image, _, _, components, junctions = analyse(name)

    G = image.getNetworkGraph(junctions, label(components, {0: 'Cell'}))

    assert sorted(G.nodes) == expected['nodes']
    assert sorted(G.graph.edges(keys=True)) == expected['edges']
    # every component knows its edge, and the edge key is its id
    for u, v, key in G.graph.edges(keys=True):
        assert components[key].edge == key
        assert components[key].nodes == (u, v)


@pytest.mark.parametrize('name', sorted(EXPECTED))
def test_fundamental_matrices(analyse, name):
    image, _, _, components, junctions = analyse(name)
    G = image.getNetworkGraph(junctions, label(components, {0: 'Cell'}))

    Df, Cf = G.getFundamentalMatrices()

    n_nodes, n_edges = len(G.nodes), len(G.edges)
    assert Df.shape == (n_nodes - 1, n_edges)
    assert Cf.shape == (n_edges - n_nodes + 1, n_edges)
    # rows of the cut-set and cycle matrices are orthogonal
    assert (Df * Cf.T).is_zero_matrix

    currents, voltages = G.linEquations()
    assert currents.shape == (n_nodes - 1, 1)
    assert voltages.shape == (n_edges - n_nodes + 1, 1)


def test_component_equations(analyse):
    image, _, _, components, junctions = analyse('test_image2.tif')
    G = image.getNetworkGraph(junctions, label(components, {0: 'Cell'}))
    G.getFundamentalMatrices()

    H, x, y, equations = G.getComponentEquations(components, matrices=True)

    n_edges = len(G.edges)
    assert H.shape == (2 * n_edges, 2 * n_edges)
    assert equations.shape == (2 * n_edges, 2)


def test_unconnected_component_does_not_shift_edge_labels(analyse):
    """ A component that cannot be connected used to shift the labels of every edge after it. """
    image, _, _, components, junctions = analyse('test_image2.tif')
    label(components, {0: 'Cell'})

    # a component between two wires that belong to no node, inserted at the front of the list
    loose = Component((5, 5))
    loose.id = 99
    loose.componentType = 'Resistor (US)'
    loose.associatedHWires = [WireHoriz(1, 1, 0, 2, image.binarySkeleton), WireHoriz(1, 1, 8, 10, image.binarySkeleton)]
    components.insert(0, loose)

    with pytest.warns(UserWarning, match='component 99'):
        G = image.getNetworkGraph(junctions, components)

    assert sorted(G.graph.edges(keys=True)) == EXPECTED['test_image2.tif']['edges']
    assert loose.nodes == []

    # the circuit equations still solve with the extra component in the list
    G.getFundamentalMatrices()
    equations = G.getComponentEquations(components)
    assert equations.shape == (2 * len(G.edges), 2)


def test_three_terminal_component_stays_in_graph(analyse):
    image, _, _, components, junctions = analyse('test_image2.tif')
    label(components, {0: 'Cell', 2: 'NPN Transistor'})
    components[2].terminalNo = 3

    with pytest.warns(UserWarning, match='3 terminals but only 2 were detected'):
        G = image.getNetworkGraph(junctions, components)

    assert len(G.edges) == len(components)
    assert components[2].nodes == ('D', 'E')


def test_two_terminal_graph_raises_no_warnings(analyse):
    image, _, _, components, junctions = analyse('test_image.tif')
    with warnings.catch_warnings():
        warnings.simplefilter('error', UserWarning)
        image.getNetworkGraph(junctions, label(components, {0: 'Cell'}))
