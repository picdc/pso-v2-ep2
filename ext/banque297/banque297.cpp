// @flags -O4 -cw_inline noauto
// Phase 297 (docs/dc/412-banque-200.md) : banque à 200 places.
//
//   Ver.2 : 60 places (24 octets) en 8C4EB680, dans la partie 2 de la fiche (+0x244 nombre, +0x248 mésètas, +0x24C objets).
//   GC : 200 places (802102AC : nombre < 200 ; copies de 0x12C0 octets, 80210B88 et 80210C0C).
//   Ici : le tableau de travail est ext297_banque (200 places). Le nombre (8C4EBC20) et les mésètas (8C4EBC24) restent où
//   ils sont : la fenêtre de retrait et le comptoir les lisent sans changement. L'ancien tableau 8C4EB680 ne sert plus.
//   Rangement : places 1 à 60 dans la partie 2, comme avant ; 61 à 200 dans le bloc d'extension (phase 296).
//   Les deux moitiés ne sont lues et écrites qu'ensemble, par ext297_charger et ext297_sauver.
//
//   Les treize fonctions de la banque (8C15B5E4..8C15BE38) sont réécrites ici d'après leur preuve
//   (decomp/tests/mwshc/units/TCheckRoomSequence.cpp) : seules changent la table, la borne et les écarts notés plus bas.
#include "include/sauve296.h"
#include "include/pile415.h"

#define PLACES   200
#define PLACES_1 60                                     // places gardées dans l'image d'origine

extern "C" {

struct ItemData { unsigned char data1[12]; long id; long data2; };
struct BankItem { ItemData data; short amount; short present; };      // 0x18
struct CharFilePart2 {
    char _0[0x244];
    long bank_item_count;
    long bank_meseta;
    BankItem bank[PLACES_1];
};

extern long bank_item_count;                            // 8C4EBC20
// @sym 8C4EBC20 bank_item_count
extern long bank_meseta;                                // 8C4EBC24
// @sym 8C4EBC24 bank_meseta
extern CharFilePart2 *char_file_part2;                  // 8C4EC4E4
// @sym 8C4EC4E4 char_file_part2
void *memcpy(void *d, const void *s, unsigned long n);  // 8C12BB60
// @sym 8C12BB60 memcpy
void *memset(void *d, long c, unsigned long n);         // 8C12BC64
// @sym 8C12BC64 memset
void ItemData_clear(ItemData *it);                      // 8C1C833C
// @sym 8C1C833C ItemData_clear
void bank_items_sort(BankItem *items, long n, long mode);   // 8C1CCC60
// @sym 8C1CCC60 bank_items_sort
long item_is_usable_tool(ItemData *d);                  // 8C1CD090
// @sym 8C1CD090 item_is_usable_tool

BankItem ext297_banque[PLACES];

static void vider_place(BankItem *it) {
    ItemData_clear(&it->data);
    it->amount = 0;
    it->present = 0;
}

// Objets présents dans [p, p + n[.
static long presents(const BankItem *p, long n) {
    long k = 0;
    for (; n; n--, p++)
        if (p->present)
            k++;
    return k;
}

static BankItem *premiere_libre(void) {
    long i;
    for (i = 0; i < PLACES; i++)
        if (!ext297_banque[i].present)
            return &ext297_banque[i];
    return 0;
}

static void poser(BankItem *it, const ItemData *d, long n) {
    it->data = *d;
    it->amount = (short)n;
    it->present = 1;
    bank_item_count++;
}

void ext297_bank_compact(void);

static long en_banque(unsigned long i) {
    return i < PLACES && ext297_banque[i].present;
}

// 8C15B5E4 bank_clear (aussi appelée une fois au démarrage, table 8C334C7C)
void ext297_bank_clear(void) {
    long i;
    for (i = 0; i < PLACES; i++)
        vider_place(&ext297_banque[i]);
    bank_item_count = 0;
    bank_meseta = 0;
}

// Phase 415 : photons au code du GC, puis une seule pile par sorte, tant que 99 suffit. La quantité d'une place est amount ;
// l'octet 5 de l'objet ne compte pas ici (le retrait le refait).
static long convertir(void) {
    BankItem *p, *q, *fin = &ext297_banque[PLACES];
    long vides = 0;
    for (p = ext297_banque; p < fin; p++)
        if (p->present && pile415_code(p->data.data1) && p->amount < 1)
            p->amount = 1;
    for (p = ext297_banque; p < fin; p++) {
        if (!p->present || p->data.data1[0] != 3 || p->data.data1[1] != PILE415_GROUPE)
            continue;
        for (q = p + 1; q < fin; q++)
            if (q->present && q->data.data1[0] == 3 && q->data.data1[1] == PILE415_GROUPE && q->data.data1[2] == p->data.data1[2]
                && p->amount + q->amount <= PILE415_MAX) {
                p->amount += q->amount;
                vider_place(q);
                vides++;
            }
    }
    return vides;
}

// 8C15B640 bank_load_from_char_file : fiche et bloc d'extension -> table.
// Le nombre est recompté sur les places prises, jamais repris du fichier : un compte faux se répare (doc 271).
// Image sans aucun objet : l'extension ne compte pas (fiche vidée par un chemin qui ne la connaît pas).
void ext297_charger(void) {
    CharFilePart2 *f = char_file_part2;
    struct Ext296 *e = ext296_ext();
    ext297_bank_clear();
    if (!f)
        return;
    bank_meseta = f->bank_meseta;
    memcpy(ext297_banque, f->bank, sizeof(f->bank));
    if (f->bank_item_count || presents(ext297_banque, PLACES_1))
        memcpy(&ext297_banque[PLACES_1], e->banque, sizeof(e->banque));
    if (convertir())
        ext297_bank_compact();
    bank_item_count = presents(ext297_banque, PLACES);
}

// 8C15B6C4 bank_save_to_char_file : table -> fiche et bloc d'extension, d'un seul coup.
void ext297_sauver(void) {
    CharFilePart2 *f = char_file_part2;
    struct Ext296 *e = ext296_ext();
    if (!f)
        return;
    f->bank_meseta = bank_meseta;
    f->bank_item_count = bank_item_count > PLACES_1 ? PLACES_1 : bank_item_count;
    memcpy(f->bank, ext297_banque, sizeof(f->bank));
    memcpy(e->banque, &ext297_banque[PLACES_1], sizeof(e->banque));
    e->banque_n = bank_item_count;
}

// Fin de char_file_wipe_items_and_bank (8C17F34C) : l'extension se vide avec la fiche. La table aussi : d'origine elle
// garde les anciens objets, et une quête (8C15BAA0) peut encore les y prendre.
void ext297_vider(void) {
    struct Ext296 *e = ext296_ext();
    memset(e->banque, 0, sizeof(e->banque));
    e->banque_n = 0;
    memset(e->materiaux, 0, sizeof(e->materiaux));       // phase 298 : 8C17F34C refait les stats sans matériaux
    ext297_charger();
}

// 8C15BB2C bank_stack_tool : pile du même outil, sinon première place libre. Comme d'origine, la pile n'est pas bornée
// ici : la fenêtre de dépôt demande d'abord la place (8C15BCB0).
long ext297_bank_stack_tool(ItemData *d, long n) {
    BankItem *it;
    long i;
    if (d->data1[0] != 3 || !item_is_usable_tool(d))
        return 0;
    for (i = 0; i < PLACES; i++) {
        it = &ext297_banque[i];
        if (it->present && it->data.data1[0] == 3 && it->data.data1[1] == d->data1[1] && it->data.data1[2] == d->data1[2]) {
            it->amount += (short)n;
            return 1;
        }
    }
    it = premiere_libre();
    if (!it)
        return 0;
    poser(it, d, n);
    return 1;
}

// 8C15BE38 bank_has_free_slot
long ext297_bank_has_free_slot(void) {
    return bank_item_count < PLACES;
}

// 8C15B718 bank_deposit_item
long ext297_bank_deposit_item(ItemData *d, long n) {
    BankItem *it;
    if (ext297_bank_stack_tool(d, n))
        return 1;
    if (!ext297_bank_has_free_slot())
        return 0;
    it = premiere_libre();
    if (!it)
        return 0;
    poser(it, d, 1);
    return 1;
}

// 8C15B82C bank_get_item
long ext297_bank_get_item(long i, ItemData *d) {
    if (!en_banque(i))
        return 0;
    *d = ext297_banque[i].data;
    return 1;
}

// 8C15B8F4 bank_get_item_and_amount
long ext297_bank_get_item_and_amount(long i, ItemData *d, long *n) {
    if (!en_banque(i))
        return 0;
    *d = ext297_banque[i].data;
    *n = ext297_banque[i].amount;
    return 1;
}

// 8C15B9C8 bank_remove_item_amount. Écart : une place vide n'est jamais comptée (d'origine, un retrait sur une place vide
// baissait le nombre).
void ext297_bank_remove_item_amount(long i, long n) {
    BankItem *it;
    long left;
    if (!en_banque(i))
        return;
    it = &ext297_banque[i];
    if (it->data.data1[0] == 3 && item_is_usable_tool(&it->data)) {
        left = it->amount - n;
        if (left < 0)
            return;
        if (left) {
            it->amount = (short)left;
            return;
        }
    }
    vider_place(it);
    bank_item_count--;
}

// 8C15BAA0 bank_take_item_by_code (commande de quête DE). Deux écarts : le nombre baisse (d'origine il reste faux, au GC
// aussi : 80210740) ; la fiche est mise à jour tout de suite, comme au GC (80210B88). Sans cela, l'objet pris revient à la
// prochaine ouverture du comptoir, qui relit la fiche.
long ext297_bank_take_item_by_code(ItemData *code) {
    BankItem *it = ext297_banque;
    long i, k;
    for (i = 0; i < PLACES; i++, it++) {
        if (!it->present)
            continue;
        for (k = 0; k < 6; k++)
            if (it->data.data1[k] != code->data1[k])
                break;
        if (k == 6) {
            vider_place(it);
            bank_item_count--;
            ext297_sauver();
            return 1;
        }
    }
    return 0;
}

// 8C15BCB0 bank_get_deposit_capacity
long ext297_bank_get_deposit_capacity(ItemData *d) {
    BankItem *it = ext297_banque;
    long i;
    if (d->data1[0] != 3 || !item_is_usable_tool(d))
        return 0;
    for (i = 0; i < PLACES; i++, it++)
        if (it->present && it->data.data1[0] == 3 && it->data.data1[1] == d->data1[1] && it->data.data1[2] == d->data1[2]
            && it->data.data1[4] == d->data1[4])
            return pile415_limite(d->data1[1]) - it->amount;
    return ext297_bank_has_free_slot() ? pile415_limite(d->data1[1]) : 0;
}

// 8C15BDB4 bank_compact : les places prises d'abord, dans le même ordre.
void ext297_bank_compact(void) {
    BankItem *p, *q = ext297_banque, *fin = &ext297_banque[PLACES];
    for (p = ext297_banque; p < fin; p++) {
        if (p->present) {
            if (p != q) {
                *q = *p;
                vider_place(p);
            }
            q++;
        }
    }
}

// 8C15BD88 bank_compact_and_sort
void ext297_bank_compact_and_sort(void) {
    ext297_bank_compact();
    bank_items_sort(ext297_banque, bank_item_count, 2);
}

}
