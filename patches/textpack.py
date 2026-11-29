from utils import _NAMES, _MESSAGES, formatText
from utils import formatText, setReplacementName, randomNumber, randomOrdinal
import json
import os
import re

class TextPack:
    def __init__(self, raw, names, messages):
        # print(raw)
        # print(names)
        # print(messages)
        self.raw = raw
        self.names = names
        self.messages = messages


def loadTextPack(settings):
    loadedPack = json.load(open(os.path.join(os.path.dirname(__file__), "..","text", settings.textpack + ".json"), "rt"))
    
    names = _NAMES.copy()
    if "names" in loadedPack:
        names.update(loadedPack.get("messages"))

    messages = _MESSAGES.copy()
    if "messages" in loadedPack:
        messages.update(loadedPack.get("messages"))

    return TextPack(loadedPack.get("raw", {}), names, messages)

def applyTextPack(rom, textpack: TextPack, rnd):
    for offsetString, line in textpack.raw.items():
        offset = int(offsetString, 16)
        if isinstance(line, str):
            rom.texts[offset] = formatText(line)
        elif "copy" in line:
            rom.texts[offset] = rom.texts[int(line["copy"], 16)]
        elif "marin" in line:
            rom.texts[offset] = getMarinStartingText(rnd)
        else:
            rom.texts[offset] = formatText(line["text"], ask=line.get("ask", None), center=line.get("center", False))
    

def getMarinStartingText(rnd: random.Random):
    lines = open(os.path.join(os.path.dirname(__file__), "marin.txt"), "rb").readlines()
    while lines[-1].strip() == b'':
        lines.pop(-1)
    
    # generate random numbers
    # [1;101[, so [1;100]
    
    line = rnd.choice(lines).strip().decode("unicode_escape")\
        .replace('<marinLinesAmount>', str(len(lines)))
    line = re.sub(r'<rnd(?:(-?\d+),)?(-?\d+)>', lambda m: randomNumber(int(m.group(1)) if m.group(1) != None else 1, int(m.group(2))+1, rnd), line)
    line = re.sub(r'<ord(?:(-?\d+),)?(-?\d+)>', lambda m: randomOrdinal(int(m.group(1)) if m.group(1) != None else 1, int(m.group(2))+1, rnd), line)

    return formatText(line)

empty_text_pack = TextPack({}, {}, {})