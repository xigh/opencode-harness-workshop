# Une vraie authentification : le troisième serveur

Avec `serveur.py`, un jeton fixe ouvre le serveur MCP : tous les appelants sont la même personne. Ici, chacun se connecte avec son compte, reçoit un jeton de cinq minutes, ne voit que les documents de ses groupes. `PROTOCOLE-AUTH.md` décrit les échanges.

| Programme | Port | Ce qu'il sait | Ce qu'il ne voit jamais |
|---|---|---|---|
| `autorisation.py`, le serveur d'autorisation | 8940 | les comptes, les clients, les jetons | les documents |
| `serveur_auth.py`, le serveur MCP | 8930 | les documents et les droits par groupe | un mot de passe |
| `client_auth.py`, le client | 8941 pour le retour du navigateur | un jeton de cinq minutes | un mot de passe |

C'est de l'OAuth : code et PKCE pour une personne, compte de service pour un programme, introspection à chaque requête, révocation immédiate. Le mot de passe se tape dans le navigateur, sur la page du serveur d'autorisation, nulle part ailleurs.

## 1. Faire écrire les programmes

Voir `README.md` : `serveur` et `client`, puis `autorisation`, `serveur-auth`, `client-auth`. Continuer ici quand `verifier.py ensemble 2` passe.

## 2. Lancer

Linux, macOS :

```bash
export SECRET_SERVEUR_MCP=$(openssl rand -hex 24) SECRET_SERVICE=$(openssl rand -hex 24)
python3 autorisation.py creer-compte alice infra,tous     # le mot de passe est demandé
python3 autorisation.py creer-compte bob tous
python3 autorisation.py > autorisation.log 2>&1 &
env -u SECRET_SERVICE python3 serveur_auth.py > serveur.log 2>&1 &
export MCP_EMETTEUR=http://127.0.0.1:8940
env -u SECRET_SERVICE -u SECRET_SERVEUR_MCP python3 client_auth.py appeler lire_document '{"nom":"vpn"}'
```

Windows (PowerShell), une fenêtre par programme, les deux secrets recopiés dans celles qui en ont besoin :

```powershell
$env:SECRET_SERVEUR_MCP = [guid]::NewGuid().ToString("N"); $env:SECRET_SERVICE = [guid]::NewGuid().ToString("N")
py -3 autorisation.py creer-compte alice infra,tous
py -3 autorisation.py
# fenêtre 2 : $env:SECRET_SERVEUR_MCP = "…" ; py -3 serveur_auth.py
# fenêtre 3 : $env:MCP_EMETTEUR = "http://127.0.0.1:8940" ; py -3 client_auth.py outils
```

Sous Windows, les droits 600 de `comptes.json` n'ont pas d'effet : régler les droits du dossier.

## 3. Vérifier soi-même

1. Se connecter en `alice`, puis en `bob` : `lister_documents` ne rend pas la même liste. Pour bob, `sauvegardes` répond comme un document inventé.
2. `python3 autorisation.py desactiver-compte bob` pendant que bob est connecté : l'appel suivant est refusé.
3. Arrêter `autorisation.py` : le serveur MCP répond 503, il ne laisse passer personne.
4. Chercher un mot de passe ou un jeton dans les deux journaux : il n'y en a pas.

## 4. La contre-épreuve : OpenCode

Le client d'OpenCode n'a été écrit ni par vous ni par votre modèle. S'il se connecte et que chacun voit ses documents, les deux serveurs parlent bien la norme sur ces échanges. Cela ne prouve pas qu'ils refusent ce qu'il faut : c'est le rôle des vérificateurs. Dans un autre dossier, avec `brancher/opencode-auth.json` (ou `opencode-auth-scaleway.json`) renommé en `opencode.json` :

```bash
opencode mcp auth base      # ouvre le navigateur, sur votre page de connexion
opencode                    # puis une question sur les documents
```

Pour changer de personne, le plus sûr est un dossier personnel neuf : `HOME=$(mktemp -d) opencode mcp auth base` puis `opencode` avec le même `HOME` (garder `MODELE_URL` et `OPENCODE_CLE`). Avec OpenCode 2.3.2 et l'option `--standalone`, `mcp list` ne montre aucun serveur et `mcp logout` répond « MCP server not found », alors que le serveur est branché.

`oauth.client_id` vaut `opencode` : il est déclaré dans `clients.json` avec son adresse de retour exacte, `http://127.0.0.1:19876/callback`.

## 5. En production

- **Ne pas déployer `autorisation.py`** : il sert à comprendre et à essayer. Le remplacer par l'annuaire de la maison (Keycloak, Entra ID, ProConnect…), qui apporte le second facteur, la procédure d'oubli, la durée de vie des comptes.
- Avec Keycloak, changer `EMETTEUR` ne suffit pas : lire l'adresse d'introspection dans ses métadonnées, déclarer les clients, ajouter l'audience et les groupes au jeton.
- Entra ID n'offre pas l'introspection : le serveur MCP vérifie alors la signature du JWT, avec une bibliothèque dédiée. La révocation n'est plus immédiate, le jeton vaut jusqu'à son expiration.
- Hors de la machine : HTTPS partout, par un reverse proxy. `RESSOURCE` est l'adresse exacte que tapent les clients.
- Le jeton de la personne ne part jamais vers l'application derrière : demander un autre jeton à l'annuaire (échange de jeton, RFC 8693) ou prendre un compte de service aux droits étroits.
