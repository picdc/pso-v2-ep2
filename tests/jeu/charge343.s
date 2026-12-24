! Phase 343 (docs/dc/542-charge-memoire.md) : sonde des deux allocateurs, en essai seulement (32 Mo de Flycast, 8DF40000).
! sy : à la place de syMalloc dans sa table ; ob : à la place de THeap_heap_alloc (copie de l'original en « copie »).
! Après chaque allocation, la liste des blocs libres est relue : le creux est exact, pas échantillonné.
! État (D, puis D + 0x20 pour le tas des objets) : refus, taille et appelant du dernier refus, allocations, plus petit total libre,
! plus petit « plus grand bloc », total et plus grand bloc courants ; D + 0x40 : plus grosse demande. Unités : 32 octets pour syMalloc, octets pour les objets.
    .little
    .text
sy: sts.l   pr, @-r15
    mov.l   r8, @-r15
    mov.l   r9, @-r15
    mov     r4, r8
    mov.l   L_orig, r0
    jsr     @r0
    nop
    mov     r0, r7
    mov.l   L_tete, r9
    mov.l   L_d, r1                 ! état de syMalloc (pas dans un délai : lecture relative au PC)
    bra     parcours
    nop
    .align 2
ob: sts.l   pr, @-r15
    mov.l   r8, @-r15
    mov.l   r9, @-r15
    mov     r5, r8
    mov     r4, r9
    bsr     copie
    nop
    mov     r0, r7
    mov.l   L_objets, r0
    mov.l   @r0, r0
    cmp/eq  r0, r9                  ! seulement obj_heap
    bf      sortie_loin
    mov.l   @r9, r9
    mov.l   L_d, r1
    add     #0x20, r1
parcours:
    mov.l   @r9, r2
    mov     #0, r5
    mov     #0, r6
1:  tst     r2, r2
    bt      2f
    cmp/eq  r9, r2
    bt      2f
    mov.l   @(4,r2), r3
    add     r3, r5
    cmp/hs  r3, r6
    bt      3f
    mov     r3, r6
3:  bra     1b
    mov.l   @r2, r2
sortie_loin:
    bra     sortie
    nop
2:  mov.l   @(12,r1), r0
    add     #1, r0
    mov.l   r0, @(12,r1)
    mov     #0x40, r0               ! plus grosse demande
    mov.l   @(r0,r1), r3
    cmp/hs  r8, r3
    bt      6f
    mov.l   r8, @(r0,r1)
6:
    mov.l   @(16,r1), r0
    cmp/hs  r0, r5
    bt      4f
    mov.l   r5, @(16,r1)
4:  mov.l   @(20,r1), r0
    cmp/hs  r0, r6
    bt      5f
    mov.l   r6, @(20,r1)
5:  mov.l   r5, @(24,r1)
    mov.l   r6, @(28,r1)
    tst     r7, r7
    bf      sortie
    mov.l   @r1, r0
    add     #1, r0
    mov.l   r0, @r1
    mov.l   r8, @(4,r1)
    mov.l   @(8,r15), r0
    mov.l   r0, @(8,r1)
    mov.l   L_journal, r2           ! 64 premiers refus : état, taille, appelant
    mov.l   @r2, r0
    mov     #64, r3
    cmp/hs  r3, r0
    bt      sortie
    mov     r0, r3
    add     #1, r3
    mov.l   r3, @r2
    shll2   r0
    shll2   r0
    add     r2, r0
    add     #16, r0
    mov.l   r1, @r0
    mov.l   r8, @(4,r0)
    mov.l   @(8,r15), r3
    mov.l   r3, @(8,r0)
sortie:
    mov     r7, r0
    mov.l   @r15+, r9
    mov.l   @r15+, r8
    lds.l   @r15+, pr
    rts
    nop
    .align 2
L_orig:    .long 0x8C379C6A
L_tete:    .long 0x8C57820C
L_d:       .long 0x8DF41000
L_objets:  .long 0x8C4EA2E0
L_journal: .long 0x8DF41100
    .align 2
copie:                              ! 68 octets de 8C122AC8, recopiés de la mémoire du jeu à la pose
