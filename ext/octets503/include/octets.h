// Phase 503 (docs/dc/649-garde-fous-alignement.md) : lire et écrire un mot dans un tampon d'octets.
//
// Le SH-4 refuse un accès de 16 bits à une adresse impaire et un accès de 32 bits à une adresse non multiple de 4 :
// exception, la console se fige. mwshc ne protège de rien : il émet l'accès direct, et ignore #pragma pack et -pack.
//
// Règle : une adresse qui vient d'un tampon d'octets (fichier lu, script de quête, fiche de sauvegarde, paquet, table
// d'octets) ne se lit jamais par *(short *) ou *(long *), ni par une structure posée dessus, sauf si son alignement est
// prouvé et écrit en commentaire sur la ligne (« // aligné : … »). Sinon, ces quatre fonctions.
// Un champ d'objet du jeu (structure ou FIELD sur un objet alloué) n'est pas concerné : il est aligné.
#ifndef OCTETS503_H
#define OCTETS503_H

extern "C" {

unsigned long ext_rd16(const void *p);            // 16 bits, petit-boutiste, non signé ; signé : (short)ext_rd16(p)
unsigned long ext_rd32(const void *p);            // 32 bits, petit-boutiste
void ext_wr16(void *p, unsigned long v);
void ext_wr32(void *p, unsigned long v);

}

#endif
