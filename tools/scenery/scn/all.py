"""from scn.all import * gives a room file everything it needs"""
import math

import bpy
from mathutils import Vector

from . import core, geo, shade as mats
from .core import CT, D, S, ST, SY, TT, U, X, Z, hexmix, lin, shade
from .geo import (G, aim, card, floor_card, grab, light, link, living, only, person, shadow_only, sun, text, world)
from .shade import (asphalt, backdrop, brass, brick, carpet, checker, chrome, cloth, cobble, concrete, copper, corrugated, emit, flat, galv,
                    glass, gravel, iron, leaf, marble, metal, paint, picture, roomwall, slabs, steel, stone, stucco, tar, tiles, water, windows, wood)
