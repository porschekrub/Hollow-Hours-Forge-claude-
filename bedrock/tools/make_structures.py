#!/usr/bin/env python3
"""Tiny structure files (1x1x1) for blocks whose data scripts can't set: tuned note blocks, a fern in its pot.
    python3 make_structures.py ../helper-buddy/BP"""
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from nbtle import BYTE, COMPOUND, INT, LIST, STRING, Tag, _wr  # noqa: E402

VER = (1 << 24) | (21 << 16) | (100 << 8)
I = lambda v: Tag(INT, v)  # noqa: E731
S = lambda v: Tag(STRING, v.encode("utf8"))  # noqa: E731
B = lambda v: Tag(BYTE, v)  # noqa: E731
C = lambda **k: Tag(COMPOUND, k)  # noqa: E731
L = lambda v, t: Tag(LIST, v, t)  # noqa: E731


def structure(name, states, entity):
    pos = C(x=I(0), y=I(0), z=I(0), isMovable=B(1), **entity)
    pal = C(block_palette=L([C(name=S(name), states=C(**states), version=I(VER))], COMPOUND), block_position_data=C(**{"0": C(block_entity_data=pos)}))
    root = C(format_version=I(1), size=L([I(1)] * 3, INT), structure=C(block_indices=L([L([I(0)], INT), L([I(-1)], INT)], LIST), entities=L([], COMPOUND), palette=C(default=pal)),
             structure_world_origin=L([I(0)] * 3, INT))
    out = bytearray(b"\x0a\0\0")
    _wr(root, out)
    return bytes(out)


def main():
    d = os.path.join(sys.argv[1], "structures", "helper")
    os.makedirs(d, exist_ok=True)
    for n in range(1, 25):
        open(os.path.join(d, f"note_{n}.mcstructure"), "wb").write(structure("minecraft:noteblock", {}, {"id": S("Music"), "note": B(n)}))
    fern = C(name=S("minecraft:fern"), states=C(), version=I(VER))
    open(os.path.join(d, "potted_fern.mcstructure"), "wb").write(structure("minecraft:flower_pot", {"update_bit": B(1)}, {"id": S("FlowerPot"), "PlantBlock": fern}))


if __name__ == "__main__":
    main()
