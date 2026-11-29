"""
Configuration Parameters
========================

Configuration Options

author: C. R. Kelly
email: CK598@cam.ac.uk

"""
import os
import shutil

PACKAGE_DIR = os.path.dirname(os.path.abspath(__file__))

# Default location of a Windows install from the official installer, used only when nothing else is found
_WINDOWS_TESSERACT = os.path.join('C:' + os.sep, 'Program Files', 'Tesseract-OCR', 'tesseract.exe')


def findTesseract():
    """ Locates the Tesseract executable.

    Order: the TESSERACT_CMD environment variable, then 'tesseract' on the PATH, then the default Windows install location.

    :return str: Path to the tesseract executable, or 'tesseract' if it could not be found (pytesseract then raises a clear error when OCR runs).
    """
    envPath = os.environ.get('TESSERACT_CMD')
    if envPath:
        return envPath
    onPath = shutil.which('tesseract')
    if onPath:
        return onPath
    if os.path.isfile(_WINDOWS_TESSERACT):
        return _WINDOWS_TESSERACT
    return 'tesseract'


# Configuration Options for module / function
class Config:
    def __init__(self):
        # actions / wireDetect config
        self.threshold = 0.05  # default: 0.05 /// % of empty space required in region either side of a wire for it to count. Value range between 0 and 1
        # actions / wireScanHough config
        self.minWireLength = 10  # default 10 /// minimum length a line can be for it to be classed as a wire
        self.borderSize = 15  # default 15  /// how many pixels the inspection region extends either side of the wire
        # actions / objectDetection config
        self.maximumDistance = 85  # default 85 /// maximum distance allowed between end of first wire and start of second for it to be classed as an ROI
        self.minimumDistance = 3  # default 3 /// minimum distance allowed between end of first wire and start of second for it to be classed as an ROI
        self.bboxOffset = 4  # default is 10 /// how many pixels the bounding box extends in the direction of each connecting wire. 0 means the start of wire 1 and end of wire 2 is the bbox.
        # actions / groundSymbolCheck config
        self.groundInspectionAreaHeight = 7   # default is 7 /// half the length of the square inspection area at the end of the wire
        self.groundInspectionAreaWidth = 10  # default is 10 /// half the length of the square inspection area at the end of the wire
        self.groundInspectionThreshold = 0.17    # default is 0.17 /// % of pixels in area to be 'on' pixels to return a found ground symbol


        # Classes / Component config
        self.componentWidth = 25  # default 35 /// how many pixels the bounding box extends at the normal to the direction of each connecting wire

        # io / config
        self.extension = '.tif'
        # Folder exported component images and OCR output are written to. Override with the CSII_EXPORT_PATH environment variable.
        self.exportPath = os.environ.get('CSII_EXPORT_PATH', os.path.join(os.getcwd(), 'csii_output'))
        self.exportDPI = (300, 300)

        # OCR / config
        self.tesseractCmd = findTesseract()  # path to the tesseract executable, see findTesseract()
        # Folder holding the bundled symbol model (model_project_final.traineddata). Override with the TESSDATA_DIR environment variable.
        self.tessdataDirSymbols = os.environ.get('TESSDATA_DIR', os.path.join(PACKAGE_DIR, 'tessdata'))
        self.langModelSymbols = 'model_project_final'
        self.langModelLabels = 'eng+grc'
        self.configLineSymbols = '--psm 13 --dpi 300 -c tessedit_char_whitelist=0123456789@[]+-*{}<>/Aa()\\\\ -c load_system_dawg=false -c load_freq_dawg=false'
        self.configLineLabels = ' -c load_system_dawg=false -c load_freq_dawg=false'
        self.labelsPSM = '--psm 12'
        self.display = True


class SPICE_Config:

    def __init__(self):
        # config for optional component values
        self.Resistor = '1kOhm'
        self.Capacitor = '1uF'
        self.Inductor = '1H'
        self.Cell = '10V'

        # Assign default component values
        self.AssignDefaultComponentValues = True

        # Netlist file extension
        self.NetlistExtension = '.txt'