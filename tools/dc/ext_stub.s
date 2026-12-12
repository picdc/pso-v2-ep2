! Extension loader stub (phase 142, docs/247-extension-1.md), assembled by tools/extension.py.
!
! Entered instead of 8C34D788 _INIT: KATSUO.SEA (8C008428) ends with "jmp @r3" where r3 is the
! word 8C01002C of the game (pool of 8C010000 program_entry_start); tools/extension.py writes the
! address of this stub there. Registers at entry: r15 = stack of the loader, PR = return address
! for _INIT. Only r0-r7 are used, no stack, PR untouched.
!
! The loader 1ST_READ.BIN reads the whole DP_ADDRESS.JPN to 8C800000 (buffer), IWASHI.SEA decodes
! 0x0010241C words (XOR 0010241C) to 8C010000, KATSUO.SEA writes back and invalidates the whole
! operand cache and jumps. The extension package is appended to the file at offset EXT_OFF, so it
! is still in the buffer at HDR = 8C800000 + EXT_OFF (not decoded, not copied).
!
! Package (little endian words):
!   +0  magic 'PSOX' (0x584F5350)      +4  version 1
!   +8  load address (P1, 32-aligned)  +12 payload bytes (multiple of 32)
!   +16 bss bytes (multiple of 32)     +20 sum of the words of hooks + payload
!   +24 number of hooks N              +28 0
!   +32 N hooks {address, value}: a 32-bit word written in the game image
!   then the payload (code and data of the extension, linked at the load address)
!
! Bad magic, version or sum: nothing is written, the game starts as if there were no extension.
! Otherwise: copy, zero the bss, write the hooks, write back/invalidate the operand cache lines
! (ocbp), restore the entry word (a later jump through 8C010000 starts _INIT directly), then
! invalidate the instruction cache (CCR.ICI, from P2, as 8C010000 program_entry_start does) and
! jump to _INIT.
!
! Symbols given with --defsym: HDR, MAGIC, ENTRYW, INIT, P2, CCR.

	.text
	.global	_ext_stub
_ext_stub:
	mov.l	L_hdr,r1
	mov.l	@r1,r0
	mov.l	L_magic,r2
	cmp/eq	r2,r0
	bf	boot
	mov.l	@(4,r1),r0
	cmp/eq	#1,r0
	bf	boot
	mov.l	@(8,r1),r2		! r2 = load address
	mov.l	@(12,r1),r3		! r3 = payload bytes
	mov.l	@(24,r1),r4		! r4 = number of hooks
	mov	r4,r5
	shll	r5			! 2 words per hook
	mov	r3,r0
	shlr2	r0
	add	r0,r5			! r5 = words to sum
	mov	r1,r6
	add	#32,r6
	mov	#0,r7
	tst	r5,r5
	bt	sumdone
sum:	mov.l	@r6+,r0
	dt	r5
	bf/s	sum
	add	r0,r7
sumdone:
	mov.l	@(20,r1),r0
	cmp/eq	r7,r0
	bf	boot
	mov	r1,r6
	add	#32,r6
	mov	r4,r0
	shll2	r0
	shll	r0
	add	r0,r6			! r6 = payload
	mov	r2,r5			! r5 = destination
	mov	r3,r0
	shlr2	r0
	tst	r0,r0
	bt	copydone
copy:	mov.l	@r6+,r7
	mov.l	r7,@r5
	dt	r0
	bf/s	copy
	add	#4,r5
copydone:
	mov.l	@(16,r1),r0
	shlr2	r0
	mov	#0,r7
	tst	r0,r0
	bt	zerodone
zero:	mov.l	r7,@r5
	dt	r0
	bf/s	zero
	add	#4,r5
zerodone:
	mov	r2,r6
	cmp/hs	r5,r6
	bt	wbdone
wb:	ocbp	@r6
	add	#32,r6
	cmp/hs	r5,r6
	bf	wb
wbdone:
	mov	r1,r6
	add	#32,r6
	tst	r4,r4
	bt	hookdone
hook:	mov.l	@r6+,r0
	mov.l	@r6+,r7
	mov.l	r7,@r0
	ocbp	@r0
	dt	r4
	bf	hook
hookdone:
	mov.l	L_entryw,r0
	mov.l	L_init,r7
	mov.l	r7,@r0
	ocbp	@r0
	mova	p2tail,r0
	mov.l	L_p2,r7
	or	r7,r0
	jmp	@r0
	nop
	.balign	4
p2tail:
	mov.l	L_ccr,r0
	mov.l	@r0,r7
	mov.w	L_ici,r6
	or	r6,r7
	mov.l	r7,@r0
	nop
	nop
	nop
	nop
	nop
	nop
	nop
	nop
boot:
	mov.l	L_init,r0
	jmp	@r0
	nop
	.balign	4
L_ici:	.short	0x0800
	.short	0
L_hdr:	.long	HDR
L_magic: .long	MAGIC
L_entryw: .long	ENTRYW
L_init:	.long	INIT
L_p2:	.long	P2
L_ccr:	.long	CCR
	.global	_ext_stub_end
_ext_stub_end:
