"""Consoles d'essai à l'identité inventée : python3 tests/jeu/identite.py

Copie scratch/p160/flycast/base/ (console enregistrée) vers base-essai/ (et base-essai2/, base-essai3/, pour jouer à plusieurs) en remplaçant le numéro de série, la clé d'accès,
les identifiants de connexion et le numéro de Guild Card. Les vraies valeurs ne sont jamais affichées. Le numéro inventé
ne vaut que pour un newserv local qui accepte tout (AllowUnregisteredUsers)."""
import pathlib
import shutil
import struct
import sys

ICI = pathlib.Path(__file__).resolve().parent
REPO = ICI.parents[1]
F = REPO.parent / "scratch/p160/flycast"
sys.path.insert(0, str(REPO / "decomp/tools/dyn"))
import make_test_character as m  # noqa: E402

CONSOLES = {"base-essai": (0x00160160, "16016016"), "base-essai2": (0x00160161, "16016017"),
            "base-essai3": (0x00160162, "16016018")}
QUATRIEME = ("base-essai4", 0x00160163, "16016019", "base-essai3")     # tirée d'une console inventée : --quatrieme ne lit pas base/ (phase 370)
DEFAUTS = (b"flycast1", b"password")                  # identifiants par défaut de Flycast


def inventer(nom, serie, cle_inventee, source="base"):
    src, dst = F / source, F / nom
    textes = {0x15A8: f"{serie:08X}", 0x15B8: cle_inventee, 0x16D4: f"{serie:08X}", 0x16E4: cle_inventee}
    dst.mkdir(exist_ok=True)
    flash = bytearray((src / "dc_nvmem.bin").read_bytes())
    vrai = m.flash_registration(src / "dc_nvmem.bin")
    cle = vrai.get("N2") or vrai["N1"]
    anciens = {v for v in vrai.values() if v}
    for phys in range(1, 255):                                        # toutes les copies du bloc 7, anciennes comprises
        o = 0x1C000 + phys * 64
        b = flash[o:o + 64]
        if struct.unpack_from("<H", b)[0] == 7 and m.flash_crc(b[:62]) == struct.unpack_from("<H", b, 62)[0]:
            for v in (8, 0xC, 0x10, 0x18, 0x1C):
                if struct.unpack_from("<I", b, 2 + v)[0] not in (0, 0xFFFFFFFF):
                    struct.pack_into("<I", b, 2 + v, serie)
            struct.pack_into("<H", b, 62, m.flash_crc(b[:62]))
            flash[o:o + 64] = b
    (dst / "dc_nvmem.bin").write_bytes(flash)

    img, e, raw, h = m.load_char(str(src / "vmu_save_A1.bin"))
    p = h["data_offset"]
    d = bytearray(m.decrypt(raw[p:p + m.STRUCT_SIZE], cle))
    presents = []
    for o in (0x434, 0x450, *textes):                                 # PSODCV2CharacterFile::Character, + 4
        n = 0x1C if o == 0x434 else 16
        t = bytes(d[4 + o:4 + o + n]).split(b"\0")[0]
        presents.append((hex(o), bool(t)))
        anciens |= {t} if len(t) > 3 and t not in DEFAUTS else set()
        d[4 + o:4 + o + n] = textes.get(o, "").encode().ljust(n, b"\0")
    gc = struct.unpack_from("<I", d, 4 + 0xC08 + 4)[0]
    presents.append(("guild card", bool(gc)))
    struct.pack_into("<I", d, 4 + 0xC08 + 4, 0)
    sortie = dst / "vmu_save_A1.bin"
    sortie.unlink(missing_ok=True)
    m.write_image(img, e, raw, h, m.encrypt(d, serie), str(sortie), [str(src / "vmu_save_A1.bin")])
    shutil.copy(src / "vmu_save_A2.bin", dst)
    print("champs remplis à l'origine :", presents)
    for f in sorted(dst.iterdir()):                                   # les anciennes valeurs ne doivent rester nulle part
        b = f.read_bytes()
        for v in anciens:
            for forme in ([v] if isinstance(v, bytes) else [struct.pack("<I", v), b"%08X" % v, b"%08x" % v]):
                if forme in b:
                    sys.exit(f"ancienne valeur encore présente dans {f.name}")
    print("aucune ancienne valeur dans", dst)


if __name__ == "__main__":
    if sys.argv[1:] == ["--quatrieme"]:
        inventer(*QUATRIEME)
        sys.exit()
    for console, ident in CONSOLES.items():
        inventer(console, *ident)
