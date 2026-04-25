from Utils import histogram
import pytest

def testHistogram():
    h = histogram(0, 360, 360/5)
    
    h.add(0)
    h.add(1)
    h.add(2)
    h.add(2)
    h.add(0)
    h.add(355)
    h.add(355)
    h.add(355)
    h.add(355)
    h.add(355)
    h.add(359)

    assert h.getMaxValue() == 357.5
