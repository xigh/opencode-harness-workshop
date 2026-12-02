# mcp2 : cinq programmes, vingt-sept étapes, une note à chaque étape

Le même but que `mcp/`, en petites étapes. Pour chacune : un prompt pour OpenCode, puis un vérificateur écrit d'avance, en Python standard, **sans aucun modèle**. Même programme, mêmes contrôles, même résultat.

| Programme | Étapes | Ce qu'il fait | Contrôles |
|---|---|---|---|
| `serveur.py` | 5 | le serveur MCP : trois outils, un jeton fixe | 80 |
| `client.py` | 6 | le client MCP | 67 |
| `autorisation.py` | 6 | le serveur d'autorisation : comptes, connexion, jetons | 113 |
| `serveur_auth.py` | 5 | le serveur MCP qui vérifie chaque jeton et les droits de chacun | 82 |
| `client_auth.py` | 5 | le client qui se connecte (personne ou compte de service) | 74 |
| `ensemble` | 2 | les vrais programmes entre eux | 15 |

`serveur_auth.py` part de `serveur.py` fini, `client_auth.py` de `client.py` fini. Les trois autres sont indépendants : on peut se les partager.

Il faut OpenCode 2, Python 3.11 ou plus récent, un modèle compatible OpenAI. Aucun paquet à installer.

## Préparer

```bash
git clone https://github.com/xigh/opencode-harness-workshop
cd opencode-harness-workshop/mcp2
cp -R depart ~/mcp2-essai
export MODELE_URL=https://api.scaleway.ai/v1   OPENCODE_CLE=…
cp ~/mcp2-essai/opencode-scaleway.json ~/mcp2-essai/opencode.json    # pour Scaleway ; llama-server : ne rien faire
```

PowerShell : `Copy-Item -Recurse depart $HOME\mcp2-essai`, `$env:MODELE_URL = "…"`, `$env:OPENCODE_CLE = "…"` ; `py -3` à la place de `python3`.

## Une étape, à la main

1. Dans le dossier de travail, `opencode`, session neuve (`/new`) : `Lis prompts/serveur-1.md, puis fais exactement ce qu'il demande.`
2. Depuis `mcp2` : `python3 verifier/verifier.py serveur 1 ~/mcp2-essai`
3. Tout est « ok » : étape suivante. Sinon, session neuve : `Lis prompts/corriger.md, puis fais exactement ce qu'il demande.` puis de nouveau le point 2.

Le vérificateur écrit `rapport.md` dans le dossier de travail : les huit premiers échecs, la requête envoyée, ce qui était attendu, ce qui a été reçu, la trace Python s'il y en a une. `corriger.md` le fait lire à OpenCode.

## Toutes les étapes d'un programme, sans y toucher

```bash
python3 jouer.py ~/mcp2-essai serveur          # les étapes 1 à 5
python3 jouer.py ~/mcp2-essai client 3         # à partir de la 3
python3 jouer.py ~/mcp2-essai autorisation 2 2 # la 2 seulement
```

Il corrige tant que la note monte, annule une correction qui la fait baisser ; il s'arrête après trois corrections de suite sans progrès, dix en tout. Dans `~/mcp2-essai-journal/` : la sortie complète d'OpenCode, la note et le programme après chaque session.

## Ce qu'on mesure

- `verifier.py PROGRAMME N DOSSIER` rejoue les étapes 1 à N : une régression se voit tout de suite. Code de sortie 0 si tout passe, 1 sinon, 2 si l'appel est faux : utilisable dans une chaîne d'intégration.
- `mesures.csv`, à côté du dossier de travail, reçoit une ligne par mesure : date, programme, étape, contrôles réussis sur l'étape et au total, durée. C'est l'historique à montrer.
- Si un programme ne démarre plus, les étapes suivantes comptent chacune un échec « étape N mesurée » : le total n'est alors pas celui du tableau.
- Les ports sont libres et changent à chaque fois ; les contrôles, leurs noms et leur ordre ne changent pas.

| Vérifié sur le vérificateur lui-même | Résultat |
|---|---|
| Cinq programmes de référence (non publiés) | tous les contrôles passent |
| Cinq passages de suite sur les mêmes programmes | cinq résultats identiques |
| Fautes introduites volontairement, une à la fois | 54 attrapées sur 57 ; les 3 autres ne changent pas le comportement (protection en double ou sans effet) |

## Une nuit d'essai (2 décembre 2026)

OpenCode 2.3.2, Qwen3.8 27B (Q4_K_M, llama.cpp, raisonnement coupé) sur un Mac Studio, sans intervention sur le code. Les consignes ont été précisées pendant la nuit, quand un échec venait d'elles ; les durées sont celles des sessions d'OpenCode.

| Programme | Note | Corrections | Ce qui a coincé |
|---|---|---|---|
| `serveur.py` | 80/80 | 2 | rien de durable |
| `client.py` | 67/67 | 3 | l'ancienne étape 5, trop chargée : coupée en deux, chacune passée du premier coup |
| `serveur_auth.py` | 82/82 | 6 | le chemin de `droits.json`, consigne ambiguë |
| `autorisation.py` | 113/114 | une vingtaine | le blocage après cinq échecs : le compteur expire à l'instant où il est écrit, jamais trouvé |
| `client_auth.py` | étapes 1 à 3 pleines, étape 4 à 62/67 | une quinzaine | rejouer une requête avec le nouveau jeton après un 401 |
| `ensemble` | 15/15 | | a révélé deux défauts que les vérificateurs par programme laissaient passer ; ils y sont maintenant |

Ce qui a le plus aidé : un rapport qui montre la requête envoyée, ce qui était attendu et la trace Python ; une étape qui donne la méthode quand elle est délicate ; annuler une correction qui fait baisser la note.

## Limites

- Non mesuré : l'expiration réelle (code 60 s, jeton 300 s, refresh 8 h), la fin du blocage de 60 s, TLS, la charge.
- Sous Windows, trois mesures sont sautées et le disent : droits 600, liens symboliques sans privilège, Ctrl-C. Essayé sur macOS seulement ; ni Linux ni Windows.
- Le vérificateur est hors du dossier de travail et OpenCode n'a pas le droit d'en sortir. Un modèle qui le lirait pourrait viser la note au lieu de la consigne.
- Une note pleine dit que les contrôles passent, pas que le programme est sans défaut.
- Réglage par défaut : OpenCode peut écrire dans le dossier et contrôler la syntaxe, rien d'autre. Les programmes sont lancés par le vérificateur, avec vos droits : travailler dans une VM, un conteneur ou un compte à part.

Le branchement d'OpenCode sur le résultat et la contre-épreuve OAuth sont dans `AUTHENTIFICATION.md`.

Prompts et vérificateurs écrits par Claude pour l'atelier.
