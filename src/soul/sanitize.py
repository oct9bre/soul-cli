"""Input cleaning.

A document is data, not a program. Control characters are stripped so prose
cannot emit terminal escape sequences, clear the screen, or move the cursor.
Tabs and newlines survive because Markdown needs them.
"""

from __future__ import annotations

import re

# C0 controls except TAB (0x09) and LF (0x0a), plus DEL and C1 controls.
_CONTROL = re.compile(r"[\x00-\x08\x0b-\x1f\x7f-\x9f]")


def clean_source(source: str) -> str:
    source = source.replace("\r\n", "\n").replace("\r", "\n")
    return _CONTROL.sub("", source)
