// Extension de démonstration (phase 142, docs/247-extension-1.md) : texte à l'écran titre.
// Branchement : slot 2 (render) de la vtable de TAdTitleMenu, mot 8C26D0EC (valeur d'origine
// 8C03F718 TAdTitleMenu_render). La fonction appelle le rendu d'origine, puis écrit une ligne
// avec un compteur d'images : la ligne prouve que l'extension est chargée et exécutée.
// @flags -O4
extern "C" {
void TAdTitleMenu_render(void *menu);                                      // 8C03F718
void draw_text_at(float x, float y, const char *s, unsigned long color);   // 8C04B58C
int sprintf(char *dst, const char *fmt, ...);                              // 8C12B410
}
// @sym 8C03F718 TAdTitleMenu_render
// @sym 8C04B58C draw_text_at
// @sym 8C12B410 sprintf

static unsigned long ext_title_frames;     // .bss de l'extension
static char ext_title_line[64];

extern "C" void ext_title_render(void *menu) {
    TAdTitleMenu_render(menu);
    ext_title_frames++;
    // "\tE" : texte à un octet (docs/arch/37-menus.md §9.3)
    sprintf(ext_title_line, "\tEPSO EXT 142 : extension OK  %lu", ext_title_frames);
    draw_text_at(24.0f, 24.0f, ext_title_line, 0xFFFFFF00);
}
