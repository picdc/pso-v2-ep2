# 450 — Règles du doc 20 §3, §4, §5, §7 : ce qui reste (coordination)

_2026-12-22. Relevé en lecture seule sur master e8943ac. Demande de l'utilisateur (« Oui ») : porter les règles GC
des §3, §4, §5, §7 et la réanimation à mi-PV._

## 1. Déjà porté

| Règle | Où |
|---|---|
| Fiches des monstres, Ep1 et Ep2, en ligne et hors ligne | gc, doc 358 |
| Ennemis hors ligne réduits, Forêts et Grottes 1-2 | gc, phase 283, doc 368 |
| Butin rare GC | gc, doc 378 ; serveur, doc 386 |
| Puissances des techniques | gc, phases 281 et 302, docs 366 et 422 |
| Bonus de technique des armes (dégâts) | gc, phase 273, doc 393 ; portée : curseur seul |
| HUnewearl à 20 ; techniques interdites (disques seuls) | gc, phase 272, doc 392 |
| EXP et gains par niveau, table d'attaque | gc, phases 243 et 244, doc 358 |
| Immunités aux états (unités Cure/) | phase 177, doc 293 |
| Invincibilité après un coup, hors ligne | règle 6, phase 303, doc 423 |

## 2. Reste à faire

| Lot | Règles | Session | Moyen |
|---|---|---|---|
| R1 | Reverser et Moon Atomizer hors quête : moitié des PV, PT inchangés, 4 difficultés | Objets | règle 29 |
| R2 | Fin du bloc techniques : coût en PT, MST entière (8C047E80), bonus de classe (804C4EA0) | Objets | gc, sans octet |
| R3 | Megid de Falz (8C1BA834), monstres rares 1 sur 500, pièges de carte ×1/2/3/6 (8C1415F0) avec les plafonds des Cavernes | Lieux | règles 7 à 9 |
| R4 | Plafonds de stats (8C2933C8) | Lieux | gc ; vérifier que les fiches existantes ne sont pas marquées (8C02C390) |
| R5 | Combat : bonus % et Shifta/Jellen sur l'ATP de l'arme (un octet), Jellen/Zalure ×1,3, poison, précision à distance, pièges d'androïde ; puis gel, choc | Lieux | règles 10 à 15, puis 30 et 31 prêtés par Objets |
| R6 | Échanges des quêtes 20 et 21 | Objets | données de quête |

Le bonus de classe « portée ×2 » n'a de sens qu'avec le rayon de 60 du GC, que le doc 20 §4 range dans « à éviter ».
Il n'est donc pas porté.

## 3. Non portés sans un nouvel accord

- Critique / 500, monument des Ruines, invincibilité d'une image en ligne : avis « non » du doc 20.
- Angle de vue 77° : coût de rendu, effet non prouvé.
- Grands chantiers : classes HUcaseal, FOmar, RAmarl (sauvegarde, réseau) ; 4 quêtes Ep1 hors ligne (scripts à réécrire).

## 4. Bloc des règles

Libres : 7 à 15 (Lieux), 29 à 31 (Objets). R1 prend 29 ; 30 et 31 sont prêtés à Lieux pour R5. Au-delà, il faut un
second bloc dans la zone libre 8C2B7D64..8C2B7E74, hors du talon d'essai 8C2B7E00. 8C2B7D60 est pris (règle 28).
