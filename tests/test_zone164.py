"""Phase 164, parcours de la Montagne : script du guide, sortie, étage des ennemis, réglages par défaut."""
import struct
import unittest

from common import exe, tool


class Parcours(unittest.TestCase):
    choices = 4                                                # parcours tirés au hasard
    @classmethod
    def setUpClass(cls):
        cls.z = tool("zone164")
        cls.z144 = cls.z.zone144
        cls.z144.OPS.update(cls.z.OPS)
        cls.rom = bytes(0x10000) + exe()                       # l'image commence en 8C010000
        cls.triggers = [(100 * k, -5, 7) for k in range(4)]
        cls.code, cls.table = cls.z.script(cls.triggers)
        cls.labels = {i: v for i, (v,) in enumerate(struct.iter_unpack("<I", cls.table)) if v != 0xFFFFFFFF}

    def run_label(self, label, picks=(), rand=0):
        """Petit interprète : suit le script depuis une étiquette ; rend les instructions exécutées."""
        names = {v[0]: (n, v[1]) for n, v in self.z144.OPS.items()}
        pc, regs, out, picks = self.labels[label], [0] * 256, [], list(picks)
        for _ in range(200):
            op = self.code[pc]
            pc += 1
            if op == 0xF8:
                op, pc = 0x100 + self.code[pc], pc + 1
            name, fmt = names[op]
            args = []
            for f in fmt:
                if f == "S":
                    end = self.code.index(0, pc)
                    args.append(self.code[pc:end].decode())
                    pc = end + 1
                elif f == "n":
                    n = self.code[pc]
                    args.append(list(struct.unpack_from(f"<{n}H", self.code, pc + 1)))
                    pc += 1 + 2 * n
                else:
                    s = {"B": 1, "W": 2, "L": 4}[f]
                    args.append(int.from_bytes(self.code[pc:pc + s], "little"))
                    pc += s
            out.append((name, args))
            if name == "ret":
                return out, regs
            if name == "leti":
                regs[args[0]] = args[1]
            elif name == "list":
                regs[args[0]] = picks.pop(0)
            elif name == "get_random":
                self.assertEqual((regs[args[0]], regs[args[0] + 1]), (0, self.choices))
                regs[args[1]] = rand
            elif name == "switch_jmp" and regs[args[0]] < len(args[1]):
                pc = self.labels[args[1][regs[args[0]]]]
            elif name == "go_floor":
                out.append(("étage", regs[args[1]]))
        self.fail("script sans fin")

    def go(self, *a, **k):
        return [v for n, v in self.run_label(110, *a, **k)[0] if n == "étage"]

    def test_opcodes_du_jeu(self):
        self.z144.check_ops(self.z144.op_formats(self.rom))

    def test_choix(self):
        self.assertEqual([self.go([k]) for k in range(4)], [[0x11], [0x10], [0x0A], [0x09]])
        self.assertEqual([self.go([4], rand=k) for k in range(4)], [[0x11], [0x10], [0x0A], [0x09]])
        self.assertEqual(self.go([5]), [])                      # rester

    def test_bulle_fermee(self):
        for pick in range(6):
            names = [n for n, _ in self.run_label(110, [pick])[0]]
            self.assertEqual(names.count("mesend"), 1, pick)

    def test_etages(self):
        ops, _ = self.run_label(0)
        self.assertEqual([a for n, a in ops if n == "set_floor_handler"], [[0x11, 11], [0x10, 12], [0x0A, 13], [9, 14]])
        self.assertEqual(sum(n == "map_designate_ex" for n, _ in ops), 5)
        for k, t in enumerate(self.triggers):
            _, regs = self.run_label(11 + k)
            self.assertEqual(regs[20:25], [v & 0xFFFFFFFF for v in t] + [40, 21])

    def test_sortie(self):
        def warp(x, p6):
            return self.z144.obj_entry(0x0201, 1, x, 0, 0, 0, (1, 1, 1), (5, 0, p6))
        exits = [(1, (10.0, 0.0, 0.0)), (9, (20.0, 0.0, 0.0))]
        self.assertEqual(self.z.exit_first(warp(10, 1) + warp(20, 0), exits)[0][0], 9)
        self.assertEqual(self.z.exit_first(warp(10, 0) + warp(20, 1), exits)[0][0], 1)
        with self.assertRaises(SystemExit):
            self.z.exit_first(warp(10, 1) + warp(20, 1), exits)

    def test_etage_des_ennemis(self):
        x = self.z144.ene_entry(0xD7, 0x11, 3, 1, 2, 3)
        (y,) = self.z.to_floor([x], 9)
        self.assertEqual(struct.unpack_from("<H", y, 8)[0], 9)
        self.assertEqual(x[:8] + x[10:], y[:8] + y[10:])

    def test_reglages_par_defaut(self):
        z = self.z.zone154
        self.assertEqual((z.EXTRA_MAPS, z.QUEST_FILES, z.QUEST_CHECK), ([], None, None))


if __name__ == "__main__":
    unittest.main()
