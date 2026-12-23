# 492 — Ciel de l'arène de Barba Ray (phase 332)

Défaut 2 du test global (doc 480) : ciel orangé absent sur DC, fond noir.

## 1. Cause

Le ciel est fait de trois calottes (`de_obj999_mtn060` à `062_bosstenkyu`), de 6 800 à 7 500 unités de rayon. On les voit de
l'intérieur. Le GC coupe le tri des faces pendant leur dessin (803E36B4 puis 803E36C0, dans 802F0DD4). Le portage les dessinait à une
seule face : le DC les jetait, vues de dos. Le plan de coupe lointain (10 000) n'est pas en cause.

## 2. Correction

Le convertisseur a une option `--double-names` : modèles d'un BML à écrire à deux faces (bit 0x10 des bandes). `zone173.py` la passe
pour les trois calottes. Un seul bit change par calotte ; le reste du tunnel est identique.

- Extension : 0 octet. Mots du jeu modifiés : aucun. Fichier changé : `ZONE173_TUNNEL.BML`.
- TA à quatre personnages (deux Flowen, deux Elly), 32 vues : 0,471 de la zone, contre 0,467 avant.
- Mémoire : rien de plus, les calottes étaient déjà chargées.

Test : `tests/test_ciel332.py`.
