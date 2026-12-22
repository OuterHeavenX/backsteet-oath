"""Clothes, hats, things to carry, poses and faces that belong to one group of people.

Every file wear_<part>.py in this folder fills these tables (gen_chars2.py loads them all); specs_<part>.py beside it says who wears what
(same form as specs_extra.py: EXTRA, EXTRA_GANGS, EXTRA_GANG_PORTRAIT, EXTRA_PORTRAITS; each of them may be missing).

  HATS[kind]     fn(frame, material)          for hat=(kind, colour) in a spec. Draws the whole hat: its own group, its own commit
  COATS[kind]    fn(frame, J, material)       for jacket=J(colour, kind=kind) in a spec, in place of Frame.outerwear
  WEAR[name]     fn(frame, steps) -> steps    for wear=(name, ...) in a spec: puts steps (name, function) into the drawing order of
                                              Frame.steps, takes some out or wraps them: a sash, an open umbrella, a board front and back
  ANIMS[id]      fn(A) -> A or None           adds to or changes the animations of one person (the dict poses.fighter_anims returns)
  STYLE, SIG     id -> fighting style, id -> signature move (gen_chars2.STORY_STYLE, SIG)
  ORDER          names of new animations, in the order they go into the sheet, after all the known ones
  PORTRAIT[id]   fn(expressions) -> picture   a face that is no person: a strip of 192 x 192 pictures, one per expression
"""
import glob
import importlib
import os

HATS, COATS, WEAR, ANIMS, STYLE, SIG, PORTRAIT = {}, {}, {}, {}, {}, {}, {}
ORDER = []


def _modules(prefix):
    here = os.path.dirname(os.path.abspath(__file__))
    return [importlib.import_module(os.path.basename(f)[:-3]) for f in sorted(glob.glob(os.path.join(here, prefix + '_*.py')))]


def load():
    return _modules('wear')


def specs():
    return [m for m in _modules('specs') if m.__name__ != 'specs_extra']
