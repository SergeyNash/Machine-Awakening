"""Check player-facing strings before converting them to SNES tiles."""
import re

BUTTONS = {'A', 'B', 'X', 'Y', 'L', 'R', 'START', 'SELECT'}


def check(text, width):
    assert len(text) <= width, text
    for word in re.findall('[a-zA-Z]+', text):
        assert word in BUTTONS, text
