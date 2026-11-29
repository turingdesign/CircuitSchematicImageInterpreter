"""
SPICE Tools
===========

A set of tools for creating netlists for circuits and running basic simulations

author: C. R. Kelly
email: CK598@cam.ac.uk

"""
import os
import warnings
from collections import Counter

from .config import SPICE_Config

# componentType -> (SPICE element prefix, SPICE_Config attribute holding its default value)
SPICE_ELEMENTS = {
    'Cell': ('V', 'Cell'),
    'Source': ('V', 'Cell'),
    'Resistor (US)': ('R', 'Resistor'),
    'Resistor (EU)': ('R', 'Resistor'),
    'Capacitor': ('C', 'Capacitor'),
    'Inductor': ('L', 'Inductor'),
}

SOURCE_TYPES = ('Cell', 'Source')


def _connected(component):
    return len(component.nodes) == 2


def findGroundNode(components):
    """ Chooses the single node that becomes SPICE ground ('0').

    The second node of the first source (cell) is used. The polarity of a cell is not detected from the image, so this
    is a convention rather than a measured negative terminal. If the circuit has no source, the node with the most
    connections is used instead and a warning is raised.

    The network graph must be generated first, as it assigns component.nodes.

    :param components: list: List of found components.
    :return: str: Node label of the ground node, or None if no component is connected to a node.
    """
    for component in components:
        if component.componentType in SOURCE_TYPES and _connected(component):
            return component.nodes[1]

    nodeCounts = Counter(node for component in components if _connected(component) for node in component.nodes)
    if not nodeCounts:
        return None
    # most connections first, ties broken by node label so the choice is repeatable
    groundNode = sorted(nodeCounts, key=lambda node: (-nodeCounts[node], str(node)))[0]
    warnings.warn('No source found in the circuit, node ' + str(groundNode) + ' (most connections) is used as ground.')
    return groundNode


def createNetList(image, components, outputPath=None):
    """ Writes a SPICE netlist for the circuit.

    Components with no SPICE equivalent, or that are not connected in the network graph, are written as comment
    lines so nothing is dropped silently.

    :param image: class: Image class of the circuit diagram.
    :param components: list: List of found components, after the network graph has been generated.
    :param outputPath: str: Where to write the netlist. Defaults to <image path>_netlist<config.NetlistExtension>.
    :return: str: Path of the written netlist.
    """
    config = SPICE_Config()
    assignValues = config.AssignDefaultComponentValues

    groundNode = findGroundNode(components)

    def spiceNode(node):
        return '0' if node == groundNode else str(node)

    if outputPath is None:
        outputPath = os.path.splitext(image.path)[0] + '_netlist' + config.NetlistExtension

    counters = Counter()
    lines = ['* ' + outputPath]
    for component in components:
        element = SPICE_ELEMENTS.get(component.componentType)
        if element is None:
            lines.append('* skipped component ' + str(component.id) + ': ' + str(component.componentType or 'unidentified')
                         + ' has no SPICE element')
            continue
        if not _connected(component):
            lines.append('* skipped component ' + str(component.id) + ': ' + component.componentType
                         + ' is not connected in the network graph')
            continue

        prefix, valueName = element
        counters[prefix] += 1
        line = prefix + str(counters[prefix]) + ' ' + spiceNode(component.nodes[0]) + ' ' + spiceNode(component.nodes[1])
        if assignValues:
            line += ' ' + getattr(config, valueName)
        lines.append(line)

    lines.append('.tran 0.1s 1s 0s')
    lines.append('.end')

    with open(outputPath, 'w') as netlist:
        netlist.write('\n'.join(lines))

    return outputPath
