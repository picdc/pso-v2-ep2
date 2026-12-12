// Pre-script: turn the raw import of PsoV3.dol (BinaryLoader at address 0) into the memory image of
// the GameCube executable, before auto-analysis.
//
//  1. read the DOL header (7 text + 11 data sections, bss, entry) from the raw block;
//  2. create one initialized block per section at its load address, with its permissions
//     (code r-x; extab, extabindex, ctors, dtors, rodata, sdata2 r--; data, sdata rw-);
//  3. create uninitialized blocks for the parts of the bss range not covered by a section
//     (CodeWarrior: .bss, .sbss, .sbss2 share the bss header range with .sdata/.sdata2);
//  4. remove the raw block;
//  5. read r2 and r13 in __init_registers (lis rN,hi ; ori rN,rN,lo in the text sections) and pin
//     them on every executable block, so that r2/r13-relative accesses resolve (SDA);
//  6. mark the entry point.
//
// Headless: -preScript LoadDol.java
//@category PSO-GC

import ghidra.app.script.GhidraScript;
import ghidra.program.model.address.Address;
import ghidra.program.model.lang.Register;
import ghidra.program.model.listing.ProgramContext;
import ghidra.program.model.mem.Memory;
import ghidra.program.model.mem.MemoryBlock;
import ghidra.program.model.symbol.SourceType;

import java.io.ByteArrayInputStream;
import java.math.BigInteger;
import java.util.ArrayList;
import java.util.List;

public class LoadDol extends GhidraScript {
    // Section names of a CodeWarrior GameCube DOL, by header slot (T0..T6, D0..D10).
    private static final String[] TEXT_NAMES = {".init", ".text"};
    private static final String[] DATA_NAMES = {"extab", "extabindex", ".ctors", ".dtors", ".rodata",
        ".data", ".sdata", ".sdata2"};

    private long u32(byte[] b, int off) {
        return ((b[off] & 0xFFL) << 24) | ((b[off + 1] & 0xFFL) << 16) | ((b[off + 2] & 0xFFL) << 8)
            | (b[off + 3] & 0xFFL);
    }

    @Override
    protected void run() throws Exception {
        Memory mem = currentProgram.getMemory();
        MemoryBlock raw = mem.getBlock(toAddr(0));
        if (raw == null) throw new IllegalStateException("no raw block at 0: import with BinaryLoader, base 0");
        byte[] file = new byte[(int) raw.getSize()];
        raw.getBytes(raw.getStart(), file);

        long bssAddr = u32(file, 0xD8), bssSize = u32(file, 0xDC), entry = u32(file, 0xE0);
        List<long[]> loaded = new ArrayList<>();   // {start, end}
        List<MemoryBlock> code = new ArrayList<>();
        int nText = 0, nData = 0;
        for (int i = 0; i < 18; i++) {
            long off = u32(file, i * 4), addr = u32(file, 0x48 + i * 4), size = u32(file, 0x90 + i * 4);
            if (size == 0) continue;
            boolean text = i < 7;
            String name;
            if (text) name = nText < TEXT_NAMES.length ? TEXT_NAMES[nText] : "T" + i;
            else name = nData < DATA_NAMES.length ? DATA_NAMES[nData] : "D" + (i - 7);
            if (text) nText++; else nData++;
            byte[] content = new byte[(int) size];
            System.arraycopy(file, (int) off, content, 0, (int) size);
            MemoryBlock b = mem.createInitializedBlock(name, toAddr(addr), new ByteArrayInputStream(content),
                size, monitor, false);
            boolean ro = text || !(name.equals(".data") || name.equals(".sdata"));
            b.setRead(true);
            b.setWrite(!ro);
            b.setExecute(text);
            b.setSourceName("PsoV3.dol " + (text ? "T" + i : "D" + (i - 7)));
            if (text) code.add(b);
            loaded.add(new long[] {addr, addr + size});
            println(String.format("LoadDol: %-11s %08X size %06X %s", name, addr, size,
                text ? "r-x" : ro ? "r--" : "rw-"));
        }
        // bss range minus the initialized sections inside it
        loaded.sort((a, b) -> Long.compare(a[0], b[0]));
        long cur = bssAddr, end = bssAddr + bssSize;
        int bssParts = 0;
        String[] bssNames = {".bss", ".sbss", ".sbss2"};
        for (long[] s : loaded) {
            if (s[1] <= cur || s[0] >= end) continue;
            if (s[0] > cur) {
                addBss(mem, bssParts < 3 ? bssNames[bssParts] : "bss" + bssParts, cur, s[0] - cur);
                bssParts++;
            }
            cur = Math.max(cur, s[1]);
        }
        if (cur < end) {
            addBss(mem, bssParts < 3 ? bssNames[bssParts] : "bss" + bssParts, cur, end - cur);
            bssParts++;
        }
        mem.removeBlock(raw, monitor);

        // r2 / r13: lis rN,hi ; ori rN,rN,lo (first occurrence in the text, __init_registers)
        Long r2 = null, r13 = null;
        Address r2At = null, r13At = null;
        for (MemoryBlock b : code) {
            long a = b.getStart().getOffset(), n = b.getSize();
            for (long k = 0; k + 8 <= n; k += 4) {
                long w0 = mem.getInt(toAddr(a + k)) & 0xFFFFFFFFL, w1 = mem.getInt(toAddr(a + k + 4)) & 0xFFFFFFFFL;
                if (r2 == null && (w0 >>> 16) == 0x3C40 && (w1 >>> 16) == 0x6042) {
                    r2 = ((w0 & 0xFFFF) << 16) | (w1 & 0xFFFF); r2At = toAddr(a + k);
                }
                if (r13 == null && (w0 >>> 16) == 0x3DA0 && (w1 >>> 16) == 0x61AD) {
                    r13 = ((w0 & 0xFFFF) << 16) | (w1 & 0xFFFF); r13At = toAddr(a + k);
                }
            }
        }
        if (r2 == null || r13 == null) throw new IllegalStateException("r2/r13 not found");
        ProgramContext ctx = currentProgram.getProgramContext();
        Register reg2 = ctx.getRegister("r2"), reg13 = ctx.getRegister("r13");
        for (MemoryBlock b : code) {
            ctx.setValue(reg2, b.getStart(), b.getEnd(), BigInteger.valueOf(r2));
            ctx.setValue(reg13, b.getStart(), b.getEnd(), BigInteger.valueOf(r13));
        }
        Address e = toAddr(entry);
        currentProgram.getSymbolTable().addExternalEntryPoint(e);
        createLabel(e, "__start", true, SourceType.IMPORTED);
        println(String.format("LoadDol: %d text, %d data, %d bss blocks; entry %08X; r2 = %08X (at %s), "
            + "r13 = %08X (at %s)", nText, nData, bssParts, entry, r2, r2At, r13, r13At));
    }

    private void addBss(Memory mem, String name, long addr, long size) throws Exception {
        MemoryBlock b = mem.createUninitializedBlock(name, toAddr(addr), size, false);
        b.setRead(true);
        b.setWrite(true);
        b.setExecute(false);
        println(String.format("LoadDol: %-11s %08X size %06X rw- (uninitialized)", name, addr, size));
    }
}
