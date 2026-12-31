# 493 — Partie en ligne coupée : ne plus perdre d'objets

## Demande

Coordination, avec l'accord de l'utilisateur. Le patch « No item loss » de newserv n'est ni sur le disque, ni envoyé d'office par le serveur.

1. Vérifier en Flycast strict, sur i7, si une coupure brutale fait perdre des objets, sans puis avec ce patch.
2. L'activer par défaut au meilleur endroit : sur le disque de préférence, si newserv peut l'envoyer en plus sans dommage et si l'ordre avec
   l'extension tient.
3. Faits de newserv seulement, aucune ligne recopiée.

## Critères

- Console éteinte net pendant une partie : à la reconnexion, le sac et les mésètas de la dernière sauvegarde sont là.
- Serveur coupé, retour au titre : rien de perdu, comme avant.
- Avec le patch du serveur en plus : même résultat.
- 0 faute en strict. Nos sauvegardes égales à celles de l'original retouché comme par newserv. Suite complète verte.
- Le serveur ne change pas.
