"""Eagle faces as small pixel sprites, 3 px per pixel, laid over the plain baked head. (x, y) is the top left on the card."""
from builder import sprite

PXL = 3
KEY = {"K": "#191a1c", "Y": "#ffb72b", "y": "#d98a12", "P": "#191a1c", "G": "#ffffff", "L": "#b7c2dd", "l": "#dfe5f2", "B": "#ff9a6c",
       "M": "#5a1810", "T": "#f26028", "O": "#eca41f", "o": "#b86f10"}

FACES = {
    "open": (156, 54, [
        "KKKKK..........",
        "KKKKKKKKK......",
        "..KKKKKKKKKKK..",
        "...YYYPPKKKKKKK",
        "...YYPPGPYKKKKK",
        "...YYPPPPYY....",
        "...yYPPPPYy....",
        "....yYYYYy.....",
    ]),
    "happy": (162, 57, [
        "....KKKK....",
        "..KKKKKKKK..",
        ".KKKK..KKKK.",
        "KKK......KKK",
        "KK........KK",
        "............",
        "BBBB........",
        "BBBB........",
    ]),
    "blink": (156, 54, [
        "KKKKK..........",
        "KKKKKKKKK......",
        "..KKKKKKKKKKK..",
        "........KKKKKKK",
        "...........KKKK",
        "...............",
        "..KKKKKKKKK....",
    ]),
    "sleepy": (159, 60, [
        "..LLLLLLLL..",
        ".LLLLLLLLLL.",
        "KKKKKKKKKKKK",
        "..YYPPPPYY..",
        "...yPPPPy...",
        "....yyyy....",
    ]),
    "sleep": (166, 78, [
        "KK......KK.",
        "KKK....KKK.",
        ".KKKKKKKK..",
        "...KKKK....",
    ]),
    "talk": (198, 91, [
        "MMMMMMMMMMMM..",
        "MMMMMMMMMMMM..",
        "MMMMTTTTTMM...",
        "OMMTTTTTMM....",
        "OOMMMMMMO.....",
        ".OOOOOOOO.....",
        "..oooooo......",
    ]),
}


def face(kind):
    x, y, rows = FACES[kind]
    return sprite(rows, KEY, x, y, PXL)
