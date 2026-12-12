// Seed the known function starts and apply the names of names.tsv (prepare_names.py).
//
//   pre  (before auto-analysis): disassemble and create a function at every seed, name the
//        functions, label the vtables and type them as {0, 0, slots...} pointer arrays;
//   post (after auto-analysis): create the named functions still missing, rename those that the
//        analysis created under a default name.
// Every applied name carries a plate comment "provenance: X" (and the other candidate names).
//
// Headless: -preScript ApplyNames.java pre <names.tsv> <seeds.txt>
//           -postScript ApplyNames.java post <names.tsv>
//@category PSO-GC

import ghidra.app.script.GhidraScript;
import ghidra.program.model.address.Address;
import ghidra.program.model.data.ArrayDataType;
import ghidra.program.model.data.PointerDataType;
import ghidra.program.model.listing.CodeUnit;
import ghidra.program.model.listing.Function;
import ghidra.program.model.symbol.SourceType;
import ghidra.program.model.symbol.Symbol;

import java.nio.file.Files;
import java.nio.file.Path;
import java.util.List;

public class ApplyNames extends GhidraScript {
    @Override
    protected void run() throws Exception {
        String[] args = getScriptArgs();
        boolean pre = args[0].equals("pre");
        List<String> rows = Files.readAllLines(Path.of(args[1]));
        int seeded = 0, seedFail = 0;
        if (pre) {
            for (String s : Files.readAllLines(Path.of(args[2]))) {
                if (s.isBlank()) continue;
                Address a = toAddr(Long.parseLong(s.trim(), 16));
                if (getFunctionAt(a) != null) continue;
                if (getInstructionAt(a) == null) disassemble(a);
                if (createFunction(a, null) != null) seeded++; else seedFail++;
            }
        }
        int named = 0, created = 0, missing = 0, labels = 0, kept = 0;
        for (String line : rows.subList(1, rows.size())) {
            String[] c = line.split("\t", -1);
            Address a = toAddr(Long.parseLong(c[0], 16));
            String kind = c[1], name = c[2], prov = c[3], comment = c[4];
            if (kind.equals("label")) {
                if (!pre) continue;
                createLabel(a, name, true, SourceType.IMPORTED);
                int slots = Integer.parseInt(comment.replace("slots=", ""));
                clearListing(a, a.add(4L * (slots + 2) - 1));
                createData(a, new ArrayDataType(PointerDataType.dataType, slots + 2, 4));
                setPlateComment(a, "provenance: " + prov + "; " + slots + " slots");
                labels++;
                continue;
            }
            Function f = getFunctionAt(a);
            if (f == null && !pre) {
                if (getInstructionAt(a) == null) disassemble(a);
                f = createFunction(a, null);
                if (f != null) created++;
            }
            if (f == null) { if (!pre) missing++; continue; }
            if (name.isEmpty()) { kept++; }
            else if (f.getSymbol().getSource() == SourceType.DEFAULT || !f.getName().equals(name)) {
                Symbol s = f.getSymbol();
                if (s.getSource() == SourceType.DEFAULT || pre || s.getSource() == SourceType.ANALYSIS) {
                    f.setName(name, SourceType.IMPORTED);
                    named++;
                }
            }
            StringBuilder pc = new StringBuilder("provenance: " + (name.isEmpty() ? "-" : prov));
            if (!comment.isEmpty()) pc.append("\nautres noms: ").append(comment.replace(" | ", "\n  "));
            setPlateComment(a, pc.toString());
        }
        println(String.format("ApplyNames(%s): %d seeds created (%d failed), %d names applied, %d functions "
            + "created, %d named addresses without function, %d vtables typed, %d comment-only",
            args[0], seeded, seedFail, named, created, missing, labels, kept));
    }
}
