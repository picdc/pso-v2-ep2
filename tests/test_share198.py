"""Phase 198 : modèles partagés dans le n.rel / d.rel (tools/convert/share.py, docs/dc/318-modeles-partages.md)."""
import functools
import hashlib
import struct
import sys
import unittest

from common import REPO, needs

sys.path.insert(0, str(REPO / "tools"))
from convert import maps, rel, share  # noqa: E402

SCENE = REPO / "disc" / "extract" / "files" / "Scene"
u32 = share._u32


def model_key(d, m):
    vl, pl = struct.unpack_from("<II", d, m)
    vb = d[vl:vl + share.vertex_list_size(d, vl)] if vl else b""
    pb = d[pl:pl + share.polygon_list_size(d, pl)] if pl else b""
    return hashlib.sha1(vb + b"|" + pb + b"|" + d[m + 8:m + 0x18]).hexdigest()


def tree(d, x):
    """Champs des nœuds (hors pointeurs) et contenu des modèles, frères puis enfants."""
    out = []
    while x:
        m = u32(d, x + 4)
        out.append((d[x:x + 4] + d[x + 8:x + 0x2C], model_key(d, m) if m else None, tree(d, u32(d, x + 0x2C))))
        x = u32(d, x + 0x30)
    return tuple(out)


def scene(d):
    """La scène décrite par un n.rel / d.rel DC, sans les adresses."""
    root, _ = rel.read_relocs(d, False)
    n, z, view, secs, tl = struct.unpack_from("<hhfII", d, root)
    sig = [(n, z, view)]
    for i in range(n):
        so = secs + 0x3C * i
        sp, dp, mp, sn, dn, mn, fl = struct.unpack_from("<7I", d, so + 0x20)
        sig.append(d[so:so + 0x20] + struct.pack("<4I", sn, dn, mn, fl))
        sig += [("s", d[e + 4:e + 0x30], tree(d, u32(d, e))) for e in range(sp, sp + 0x30 * sn, 0x30)]
        sig += [("d", d[e:e + 0xC]) for e in range(dp, dp + 0xC * dn, 0xC)]
        sig += [("a", d[e + 8:e + 0x3C], tree(d, u32(d, e)), d[u32(d, e + 4) + 4:u32(d, e + 4) + 0xC] if u32(d, e + 4) else None)
                for e in range(mp, mp + 0x3C * mn, 0x3C)]
    if tl:
        p, c = struct.unpack_from("<II", d, tl)
        for q in range(p, p + 0xC * c, 0xC):
            sig.append(("t", d[u32(d, q):d.index(b"\0", u32(d, q))], d[q + 4:q + 0xC]))
    return sig


def models_of(d):
    root, _ = rel.read_relocs(d, False)
    res = []
    for obj, fl in share._entries(d, root):
        res += [(m, fl) for m in share._tree_models(d, obj)]
    return res


@functools.lru_cache(None)
def converted(base, share_models):
    src = (SCENE / f"{base}n.rel").read_bytes()
    tam = maps.convert_tam((SCENE / f"{base}.tam").read_bytes(), {})
    r = {}
    n, d, _ = maps.convert_nrel(src, tam[1:], maps.Opts(direct_budget=0xE0000, share_models=share_models), r)
    return n, d, r


@needs(SCENE / "map_seabed01_00n.rel", SCENE / "map_jungle05_00n.rel")
class Partage(unittest.TestCase):
    def test_meme_scene(self):
        """Le partage seul ne change rien à la scène (n.rel et d.rel), et retire bien des octets."""
        n, d, _ = converted("map_seabed01_00", False)
        for data, gain in ((n, 600_000), (d, 90_000)):
            out = share.share_models(data)
            self.assertEqual(scene(out), scene(data))
            self.assertGreater(len(data) - len(out), gain)
            self.assertEqual(share.share_models(out), out)                 # rien à refaire

    def test_defilement_jamais_partage(self):
        """Un modèle d'entrée à défilement UV ou animation de texture n'est visé que par un seul nœud."""
        n, _, _ = converted("map_seabed01_00", True)
        refs = {}
        for m, fl in models_of(n):
            refs.setdefault(m, set()).add(fl & share.SHARE_EXCLUDED != 0)
        moving = [m for m, f in refs.items() if True in f]
        self.assertTrue(moving)
        users = {}
        root, relocs = rel.read_relocs(n, False)
        for p in relocs:
            users[u32(n, p)] = users.get(u32(n, p), 0) + 1
        self.assertEqual({users[m] for m in moving}, {1})

    def test_carte_sans_doublon_inchangee(self):
        """Jungle 05 : aucun modèle en double, fichiers identiques avec ou sans partage."""
        a, b = converted("map_jungle05_00", True), converted("map_jungle05_00", False)
        self.assertEqual(a[:2], b[:2])

    def test_g2_tampon_aux_modeles_propres(self):
        """Fonds marins haut : n.rel 558 144 (557 728 avant l'alignement de la 484, 571 072 avant les bandes recousues de la 354 ; étude 340 : 1 254 848 sans partage), compilation sous le tampon."""
        n, d, r = converted("map_seabed01_00", True)
        self.assertEqual(len(n), 558_144)
        self.assertLessEqual(r["direct_compile_estimate"], 0xE0000)
        self.assertEqual(scene(share.share_models(converted("map_seabed01_00", False)[0]))[0], scene(n)[0])


if __name__ == "__main__":
    unittest.main()
