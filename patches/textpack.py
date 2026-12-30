# from utils import _NAMES, _MESSAGES, formatText, randomNumber, randomOrdinal
import utils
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


    def applyTextPack(self, rom, rnd):
        print(self.names)
        for offsetString, line in self.raw.items():
            offset = int(offsetString, 16)
            if isinstance(line, str):
                rom.texts[offset] = utils.formatText(line, textpack=self)
            elif "copy" in line:
                rom.texts[offset] = rom.texts[int(line["copy"], 16)]
            elif "marin" in line:
                rom.texts[offset] = getMarinStartingText(rnd)
            else:
                rom.texts[offset] = utils.formatText(line["text"], ask=line.get("ask", None), center=line.get("center", False), textpack=self)
    
    def applyGfxNames(self, filename):
        if os.path.exists(filename + ".names"):
            for line in open(filename + ".names", "rt"):
                if ":" in line:
                    k, v = line.strip().split(":", 1)
                    self.names[k] = v

def loadTextPack(settings):
    loadedPack = json.load(open(os.path.join(os.path.dirname(__file__), "..","text", settings.textpack + ".json"), "rt"))
    names = utils._NAMES.copy()
    if "names" in loadedPack:
        names.update(loadedPack.get("names"))

    messages = utils._MESSAGES.copy()
    if "messages" in loadedPack:
        messages.update(loadedPack.get("messages"))

    return TextPack(loadedPack.get("raw", {}), names, messages)


def getMarinStartingText(rnd: random.Random):
    lines = open(os.path.join(os.path.dirname(__file__), "marin.txt"), "rb").readlines()
    while lines[-1].strip() == b'':
        lines.pop(-1)
    
    # generate random numbers
    # [1;101[, so [1;100]
    
    line = rnd.choice(lines).strip().decode("unicode_escape")\
        .replace('<marinLinesAmount>', str(len(lines)))
    line = re.sub(r'<rnd(?:(-?\d+),)?(-?\d+)>', lambda m: utils.randomNumber(int(m.group(1)) if m.group(1) != None else 1, int(m.group(2))+1, rnd), line)
    line = re.sub(r'<ord(?:(-?\d+),)?(-?\d+)>', lambda m: utils.randomOrdinal(int(m.group(1)) if m.group(1) != None else 1, int(m.group(2))+1, rnd), line)

    return utils.formatText(line)

empty_text_pack = TextPack({}, {}, {})