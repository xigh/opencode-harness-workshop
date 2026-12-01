# Développer un serveur et un client MCP avec OpenCode

Des prompts et une méthode, pas de code : c'est OpenCode qui l'écrit. Linux, macOS ou Windows. Il faut OpenCode 2, Python 3.11 ou plus récent, un modèle compatible OpenAI. Aucun paquet à installer.

La série de démonstration (01, 01b, 02, les corrections, 05, 06) a servi le 30 novembre 2026 avec OpenCode 2.3.2 et Qwen3.8 27B, sur macOS. Les prompts 03, 04 et 11 à 14 ont été ajoutés ensuite et n'ont pas encore été joués ; Linux et Windows non plus. Le 1er décembre, 01 et 02 ont été rejoués sur macOS avec Qwen3.8 27B chez Scaleway : 78 contrôles réussis sur 86, avant relecture et corrections.

## 1. Préparer

```bash
git clone https://github.com/xigh/opencode-harness-workshop
cd opencode-harness-workshop
cp -R mcp/depart ~/mon-mcp && cd ~/mon-mcp       # tout le dossier, avec base/ et opencode.json
export MODELE_URL=https://api.scaleway.ai/v1     # ou http://127.0.0.1:8080/v1
export OPENCODE_CLE=…                            # la clé du modèle
cp opencode-scaleway.json opencode.json          # pour Scaleway ; llama-server : garder opencode.json
opencode --standalone
```

Windows (PowerShell) :

```powershell
git clone https://github.com/xigh/opencode-harness-workshop
Copy-Item -Recurse opencode-harness-workshop\mcp\depart $HOME\mon-mcp; cd $HOME\mon-mcp
$env:MODELE_URL = "https://api.scaleway.ai/v1"
$env:OPENCODE_CLE = "…"
Copy-Item -Force opencode-scaleway.json opencode.json
opencode --standalone
```

Autre modèle ou passerelle : changer l'adresse, puis le nom `qwen3.8-27b` dans `opencode.json`. Les deux fichiers coupent le raisonnement, chacun à sa façon (`chat_template_kwargs` pour llama-server, `reasoning_effort: none` pour Scaleway) : actif, il a coupé deux réponses avant la fin du fichier.

## 2. Jouer la démonstration

Une **session neuve** pour chaque ligne (`/new`), sauf 01b qui continue la session de 01. Dans OpenCode, on tape :

| Étape | Ce qu'on tape | Ce qu'on obtient |
|---|---|---|
| 1 | `Lis prompts/01-serveur.md et fais ce qu'il demande.` | `serveur.py`, `essai_serveur.py` |
| 1 bis, si la réponse a été coupée | `Lis prompts/01b-serveur-reprise.md et fais ce qu'il demande.` | l'essai manquant |
| 2 | `Lis prompts/02-client.md et fais ce qu'il demande.` | `client.py`, `essai_client.py` |
| 3 | `Lis prompts/03-relecture.md et fais ce qu'il demande.` | `corrections.md` : des défauts reproduits, en mots |
| 4 | `Lis prompts/04-corrections.md et fais ce qu'il demande.` | les corrections et leurs essais |

Sans interface : `opencode run "$(cat prompts/01-serveur.md)" < /dev/null` (Linux, macOS ; sans `< /dev/null`, la commande attend) ou `Get-Content -Raw -Encoding UTF8 prompts\01-serveur.md | opencode run` (PowerShell).

Le 30 novembre, avec ses seuls essais, le modèle passait 77 contrôles sur 86 d'une validation écrite à part. `exemple-corrections.md` est la liste des huit défauts trouvés : à lire après votre relecture, pour voir ce qu'elle a manqué, puis à donner à OpenCode à la place de `corrections.md` s'il en reste.

## 3. Le jeton, puis l'essai à la main

Le serveur et le client lisent `MCP_JETON` dans l'environnement. Pendant les étapes 1 à 4, ne pas le définir : les essais fabriquent le leur et le modèle peut lire les variables d'environnement.

Pour l'essai à la main et le branchement, le ranger dans un fichier **hors du dossier où travaille OpenCode** : dans le dossier, le modèle peut l'ouvrir avec `cat` ou `python3`, quoi que dise `AGENTS.md`.

Linux et macOS :

```bash
mkdir -p ~/.config/mcp-demo
(umask 077; echo "MCP_JETON=$(openssl rand -hex 16)" > ~/.config/mcp-demo/env)     # une seule fois

set -a; . ~/.config/mcp-demo/env; set +a      # dans chaque terminal
PORT=8930 BASE=base python3 serveur.py        # terminal 1
python3 client.py outils                      # terminal 2
python3 client.py appeler lire_document '{"nom":"vpn"}'
```

Windows (PowerShell) :

```powershell
New-Item -ItemType Directory -Force "$HOME\.config\mcp-demo" | Out-Null
"MCP_JETON=$([guid]::NewGuid().ToString('N'))" | Set-Content "$HOME\.config\mcp-demo\env"     # une seule fois

# dans chaque fenêtre
$env:MCP_JETON = (Get-Content "$HOME\.config\mcp-demo\env") -replace '^MCP_JETON=', ''
$env:PORT = "8930"; $env:BASE = "base"
py -3 serveur.py            # fenêtre 1
py -3 client.py outils      # fenêtre 2
```

Si le fichier doit rester dans le dossier : `.env` dans `.gitignore`, `chmod 600` et un `.env.example` sans valeur. C'est acceptable pour un jeton jetable sur 127.0.0.1, pas pour la clé d'une application. En production : un coffre ou le gestionnaire de secrets de l'orchestrateur.

## 4. Brancher OpenCode sur le serveur

Dans un **autre dossier**, avec `mcp/brancher/opencode.json` (ou `opencode-scaleway.json` renommé en `opencode.json`) et les mêmes variables `MODELE_URL`, `OPENCODE_CLE`, `MCP_JETON`. Le fichier ne contient que `{env:MCP_JETON}`, jamais la valeur : il reste partageable. Lancer **`opencode --standalone`** : OpenCode 2 passe sinon par un service en arrière-plan, qui a pu démarrer avant que la variable existe, d'où un 401 possible (non essayé avec l'interface).

Tout y est refusé sauf les outils MCP : la réponse ne peut venir que de la base. Copier-coller ensuite le texte de `prompts/05-question.md`, puis celui de `prompts/06-question-sans-reponse.md` : le modèle doit dire qu'il ne sait pas. Le relire, il lui arrive d'ajouter une explication inventée.

## 5. Votre serveur à vous

Repartir d'une copie neuve de `mcp/depart`.

1. Remplir `besoin.md` à la main : la question à résoudre, les appels autorisés, les droits du compte, la documentation de l'API recopiée. Jamais de clé.
2. `Lis prompts/11-mon-serveur-consigne.md et fais ce qu'il demande.` OpenCode écrit `consigne-mon-serveur.md`. **Le relire et répondre à « À trancher »** : c'est l'étape qui décide de la qualité du reste.
3. Session neuve : `Lis prompts/12-mon-serveur.md et fais ce qu'il demande.`
4. Validation à l'aveugle : dans un **second dossier** qui ne contient que `PROTOCOLE.md`, `consigne-mon-serveur.md`, `AGENTS.md`, `opencode.json` et `prompts/`, `Lis prompts/13-validation-a-l-aveugle.md et fais ce qu'il demande.` Puis lancer `python3 valider_mon_serveur.py ~/mon-mcp` soi-même (Windows : `py -3`).
5. Pour chaque échec, regarder d'abord si c'est la validation qui a tort. Les vrais défauts vont dans `corrections.md`, en mots : ce qu'on envoie, ce qu'on obtient, ce qu'il faut. Puis session neuve : `Lis corrections.md, consigne-mon-serveur.md, PROTOCOLE.md et serveur.py. Corrige les défauts un par un, ajoute un essai pour chacun, relance les essais, n'en affaiblis aucun.` Revenir au point 4.
6. Pour un client : `Lis prompts/14-client-seul.md et fais ce qu'il demande.` Un client conforme marche avec tout serveur qui suit `PROTOCOLE.md`.
7. Brancher (partie 4), d'abord sur l'application simulée, puis sur la vraie avec un compte en lecture seule.

## La méthode, en bref

- **La consigne vit dans un fichier**, pas dans la conversation : on la relit, on la versionne, on la rejoue.
- **Une étape, une session neuve**, des entrées et des sorties nommées.
- **Donner le protocole** (`PROTOCOLE.md`) au lieu de compter sur la mémoire du modèle.
- **Celui qui écrit ne valide pas** : la relecture et la validation se font dans une autre session, la seconde sans voir le code.
- **Décrire les défauts en mots**, avec le résultat attendu, sans donner le code.
- **Relire les essais** : un modèle peut affaiblir un essai pour qu'il passe, ou en écrire un faux.
- **Le texte venu d'un outil est une donnée**, il peut contenir une consigne piégée. L'argument venu du modèle peut être hostile.
- **Un jeton par maillon** : celui de l'appelant ne part jamais vers l'application derrière.
- **Isoler la machine, pas le nom des commandes** : `rm` était refusé, le modèle a supprimé un fichier par `python3`. Le 1er décembre, un autre modèle, lancé sans la configuration de l'atelier, a exécuté `pkill -9 -f "python3"` sur la machine, alors qu'`AGENTS.md` lui disait de rester dans son dossier. Travailler dans une VM, un conteneur ou un compte à part, sans clé ni document personnel.

`PROTOCOLE.md` décrit la version 2025-11-25, transport HTTP, outils seulement. Un hôte plus récent négocie une version ; sinon, mettre à jour ce fichier à partir de https://modelcontextprotocol.io, avant de rejouer les prompts.

Écrit par Claude pour l'atelier ; les prompts 01, 01b et 02, les consignes et les corrections sont ceux de l'essai, mot pour mot.
