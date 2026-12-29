"""Socle des tests de PSO Ver.2 (phase 158) : chemins, exécutable, symboles. Lecture seule.

Variables : PSO_CDI (CDI de l'EP), PSO_CDI_V2 (CDI d'origine), PSO_WORK (brouillon hors dépôt), PSO_SLOW=1 (constructions d'images).
Une donnée absente fait SAUTER le test (needs), jamais réussir."""
import csv
import functools
import hashlib
import importlib.util
import os
import pathlib
import struct
import unittest

REPO = pathlib.Path(__file__).resolve().parent.parent
DECOMP = (REPO / "decomp").resolve()
TOOLS = REPO / "tools" / "dc"
CDI = pathlib.Path(os.environ.get("PSO_CDI", REPO / "disc" / "dc" / "ep.cdi")).expanduser()
CDI_V2 = pathlib.Path(os.environ.get("PSO_CDI_V2", REPO / "disc" / "dc" / "v2.cdi")).expanduser()
WORK = pathlib.Path(os.environ.get("PSO_WORK", DECOMP.parent / "scratch" / "p158" / "work"))
SLOW = os.environ.get("PSO_SLOW") == "1"
EXE = DECOMP / "build" / "disc" / "dp_address.dec"
BASE = 0x8C010000
EXE_SHA1 = "cf11fa9ec31cd363cb47f11c0bb62f084fa4ce19"


def needs(*paths):
    miss = [str(p) for p in paths if not pathlib.Path(p).exists()]
    return unittest.skipIf(miss, "absent : " + ", ".join(miss))


slow = unittest.skipUnless(SLOW, "long : PSO_SLOW=1")


def sha1(path):
    h = hashlib.sha1()
    with open(path, "rb") as f:
        while b := f.read(1 << 20):
            h.update(b)
    return h.hexdigest()


@functools.lru_cache(None)
def exe():
    return EXE.read_bytes()


def u32(addr, image=None):
    return struct.unpack_from("<I", exe() if image is None else image, addr - BASE)[0]


@functools.lru_cache(None)
def functions():
    """adresse -> (nom, taille) d'après symbols/functions.csv."""
    with open(DECOMP / "symbols" / "functions.csv") as f:
        return {int(r["address"], 16): (r["name"], int(r["size"])) for r in csv.DictReader(f)}


def tool(name):
    """Charge tools/dc/NAME.py comme module."""
    spec = importlib.util.spec_from_file_location(name, TOOLS / f"{name}.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m
