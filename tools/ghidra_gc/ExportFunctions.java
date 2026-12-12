// Export the function list (TSV) and print the coverage measures.
//
// Columns: addr, size (bytes of the body), name, provenance, section
//   provenance = that of names.tsv when the name is the one applied by ApplyNames.java,
//   else "ghidra" (default FUN_ name) or "ghidra-<source>" (name given by an analyzer).
//
// Headless: -postScript ExportFunctions.java <names.tsv> <out.tsv>
//@category PSO-GC

import ghidra.app.script.GhidraScript;
import ghidra.program.model.address.AddressSet;
import ghidra.program.model.address.AddressSetView;
import ghidra.program.model.listing.Function;
import ghidra.program.model.mem.MemoryBlock;
import ghidra.program.model.symbol.SourceType;

import java.io.PrintWriter;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.TreeMap;

public class ExportFunctions extends GhidraScript {
    @Override
    protected void run() throws Exception {
        String[] args = getScriptArgs();
        Map<Long, String[]> names = new HashMap<>();
        List<String> rows = Files.readAllLines(Path.of(args[0]));
        for (String line : rows.subList(1, rows.size())) {
            String[] c = line.split("\t", -1);
            if (c[1].equals("function") && !c[2].isEmpty()) names.put(Long.parseLong(c[0], 16), c);
        }
        AddressSet text = new AddressSet();
        for (MemoryBlock b : currentProgram.getMemory().getBlocks()) {
            if (b.isExecute()) text.add(b.getStart(), b.getEnd());
        }
        AddressSet covered = new AddressSet();
        Map<String, Integer> byProv = new TreeMap<>();
        int n = 0, outside = 0;
        try (PrintWriter w = new PrintWriter(args[1])) {
            w.println("addr\tsize\tname\tprovenance\tsection");
            for (Function f : currentProgram.getFunctionManager().getFunctions(true)) {
                long a = f.getEntryPoint().getOffset();
                String name = f.getName();
                String[] k = names.get(a);
                String prov;
                if (k != null && k[2].equals(name)) prov = k[3];
                else if (f.getSymbol().getSource() == SourceType.DEFAULT) prov = "ghidra";
                else prov = "ghidra-" + f.getSymbol().getSource().toString().toLowerCase();
                AddressSetView body = f.getBody();
                MemoryBlock b = currentProgram.getMemory().getBlock(f.getEntryPoint());
                w.printf("%08X\t%d\t%s\t%s\t%s%n", a, body.getNumAddresses(), name, prov,
                    b == null ? "?" : b.getName());
                covered.add(body.intersect(text));
                if (b == null || !b.isExecute()) outside++;
                byProv.merge(prov, 1, Integer::sum);
                n++;
            }
        }
        long t = text.getNumAddresses(), c = covered.getNumAddresses();
        StringBuilder sb = new StringBuilder();
        byProv.forEach((p, v) -> sb.append(sb.length() == 0 ? "" : ", ").append(p).append(' ').append(v));
        println(String.format("ExportFunctions: %d functions (%d outside code), text covered %d / %d bytes "
            + "(%.2f %%); by provenance: %s", n, outside, c, t, 100.0 * c / t, sb));
    }
}
