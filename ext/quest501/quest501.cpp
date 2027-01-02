// Phase 501 (docs/dc/647-alignement-statique.md) : opcode F841 get_npc_data, fiche de PNJ à n'importe quelle adresse.
//
// Le gestionnaire d'origine (8C170958) copie les 0x50 octets de la fiche par mots de 32 bits. Une étiquette de données n'est pas
// toujours à un multiple de 4 (QUEST22, VR222, q9073 en f, g et s, q9230) : une vraie SH-4 lève alors une exception. memcpy
// (8C12BB60) teste lui-même l'alignement. Même résultat pour une fiche alignée. Les quêtes ne changent pas.

extern "C" {
extern unsigned char *quest_bytecode;                    // 8C4EBF00
extern unsigned long *quest_label_offsets;               // 8C4EBF04
extern unsigned char quest_npc_data[0x50];               // 8C4E8C54
void *memcpy(void *d, const void *s, unsigned long n);   // 8C12BB60
// @sym 8C4EBF00 quest_bytecode
// @sym 8C4EBF04 quest_label_offsets
// @sym 8C4E8C54 quest_npc_data
// @sym 8C12BB60 memcpy

void ext501_op_npc_data(unsigned short label) {
    unsigned char *s = quest_bytecode + quest_label_offsets[label];
    if (s)
        memcpy(quest_npc_data, s, sizeof quest_npc_data);
}
}
