! Phase 180, lot 4 (docs/dc/302) : test d'un segment contre les murs, à la place de 8C011960 csn_vector_test_cell_polys.
! Écrit d'après le comportement de la source prouvée. Mêmes résultats au bit près : fipr, fmul, fmac, fadd et fdiv
! reçoivent les mêmes nombres dans le même ordre que l'original. Ce qui change :
!   - aucun appel de fonction : les nombres restent dans les registres ;
!   - un triangle dont le cercle est à plus d'une unité de la ligne du segment, vue de dessus, est écarté ;
!     sauf dans une cellule de 8 triangles ou moins : porte du salon 8C1C29D8 et boîtes 8C1A19AC, au rayon faux ;
!   - un impact plus loin que le meilleur est écarté avant le calcul des arêtes.
! Les vecteurs de travail 8C4800A0..8C480120 ne sont plus écrits (docs/dc/302 §3).
!
! long f(float *a, float *b, u32 masque, Cellule **cellules)
! Cellule : +0 ensemble {long n ; Triangle *t}. Triangle (0x44) : +0 sommets, +0x24 normale, +0x30 centre, +0x3C rayon, +0x40 masque.
! Pile : +0 direction, +12 a.x a.z, +20 ligne (x, z ou NaN), +28 impact, +40 premier sommet moins impact, +52 ligne z.
	.text
	.global	_murs180
	.align	5
_murs180:
	fmov.s	fr15,@-r15
	fmov.s	fr14,@-r15
	fmov.s	fr13,@-r15
	fmov.s	fr12,@-r15
	mov.l	r8,@-r15
	mov.l	r9,@-r15
	fmov.s	@r4+,fr8		! a
	mov	r7,r8
	mov	r4,r9			! r9 : a.y
	fmov.s	@r4+,fr1
	fmov.s	@r4,fr9
	fmov.s	@r5+,fr12		! direction = b - a
	mov	#0x40,r4
	fmov.s	@r5+,fr13
	shll8	r4
	fmov.s	@r5,fr14
	shll16	r4			! r4 : meilleur t, 2.0 au départ
	fsub	fr8,fr12
	mov.l	L_query,r0
	fsub	fr1,fr13
	mov	#0,r1
	fsub	fr9,fr14
	mov.l	r1,@r0			! pas d'impact
	fmov	fr12,fr10
	fmul	fr12,fr10
	fmov	fr14,fr0
	fmac	fr0,fr14,fr10
	fsrra	fr10			! 1 / longueur vue de dessus ; segment vertical : infini, puis rien n'est écarté
	fmov	fr10,fr11
	fldi0	fr7
	fmul	fr12,fr10
	fmul	fr14,fr11
	fmov.s	fr11,@-r15
	add	#-24,r15
	fmov.s	fr11,@-r15
	fmov.s	fr10,@-r15
	fmov.s	fr9,@-r15
	fmov.s	fr8,@-r15
	fmov.s	fr14,@-r15
	fmov.s	fr13,@-r15
	fmov.s	fr12,@-r15
	mova	L_moins,r0
	bra	L_cellule
	fmov.s	@r0,fr3

	.align	5
L_triangle:				! r1 : normale du triangle ; r7 : triangles restants
	mov.l	@(0x1C,r1),r0
	mov	r1,r2
	fldi0	fr15
	tst	r6,r0
	bt	L_suivant
	fmov.s	@r2+,fr4
	fmov.s	@r2+,fr5
	fmov.s	@r2+,fr6
	fipr	fv4,fv12		! d = direction . normale
	fmov.s	@r2+,fr0		! centre
	add	#4,r2
	fmov.s	@r2+,fr1
	fcmp/gt	fr15,fr3
	fmov.s	@r2,fr2			! rayon
	bf	L_suivant		! de dos
	fsub	fr8,fr0
	fsub	fr9,fr1
	fmul	fr11,fr0
	fmul	fr10,fr1
	fsub	fr1,fr0
	fldi1	fr1
	fadd	fr1,fr2
	fabs	fr0
	fcmp/gt	fr2,fr0
	bf	L_proche		! sinon : trop loin de la ligne
L_suivant:
	dt	r7
	bf/s	L_triangle
	add	#0x44,r1
L_cellule:
	mov.l	@r8+,r0
	tst	r0,r0
	bt	L_fin
	mov.l	@r0,r0
	mov	#8,r2
	mov.l	@r0,r7
	mov.l	@(4,r0),r1
	cmp/gt	r2,r7
	bt/s	1f
	mov.l	@(52,r15),r0
	mov.l	L_nan,r0		! comparaison toujours fausse : rien n'est écarté
1:	mov.l	r0,@(24,r15)
	lds	r0,fpul
	fsts	fpul,fr11
	cmp/pl	r7
	bt/s	L_triangle
	add	#0x24,r1
	bra	L_cellule
	nop

L_fin:
	mov.l	L_query,r0
	mov.l	@r0,r0
	add	#56,r15
	mov.l	@r15+,r9
	mov.l	@r15+,r8
	fmov.s	@r15+,fr12
	fmov.s	@r15+,fr13
	fmov.s	@r15+,fr14
	rts
	fmov.s	@r15+,fr15

L_reprend:
	mova	L_moins,r0
	bra	L_suivant
	fmov.s	@r0,fr3

L_proche:
	mov	r1,r3
	fneg	fr15			! |d|
	add	#-0x24,r3
	fmov.s	@r3+,fr1
	fmov	fr8,fr0
	fsub	fr1,fr0			! a - premier sommet
	fmov.s	@r9,fr1
	fmov.s	@r3+,fr2
	fsub	fr2,fr1
	fmov.s	@r3+,fr3
	fmov	fr9,fr2
	fsub	fr3,fr2
	fldi0	fr3
	mova	L_moins,r0
	fipr	fv4,fv0			! t0
	fmov.s	@r0,fr1
	fneg	fr1
	fcmp/gt	fr1,fr3
	bf	L_reprend		! derrière le départ
	fdiv	fr15,fr3		! t
	lds	r4,fpul
	fldi1	fr2
	fcmp/gt	fr2,fr3
	bt	L_reprend		! après l'arrivée
	fsts	fpul,fr1
	fcmp/gt	fr3,fr1
	bf	L_reprend		! un impact plus proche est déjà connu
	mov	r15,r2
	add	#40,r2
	fmul	fr3,fr12		! impact = direction * t + a : fr8, fr15, fr9
	fmov.s	@r9,fr15
	fmul	fr3,fr13
	fmul	fr3,fr14
	fadd	fr12,fr8
	fadd	fr13,fr15
	fadd	fr14,fr9
	fmov.s	fr9,@-r2
	fmov.s	fr15,@-r2
	fmov.s	fr8,@-r2
	flds	fr3,fpul
	sts	fpul,r5			! r5 : t
	add	#-12,r3
	fmov.s	@r3+,fr1		! A = sommet 0 - impact
	fmov.s	@r3+,fr2
	fmov.s	@r3+,fr3
	fsub	fr8,fr1
	fmov.s	@r3+,fr12		! B = sommet 1 - impact
	fsub	fr15,fr2
	fmov.s	@r3+,fr13
	fsub	fr9,fr3
	fmov.s	@r3+,fr14
	fsub	fr8,fr12
	add	#24,r2
	fsub	fr15,fr13
	fmov.s	fr3,@-r2
	fsub	fr9,fr14
	fmov.s	fr2,@-r2
	fmov.s	fr1,@-r2

! (P ^ Q) . normale, dans fr11. fmac fusionne : mêmes produits que njOuterProduct (8C397828).
	.macro	COTE px,py,pz,qx,qy,qz
	fmov	\py,fr8
	fmov	\pz,fr0
	fmul	\qz,fr8
	fneg	fr0
	fmov	\pz,fr9
	fmul	\qx,fr9
	fmac	fr0,\qy,fr8
	fmov	\px,fr0
	fmov	\px,fr10
	fneg	fr0
	fmul	\qy,fr10
	fmac	fr0,\qz,fr9
	fmov	\py,fr0
	fneg	fr0
	fldi0	fr11
	fmac	fr0,\qx,fr10
	fipr	fv4,fv8
	.endm

	COTE	fr1,fr2,fr3,fr12,fr13,fr14
	add	#-12,r2			! r2 : impact
	fcmp/gt	fr11,fr7
	bt	L_dehors
	fmov.s	@r2+,fr8
	fmov.s	@r3+,fr1		! C = sommet 2 - impact
	fmov.s	@r2+,fr15
	fmov.s	@r3+,fr2
	fmov.s	@r2+,fr9
	fmov.s	@r3+,fr3
	fsub	fr8,fr1
	fsub	fr15,fr2
	fsub	fr9,fr3
	COTE	fr12,fr13,fr14,fr1,fr2,fr3
	fcmp/gt	fr11,fr7
	bt	L_dehors
	fmov.s	@r2+,fr12		! A
	fmov.s	@r2+,fr13
	fmov.s	@r2,fr14
	COTE	fr1,fr2,fr3,fr12,fr13,fr14
	fcmp/gt	fr11,fr7
	bt	L_dehors

	mov	r5,r4			! nouveau meilleur t
	mov.l	L_query,r3
	mov	#1,r0
	mov.l	r0,@r3
	mov.l	@(4,r3),r3
	mov.l	@(28,r15),r0
	mov.l	r0,@r3
	mov.l	@(32,r15),r0
	mov.l	r0,@(4,r3)
	mov.l	@(36,r15),r0
	mov.l	r0,@(8,r3)
	mov.l	@r1,r0
	mov.l	r0,@(12,r3)
	mov.l	@(4,r1),r0
	mov.l	r0,@(16,r3)
	mov.l	@(8,r1),r0
	mov.l	r0,@(20,r3)
	mov.l	@(0x1C,r1),r0
	mov.l	r0,@(24,r3)
	mov	r1,r0
	add	#-0x24,r0
	mov.l	r0,@(28,r3)
L_dehors:				! les arêtes ont pris les registres de la boucle
	mov	r15,r2
	fmov.s	@r2+,fr12
	fmov.s	@r2+,fr13
	fmov.s	@r2+,fr14
	fmov.s	@r2+,fr8
	fmov.s	@r2+,fr9
	fmov.s	@r2+,fr10
	bra	L_reprend
	fmov.s	@r2+,fr11

	.align	2
L_query:
	.long	0x8C428A80
L_nan:
	.long	0x7FBFFFFF
L_moins:
	.long	0xB3D6BF95		! -1e-7
