"""Phase 234 : code du Dolmolm et du Morfos dans le module des Fonds marins (tools/dc/zone234.py, docs/dc/354-module-fonds-marins.md)."""
import functools
import json
import tempfile
import pathlib
import unittest

from common import REPO, tool


@functools.lru_cache(None)
def z():
    return tool("zone234")


class Outil(unittest.TestCase):
    def test_sources_du_module(self):
        """Classe, fiches et mouvement du Dolmolm, classe et particules du Morfos ; module ZONE215_CODE."""
        self.assertEqual(z().MODULE, "ZONE215_CODE")
        for gc, data in ((None, "gc_none.cpp"), ("x", "gc_data231.cpp")):
            names = [pathlib.Path(s).name for s in z().module_sources("/w", gc)]
            self.assertEqual(names, ["bp230.cpp", "dolmolm.cpp", "move_dc.cpp", "morfos.cpp", data])

    def test_residents(self):
        """Le résident ne touche pas aux données du module : les fiches passent par ext230_dolm_bp (bp230.cpp)."""
        src = (REPO / "ext" / "zone230" / "zone230.cpp").read_text(encoding="utf-8")
        self.assertNotIn("ext145_bp_", src)
        self.assertIn("ext230_dolm_bp();", src)
        core = json.loads((REPO / "ext" / "zone230" / "core.json").read_text(encoding="utf-8"))
        self.assertIn("bp230.cpp", core["sources"])

    def test_ordre(self):
        """Le module est chargé avant l'init du Dolmolm (ext230) et libéré après sa libération."""
        src = (REPO / "ext" / "zone215" / "zone215.cpp").read_text(encoding="utf-8")
        init = src[src.index("void ext215_area_init"):src.index("void ext215_area_release")]
        rel = src[src.index("void ext215_area_release"):]
        self.assertLess(init.index('ext192_load("ZONE215_CODE.BIN");'), init.index("ext230_area_init();"))
        self.assertLess(rel.index("ext230_area_release();"), rel.index("ext192_unload();"))
        w = (REPO / "ext" / "zone231" / "zone231.cpp").read_text(encoding="utf-8")
        self.assertLess(w.index("ext215_area_init();"), w.index("ext231_morfos_load_assets();"))


if __name__ == "__main__":
    unittest.main()
