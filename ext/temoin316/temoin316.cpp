// Phase 316 (docs/dc/436-budget-ta.md) : témoin du débordement de la zone de paramètres du TA, pour une vraie console.
// Outil de mesure, désactivé par défaut (option de construction --temoin-ta, tools/dc/temoin316.py).
//
// Kamui compte lui-même les débordements (interruption ISTERR, bit 2) et agrandit la zone. On affiche, petit, en haut à
// droite, sous la forme « TA n o TAILLE » :
//   n       débordements de la zone de paramètres (ISP) depuis le démarrage   kmiIntStatisticData[8]  8C5B9294
//   o       débordements des listes d'objets (OL)                            kmiIntStatisticData[7]  8C5B9290
//   TAILLE  plus grande taille courante de la zone, limite - base, en hexa    kmi_ta_buffers 8C5B91D8 (+0 base, +0x1C limite)
// 10F700 au départ ; Kamui l'agrandit de 0x2000 à chaque débordement, jusqu'à 14F700. Vert sans débordement, rouge sinon.
// Branchement : un mot, la vtable de TWindowCtrlMain (render), comme le chronomètre de la phase 180. Rien d'autre ne change.
// @flags -O4

typedef unsigned long u32;

extern "C" {
void TWindowCtrlMain_render(void *w);
void draw_text_at(float x, float y, const char *s, u32 color);
int sprintf(char *dst, const char *fmt, ...);
extern volatile u32 kmi_ta_isp_overflows, kmi_ta_ol_overflows;
extern volatile u32 kmi_ta_buffers[16];
}
// @sym 8C1BF30C TWindowCtrlMain_render
// @sym 8C04B58C draw_text_at
// @sym 8C12B410 sprintf
// @sym 8C5B9294 kmi_ta_isp_overflows
// @sym 8C5B9290 kmi_ta_ol_overflows
// @sym 8C5B91D8 kmi_ta_buffers

#define TEMOIN_X 478.0f
#define TEMOIN_Y 40.0f

extern "C" u32 ext316_isp_size(void) {
    u32 a = kmi_ta_buffers[7] - kmi_ta_buffers[0], b = kmi_ta_buffers[15] - kmi_ta_buffers[8];
    return a > b ? a : b;
}

extern "C" void ext316_window_render(void *w) {
    char t[48];
    TWindowCtrlMain_render(w);
    u32 n = kmi_ta_isp_overflows, o = kmi_ta_ol_overflows;
    sprintf(t, "\tETA %lu %lu %lX", n, o, ext316_isp_size());
    draw_text_at(TEMOIN_X, TEMOIN_Y, t, (n | o) ? 0xFFFF6060 : 0xFF60FF60);
}
