// @flags -O4
// Crochets de l'arène du Gal Gryphon (include/enemy168.h). Hors de gryphon.cpp depuis la phase 192 : l'arène (résidente)
// les remplit avant que le code du boss (module chargé à la demande) soit là.
#include "include/enemy168.h"

extern "C" {
Arena168 ext168_arena = { 0, 0, 0 };
}
