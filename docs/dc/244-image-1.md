# 244 — Phase 140 : image jouable (CDI de l'Enhancement Pack)

_Déplacé de `pso-v2-decomp` le 2026-12-12 (decomp ne garde que la décompilation). Chemins relatifs à la racine de pso-v2-ep2 ; `decomp/` est le lien vers pso-v2-decomp._

_Chantier de `specs/139-image-1/`. Agent principal seul. 2026-12-12. Demande de l'utilisateur : recompiler et
refaire une image pour jouer sur Dreamcast ou émulateur._

## Ce qui est possible, ce qui ne l'est pas

- **Possible (fait)** : partir du CDI de l'Enhancement Pack de l'utilisateur, remplacer des fonctions par du code
  recompilé depuis les preuves, et réécrire le CDI. L'exécutable garde sa taille ; le code nouveau va sur
  place ou dans la zone libre 8C296D00..8C299674 (`decomp/docs/arch/40-patch-sh4.md`).
- **Pas encore possible** : relier tout l'exécutable depuis les sources. Il manque une édition de liens
  complète, les données (vtables, chaînes, tables) en source, des relocations reconstruites (le code ne peut
  pas bouger), et ~120 fonctions non identiques (jeu, SHC, `sdk_text`, assembleur ; decomp/docs/243 §4).
- **GDI du disque d'origine** : non traité. L'exécutable y est chiffré par le schéma de Sega (PRS, PR2,
  corrections KATSUO/IWASHI, `decomp/docs/15-disc-image.md`) ; seul le XOR de l'EP est réimplémenté.

## Format (mesuré sur `IVES_PSOV2_US_R2_EP.cdi`, sha1 `a1169516…`)

- Piste de données en secteurs Mode 2 bruts de 2 336 octets : sous-en-tête 8 octets (`00000800 00000800`,
  forme 1), données 2 048, EDC 4 (CRC CD-ROM sur sous-en-tête + données), ECC 276 (P 172 + Q 104,
  en-tête à zéro en Mode 2).
- `DP_ADDRESS.JPN` : 4 231 264 octets, 2 067 secteurs contigus, à +0x301F6D60 dans le CDI ; exécutable non
  compressé, XOR mot à mot avec 0010241C, chargé en 8C010000.

## Outils

- `tools/dc/cdi_patch.py` :
  - `--check` : recalcule EDC/ECC des 2 067 secteurs et les compare : **2 067/2 067 identiques** ;
    le décodage XOR est identique à `decomp/build/disc/dp_address.dec` ;
  - `--identity --out X` : réécrit tous les secteurs sans changement : **CDI identique (même sha1)** ;
  - `--patch P.txt` (lignes `ADRESSE octets_hex`) ou `--exe NOUVEAU.dec` : réécrit les secteurs touchés,
    recalcule EDC/ECC, relit le résultat.
- `tools/dc/make_patch.py` : compile la preuve (base) et sa copie modifiée avec le pilote de `mw_compare.py`
  (mwshc, r3, r3ide) ; vérifie que la base égale l'image ; lit l'adresse de chaque symbole dans les mots
  relogés de l'image ; lie la fonction nouvelle sur place (`--inplace`, si la place suffit) ou en `--at`
  avec un détour d'entrée de 12 octets (`mov.l @(1,pc),r0 ; jmp @r0 ; nop ; nop ; .long cible`). Relocations
  `R_SH_DIR32` seulement (ce que mwshc émet pour appels et globales) ; objets SHC refusés.

## Essai : expérience ×10

- Fonction : 8C012884 `enemy_award_experience`, prouvée (`decomp/tests/mwshc/units/TObjAction_8C012008.cpp`,
  r3ide, `-O4`).
- Changement : `exp = exp * 10;` avant `p->add_exp(exp)` (le chiffre affiché au-dessus de l'ennemi suit).
- Mesure : 364 octets contre 356 ; la fonction suivante (8C0129E8) commence à +356 : pas de place sur
  place. Code lié en 8C296D00 ; détour en 8C012884 (5 mots de l'image citent la fonction : le détour les
  couvre tous).
- Relecture : `mov #10,r0 ; mul.l r0,r13 ; sts macl,r13` avant l'appel ; 22 mots de pool identiques à ceux
  de l'original ; détour `01d02b40 09000900 006d298c`.
- CDI : 376 octets de patch, 348 octets de l'exécutable changés, 2 secteurs réécrits, relecture OK ;
  715 octets différents dans le CDI (données, EDC, ECC). Sortie : `pso/scratch/p140/PSOV2_EP_exp_x10.cdi`
  (sha1 `1e1a35e6…`), hors dépôt.
- Sources de l'essai : `pso/scratch/p140/exp/` (`base.cpp`, `x10.cpp`, `x10.patch`).

## Marche à suivre (autre patch)

```text
cp decomp/tests/mwshc/units/X.cpp BROUILLON/base.cpp ; ln -s $PWD/tests/mwshc/include BROUILLON/include
python3 decomp/tools/mw_compare.py BROUILLON/base.cpp            # MATCH partout
cp BROUILLON/base.cpp BROUILLON/new.cpp ; (modifier la fonction)
python3 tools/dc/make_patch.py --base BROUILLON/base.cpp --new BROUILLON/new.cpp --func NOM \
        --orig ADRESSE (--inplace | --at 8C296D00) --out BROUILLON/p.patch
python3 -I tools/dc/cdi_patch.py --cdi ~/disques/IVES_PSOV2_US_R2_EP/IVES_PSOV2_US_R2_EP.cdi \
        --out BROUILLON/jeu.cdi --patch BROUILLON/p.patch
```

Plusieurs patchs : plusieurs `--patch`, avec des `--at` distincts dans la zone libre (fin du précédent
arrondie à 4).

## Limites et risques

- Non essayé en émulateur ni sur console à la clôture : essai par l'utilisateur (T004).
- Le chargeur `1ST_READ.BIN` de l'EP n'a pas été désassemblé : s'il contrôlait une somme de
  `DP_ADDRESS.JPN`, l'image ne démarrerait pas (aucun indice : le fichier est un simple XOR).
- Un patch qui change le jeu en ligne (expérience, objets) désynchronise les autres joueurs : essai hors ligne.
- `mul.l` écrit MACL : sans effet ici (appelants mwshc, qui ne conservent pas MACL ; decomp/docs/arch/41 §7).
- Les images contiennent le jeu : elles restent chez l'utilisateur, jamais dans le dépôt.
