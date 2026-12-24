! sq_copy(dst TA 0x1xxxxxxx, src RAM aligné 32, n octets multiple de 32) : files d'attente d'écriture vers la FIFO du TA
	.text
	.global _sq_copy
	.align 2
_sq_copy:
	tst	r6,r6
	bt	9f
	mov	r4,r0
	shlr16	r0
	shlr8	r0
	and	#0x1C,r0
	mov.l	1f,r1
	mov.l	r0,@r1
	mov.l	r0,@(4,r1)
	mov.l	2f,r1
	and	r1,r4
	mov.l	3f,r1
	or	r1,r4
	shlr2	r6
	shlr2	r6
	shlr	r6
5:	mov.l	@r5+,r0
	mov.l	r0,@r4
	mov.l	@r5+,r0
	mov.l	r0,@(4,r4)
	mov.l	@r5+,r0
	mov.l	r0,@(8,r4)
	mov.l	@r5+,r0
	mov.l	r0,@(12,r4)
	mov.l	@r5+,r0
	mov.l	r0,@(16,r4)
	mov.l	@r5+,r0
	mov.l	r0,@(20,r4)
	mov.l	@r5+,r0
	mov.l	r0,@(24,r4)
	mov.l	@r5+,r0
	mov.l	r0,@(28,r4)
	pref	@r4
	add	#32,r4
	dt	r6
	bf	5b
9:	rts
	nop
	.align 2
1:	.long 0xFF000038
2:	.long 0x03FFFFE0
3:	.long 0xE0000000
