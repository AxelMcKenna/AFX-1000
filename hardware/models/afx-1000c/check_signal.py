"""Check the external C01 endpoints on another KiCad 10 signal board without editing it."""

import sys
from hashlib import sha256
from pathlib import Path

from model import PORTS

from hardware.electronics.common.sexpr import children, first, read_sexpr


def check(path):
    data = path.read_bytes()
    pins = {}
    for block in data.decode().split("\n\t(footprint ")[1:]:
        part = read_sexpr("(footprint " + block.split("\n\t)")[0] + ")")
        ref = first(part, "property")[2]
        for pad in children(part, "pad"):
            if pad[1] and children(pad, "net"):
                key = (ref, pad[1])
                net = first(pad, "net")[1]
                if key in pins and pins[key] != net:
                    raise ValueError(key)
                pins[key] = net
    for _, _, target, pin, _, name, _, _ in PORTS:
        found = pins.get((target, str(pin)))
        if found != name:
            raise ValueError((target, pin, name, found))
    print(sha256(data).hexdigest(), len(PORTS), "logical paths matched")


if __name__ == "__main__":
    check(Path(sys.argv[1]))
