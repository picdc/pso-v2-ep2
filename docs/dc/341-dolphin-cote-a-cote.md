# 341 — Dolphin (GC) à côté de Flycast (DC) : faisabilité

_2026-12-21. Dolphin 2609 (paquet Arch `dolphin-emu 1:2609-1.1`), disque `GPOP8P.iso` (Europe, v1.0 :
octets 6–7 de l'en-tête = 00 00). Scripts et sorties hors dépôt : `../scratch/p341/`. Aucun réseau._

## Bilan

| Étape | État | En bref |
|---|---|---|
| 1. Dolphin sans fenêtre | **fait** | Xvfb à nous (écran :141–:149), espace réseau vide, dossier utilisateur à nous, `-b -e`. Photos OK. |
| 2. Mémoire GC par script | **fait** | GDB stub de Dolphin (`GDBPort`), relais Python. Lecture **et** écriture prouvées. |
| 3. Carte avec le perso newserv | **fait** | Fiche JP de newserv → carte GPOP : ville de l'épisode 2 atteinte avec « Tali » (RAcaseal niv. 1). |
| 4. Donnée de jeu | **en partie** | Position et PV du joueur lus ; PV écrits (le HUD suit). Pas de zone à monstres : marche à l'aveugle trop lente. Lecteur d'ennemis écrit, non essayé sur un monstre. |
| 5. Même perso des deux côtés | **bloqué (côté GC en ligne)** | Dolphin n'obtient pas d'adresse DHCP de son adaptateur réseau dans l'espace vide. Côté DC : plausible, non essayé. |

## 1. Lancer Dolphin sans fenêtre

Fichiers : `dolphin-demarrer.sh`, `ns-demarrer.sh`, `ns-entrer.sh`, `photo.sh`, `tout-arreter.sh`.

```sh
cd scratch/p341
./dolphin-demarrer.sh            # espace réseau vide + Xvfb + Dolphin + relais GDB ; PIDs dans etat/
./photo.sh nom                   # -> photos/nom.png (640x480, fenêtre de rendu)
./tout-arreter.sh                # arrête relais, Dolphin, newserv, Xvfb, espace (par PID ; SIGKILL après 3 s)
```

- Espace réseau : `setsid unshare -rn sleep infinity` garde l'espace ; tout y entre par
  `nsenter -t PID -U -n --preserve-credentials`. On y monte `lo` (le stub GDB écoute en TCP) et
  l'adresse 10.77.0.1 (pour newserv).
- Écran : le premier libre entre :141 et :149 (ni `/tmp/.X11-unix/X<n>` ni `/tmp/.X<n>-lock`).
  Refuse de lancer un 2e Dolphin.
- Dolphin : `taskset -c 0-2 dolphin-emu -u scratch/p341/dolphin-user -b -v OGL -e GPOP8P.iso`,
  `QT_QPA_PLATFORM=xcb`. Rendu OpenGL logiciel (llvmpipe) : lent mais lisible.
- Réglages (`dolphin-user/Config/Dolphin.ini`) : `[General] GDBPort = 2345`, `[Core] SlotA = 8`
  (dossier GCI), `SIDevice0 = 6` (manette), pas d'analytics, pas de mise à jour, pas de son.
- **Piège** : Dolphin en mode batch ignore souvent SIGTERM. Il faut vérifier et finir par SIGKILL
  (`tout-arreter.sh` le fait). Des Dolphin restés vivants réécrivent la carte en partant.

### Manette

Les touches X11 (xdotool) ne passent pas. Ce qui marche : le **backend « Pipe »** de Dolphin
(tube nommé `dolphin-user/Pipes/pad1`, créé avant le lancement ; `GCPadNew.ini` le relie).

```sh
python3 -I pad.py A                 # appui bref (A B X Y Z START L R D_UP D_DOWN D_LEFT D_RIGHT)
python3 -I pad.py suite "D_DOWN A" 1
python3 -I pad.py MAIN 0.5 1.0 3    # stick : x y en 0..1 (0.5 = centre ; y 0 = haut) pendant 3 s
```

## 2. Mémoire du jeu GC

**GDB stub** présent dans ce Dolphin (`GDBPort`). Au boot, Dolphin attend la connexion avant de
lancer le jeu. Il n'accepte **qu'une** connexion et ne réécoute pas après. D'où un relais :

- `gdbmem.py relais` (lancé par `dolphin-demarrer.sh`) garde la connexion, relance le jeu, et sert
  des requêtes JSON sur le socket unix `etat/gdb.sock` (utilisable hors de l'espace réseau).
- Client : `python3 -I gdbmem.py lire 0x80000000 32` ; `ecrire ADR HEX` ; `pause` ; `continuer`.
  En Python : `from gdbmem import Client; c = Client(); c.lire(adr, n); c.ecrire(adr, b)`.
- Chaque requête met le jeu en pause (^C), lit, relance. Dolphin renvoie deux réponses d'arrêt
  après ^C : le client les jette.
- Preuve : `80000000  47 50 4f 50 38 50 00 00  GPOP8P..` (au boot et en jeu).
- Débit : environ 50 Ko/s (≈ 40 ms par paquet de 2 Ko). Une lecture ciblée prend 0,25 s ; un
  vidage complet de MEM1 (24 Mo) prend 8 min 30 (`ram.py vidage`). Lire peu et souvent.

## 3. Carte mémoire avec le personnage de newserv

Les sauvegardes de test de newserv (`tests/saves-gci/8P-GPOJ-*`) sont japonaises. **Même format**
que GPOP (même taille, même chiffrement : graine = date de création du fichier système). Mais
trois différences comptent :

1. **En-tête GCI** : `GPOJ` → `GPOP` (octet 3). Le reste de l'en-tête peut rester japonais.
2. **Fichier système** : il porte le **n° de série de la carte** (8 octets, `+0x2198` du .gci)
   et un CRC32 (`+0x2088`, sur 0x11C octets, champ à zéro). On prend le n° de série d'un fichier
   système créé par le jeu dans notre carte ; langue mise à 1 (anglais). `gci_pso.py systeme`.
3. **Fiche personnage** : la cause du « corrupt » était le champ **`signature`** de chaque
   personnage (`+0x424`) : `0xABCD755F` dans la fiche JP, `0xA205B064` attendu par GPOP.
   Le n° de série / clé d'accès / mot de passe de la fiche peuvent rester (essai C).
   `fiche_pso.py NATIF.gcid SOURCE.gcid SORTIE.gcid --signature A205B064`.

Recette (fichiers dans `gci/`) :

```sh
N=../p181/build-newserv/newserv; J=../p181/newserv/tests/saves-gci
# a) laisser le jeu créer ses fichiers dans une carte vide (licence « Agree », date « NO ») -> gci/natif/
# b) système JP + n° de série natif + langue 1
python3 -I gci_pso.py systeme $J/8P-GPOJ-PSO_SYSTEM.gci gci/natif/8P-GPOP-PSO_SYSTEM.gci SYS.gci --langue 1
# c) fiche : contenu JP déchiffré dans l'enveloppe native, signature corrigée, rechiffrée
$N decrypt-gci-save --sys=$J/8P-GPOJ-PSO_SYSTEM.gci $J/8P-GPOJ-PSO_CHARACTER.gci char-j.gcid
python3 -I fiche_pso.py gci/natif/char-natif.gcid char-j.gcid essai.gcid --signature A205B064
$N encrypt-gci-save --sys=SYS.gci essai.gcid 8P-GPOP-PSO_CHARACTER.gci
```

Carte prête : `gci/carte-ok/` (variante sans n° de série) ; `gci/essai-c.gci` garde le n° de série.
`aller-ville.sh` va du titre à la ville de l'épisode 2 (hors ligne, solo, 1er perso).
Photos : `photos/20-choix-perso.png` (Tali, RAcaseal, PURPLENUM), `photos/24-ville.png`.

## 4. Données de jeu (adresses GC mesurées)

| Quoi | Adresse / champ | Source |
|---|---|---|
| liste d'objets (joueur, PNJ, portes, ennemis…) | `0x8050E480`, pointeurs | mesuré (vidage) |
| joueurs | `0x8050FA30`, 4 pointeurs | mesuré |
| `TObjPlayer` vtable | `0x804C403C` | docs/03 |
| classe d'un objet | mot en `+0x18` → `analysis/gc-vtables.tsv` | docs/06 |
| position x, y, z | `+0x38/+0x3C/+0x40` (float) | docs/06 ; vérifié en marchant |
| PV max | `+0x2B8` (u16) | gc-dc-fields.tsv ; = 31 |
| PV courants | `+0x32C` (u16) | **mesuré** : écrit 20, HUD affiche 21 (régénération) |

`ram.py joueur` : `80ddd0e0 TObjPlayer PV 31/31 pos (-10001.6, 30.0, -142.3)`.
`ram.py ennemis` parcourt la liste et garde les classes `TObjEne*` / `TBoss*` (PV, PV max, position).
Non essayé sur un monstre : le labo n'en a pas, et la marche au stick à l'aveugle vers un
téléporteur coûtait trop. PV courants GC `+0x32C` ↔ DC `+0x330` (`enligne.py`) : cohérent avec
l'écart de +4 de `TObjBase`.

## 5. Même personnage sur GC et DC

### a) `$savechar` / `$loadchar` par newserv

- Lu dans `ChatCommands.cc` / `SendCommands.cc` : `$savechar N` lit la fiche du client
  (fonction client `GetExtendedPlayerInfo`, sinon commande 61 réduite) ; `$loadchar N` la pousse
  par `SetExtendedPlayerInfo` (`DC_V2`, `GC_V3`…), hors partie, puis il faut se déconnecter du
  salon pour garder (v1/v2). Les fiches sont rangées par compte : **même compte** des deux côtés.
- **GC** : notre disque est bien `3OP0` (CRC32 de `GPOP8P\0\0` = `0xFA9174A6`, la valeur de
  newserv), supporté par `Get/SetExtendedPlayerInfoGC.s`. Pas besoin d'`EnableSendFunctionCallQuestNumbers`.
- **DC V2.5** : `SetExtendedPlayerInfoDC.s` vise `2OEF` avec `char_file_part1/2` = `0x8C4EC4E0/E4`.
  `enligne.py` utilise `FICHE2 = 0x8C4EC4E4` sur notre disque : même adresse, bon signe. Reste à
  vérifier que `VersionDetect` reconnaît le disque modifié (il lit le mot en `0x8C2F3738`, attendu
  `0x61657244` pour 2OEF). Non essayé (Flycast non lancé).
- **Ce qui bloque, côté GC** : connexion de Dolphin au newserv local.
  - newserv (binaire p181, branche `feature/dc-v25`) tourne dans l'espace vide en 10.77.0.1
    (`newserv-demarrer.sh`, dossier `serveur/`, même recette que `pilote.py`).
  - Dolphin : `SerialPort1 = 11` (adaptateur « intégré », valeur supposée), `BBA_BUILTIN_DNS =
    10.77.0.1`, puis `BBA_BUILTIN_IP`, puis une route par défaut sur `lo`. Le jeu voit un
    adaptateur, mais : **« (No.015) Failed to retrieve IP address from DHCP »** dans tous les cas.
    newserv ne voit rien. Le journal de Dolphin est resté vide (réglage `Logger.ini` à revoir).
  - Gêne annexe : le **fichier réseau** (`8P-G9AP-sega_network_information.gci`) devient
    « corrompu » au lancement suivant de Dolphin, même avec une horloge fixe (`EnableCustomRTC`).
    Supposé : protégé contre la copie (position des blocs, ou n° de carte) ; Dolphin ne répare que
    PSO et F-Zero. Il faut donc le créer et se connecter dans la **même** session.
  - L'outil réseau se pilote avec une **main** (curseur au stick) : faisable mais fragile.
  - Pistes : vérifier la valeur de l'énumération (10/11/12) dans le source Dolphin 2609 ; activer
    le journal SP1 ; essayer `EthernetTapServer`/`XLink` pointés sur newserv, ou une **carte
    .raw** (n° de série fixe dans l'image) au lieu du dossier GCI.

### b) Conversion hors ligne

newserv n'a **pas** d'action CLI pour convertir une fiche d'un format à l'autre (seulement
chiffrer/déchiffrer : `*-vms-save`, `*-gci-save`). La conversion existe en C++ (opérateurs
`PSODCV2CharacterFile::Character = PSOBBCharacterFile`), atteinte seulement par `$loadchar`.

### c) Recopie à la main (voie qui marche dès maintenant)

On sait déjà lire et écrire la fiche des deux côtés : GC par `gci` déchiffré (ou en mémoire, par
le relais), DC par la VMU (`decrypt-vms-save`) ou la mémoire Flycast (`FICHE2`). Champs à
recopier (même ordre, gros-boutiste GC / petit-boutiste DC) :
`disp` (classe, section ID, apparence, nom, stats, niveau, EXP, méseta), inventaire (30 objets),
niveaux des techniques. Ne pas recopier `creation_timestamp`, `signature`, `save_count`
(c'est ce que garde `SetExtendedPlayerInfo`). Objets Ep2 : codes inconnus du DC à filtrer.
Conseil : un petit outil `fiche_gc_vers_dc.py` (struct décrites dans `SaveFileFormats.hh`, à
réécrire, pas à copier).

## Banc d'essai comparé proposé (Flycast DC ↔ Dolphin GC)

1. **Un espace réseau vide par banc**, écrans réservés (:141–:149 pour Dolphin), un seul Dolphin.
2. **Même personnage** : fiche de référence (classe, niveau, équipement) écrite des deux côtés —
   par recopie (§5c) tant que `$loadchar` n'est pas prouvé.
3. **Même scène** : même zone, même difficulté, même section ID ; position imposée par écriture
   mémoire (`+0x38..0x40` GC, `+0x3C..` DC) pour des photos au même endroit.
4. **Relevés** : liste d'objets → pour chaque ennemi, classe, PV max, position (GC `ram.py
   ennemis`, DC `ENTITES`/`PV 0x330`). Comparer table contre table (PV max = barème ; position =
   placement de la carte). Photos côte à côte.
5. **Butin** : tuer par écriture (PV à 0) puis relever les objets au sol ; répéter N fois par
   graine pour comparer les tables.
6. **Vitesse** : le rendu logiciel est lent ; lire peu (0,25 s par lecture) et éviter les vidages.

## Fichiers

- Scripts : `dolphin-demarrer.sh`, `ns-demarrer.sh`, `ns-entrer.sh`, `newserv-demarrer.sh`,
  `tout-arreter.sh`, `photo.sh`, `pad.py`, `gdbmem.py`, `ram.py`, `gci_pso.py`, `fiche_pso.py`,
  `aller-ville.sh`, `aller-en-ligne.sh`, `reseau-puis-en-ligne.sh` (ce dernier : minutage faux,
  à reprendre pas à pas), `touche.sh` (xdotool : ne marche pas, gardé pour mémoire).
- Cartes : `gci/carte-ok/`, `gci/essai-c.gci`, `gci/natif/` ; ratés gardés dans `gci/en-attente`,
  `gci/retire`, `gci/ecrase-par-anciens-dolphin`, `gci/reseau-*`.
- Photos (locales, à ne pas diffuser) : `photos/`.
