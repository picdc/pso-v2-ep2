// Phase 152 (docs/dc/255-zone-ep2-1.md) : sans lumière générée, la zone 0x12 prend celle du Temple
// (area_apply_light_params, détournée par ext/zones148). tools/dc/zone152.py remplace ce fichier par
// gc_light.cpp : entrées 0x1A et 0x4A de lightentry.bin du disque GC (hors dépôt).
// @flags -O4
extern "C" const unsigned long *const ext152_light = 0;
