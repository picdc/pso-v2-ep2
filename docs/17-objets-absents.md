# 17 — Tous les objets d'Ep1&2 GameCube absents de la Ver.2

_2026-12-20. Demande de l'utilisateur : la liste des objets manquants, zone par zone et hors zones, avec leur emplacement dans
le code de PSO GC. **Étude seulement : rien n'est converti.** Suite de [16](16-butin-temple.md), qui détaille le Temple._

## 1. Bilan

327 codes d'objets GC n'ont pas d'équivalent exact en Ver.2 :

| Groupe | Codes |
|---|---:|
| Objets au nom nouveau, hors rang S | 183 |
| Armes de rang S nouvelles : SWORDS, LAUNCHER, CARDS, KNUCKLE, AXE (17 variantes chacune) | 85 |
| Anneaux de couleur (6 couleurs × 8 codes, même fiche partout) | 48 |
| Nom connu en Ver.2, objet nouveau : 9 FLOWEN'S SWORD, NEI'S CLAW (009B00), Cake (031402) | 11 |

- **97** tombent dans une zone (§2). Les autres sont au §3.
- Le même objet peut tomber dans plusieurs zones : il est répété dans chacune.
- Fichier complet, une ligne par code : `analysis/objets-absents.tsv`. Il est produit par `tools/study/objets_absents.py`.

**Laissés de côté** : les objets renommés ou au nom corrigé (YASMINKOV 9000M, KATANA / J-BLADE, HUNTER'S SHELL, RICO'S GLASSES,
RICO'S EARRING, BELRA CANNON, SORCERER'S CANE, BRINGER'S RIFLE, Bringer's Right Arm, Delsaber's Left Arm) ; ceux qui ont
seulement changé de code (badges, cartes, livres de KATANA, Luck Material…) ; les variantes par spécial des anciennes armes de
rang S (0070 à 0088) ; les entrées « ???? ».

Sources : `ItemPMT.prs`, `TextEnglish.pr2` et `PsoV3.dol` du disque européen ; tables de butin, cartes et quêtes de newserv.
Les noms et identifiants du disque et de newserv concordent. La table de butin a été comparée au disque dans la doc 16.

## 2. Zone par zone

Lecture : monstre, difficultés (N, H, VH, U), puis section ID entre parenthèses. Vi Viridia, Gr Greennill, Sk Skyly, Bl Bluefull,
Pu Purplenum, Pi Pinkal, Re Redria, Or Oran, Ye Yellowboze, Wh Whitill. Butin **rare** du mode normal seulement.
Les monstres viennent des cartes du jeu libre ; une quête peut en placer d'autres. Love, Saint, Egg et Hallo Rappy ne viennent
que pendant leur fête. La Tour et ses monstres n'existent que dans des quêtes.

### Épisode I

#### Forêt 1

| Code | Objet | Source |
|---|---|---|
| 008901 | YAMATO | Savage Wolf U (Wh) |
| 008B01 | GUILTY LIGHT | Gobooma U (Vi Bl Or Wh) |
| 008B02 | RED SCORPIO | Al Rappy U (Vi) |
| 008C01 | MAHU | Mothmant U (Gr Re) |
| 008F01 | FLOWEN'S SWORD | Hildebear U (Sk) |
| 008F06 | FLOWEN'S SWORD | Barbarous Wolf U (Or) |
| 008F08 | FLOWEN'S SWORD | Rag Rappy U (Wh) |
| 009900 | ANGEL HARP | Al Rappy U (Sk) |
| 01024A | RECOVERY BARRIER | Savage Wolf N (Pi), caisses H (Re) |
| 010345 | Cure/Confuse | Barbarous Wolf U (Ye) |
| 010346 | Cure/Freeze | Barbarous Wolf U (Wh) |
| 010347 | Cure/Shock | Hildeblue VH (Re) |
| 030D0F | Booma's Right Arm | Booma N/H/VH (toutes) |
| 030D10 | Gobooma's Right Arm | Gobooma N/H (toutes) ; VH (Vi Gr Sk Bl Pu Re Or Ye Wh) |
| 030D11 | Gigobooma's Right Arm | Gigobooma VH (Sk Re Ye Wh) |
| 030D13 | Rappy's Wing | Rag Rappy N/H/VH (toutes) |
| 030E02 | Magic Stone "Iritista" | Hildeblue U (Re) |
| 030E04 | Syncesta | Hildeblue U (Or) |
| 030E09 | Star Amplifier | Al Rappy U (Or), Hildebear U (Vi Gr), Hildeblue U (Pi) |
| 030E16 | Amplifier of Resta | caisses VH (Vi Pu Or) |
| 030E18 | Amplifier of Shifta | caisses H (Bl Ye) |
| 030E19 | Amplifier of Deband | caisses H (Gr Pi) |
| 030E1A | Amplifier of Foie | caisses N (Vi) |
| 030E1D | Amplifier of Barta | caisses N (Pu Pi Wh) ; H (Vi Gr Pu Pi Wh) ; U (Pi) |
| 030E20 | Amplifier of Zonde | caisses VH (Bl Pu Or) |
| 030F00 | AddSlot | caisses N (Vi) ; H (Re Ye) ; VH (Ye) ; U (Bl) |

#### Forêt 2

| Code | Objet | Source |
|---|---|---|
| 008901 | YAMATO | Savage Wolf U (Wh) |
| 008B01 | GUILTY LIGHT | Gobooma U (Vi Bl Or Wh) |
| 008B02 | RED SCORPIO | Al Rappy U (Vi) |
| 008C01 | MAHU | Mothmant U (Gr Re) |
| 008F01 | FLOWEN'S SWORD | Hildebear U (Sk) |
| 008F06 | FLOWEN'S SWORD | Barbarous Wolf U (Or) |
| 008F08 | FLOWEN'S SWORD | Rag Rappy U (Wh) |
| 009900 | ANGEL HARP | Al Rappy U (Sk) |
| 01024A | RECOVERY BARRIER | Savage Wolf N (Pi) |
| 010345 | Cure/Confuse | Barbarous Wolf U (Ye) |
| 010346 | Cure/Freeze | Barbarous Wolf U (Wh) |
| 010347 | Cure/Shock | Hildeblue VH (Re) |
| 030D0F | Booma's Right Arm | Booma N/H/VH (toutes) |
| 030D10 | Gobooma's Right Arm | Gobooma N/H (toutes) ; VH (Vi Gr Sk Bl Pu Re Or Ye Wh) |
| 030D11 | Gigobooma's Right Arm | Gigobooma VH (Sk Re Ye Wh) |
| 030D13 | Rappy's Wing | Rag Rappy N/H/VH (toutes) |
| 030E02 | Magic Stone "Iritista" | Hildeblue U (Re) |
| 030E04 | Syncesta | Hildeblue U (Or) |
| 030E09 | Star Amplifier | Al Rappy U (Or), Hildebear U (Vi Gr), Hildeblue U (Pi) |
| 030E16 | Amplifier of Resta | caisses H (Gr Pi) |
| 030E17 | Amplifier of Anti | caisses H (Pu Or) |
| 030E18 | Amplifier of Shifta | caisses H (Vi Sk Wh) |
| 030E1A | Amplifier of Foie | caisses N (Sk Bl Pi Or Wh) ; H (Vi Sk Bl Pi Or Wh) ; U (Vi Bl Pi Or) |
| 030E1D | Amplifier of Barta | caisses N (Vi Gr) ; VH (Vi Gr Pi Wh) |
| 030F00 | AddSlot | caisses N (Gr Pi Re Ye) ; H (Or) ; VH (Re) ; U (Ye) |

#### Grottes 1

| Code | Objet | Source |
|---|---|---|
| 008901 | YAMATO | Migium U (Vi Sk Or), Pan Arms U (Pi) |
| 008902 | ASUKA | Grass Assassin U (Re) |
| 008A00 | SANGE | Nar Lily U (Sk Ye), Pan Arms U (Vi Re) |
| 008A01 | YASHA | Guil Shark U (Vi) |
| 008B01 | GUILTY LIGHT | Evil Shark U (Re), Migium U (Gr), Nano Dragon U (Pi), Pal Shark U (Pu), Poison Lily U (Sk) |
| 008B02 | RED SCORPIO | Hidoom U (Wh), Nano Dragon U (Ye) |
| 008C01 | MAHU | Hidoom U (Vi Bl) |
| 009000 | DB's SWORD | Nar Lily U (Gr) |
| 009304 | PURPLENUM CARD | Nano Dragon U (Pu) |
| 009A00 | DEMOLITION COMET | Guil Shark U (Gr), Nar Lily U (Bl Re) |
| 01024B | ASSIST  BARRIER | Evil Shark N (Pi), caisses H (Pu Or) |
| 01024D | BLUE BARRIER | Evil Shark N (Pu Wh), Pal Shark N (Re Ye) |
| 010342 | Cure/Poison | Evil Shark VH (Re), Poison Lily U (Re) |
| 010345 | Cure/Confuse | Guil Shark U (Bl), Hidoom U (Re), Nar Lily VH (Bl Ye) |
| 030D0E | Grass Assassin's Arms | Grass Assassin N/H/VH (toutes) |
| 030E04 | Syncesta | Grass Assassin U (Gr) |
| 030E08 | magic rock "Moola" | Guil Shark VH (Pi), Pan Arms VH (Gr Bl Pu Ye), Poison Lily VH (Re) |
| 030E16 | Amplifier of Resta | caisses H (Vi Sk Re Wh) |
| 030E17 | Amplifier of Anti | caisses VH (Gr Sk Bl Pi Re Ye Wh) |
| 030E18 | Amplifier of Shifta | caisses VH (Vi Gr Bl Pu Or) |
| 030E19 | Amplifier of Deband | caisses H (Bl Ye) |
| 030E20 | Amplifier of Zonde | caisses N/H (Bl Pu Pi Or) ; U (Pu Pi) |
| 030F00 | AddSlot | Nano Dragon VH (Pu), caisses N (Ye Wh) ; H (Re Ye) ; U (Re) |

#### Grottes 2

| Code | Objet | Source |
|---|---|---|
| 008902 | ASUKA | Grass Assassin U (Re) |
| 008A00 | SANGE | Nar Lily U (Sk Ye) |
| 008A01 | YASHA | Guil Shark U (Vi) |
| 008B01 | GUILTY LIGHT | Evil Shark U (Re), Nano Dragon U (Pi), Pal Shark U (Pu), Poison Lily U (Sk) |
| 008B02 | RED SCORPIO | Nano Dragon U (Ye), Pouilly Slime U (Pu) |
| 009000 | DB's SWORD | Nar Lily U (Gr) |
| 009304 | PURPLENUM CARD | Nano Dragon U (Pu) |
| 009400 | MORNING GLORY | Pouilly Slime U (Gr) |
| 009A00 | DEMOLITION COMET | Guil Shark U (Gr), Nar Lily U (Bl Re), Pouilly Slime U (Sk) |
| 01024B | ASSIST  BARRIER | Evil Shark N (Pi) |
| 01024D | BLUE BARRIER | Evil Shark N (Pu Wh), Pal Shark N (Re Ye), caisses H (Vi Gr Pu Pi Re Ye Wh) ; U (Gr Pi Re Ye) |
| 010342 | Cure/Poison | Evil Shark VH (Re), Poison Lily U (Re) |
| 010343 | Cure/Paralysis | Pouilly Slime VH (Gr) |
| 010344 | Cure/Slow | Pouilly Slime VH (Pi) |
| 010345 | Cure/Confuse | Guil Shark U (Bl), Nar Lily VH (Bl Ye) |
| 010346 | Cure/Freeze | Pouilly Slime VH (Wh) |
| 010347 | Cure/Shock | Pouilly Slime VH (Ye) |
| 030D0E | Grass Assassin's Arms | Grass Assassin N/H/VH (toutes) |
| 030E04 | Syncesta | Grass Assassin U (Gr) |
| 030E08 | magic rock "Moola" | Guil Shark VH (Pi), Poison Lily VH (Re) |
| 030E19 | Amplifier of Deband | caisses H (Pu Or) |
| 030E1B | Amplifier of Gifoie | caisses N (Vi) |
| 030E1E | Amplifier of Gibarta | caisses VH (Pi Wh) |
| 030E21 | Amplifier of Gizonde | caisses N/H (Bl Pu Pi Or) ; U (Pi) |
| 030F00 | AddSlot | Nano Dragon VH (Pu), caisses N (Or) ; H (Vi Wh) ; VH (Vi Gr Pu Pi Re Wh) ; U (Or Ye) |

#### Grottes 3

| Code | Objet | Source |
|---|---|---|
| 008901 | YAMATO | Migium U (Vi Sk Or), Pan Arms U (Pi) |
| 008A00 | SANGE | Nar Lily U (Sk Ye), Pan Arms U (Vi Re) |
| 008A01 | YASHA | Guil Shark U (Vi) |
| 008B01 | GUILTY LIGHT | Evil Shark U (Re), Migium U (Gr), Nano Dragon U (Pi), Pal Shark U (Pu), Poison Lily U (Sk) |
| 008B02 | RED SCORPIO | Hidoom U (Wh), Nano Dragon U (Ye), Pouilly Slime U (Pu) |
| 008C01 | MAHU | Hidoom U (Vi Bl) |
| 009000 | DB's SWORD | Nar Lily U (Gr) |
| 009304 | PURPLENUM CARD | Nano Dragon U (Pu) |
| 009400 | MORNING GLORY | Pouilly Slime U (Gr) |
| 009A00 | DEMOLITION COMET | Guil Shark U (Gr), Nar Lily U (Bl Re), Pouilly Slime U (Sk) |
| 01024A | RECOVERY BARRIER | caisses H (Gr Bl Pi Ye) |
| 01024B | ASSIST  BARRIER | Evil Shark N (Pi) |
| 01024C | RED BARRIER | caisses VH (Sk Pi Or Wh) |
| 01024D | BLUE BARRIER | Evil Shark N (Pu Wh), Pal Shark N (Re Ye) |
| 010342 | Cure/Poison | Evil Shark VH (Re), Poison Lily U (Re) |
| 010343 | Cure/Paralysis | Pouilly Slime VH (Gr) |
| 010344 | Cure/Slow | Pouilly Slime VH (Pi) |
| 010345 | Cure/Confuse | Guil Shark U (Bl), Hidoom U (Re), Nar Lily VH (Bl Ye) |
| 010346 | Cure/Freeze | Pouilly Slime VH (Wh) |
| 010347 | Cure/Shock | Pouilly Slime VH (Ye) |
| 030E08 | magic rock "Moola" | Guil Shark VH (Pi), Pan Arms VH (Gr Bl Pu Ye), Poison Lily VH (Re) |
| 030E17 | Amplifier of Anti | caisses H (Re) |
| 030E1B | Amplifier of Gifoie | caisses N (Sk Bl Pi Or Wh) ; H (Vi Sk Bl Pi Or Wh) ; U (Pi) |
| 030E1E | Amplifier of Gibarta | caisses N (Vi) |
| 030E21 | Amplifier of Gizonde | caisses VH (Bl Pi Or) |
| 030F00 | AddSlot | Nano Dragon VH (Pu), caisses N (Sk Re) ; H (Pu) ; VH/U (Ye) |

#### Mines 1

| Code | Objet | Source |
|---|---|---|
| 008901 | YAMATO | Dubchic U (Bl) |
| 008902 | ASUKA | Canane U (Sk Or Wh) |
| 008D00 | NUG2000-BAZOOKA | Canadine U (Ye), Canadine Group U (Ye), Sinow Gold U (Gr) |
| 008F03 | FLOWEN'S SWORD | Gillchic U (Pu) |
| 009005 | DB's SWORD | Canadine U (Re), Canadine Group U (Re) |
| 009300 | VIRIDIA CARD | Canadine U (Vi), Canadine Group U (Vi) |
| 009307 | ORAN CARD | Dubchic U (Or) |
| 009309 | WHITILL CARD | Canadine U (Wh), Canadine Group U (Wh) |
| 01024A | RECOVERY BARRIER | caisses H (Bl Pu Or) ; U (Pi) |
| 01024B | ASSIST  BARRIER | caisses H (Gr Wh) ; U (Wh) |
| 01024C | RED BARRIER | Canadine N (Vi), Canadine Group N (Vi), caisses H (Vi Re) ; U (Pi) |
| 01024D | BLUE BARRIER | Canadine N (Gr), Canadine Group N (Gr), caisses H/U (Ye) |
| 01024E | YELLOW BARRIER | Canadine N (Bl Pu Pi Re Or Ye), Canadine Group N (Bl Pu Pi Re Or Ye), caisses H (Sk Pu Re Ye) ; VH (Pu Pi) ; U (Pu Pi Ye) |
| 010343 | Cure/Paralysis | Dubchic VH (Re) |
| 010344 | Cure/Slow | Sinow Beat U (Pi) |
| 010347 | Cure/Shock | Dubchic U (Ye) |
| 030E04 | Syncesta | Sinow Gold U (Pu) |
| 030E08 | magic rock "Moola" | Canane U (Re Ye), Dubchic U (Pi), Sinow Beat U (Gr Bl Pu) |
| 030E17 | Amplifier of Anti | caisses H (Gr Bl Pi Ye) |
| 030E1B | Amplifier of Gifoie | caisses VH (Bl Pi Or Wh) |
| 030E1C | Amplifier of Rafoie | caisses N (Vi) |
| 030E1E | Amplifier of Gibarta | caisses N (Gr Pu Pi Wh) ; H (Vi Gr Pu Pi Wh) ; U (Pi) |
| 030F00 | AddSlot | Sinow Gold N (Re) ; VH (Bl Pu Wh), caisses N (Pu Re) ; H (Bl Re Ye) ; U (Wh) |

#### Mines 2

| Code | Objet | Source |
|---|---|---|
| 008901 | YAMATO | Dubchic U (Bl) |
| 008902 | ASUKA | Canane U (Sk Or Wh) |
| 008B02 | RED SCORPIO | Garanz U (Re Or) |
| 008C01 | MAHU | Garanz U (Pi) |
| 008D00 | NUG2000-BAZOOKA | Canadine U (Ye), Canadine Group U (Ye), Sinow Gold U (Gr) |
| 008F03 | FLOWEN'S SWORD | Gillchic U (Pu) |
| 009005 | DB's SWORD | Canadine U (Re), Canadine Group U (Re) |
| 009300 | VIRIDIA CARD | Canadine U (Vi), Canadine Group U (Vi) |
| 009307 | ORAN CARD | Dubchic U (Or) |
| 009309 | WHITILL CARD | Canadine U (Wh), Canadine Group U (Wh) |
| 01024A | RECOVERY BARRIER | caisses H (Vi Sk Bl Or Wh) |
| 01024B | ASSIST  BARRIER | caisses H (Gr Wh) ; U (Wh) |
| 01024C | RED BARRIER | Canadine N (Vi), Canadine Group N (Vi), caisses H (Vi Re) |
| 01024D | BLUE BARRIER | Canadine N (Gr), Canadine Group N (Gr), caisses H/U (Ye) |
| 01024E | YELLOW BARRIER | Canadine N (Bl Pu Pi Re Or Ye), Canadine Group N (Bl Pu Pi Re Or Ye), caisses H (Sk Bl Pu Pi Re Or Ye) ; U (Pu Pi Re Ye) |
| 010343 | Cure/Paralysis | Dubchic VH (Re) |
| 010344 | Cure/Slow | Sinow Beat U (Pi) |
| 010347 | Cure/Shock | Dubchic U (Ye) |
| 030E04 | Syncesta | Garanz U (Sk), Sinow Gold U (Pu) |
| 030E08 | magic rock "Moola" | Canane U (Re Ye), Dubchic U (Pi), Sinow Beat U (Gr Bl Pu) |
| 030E16 | Amplifier of Resta | caisses H (Bl Ye) |
| 030E18 | Amplifier of Shifta | caisses H (Re) |
| 030E19 | Amplifier of Deband | caisses VH (Sk Pi Re Ye Wh) |
| 030E1F | Amplifier of Rabarta | caisses N (Pu Pi Wh) ; H (Vi Gr Pu Pi Wh) ; U (Pi) |
| 030E22 | Amplifier of Razonde | caisses VH (Pu Pi) |
| 030F00 | AddSlot | Garanz VH (Ye), Sinow Gold N (Re) ; VH (Bl Pu Wh), caisses N (Bl Ye) ; H/U (Sk) ; VH (Gr Bl Pu Pi Or) |

#### Ruines 1

| Code | Objet | Source |
|---|---|---|
| 008B02 | RED SCORPIO | Dimenian U (Gr), La Dimenian U (Bl), So Dimenian U (Vi) |
| 008C00 | TALIS | Chaos Sorcerer VH (Vi Gr Sk Pu Re Ye Wh) |
| 008C01 | MAHU | Chaos Sorcerer VH (Bl Pi Or), Claw U (Pu) |
| 009002 | DB's SWORD | Dimenian U (Bl) |
| 009004 | DB's SWORD | La Dimenian U (Pi) |
| 009007 | DB's SWORD | Claw U (Ye) |
| 009200 | GUARDIANNA | Dark Belra U (Pi Or), Dimenian U (Pu), So Dimenian U (Bl) |
| 009400 | MORNING GLORY | Bulclaw U (Sk), Delsaber U (Bl Wh) |
| 01024C | RED BARRIER | Claw N (Sk Bl Pi Re Or Ye Wh) |
| 01024D | BLUE BARRIER | Claw N (Vi), Dimenian N (Pi), caisses VH (Vi Re Ye) |
| 010343 | Cure/Paralysis | Bulclaw U (Gr) |
| 030E0A | Book of HITOGATA | Chaos Sorcerer U (Pu), Dark Belra U (Bl) |
| 030E16 | Amplifier of Resta | caisses H (Pu Or) |
| 030E19 | Amplifier of Deband | caisses H (Vi Sk Wh) |
| 030E1C | Amplifier of Rafoie | caisses N (Sk Bl Pi Or Wh) ; H (Vi Sk Bl Pi Or Wh) ; U (Pi) |
| 030E1F | Amplifier of Rabarta | caisses N (Vi) ; VH (Vi Gr Pu) |
| 030E23 | Amplifier of Red | caisses N (Sk Pi Re Or Ye) ; H/U (Sk Pi Re Ye) |
| 030E24 | Amplifier of Blue | caisses VH (Gr Pi Ye) |
| 030F00 | AddSlot | caisses N (Re) ; H/U (Gr Ye) ; VH (Sk Re) |

#### Ruines 2

| Code | Objet | Source |
|---|---|---|
| 008B02 | RED SCORPIO | Dimenian U (Gr), La Dimenian U (Bl), So Dimenian U (Vi) |
| 008C01 | MAHU | Claw U (Pu) |
| 009002 | DB's SWORD | Dimenian U (Bl) |
| 009004 | DB's SWORD | La Dimenian U (Pi) |
| 009007 | DB's SWORD | Claw U (Ye) |
| 009200 | GUARDIANNA | Dark Gunner U (Ye), Dimenian U (Pu), So Dimenian U (Bl) |
| 009302 | SKYLY CARD | Dark Gunner U (Sk) |
| 009400 | MORNING GLORY | Bulclaw U (Sk), Dark Gunner U (Pi Or), Delsaber U (Bl Wh) |
| 01024A | RECOVERY BARRIER | caisses VH (Vi Pu Re Or Ye) |
| 01024B | ASSIST  BARRIER | caisses H (Gr Bl Pi Ye) |
| 01024C | RED BARRIER | Claw N (Sk Bl Pi Re Or Ye Wh), caisses H (Vi Sk Bl Pi Re Or Ye Wh) ; U (Vi Sk Bl Pi Re Or Ye) |
| 01024D | BLUE BARRIER | Claw N (Vi), Dimenian N (Pi) |
| 010343 | Cure/Paralysis | Bulclaw U (Gr) |
| 030E17 | Amplifier of Anti | caisses H (Vi Sk Wh) |
| 030E19 | Amplifier of Deband | caisses H (Re) |
| 030E1C | Amplifier of Rafoie | caisses VH (Vi Sk Bl) |
| 030E1F | Amplifier of Rabarta | caisses N (Gr) |
| 030E22 | Amplifier of Razonde | caisses N/H (Bl Pu Pi Or) ; U (Pi) |
| 030E23 | Amplifier of Red | caisses VH (Sk Re Ye) |
| 030E25 | Amplifier of Yellow | caisses N (Pi Re Or Ye) ; H/U (Pi Re Ye) |
| 030F00 | AddSlot | caisses VH (Vi Sk Bl Or Wh) ; U (Vi) |

#### Ruines 3

| Code | Objet | Source |
|---|---|---|
| 008B02 | RED SCORPIO | Dimenian U (Gr), La Dimenian U (Bl), So Dimenian U (Vi) |
| 008C00 | TALIS | Chaos Sorcerer VH (Vi Gr Sk Pu Re Ye Wh) |
| 008C01 | MAHU | Chaos Sorcerer VH (Bl Pi Or), Claw U (Pu) |
| 009002 | DB's SWORD | Dimenian U (Bl) |
| 009004 | DB's SWORD | La Dimenian U (Pi) |
| 009007 | DB's SWORD | Claw U (Ye) |
| 009200 | GUARDIANNA | Dark Belra U (Pi Or), Dark Gunner U (Ye), Dimenian U (Pu), So Dimenian U (Bl) |
| 009302 | SKYLY CARD | Dark Gunner U (Sk) |
| 009400 | MORNING GLORY | Bulclaw U (Sk), Dark Gunner U (Pi Or) |
| 01024B | ASSIST  BARRIER | caisses H (Vi Sk Re Wh) ; VH (Gr Sk Bl Pi Wh) |
| 01024C | RED BARRIER | Claw N (Sk Bl Pi Re Or Ye Wh) |
| 01024D | BLUE BARRIER | Claw N (Vi), Dimenian N (Pi) |
| 010343 | Cure/Paralysis | Bulclaw U (Gr) |
| 030E0A | Book of HITOGATA | Chaos Sorcerer U (Pu), Dark Belra U (Bl) |
| 030E18 | Amplifier of Shifta | caisses H (Gr Pu Pi Or) |
| 030E24 | Amplifier of Blue | caisses N (Gr Pi Re Or Ye) ; H/U (Gr Pi Re Ye) |
| 030E25 | Amplifier of Yellow | caisses VH (Re) |
| 030F00 | AddSlot | caisses H (Pi) ; VH (Gr Sk) |

#### Dragon

| Code | Objet | Source |
|---|---|---|
| 008900 | MUSASHI | Dragon H (toutes) |
| 008901 | YAMATO | Dragon VH (toutes) |

#### De Rol Le

| Code | Objet | Source |
|---|---|---|
| 008C00 | TALIS | De Rol Le H (toutes) |
| 008C01 | MAHU | De Rol Le VH (toutes) |

#### Vol Opt

| Code | Objet | Source |
|---|---|---|
| 008B00 | PHOTON LAUNCHER | Vol Opt 2 H (toutes) |
| 008B01 | GUILTY LIGHT | Vol Opt 2 VH (toutes) |
| 00A300 | RUBY BULLET | Vol Opt 2 U (Vi Gr Pu Pi Wh) |

#### Dark Falz

Aucun.

### Épisode II

#### Temple VR α

| Code | Objet | Source |
|---|---|---|
| 008902 | ASUKA | Hildebear U (Vi) |
| 008A02 | KAMUI | Hildebear U (Pu), Hildeblue U (Vi) |
| 008C01 | MAHU | Hildeblue VH (Sk), So Dimenian U (Sk) |
| 008F00 | FLOWEN'S SWORD | Hildebear U (Gr) |
| 008F02 | FLOWEN'S SWORD | Hildebear U (Bl) |
| 008F05 | FLOWEN'S SWORD | Hildebear U (Re) |
| 008F07 | FLOWEN'S SWORD | Poison Lily U (Ye) |
| 009001 | DB's SWORD | Grass Assassin U (Sk) |
| 009008 | DB's SWORD | Rag Rappy U (Wh) |
| 010342 | Cure/Poison | Nar Lily U (Wh), Poison Lily U (Vi) |
| 010344 | Cure/Slow | So Dimenian U (Re) |
| 030E08 | magic rock "Moola" | Hildebear VH (Gr) |
| 030E0C | Parts of EGG BLASTER | Rag Rappy U (Or) |
| 030E16 | Amplifier of Resta | caisses VH (Gr Sk Bl Pi Re Ye Wh) |
| 030E20 | Amplifier of Zonde | caisses N/U (Bl Pu Pi Or) ; H (Bl Pu Pi Re Or) ; VH (Pi) |
| 030F00 | AddSlot | Hildeblue N (Re), Nar Lily N (Re), caisses N (Vi) ; H (Or Ye) ; U (Ye) |
| 031500 | Christmas Present | Saint Rappy N/H/VH/U (toutes) |
| 031501 | Easter Egg | Egg Rappy N/H/VH/U (toutes) |
| 031502 | Jack-O'-Lantern | Hallo Rappy N/H/VH/U (toutes) |

#### Temple VR β

| Code | Objet | Source |
|---|---|---|
| 008A01 | YASHA | Dark Belra U (Sk) |
| 008C01 | MAHU | So Dimenian U (Sk) |
| 008F07 | FLOWEN'S SWORD | Poison Lily U (Ye) |
| 009001 | DB's SWORD | Grass Assassin U (Sk) |
| 009008 | DB's SWORD | Rag Rappy U (Wh) |
| 01024A | RECOVERY BARRIER | caisses H (Vi Pu) |
| 01024B | ASSIST  BARRIER | caisses H (Sk Re Or) ; U (Re) |
| 01024C | RED BARRIER | caisses H/U (Ye) |
| 01024D | BLUE BARRIER | caisses H (Gr Bl Pi Wh) |
| 01024E | YELLOW BARRIER | caisses H (Wh) |
| 010342 | Cure/Poison | Nar Lily U (Wh), Poison Lily U (Vi) |
| 010344 | Cure/Slow | So Dimenian U (Re) |
| 030E08 | magic rock "Moola" | Dark Belra U (Gr) |
| 030E0C | Parts of EGG BLASTER | Rag Rappy U (Or) |
| 030E1D | Amplifier of Barta | caisses N/H (Vi Gr Pu Pi Wh) ; VH (Pu) ; U (Vi Pi) |
| 030F00 | AddSlot | Nar Lily N (Re), caisses N (Gr Re) ; H (Re) ; VH (Ye Wh) |
| 031500 | Christmas Present | Saint Rappy N/H/VH/U (toutes) |
| 031501 | Easter Egg | Egg Rappy N/H/VH/U (toutes) |
| 031502 | Jack-O'-Lantern | Hallo Rappy N/H/VH/U (toutes) |

#### Vaisseau VR α

| Code | Objet | Source |
|---|---|---|
| 008A02 | KAMUI | Hidoom U (Gr) |
| 008B01 | GUILTY LIGHT | Gillchic U (Bl) |
| 008C01 | MAHU | Migium U (Bl) |
| 009006 | DB's SWORD | Delsaber U (Or) |
| 01024A | RECOVERY BARRIER | caisses H (Vi Pu) |
| 01024B | ASSIST  BARRIER | caisses H (Sk Re Or) |
| 01024C | RED BARRIER | caisses H/U (Ye) |
| 01024D | BLUE BARRIER | caisses H (Gr Bl Pi Wh) ; U (Wh) |
| 01024E | YELLOW BARRIER | caisses H (Wh) |
| 010346 | Cure/Freeze | Migium VH (Re) |
| 030E08 | magic rock "Moola" | Delsaber VH/U (Ye), Dubchic VH/U (Re), Hidoom VH/U (Bl Pi), Migium VH/U (Pu) |
| 030E0C | Parts of EGG BLASTER | Garanz U (Sk Pi Ye), Pan Arms U (Gr) |
| 030E17 | Amplifier of Anti | caisses VH (Vi Pu Or) |
| 030E18 | Amplifier of Shifta | caisses VH (Sk Pi Re Ye Wh) |
| 030E1A | Amplifier of Foie | caisses N/VH (Vi Sk Bl Pi Or Wh) ; H (Vi Sk Bl Pi Re Or Wh) ; U (Pi Wh) |
| 030F00 | AddSlot | Barbarous Wolf N (Gr), caisses N (Sk) ; H (Pi Ye) ; U (Or Ye) |

#### Vaisseau VR β

| Code | Objet | Source |
|---|---|---|
| 008A02 | KAMUI | Hidoom U (Gr) |
| 008B01 | GUILTY LIGHT | Gillchic U (Bl) |
| 008C01 | MAHU | Chaos Sorcerer U (Sk), Migium U (Bl) |
| 009006 | DB's SWORD | Delsaber U (Or) |
| 009301 | GREENILL CARD | Chaos Sorcerer U (Gr) |
| 009306 | REDRIA CARD | Chaos Sorcerer U (Re) |
| 010346 | Cure/Freeze | Migium VH (Re) |
| 030E08 | magic rock "Moola" | Delsaber VH/U (Ye), Dubchic VH/U (Re), Hidoom VH/U (Bl Pi), Migium VH/U (Pu) |
| 030E0C | Parts of EGG BLASTER | Pan Arms U (Gr) |
| 030E1E | Amplifier of Gibarta | caisses N/H (Vi Gr Pu Pi Wh) ; VH (Vi Gr Pu) ; U (Pi) |
| 030F00 | AddSlot | Barbarous Wolf N (Gr), caisses N (Bl Re) ; H (Pu) ; VH (Gr) |

#### Zone de contrôle central

| Code | Objet | Source |
|---|---|---|
| 005601 | FATSIA | Gee U (Vi), Meriltas U (Sk Pi Wh) |
| 008902 | ASUKA | Meriltas U (Gr) |
| 008C01 | MAHU | Gee U (Ye), Sinow Berill U (Wh), Sinow Spigell VH (Wh) |
| 009303 | BLUEFULL CARD | Ul Gibbon U (Bl) |
| 009305 | PINKAL CARD | Merillia U (Pi) |
| 010344 | Cure/Slow | Gee U (Gr) |
| 010347 | Cure/Shock | Meriltas U (Vi) |
| 030D0D | Sinow Berill's Arms | Sinow Berill H (Gr Sk Bl Pu Re Ye) ; VH/U (Gr Sk Bl Pu Pi Re Ye) |
| 030F00 | AddSlot | Ul Gibbon N (Sk), Zol Gibbon N (Sk) |

#### Jungle Nord

| Code | Objet | Source |
|---|---|---|
| 005601 | FATSIA | Gee U (Vi), Meriltas U (Sk Pi Wh) |
| 008902 | ASUKA | Meriltas U (Gr) |
| 008C01 | MAHU | Gee U (Ye), Sinow Berill U (Wh), Sinow Spigell VH (Wh) |
| 009303 | BLUEFULL CARD | Ul Gibbon U (Bl) |
| 009305 | PINKAL CARD | Merillia U (Pi) |
| 01024C | RED BARRIER | caisses N/H (Vi Sk Bl Pi Re Or Ye Wh) ; VH (Vi Bl Re Ye) ; U (Sk Pi Re Ye Wh) |
| 010344 | Cure/Slow | Gee U (Gr) |
| 010347 | Cure/Shock | Meriltas U (Vi) |
| 030D0D | Sinow Berill's Arms | Sinow Berill H (Gr Sk Bl Pu Re Ye) ; VH/U (Gr Sk Bl Pu Pi Re Ye) |
| 030E21 | Amplifier of Gizonde | caisses N (Bl Pu Pi Or) ; H (Bl Pu Pi Re Or) ; VH (Pu) ; U (Pi) |
| 030F00 | AddSlot | Ul Gibbon N (Sk), Zol Gibbon N (Sk), caisses N (Pu Ye) ; H (Bl Re) ; VH (Vi Sk Bl Re Or) ; U (Ye) |

#### Jungle Est

| Code | Objet | Source |
|---|---|---|
| 005601 | FATSIA | Gee U (Vi), Mericarand VH (Sk), Mericarol VH (Sk), Mericus VH (Wh), Meriltas U (Sk Pi Wh) |
| 008901 | YAMATO | Mericarand VH (Vi Bl Pu Pi Re Or), Mericarol VH (Vi Bl Pu Pi Re Or), Merikle VH (Wh) |
| 008902 | ASUKA | Mericarand U (Pi Re Or Ye Wh), Mericarol U (Pi Re Or Ye Wh), Meriltas U (Gr) |
| 008B01 | GUILTY LIGHT | Mericus VH (Vi Sk Bl Pu Pi Or), Merikle VH (Ye) |
| 008B02 | RED SCORPIO | Mericus U (Gr Pi Re Or Wh) |
| 008C01 | MAHU | Gee U (Ye), Mericus VH (Gr), Sinow Berill U (Wh), Sinow Spigell VH (Wh) |
| 009303 | BLUEFULL CARD | Ul Gibbon U (Bl) |
| 009305 | PINKAL CARD | Merillia U (Pi) |
| 009500 | PARTISAN of LIGHTNING | Merikle U (Bl Pu) |
| 01024E | YELLOW BARRIER | caisses N/H/U (Bl Pu Pi Re Or Ye) ; VH (Bl Re Or Ye) |
| 010344 | Cure/Slow | Gee U (Gr) |
| 010346 | Cure/Freeze | Merikle U (Or) |
| 010347 | Cure/Shock | Meriltas U (Vi) |
| 030D0D | Sinow Berill's Arms | Sinow Berill H (Gr Sk Bl Pu Re Ye) ; VH/U (Gr Sk Bl Pu Pi Re Ye) |
| 030E1B | Amplifier of Gifoie | caisses N (Vi Sk Bl Pi Or Wh) ; H (Vi Sk Bl Pi Re Or Wh) ; VH (Vi Sk) ; U (Pi) |
| 030F00 | AddSlot | Ul Gibbon N (Sk), Zol Gibbon N (Sk), caisses N (Or Wh) ; H (Sk Ye) ; VH (Bl Pu Re Ye) ; U (Vi) |

#### Montagne

| Code | Objet | Source |
|---|---|---|
| 005601 | FATSIA | Gee U (Vi), Gibbles H (Sk), Meriltas U (Sk Pi Wh) |
| 008902 | ASUKA | Meriltas U (Gr) |
| 008C01 | MAHU | Gee U (Ye), Sinow Berill U (Wh), Sinow Spigell VH (Wh) |
| 009303 | BLUEFULL CARD | Ul Gibbon U (Bl) |
| 009305 | PINKAL CARD | Merillia U (Pi) |
| 009500 | PARTISAN of LIGHTNING | Gibbles U (Sk) |
| 009900 | ANGEL HARP | Gibbles U (Gr) |
| 010344 | Cure/Slow | Gee U (Gr) |
| 010347 | Cure/Shock | Meriltas U (Vi) |
| 030D0D | Sinow Berill's Arms | Sinow Berill H (Gr Sk Bl Pu Re Ye) ; VH/U (Gr Sk Bl Pu Pi Re Ye) |
| 030E19 | Amplifier of Deband | caisses VH (Vi Gr Bl Pu Or) |
| 030E22 | Amplifier of Razonde | caisses N (Bl Pu Pi Or) ; H (Bl Pu Pi Re Or) ; VH (Bl Or) ; U (Pi) |
| 030F00 | AddSlot | Ul Gibbon N (Sk), Zol Gibbon N (Sk), caisses N (Re Ye) ; H (Gr Re) ; VH (Wh) ; U (Gr) |

#### Côte

| Code | Objet | Source |
|---|---|---|
| 005601 | FATSIA | Gee U (Vi), Gi Gue VH (Vi Pi), Meriltas U (Sk Pi Wh) |
| 008902 | ASUKA | Meriltas U (Gr) |
| 008C01 | MAHU | Gee U (Ye), Gi Gue VH (Ye), Sinow Berill U (Wh), Sinow Spigell VH (Wh) |
| 009303 | BLUEFULL CARD | Ul Gibbon U (Bl) |
| 009305 | PINKAL CARD | Merillia U (Pi) |
| 01024D | BLUE BARRIER | caisses N (Vi Gr Pu Pi Re Ye Wh) ; H (Vi Gr Pu Pi Re Or Ye Wh) ; VH (Gr Pu Pi Wh) ; U (Vi Gr Pi Re Ye) |
| 010344 | Cure/Slow | Gee U (Gr) |
| 010347 | Cure/Shock | Meriltas U (Vi) |
| 030D0C | Gi Gue's body | Gi Gue U (Vi Gr Pu Pi Re Or Ye Wh) |
| 030D0D | Sinow Berill's Arms | Sinow Berill H (Gr Sk Bl Pu Re Ye) ; VH/U (Gr Sk Bl Pu Pi Re Ye) |
| 030E1F | Amplifier of Rabarta | caisses N/H (Vi Gr Pu Pi Wh) ; VH (Pi Wh) ; U (Pi) |
| 030E24 | Amplifier of Blue | caisses N/U (Gr Pi Re Ye) ; H (Gr Pi Re Or Ye) |
| 030F00 | AddSlot | Ul Gibbon N (Sk), Zol Gibbon N (Sk), caisses N (Pi Ye) ; H (Ye) ; VH (Vi Gr Pu Re) ; U (Sk) |

#### Fonds marins, haut

| Code | Objet | Source |
|---|---|---|
| 005601 | FATSIA | Delbiter H (Pi), Dolmolm VH/U (Bl) |
| 008900 | MUSASHI | Delbiter H (Sk Re Or) |
| 008B01 | GUILTY LIGHT | Deldepth VH (Ye) ; U (Wh), Dolmdarl U (Vi), Recon U (Sk Ye) |
| 008C01 | MAHU | Deldepth VH (Pu), Dolmdarl U (Gr) |
| 008C02 | HITOGATA | Delbiter U (Pi Re), Sinow Zele U (Ye) |
| 008F04 | FLOWEN'S SWORD | Sinow Zoa U (Pi) |
| 009003 | DB's SWORD | Dolmdarl U (Pu) |
| 009308 | YELLOWBOZE CARD | Deldepth U (Ye) |
| 009700 | ZANBA | Sinow Zele U (Sk Bl Or), Sinow Zoa U (Ye) |
| 009800 | RIKA'S CLAW | Delbiter U (Wh), Deldepth U (Or) |
| 01024A | RECOVERY BARRIER | caisses VH (Gr Sk Bl Pi Wh) |
| 010343 | Cure/Paralysis | Dolmolm U (Sk) |
| 030E1C | Amplifier of Rafoie | caisses N (Vi Sk Bl Pi Or Wh) ; H (Vi Sk Bl Pi Re Or Wh) ; VH (Pi Or Wh) ; U (Pi) |
| 030E23 | Amplifier of Red | caisses N/U (Sk Pi Re Ye) ; H (Sk Pi Re Or Ye) ; VH (Pi) |
| 030F00 | AddSlot | Dolmdarl N (Bl), Dolmolm N (Vi), caisses N (Re) ; H (Re Wh) ; VH (Sk) ; U (Bl Ye) |

#### Fonds marins, bas

| Code | Objet | Source |
|---|---|---|
| 005601 | FATSIA | Delbiter H (Pi), Dolmolm VH/U (Bl) |
| 008900 | MUSASHI | Delbiter H (Sk Re Or) |
| 008B01 | GUILTY LIGHT | Dolmdarl U (Vi), Recon U (Sk Ye) |
| 008C01 | MAHU | Dolmdarl U (Gr) |
| 008C02 | HITOGATA | Delbiter U (Pi Re), Sinow Zele U (Ye) |
| 008F04 | FLOWEN'S SWORD | Sinow Zoa U (Pi) |
| 009003 | DB's SWORD | Dolmdarl U (Pu) |
| 009700 | ZANBA | Sinow Zele U (Sk Bl Or), Sinow Zoa U (Ye) |
| 009800 | RIKA'S CLAW | Delbiter U (Wh) |
| 01024B | ASSIST  BARRIER | caisses VH (Vi Pu Re Or Ye) |
| 010343 | Cure/Paralysis | Dolmolm U (Sk) |
| 030E25 | Amplifier of Yellow | caisses N/U (Pi Re Ye) ; H (Pi Re Or Ye) ; VH (Ye) |
| 030F00 | AddSlot | Dolmdarl N (Bl), Dolmolm N (Vi), caisses N (Ye) ; H (Vi) ; VH (Re Or) ; U (Pu) |

#### Barba Ray (Temple)

| Code | Objet | Source |
|---|---|---|
| 008901 | YAMATO | Barba Ray VH (Vi Gr Bl Pu Pi Or Wh), Barba Ray (segment) VH (Vi Gr Bl Pu Pi Or Wh) |
| 008902 | ASUKA | Barba Ray U (Pi), Barba Ray (segment) U (Pi) |
| 008B02 | RED SCORPIO | Barba Ray U (Or), Barba Ray (segment) U (Or) |

#### Gol Dragon (Vaisseau)

| Code | Objet | Source |
|---|---|---|
| 008902 | ASUKA | Gol Dragon U (Wh) |
| 008B01 | GUILTY LIGHT | Gol Dragon VH (Vi Gr Sk Bl Pu Pi Re Or Wh) |
| 009500 | PARTISAN of LIGHTNING | Gol Dragon U (Pi) |

#### Gal Gryphon (Jungle)

| Code | Objet | Source |
|---|---|---|
| 008901 | YAMATO | Gal Gryphon VH (Ye) |
| 008B02 | RED SCORPIO | Gal Gryphon U (Vi) |
| 008C01 | MAHU | Gal Gryphon VH (Vi Gr Bl Pu Pi Re Or Wh) |
| 030D12 | Gal Gryphon's Wing | Gal Gryphon U (Gr Bl Pu Pi Re Or Ye Wh) |

#### Olga Flow (Fonds marins)

| Code | Objet | Source |
|---|---|---|
| 030E01 | Parasitic gene "Flow" | Olga Flow 2 U (toutes) |

#### Tour (quêtes seulement)

| Code | Objet | Source |
|---|---|---|
| 008C02 | HITOGATA | Del Lily U (Bl Pu Or) |
| 009800 | RIKA'S CLAW | Epsilon U (Sk Pu Pi Wh) |
| 009B00 | NEI'S CLAW | Ill Gill U (Vi) |
| 030E0A | Book of HITOGATA | Del Lily U (Vi) |

## 3. Hors zones

Ces objets ne sont dans aucune table de butin **rare**. Le Photon Drop est un butin ordinaire, présent partout. « Quête » : le script crée cet objet avec un code fixe. « Cité » : le code est
dans le script, son rôle n'a pas été lu. « Aucune » : rien trouvé, ce qui **ne prouve pas** que l'objet soit introuvable (codes
calculés par une quête, quêtes absentes de newserv, événements). Deux quêtes propres à newserv sont écartées (The Lab, The Construct).

### Armes

| Code | Objet | Source trouvée |
|---|---|---|
| 001501 | BURNING VISIT | combinaison : FLAME VISIT + Photon Booster |
| 002F01 | BLACK KING BAR | combinaison : MONKEY KING BAR + Blue-black stone |
| 004501 | SNOW QUEEN | combinaison : FROZEN SHOOTER + Photon Booster |
| 004E01 | IRON FAUST | combinaison : PANZER FAUST + Photon Booster |
| 006D01 | POWER MASER | combinaison : MASER BEAM + Photon Booster |
| 008903 | SANGE & YASHA | combinaison : YASHA + SANGE ; combinaison : SANGE + YASHA |
| 008C03 | DANCING HITOGATA | combinaison : HITOGATA + Book of HITOGATA |
| 008E00 | S-BERILL'S HANDS #0 | aucune |
| 008E01 | S-BERILL'S HANDS #1 | combinaison : S-BERILL'S HANDS #0 + Berill Photon |
| 009100 | GI GUE BAZOOKA | aucune |
| 009600 | GAL WIND | aucune |
| 009C00 | RAINBOW BATON | combinaison : Slicer / Spinner / Cutter / Sawcer / Diska + Magic Stone "Iritista" |
| 009D00 | DARK FLOW | combinaison : Sword / Gigush / Breaker / Claymore / Calibur + Parasitic gene "Flow" |
| 009E00 | DARK METEOR | combinaison : Shot / Spread / Cannon / Launcher / Arms + Parasitic gene "Flow" |
| 009F00 | DARK BRIDGE | combinaison : Rod / Pole / Pillar / Striker + Parasitic gene "Flow" |
| 00A000 | G-ASSASSIN'S SABERS | aucune |
| 00A100 | RAPPY'S FAN | aucune |
| 00A200 | BOOMA'S CLAW | aucune |
| 00A201 | GOBOOMA'S CLAW | aucune |
| 00A202 | GIGOBOOMA'S CLAW | aucune |
| 00A400 | AMORE ROSE | cadeau : Easter Egg (7/100) ; portée en 412 (00051A) |

### Boucliers et unités

| Code | Objet | Source trouvée |
|---|---|---|
| 01023A | RESTA MERGE | combinaison : RECOVERY BARRIER + Amplifier of Resta |
| 01023B | ANTI MERGE | combinaison : RECOVERY BARRIER + Amplifier of Anti |
| 01023C | SHIFTA MERGE | combinaison : ASSIST  BARRIER + Amplifier of Shifta |
| 01023D | DEBAND MERGE | combinaison : ASSIST  BARRIER + Amplifier of Deband |
| 01023E | FOIE MERGE | combinaison : RED BARRIER + Amplifier of Foie |
| 01023F | GIFOIE MERGE | combinaison : RED BARRIER + Amplifier of Gifoie |
| 010240 | RAFOIE MERGE | combinaison : RED BARRIER + Amplifier of Rafoie |
| 010241 | RED MERGE | combinaison : RED BARRIER + Amplifier of Red |
| 010242 | BARTA MERGE | combinaison : BLUE BARRIER + Amplifier of Barta |
| 010243 | GIBARTA MERGE | combinaison : BLUE BARRIER + Amplifier of Gibarta |
| 010244 | RABARTA MERGE | combinaison : BLUE BARRIER + Amplifier of Rabarta |
| 010245 | BLUE MERGE | combinaison : BLUE BARRIER + Amplifier of Blue |
| 010246 | ZONDE MERGE | combinaison : YELLOW BARRIER + Amplifier of Zonde |
| 010247 | GIZONDE MERGE | combinaison : YELLOW BARRIER + Amplifier of Gizonde |
| 010248 | RAZONDE MERGE | combinaison : YELLOW BARRIER + Amplifier of Razonde |
| 010249 | YELLOW MERGE | combinaison : YELLOW BARRIER + Amplifier of Yellow |
| 01024F | WEAPONS GOLD SHIELD | aucune |
| 010250 | BLACK GEAR | aucune |
| 010251 | WORKS GUARD | quête : Respective Tomorrow |
| 010252 | RAGOL RING | quête : Seat of the Heart |
| 010283 | WEAPONS SILVER SHIELD | aucune |
| 010284 | WEAPONS COPPER SHIELD | aucune |

### Mags

| Code | Objet | Source trouvée |
|---|---|---|
| 023900 | Deva | évolution de mag (niveau 100 et plus) |
| 023A00 | Rati | évolution de mag (niveau 100 et plus) |
| 023B00 | Savitri | évolution de mag (niveau 100 et plus) |
| 023C00 | Rukmin | évolution de mag (niveau 100 et plus) |
| 023D00 | Pushan | évolution de mag (niveau 100 et plus) |
| 023E00 | Diwari | évolution de mag (niveau 100 et plus) |
| 023F00 | Sato | évolution de mag (niveau 100 et plus) |
| 024000 | Bhima | évolution de mag (niveau 100 et plus) |
| 024100 | Nidra | évolution de mag (niveau 100 et plus) |

### Outils

| Code | Objet | Source trouvée |
|---|---|---|
| 030E00 | Berill Photon | cité dans Gallon's Shop, Today's Rate |
| 030E03 | Blue-black stone | cité dans Gallon's Shop, Today's Rate |
| 030E05 | Magic Water | cité dans Gallon's Shop, Today's Rate |
| 030E06 | Parasitic cell Type D | cité dans Gallon's Shop |
| 030E07 | magic rock "Heart Key" | quête : Famitsu -Maximum Attack- ; quête : White Day ; portée en 412 (030E6A) |
| 030E0B | Heart of Chu Chu | cadeau : Jack-O'-Lantern (13/100) |
| 030E0D | Heart of Angel | cadeau : Christmas Present (15/100) |
| 030E0E | Heart of Devil | cadeau : Christmas Present (15/100) |
| 030E0F | Kit of Hamburger | cadeau : Christmas Present (15/100) |
| 030E10 | Panther's Spirit | cadeau : Christmas Present (15/100) |
| 030E11 | Kit of MARK3 | cadeau : Christmas Present (15/100) |
| 030E12 | Kit of MASTER SYSTEM | cadeau : Christmas Present (10/100) |
| 030E13 | Kit of GENESIS | cadeau : Christmas Present (7/100) |
| 030E14 | Kit of SEGA SATURN | cadeau : Christmas Present (5/100) |
| 030E15 | Kit of DREAMCAST | cadeau : Christmas Present (3/100) |
| 030E26 | Heart of KAPU KAPU | cadeau : Jack-O'-Lantern (13/100) |
| 030E27 | Photon Booster | cité dans Gallon's Shop |
| 031000 | Photon Drop | butin ordinaire de toutes les zones (classe d’outil 0x1A : 0,15 % N, 0,2 % H, 0,5 % VH, 0,8 % U des outils tirés) ; quête : AOL CUP -Sunset Base- |
| 031001 | Photon Sphere | quête : Beach Laughter |
| 031002 | Photon Crystal | aucune |
| 031300 | Present | aucune |
| 031400 | Chocolate | quête : Gallon's Shop |
| 031401 | Candy | quête : The Principal's Gift |
| 031402 | Cake | quête : Pioneer Halloween |
| 031403 | Silver Badge | aucune |
| 031404 | Gold Badge | aucune |
| 031405 | Crystal Badge | aucune |
| 031406 | Iron Badge | aucune |
| 031407 | Aluminum Badge | aucune |
| 031408 | Leather Badge | aucune |
| 031409 | Bone Badge | aucune |
| 03140A | Bouquet | aucune |
| 03140B | Decoction | aucune |
| 031600 | DISK Vol.1 | quête : Gallon's Shop |
| 031601 | DISK Vol.2 | aucune |
| 031602 | DISK Vol.3 | aucune |
| 031603 | DISK Vol.4 | aucune |
| 031604 | DISK Vol.5 | aucune |
| 031605 | DISK Vol.6 | quête : Singing by the beach |
| 031606 | DISK Vol.7 | aucune |
| 031700 | Hunters Report | aucune |
| 031701 | Hunters Report | aucune |
| 031702 | Hunters Report | aucune |
| 031703 | Hunters Report | aucune |
| 031704 | Hunters Report | aucune |

**Rang S** (00A5 à 00A9) : les quêtes ont une instruction à part, `give_s_rank_weapon`. **Anneaux** (010253 à 010282) : trois quêtes trouvées, 010259 (Beach Laughter), 01026C (Towards the Future), 010275 (Labyrinthine Trial).

Objets du §2 qui ont aussi une autre source :

| Code | Objet | Autre source |
|---|---|---|
| 008900 | MUSASHI | quête : 7-5:Isle of Mutants |
| 008901 | YAMATO | quête : 7-5:Isle of Mutants |
| 008B00 | PHOTON LAUNCHER | quête : 7-5:Isle of Mutants |
| 008B01 | GUILTY LIGHT | quête : 7-5:Isle of Mutants |
| 008C01 | MAHU | quête : 7-5:Isle of Mutants |
| 01024B | ASSIST  BARRIER | quête : Gallon's Shop |
| 030E08 | magic rock "Moola" | quête : Famitsu -Maximum Attack- |
| 030E09 | Star Amplifier | quête : Famitsu -Maximum Attack- |
| 030E1A | Amplifier of Foie | quête : Central Dome Fire Swirl |
| 031500 | Christmas Present | quête : Pioneer Christmas |
| 031502 | Jack-O'-Lantern | quête : Pioneer Halloween |

## 4. Où ils sont dans le code GC

Adresses de `PsoV3.dol`, version **européenne** (GPOP8P). Les versions américaine et japonaise ont d'autres adresses.
Noms : ceux de `analysis/gc-functions.tsv`, quand il y en a un.

### 4.1 Le chemin commun

| Étape | Adresse |
|---|---|
| Création d'après le code de l'objet | 8010561C `item_create_from_item_data` |
| Table par classe (arme, armure, mag, outil, argent) | 8049F368, 5 entrées |
| Armes : choix par groupe (octet 1) | 801211E8, table 8049EFD8 (0xAA entrées) : entrée du groupe = 8049EFD8 + 4 × groupe |
| Armures, boucliers, unités | 801056D0, fabriques 80117E38, 801189A8, 80119134 |
| Mags | 80113CAC |
| Outils : choix par sous-type | 801045FC, table 8049F280 (0x18 entrées) |
| Fiche d'un mag | 8011CE30 |
| Recherche d'une combinaison | 8011C290 (table à la racine + 0x44 d'`ItemPMT`) |
| Table des cadeaux | 8011C1D8 (racine + 0x50) |
| Évolution des mags : contrôle, puis formes nouvelles | 801126A8, 80111B5C |

### 4.2 Lire les tables ci-dessous

- **Fiche** : position dans `ItemPMT.prs` **décompressé** (hexadécimal). **Id** : indice du nom (collection 0) et de la description
  (collection 1) dans `TextEnglish.pr2`.
- **Modèle** : indice dans `ItemModel.afs` et, sauf exception notée dans le TSV, dans `ItemTexture.afs`.
- **Fabrique, constructeur, vtable** : le code propre à l'arme ou à l'outil. 8012119C est l'arme ordinaire, sans code à elle ;
  80116644 l'outil ordinaire.
- Boucliers : constructeur 801188C4, vtable 804A05E8. Unités : 8011903C, 804A0730. Mags : 80113BCC, 8049F8F8. Pas de classe propre à
  un objet ; un effet codé par numéro n'a pas été cherché.

### Armes

| Code | Objet | Fiche | Id | Modèle | Fabrique | Constructeur | Vtable |
|---|---|---|---|---|---|---|---|
| 001501 | BURNING VISIT | 3ED4 | 1C4 | 20 | 8012622C | 801261B0 | 804A2CE8 |
| 002F01 | BLACK KING BAR | 430C | 1AA | 46 | 80128440 | 801283F4 | 804A3DA8 |
| 004501 | SNOW QUEEN | 46A4 | 1C5 | 68 | 80126594 | 8012650C | 804A2DE0 |
| 004E01 | IRON FAUST | 4834 | 1C6 | 77 | 80125B1C | 80125A78 | 804A29E4 |
| 005601 | FATSIA | 499C | 1AB | 85 | 8012119C | 80120F28 | 804A0B48 |
| 006D01 | POWER MASER | 4D5C | 1C3 | 108 | 80127F44 | 80127EFC | 804A3AC0 |
| 008900 | MUSASHI | 903C | 17F | 170 | 802D4950 | 802D4908 | 804E2B00 |
| 008901 | YAMATO | 9064 | 180 | 171 | 802D4950 | 802D4908 | 804E2B00 |
| 008902 | ASUKA | 908C | 181 | 172 | 802D4950 | 802D4908 | 804E2B00 |
| 008903 | SANGE & YASHA | 90B4 | 1AC | 198 | 802D4950 | 802D4908 | 804E2B00 |
| 008A00 | SANGE | 90DC | 182 | 156 | 8012119C | 80120F28 | 804A0B48 |
| 008A01 | YASHA | 9104 | 183 | 157 | 8012119C | 80120F28 | 804A0B48 |
| 008A02 | KAMUI | 912C | 1AD | 155 | 8012119C | 80120F28 | 804A0B48 |
| 008B00 | PHOTON LAUNCHER | 9154 | 184 | 138 | 802D5C98 | 802D5C48 | 804E3440 |
| 008B01 | GUILTY LIGHT | 917C | 185 | 139 | 802D5C98 | 802D5C48 | 804E3440 |
| 008B02 | RED SCORPIO | 91A4 | 186 | 140 | 802D5C98 | 802D5C48 | 804E3440 |
| 008C00 | TALIS | 91CC | 187 | 151 | 802D56D8 | 802D5250 | 804E2D58 |
| 008C01 | MAHU | 91F4 | 188 | 175 | 802D56D8 | 802D51F4 | 804E2E54 |
| 008C02 | HITOGATA | 921C | 189 | 177 | 802D56D8 | 802D5198 | 804E3244 |
| 008C03 | DANCING HITOGATA | 9244 | 1AE | 177 | 802D56D8 | 802D50F0 | 804E3148 |
| 008D00 | NUG2000-BAZOOKA | 926C | 18A | 141 | 803077BC | 80307774 | 804E8100 |
| 008E00 | S-BERILL'S HANDS #0 | 9294 | 18B | 173 | 80306BD8 | 80306B5C | 804E7FB0 |
| 008E01 | S-BERILL'S HANDS #1 | 92BC | 1AF | 173 | 80306BD8 | 80306B5C | 804E7FB0 |
| 008F00 | FLOWEN'S SWORD | 92E4 | 18C | 158 | 8012F650 | 8012F5B4 | 804A6778 |
| 008F01 | FLOWEN'S SWORD | 930C | 18D | 158 | 8012F650 | 8012F5B4 | 804A6778 |
| 008F02 | FLOWEN'S SWORD | 9334 | 18E | 158 | 8012F650 | 8012F5B4 | 804A6778 |
| 008F03 | FLOWEN'S SWORD | 935C | 18F | 158 | 8012F650 | 8012F5B4 | 804A6778 |
| 008F04 | FLOWEN'S SWORD | 9384 | 190 | 158 | 8012F650 | 8012F5B4 | 804A6778 |
| 008F05 | FLOWEN'S SWORD | 93AC | 191 | 158 | 8012F650 | 8012F5B4 | 804A6778 |
| 008F06 | FLOWEN'S SWORD | 93D4 | 192 | 158 | 8012F650 | 8012F5B4 | 804A6778 |
| 008F07 | FLOWEN'S SWORD | 93FC | 193 | 158 | 8012F650 | 8012F5B4 | 804A6778 |
| 008F08 | FLOWEN'S SWORD | 9424 | 194 | 158 | 8012F650 | 8012F5B4 | 804A6778 |
| 009000 | DB's SWORD | 944C | 195 | 153 | 8012CE4C | 8012CDF4 | 804A59D0 |
| 009001 | DB's SWORD | 9474 | 196 | 153 | 8012CE4C | 8012CDF4 | 804A59D0 |
| 009002 | DB's SWORD | 949C | 197 | 153 | 8012CE4C | 8012CDF4 | 804A59D0 |
| 009003 | DB's SWORD | 94C4 | 198 | 153 | 8012CE4C | 8012CDF4 | 804A59D0 |
| 009004 | DB's SWORD | 94EC | 199 | 153 | 8012CE4C | 8012CDF4 | 804A59D0 |
| 009005 | DB's SWORD | 9514 | 19A | 153 | 8012CE4C | 8012CDF4 | 804A59D0 |
| 009006 | DB's SWORD | 953C | 19B | 153 | 8012CE4C | 8012CDF4 | 804A59D0 |
| 009007 | DB's SWORD | 9564 | 19C | 153 | 8012CE4C | 8012CDF4 | 804A59D0 |
| 009008 | DB's SWORD | 958C | 19D | 153 | 8012CE4C | 8012CDF4 | 804A59D0 |
| 009100 | GI GUE BAZOOKA | 95B4 | 19E | 174 | 8034EBAC | 8034EB48 | 804F18D8 |
| 009200 | GUARDIANNA | 95DC | 19F | 176 | 8032CF98 | 8032CF50 | 804EEB00 |
| 009300 | VIRIDIA CARD | 9604 | 1A0 | 178 | 802D56D8 | 802D4D2C | 804E2F50 |
| 009301 | GREENILL CARD | 962C | 1A1 | 178 | 802D56D8 | 802D4D2C | 804E2F50 |
| 009302 | SKYLY CARD | 9654 | 1A2 | 178 | 802D56D8 | 802D4D2C | 804E2F50 |
| 009303 | BLUEFULL CARD | 967C | 1A3 | 178 | 802D56D8 | 802D4D2C | 804E2F50 |
| 009304 | PURPLENUM CARD | 96A4 | 1A4 | 178 | 802D56D8 | 802D4D2C | 804E2F50 |
| 009305 | PINKAL CARD | 96CC | 1A5 | 178 | 802D56D8 | 802D4D2C | 804E2F50 |
| 009306 | REDRIA CARD | 96F4 | 1A6 | 178 | 802D56D8 | 802D4D2C | 804E2F50 |
| 009307 | ORAN CARD | 971C | 1A7 | 178 | 802D56D8 | 802D4D2C | 804E2F50 |
| 009308 | YELLOWBOZE CARD | 9744 | 1A8 | 178 | 802D56D8 | 802D4D2C | 804E2F50 |
| 009309 | WHITILL CARD | 976C | 1A9 | 178 | 802D56D8 | 802D4D2C | 804E2F50 |
| 009400 | MORNING GLORY | 9794 | 1B0 | 188 | 80325FB0 | 80325F54 | 804EE078 |
| 009500 | PARTISAN of LIGHTNING | 97BC | 1B1 | 181 | 803263F4 | 803263B0 | 804EE268 |
| 009600 | GAL WIND | 97E4 | 1B2 | 194 | 802D56D8 | 802D4B10 | 804E2BF8 |
| 009700 | ZANBA | 980C | 1B3 | 180 | 8012119C | 80120F28 | 804A0B48 |
| 009800 | RIKA'S CLAW | 9834 | 1B4 | 192 | 8034E5A0 | 8034E550 | 804F16E8 |
| 009900 | ANGEL HARP | 985C | 1B5 | 190 | 803259C4 | 8032597C | 804EDD90 |
| 009A00 | DEMOLITION COMET | 9884 | 1B6 | 182 | 80326250 | 80326204 | 804EE170 |
| 009B00 | NEI'S CLAW | 98AC | 1B7 | 193 | 8034EDEC | 8034ED94 | 804F19D0 |
| 009C00 | RAINBOW BATON | 98D4 | 1B8 | 191 | 803258CC | 80325884 | 804EDC98 |
| 009D00 | DARK FLOW | 98FC | 1B9 | 179 | 80326644 | 803265FC | 804EE360 |
| 009E00 | DARK METEOR | 9924 | 1BA | 197 | 80356EC8 | 80356E6C | 804F2380 |
| 009F00 | DARK BRIDGE | 994C | 1BB | 189 | 80325C30 | 80325BE4 | 804EDE88 |
| 00A000 | G-ASSASSIN'S SABERS | 9974 | 1BC | 187 | 80325E88 | 80325E34 | 804EDF80 |
| 00A100 | RAPPY'S FAN | 999C | 1BD | 196 | 8034E80C | 8034E7B8 | 804F17E0 |
| 00A200 | BOOMA'S CLAW | 99C4 | 1BE | 184 | 8012119C | 80120F28 | 804A0B48 |
| 00A201 | GOBOOMA'S CLAW | 99EC | 1BF | 185 | 8012119C | 80120F28 | 804A0B48 |
| 00A202 | GIGOBOOMA'S CLAW | 9A14 | 1C0 | 186 | 8012119C | 80120F28 | 804A0B48 |
| 00A300 | RUBY BULLET | 9A3C | 1C1 | 183 | 8035C8DC | 8035C890 | 804F2DA0 |
| 00A400 | AMORE ROSE | 9A64 | 1C2 | 195 | 802D56D8 | 802D4BB0 | 804E304C |
| 00A500 à 10 | SWORDS (rang S, 17 variantes) | 9A8C à 9D0C | 1C7 à 1C7 | 172 | 801284E0 | 80128498 | 804A3EA0 |
| 00A600 à 10 | LAUNCHER (rang S, 17 variantes) | 9D34 à 9FB4 | 1C8 à 1C8 | 138 | 80362750 | 80362700 | 804F37B8 |
| 00A700 à 10 | CARDS (rang S, 17 variantes) | 9FDC à A25C | 1C9 à 1C9 | 151 | 803624E4 | 80362494 | 804F36B8 |
| 00A800 à 10 | KNUCKLE (rang S, 17 variantes) | A284 à A504 | 1CA à 1CA | - | 8036212C | 803620F0 | 804F35B8 |
| 00A900 à 10 | AXE (rang S, 17 variantes) | A52C à A7AC | 1CB à 1CB | 31 | 8012AB8C | 8012AA5C | 804A4DC8 |

### Boucliers et unités

| Code | Objet | Fiche | Id | Modèle |
|---|---|---|---|---|
| 01023A | RESTA MERGE | 0698 | 264 | 30 |
| 01023B | ANTI MERGE | 06B4 | 265 | 31 |
| 01023C | SHIFTA MERGE | 06D0 | 266 | 35 |
| 01023D | DEBAND MERGE | 06EC | 267 | 36 |
| 01023E | FOIE MERGE | 0708 | 268 | 32 |
| 01023F | GIFOIE MERGE | 0724 | 269 | 32 |
| 010240 | RAFOIE MERGE | 0740 | 26A | 32 |
| 010241 | RED MERGE | 075C | 26B | 32 |
| 010242 | BARTA MERGE | 0778 | 26C | 34 |
| 010243 | GIBARTA MERGE | 0794 | 26D | 34 |
| 010244 | RABARTA MERGE | 07B0 | 26E | 34 |
| 010245 | BLUE MERGE | 07CC | 26F | 34 |
| 010246 | ZONDE MERGE | 07E8 | 270 | 33 |
| 010247 | GIZONDE MERGE | 0804 | 271 | 33 |
| 010248 | RAZONDE MERGE | 0820 | 272 | 33 |
| 010249 | YELLOW MERGE | 083C | 273 | 33 |
| 01024A | RECOVERY BARRIER | 0858 | 274 | - |
| 01024B | ASSIST  BARRIER | 0874 | 275 | - |
| 01024C | RED BARRIER | 0890 | 276 | - |
| 01024D | BLUE BARRIER | 08AC | 277 | - |
| 01024E | YELLOW BARRIER | 08C8 | 278 | - |
| 01024F | WEAPONS GOLD SHIELD | 08E4 | 279 | 19 |
| 010250 | BLACK GEAR | 0900 | 27A | 20 |
| 010251 | WORKS GUARD | 091C | 27B | 21 |
| 010252 | RAGOL RING | 0938 | 27C | 27 |
| 010283 | WEAPONS SILVER SHIELD | 0E94 | 2AD | 28 |
| 010284 | WEAPONS COPPER SHIELD | 0EB0 | 2AE | 29 |
| 010342 | Cure/Poison | 18F0 | 2F1 | - |
| 010343 | Cure/Paralysis | 1900 | 2F2 | - |
| 010344 | Cure/Slow | 1910 | 2F3 | - |
| 010345 | Cure/Confuse | 1920 | 2F4 | - |
| 010346 | Cure/Freeze | 1930 | 2F5 | - |
| 010347 | Cure/Shock | 1940 | 2F6 | - |
| 010253 à 82 | RING, 6 couleurs × 8 | 0954 à 0E78 | 27D à 2AC | 12/13/15/16/17/18 |

### Mags

| Code | Objet | Fiche | Id | Modèle |
|---|---|---|---|---|
| 023900 | Deva | 1EB8 | 336 | 58 |
| 023A00 | Rati | 1ED0 | 337 | 59 |
| 023B00 | Savitri | 1EE8 | 338 | 60 |
| 023C00 | Rukmin | 1F00 | 339 | 61 |
| 023D00 | Pushan | 1F18 | 33A | 62 |
| 023E00 | Diwari | 1F30 | 33B | 63 |
| 023F00 | Sato | 1F48 | 33C | 64 |
| 024000 | Bhima | 1F60 | 33D | 65 |
| 024100 | Nidra | 1F78 | 33E | 66 |

### Outils

| Code | Objet | Fiche | Id | Fabrique | Constructeur | Vtable |
|---|---|---|---|---|---|---|
| 030D0C | Gi Gue's body | 246C | 043 | 80116644 | 80116588 | 8049FB18 |
| 030D0D | Sinow Berill's Arms | 2480 | 044 | 80116644 | 80116588 | 8049FB18 |
| 030D0E | Grass Assassin's Arms | 2494 | 045 | 80116644 | 80116588 | 8049FB18 |
| 030D0F | Booma's Right Arm | 24A8 | 046 | 80116644 | 80116588 | 8049FB18 |
| 030D10 | Gobooma's Right Arm | 24BC | 047 | 80116644 | 80116588 | 8049FB18 |
| 030D11 | Gigobooma's Right Arm | 24D0 | 048 | 80116644 | 80116588 | 8049FB18 |
| 030D12 | Gal Gryphon's Wing | 24E4 | 049 | 80116644 | 80116588 | 8049FB18 |
| 030D13 | Rappy's Wing | 24F8 | 04A | 80116644 | 80116588 | 8049FB18 |
| 030E00 | Berill Photon | 250C | 04B | 80116644 | 80116588 | 8049FB18 |
| 030E01 | Parasitic gene "Flow" | 2520 | 04C | 80116644 | 80116588 | 8049FB18 |
| 030E02 | Magic Stone "Iritista" | 2534 | 04D | 80116644 | 80116588 | 8049FB18 |
| 030E03 | Blue-black stone | 2548 | 04E | 80116644 | 80116588 | 8049FB18 |
| 030E04 | Syncesta | 255C | 04F | 80116644 | 80116588 | 8049FB18 |
| 030E05 | Magic Water | 2570 | 050 | 80116644 | 80116588 | 8049FB18 |
| 030E06 | Parasitic cell Type D | 2584 | 051 | 80116644 | 80116588 | 8049FB18 |
| 030E07 | magic rock "Heart Key" | 2598 | 052 | 80116644 | 80116588 | 8049FB18 |
| 030E08 | magic rock "Moola" | 25AC | 053 | 80116644 | 80116588 | 8049FB18 |
| 030E09 | Star Amplifier | 25C0 | 054 | 80116644 | 80116588 | 8049FB18 |
| 030E0A | Book of HITOGATA | 25D4 | 055 | 80116644 | 80116588 | 8049FB18 |
| 030E0B | Heart of Chu Chu | 25E8 | 056 | 80116644 | 80116588 | 8049FB18 |
| 030E0C | Parts of EGG BLASTER | 25FC | 057 | 80116644 | 80116588 | 8049FB18 |
| 030E0D | Heart of Angel | 2610 | 058 | 80116644 | 80116588 | 8049FB18 |
| 030E0E | Heart of Devil | 2624 | 059 | 80116644 | 80116588 | 8049FB18 |
| 030E0F | Kit of Hamburger | 2638 | 05A | 80116644 | 80116588 | 8049FB18 |
| 030E10 | Panther's Spirit | 264C | 05B | 80116644 | 80116588 | 8049FB18 |
| 030E11 | Kit of MARK3 | 2660 | 05C | 80116644 | 80116588 | 8049FB18 |
| 030E12 | Kit of MASTER SYSTEM | 2674 | 05D | 80116644 | 80116588 | 8049FB18 |
| 030E13 | Kit of GENESIS | 2688 | 05E | 80116644 | 80116588 | 8049FB18 |
| 030E14 | Kit of SEGA SATURN | 269C | 05F | 80116644 | 80116588 | 8049FB18 |
| 030E15 | Kit of DREAMCAST | 26B0 | 060 | 80116644 | 80116588 | 8049FB18 |
| 030E16 | Amplifier of Resta | 26C4 | 061 | 80116644 | 80116588 | 8049FB18 |
| 030E17 | Amplifier of Anti | 26D8 | 062 | 80116644 | 80116588 | 8049FB18 |
| 030E18 | Amplifier of Shifta | 26EC | 063 | 80116644 | 80116588 | 8049FB18 |
| 030E19 | Amplifier of Deband | 2700 | 064 | 80116644 | 80116588 | 8049FB18 |
| 030E1A | Amplifier of Foie | 2714 | 065 | 80116644 | 80116588 | 8049FB18 |
| 030E1B | Amplifier of Gifoie | 2728 | 066 | 80116644 | 80116588 | 8049FB18 |
| 030E1C | Amplifier of Rafoie | 273C | 067 | 80116644 | 80116588 | 8049FB18 |
| 030E1D | Amplifier of Barta | 2750 | 068 | 80116644 | 80116588 | 8049FB18 |
| 030E1E | Amplifier of Gibarta | 2764 | 069 | 80116644 | 80116588 | 8049FB18 |
| 030E1F | Amplifier of Rabarta | 2778 | 06A | 80116644 | 80116588 | 8049FB18 |
| 030E20 | Amplifier of Zonde | 278C | 06B | 80116644 | 80116588 | 8049FB18 |
| 030E21 | Amplifier of Gizonde | 27A0 | 06C | 80116644 | 80116588 | 8049FB18 |
| 030E22 | Amplifier of Razonde | 27B4 | 06D | 80116644 | 80116588 | 8049FB18 |
| 030E23 | Amplifier of Red | 27C8 | 06E | 80116644 | 80116588 | 8049FB18 |
| 030E24 | Amplifier of Blue | 27DC | 06F | 80116644 | 80116588 | 8049FB18 |
| 030E25 | Amplifier of Yellow | 27F0 | 070 | 80116644 | 80116588 | 8049FB18 |
| 030E26 | Heart of KAPU KAPU | 2804 | 071 | 80116644 | 80116588 | 8049FB18 |
| 030E27 | Photon Booster | 2818 | 076 | 80116644 | 80116588 | 8049FB18 |
| 030F00 | AddSlot | 282C | 072 | 80305E3C | 80305E00 | 804E7EB0 |
| 031000 | Photon Drop | 2840 | 073 | 80116644 | 80116588 | 8049FB18 |
| 031001 | Photon Sphere | 2854 | 074 | 80116644 | 80116588 | 8049FB18 |
| 031002 | Photon Crystal | 2868 | 075 | 80116644 | 80116588 | 8049FB18 |
| 031300 | Present | 2A48 | 077 | 80116644 | 80116588 | 8049FB18 |
| 031400 | Chocolate | 2A5C | 078 | 80352808 | 803527CC | 804F2004 |
| 031401 | Candy | 2A70 | 079 | 80352808 | 803527CC | 804F2004 |
| 031402 | Cake | 2A84 | 07A | 80352808 | 803527CC | 804F2004 |
| 031403 | Silver Badge | 2A98 | 07C | 80352808 | 803527CC | 804F2004 |
| 031404 | Gold Badge | 2AAC | 07D | 80352808 | 803527CC | 804F2004 |
| 031405 | Crystal Badge | 2AC0 | 07E | 80352808 | 803527CC | 804F2004 |
| 031406 | Iron Badge | 2AD4 | 07F | 80352808 | 803527CC | 804F2004 |
| 031407 | Aluminum Badge | 2AE8 | 080 | 80352808 | 803527CC | 804F2004 |
| 031408 | Leather Badge | 2AFC | 081 | 80352808 | 803527CC | 804F2004 |
| 031409 | Bone Badge | 2B10 | 082 | 80352808 | 803527CC | 804F2004 |
| 03140A | Bouquet | 2B24 | 083 | 80352808 | 803527CC | 804F2004 |
| 03140B | Decoction | 2B38 | 084 | 80352808 | 803527CC | 804F2004 |
| 031500 | Christmas Present | 2B4C | 085 | 8034F730 | 8034F6E8 | 804F1B20 |
| 031501 | Easter Egg | 2B60 | 086 | 8034F730 | 8034F6E8 | 804F1B20 |
| 031502 | Jack-O'-Lantern | 2B74 | 087 | 8034F730 | 8034F6E8 | 804F1B20 |
| 031600 | DISK Vol.1 | 2B88 | 088 | 8034F9B8 | 8034F97C | 804F1C0C |
| 031601 | DISK Vol.2 | 2B9C | 089 | 8034F9B8 | 8034F97C | 804F1C0C |
| 031602 | DISK Vol.3 | 2BB0 | 08A | 8034F9B8 | 8034F97C | 804F1C0C |
| 031603 | DISK Vol.4 | 2BC4 | 08B | 8034F9B8 | 8034F97C | 804F1C0C |
| 031604 | DISK Vol.5 | 2BD8 | 08C | 8034F9B8 | 8034F97C | 804F1C0C |
| 031605 | DISK Vol.6 | 2BEC | 08D | 8034F9B8 | 8034F97C | 804F1C0C |
| 031606 | DISK Vol.7 | 2C00 | 08E | 8034F9B8 | 8034F97C | 804F1C0C |
| 031700 | Hunters Report | 2C14 | 08F | 80351F54 | 80351F0C | 804F1EC8 |
| 031701 | Hunters Report | 2C28 | 090 | 80351F54 | 80351F0C | 804F1EC8 |
| 031702 | Hunters Report | 2C3C | 091 | 80351F54 | 80351F0C | 804F1EC8 |
| 031703 | Hunters Report | 2C50 | 092 | 80351F54 | 80351F0C | 804F1EC8 |
| 031704 | Hunters Report | 2C64 | 093 | 80351F54 | 80351F0C | 804F1EC8 |

## 5. Ce que cela veut dire pour un portage

- **Sans classe propre** (fabrique 8012119C, boucliers, badges, pièces) : des données à convertir, plus le comportement du genre.
- **Avec une classe propre** : du code à réécrire, ou un genre de remplacement.
- MUSASHI, YAMATO, ASUKA et SANGE & YASHA partagent une seule classe (804E2B00) : un travail pour quatre armes.
- FLOWEN'S SWORD et DB's SWORD prennent la classe de Sword et de Saber (fabriques des groupes 2 et 1) : des données suffisent.
- Les objets de combinaison n'ont d'intérêt qu'avec la table des combinaisons, absente de la Ver.2.
