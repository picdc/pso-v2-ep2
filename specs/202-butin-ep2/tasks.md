# Tâches — phase 202 (état au 2026-12-21, pause avant redémarrage)

- [x] Tables Ep2, code, rt GC des ennemis (Olga Flow 0x4E compris) ; fusionné (master 549b5fd).
- [x] Flycast, image d'après le rebase (`scratch/p202/gdi193/disc.gdi`, banc `scratch/p202/j`, scripts o0 à o4.code) :
  - rare Ep2 à taux forcé (taux 100 %, probabilité 0xFF) : Ul Gibbon rt 0x3B → 030A00 (Monogrinder, rare de ItemRTln4).
  - Olga Flow : combat fini (état 7), **rien lâché**. Cause : `finish` (ext/enemy193/plot193.cpp) n'appelle que
    enemy_award_experience, sans demande de butin (6x60). Le rt 0x4E est posé sur la forme 2 (olga2.cpp), pas sur le
    contrôleur (+0x38C vaut 0). Code de Lieux : à décider avec la coordination.
- [ ] Envoyer à la coordination : résultats ci-dessus et liste de ce qui reste à importer.
- Reprise : rien à relancer ; aucune construction ni session ouverte.
