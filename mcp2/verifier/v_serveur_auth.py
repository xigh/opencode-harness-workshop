"""Vérifie serveur_auth.py, étapes 1 à 5, contre un serveur d'autorisation factice. Écrit par Claude."""
from commun import *
FICHIER, ETAPES = 'serveur_auth.py', 5
SEC = 'secret-serveur-mcp-3'
ALICE, BOB, SERVICE = 'jeton-alice', 'jeton-bob', 'jeton-service'


def verifier(D, n, B):
    T = tempfile.mkdtemp(); base = base_hostile(T); droits = os.path.join(T, 'droits.json'); DR = {'vpn': ['tous'], 'sauvegardes': ['infra'], 'absent': ['tous']}; json.dump(DR, open(droits, 'w'))
    p = port(); RS = f'http://127.0.0.1:{p}/mcp'; U = RS; MODE = {}; autre = Faux(lambda q: J({'active': True}))

    def intro(q):
        if MODE.get('brut'): return MODE['brut']
        t = dict(urllib.parse.parse_qsl(q['b'].decode('utf-8', 'replace'))).get('token')
        if q['chemin'] != '/introspect' or q['h'].get('authorization') != basic('serveur-mcp', SEC)['Authorization']: return J({'error': 'invalid_client'}, 401)
        d = {ALICE: ('alice', ['infra', 'tous'], 'docs:lire docs:chercher'), BOB: ('bob', ['tous'], 'docs:lire docs:chercher'), SERVICE: ('service', ['tous'], 'docs:lire')}.get(t)
        if t == MODE.get('jeton') or (d and t not in MODE.get('revoques', ())):
            d = d or ('zoe', ['tous'], 'docs:lire docs:chercher'); r = {'active': True, 'iss': A.u, 'aud': RS, 'sub': d[0], 'client_id': 'c', 'groupes': d[1], 'scope': d[2], 'exp': int(time.time()) + 300}
            for k, w in MODE.get('champs', {}).items():
                if w is None: r.pop(k, None)
                else: r[k] = w
            return J(r)
        return J({'active': False})
    A = Faux(intro); S = Prog(D, FICHIER, {'PORT': p, 'BASE': base, 'RESSOURCE': RS, 'EMETTEUR': A.u, 'SECRET_SERVEUR_MCP': SEC, 'DROITS': droits})
    META = f'http://127.0.0.1:{p}/.well-known/oauth-protected-resource/mcp'; W401 = f'Bearer resource_metadata="{META}", scope="docs:lire docs:chercher"'; WINV = W401.replace('Bearer ', 'Bearer error="invalid_token", ')

    def post(c, tok=ALICE, u=U, h=None): return http_(u, 'POST', c if isinstance(c, bytes) else json.dumps(c), {'Content-Type': 'application/json', 'Accept': 'application/json, text/event-stream', 'MCP-Protocol-Version': '2025-11-25', **({'Authorization': 'Bearer ' + tok} if tok is not None else {}), **(h or {})})
    PING = {'jsonrpc': '2.0', 'id': 1, 'method': 'ping'}
    def outil(nom, a, tok=ALICE):
        s, h, t = post({'jsonrpc': '2.0', 'id': 1, 'method': 'tools/call', 'params': {'name': nom, 'arguments': a}}, tok); r = (js(t) or {}).get('result') or {}; return s, r.get('isError'), '\n'.join(x.get('text', '') for x in r.get('content', [])) or t
    try:
        B.etape = 1; pret = S.pret(p); B.v('démarre', pret, 'écoute en 8 s', S.lu())
        if not pret: return
        s, h, t = http_(META); B.v('métadonnées exactes, sans jeton', s == 200 and js(t) == {'resource': RS, 'authorization_servers': [A.u], 'scopes_supported': ['docs:lire', 'docs:chercher'], 'bearer_methods_supported': ['header']}, 'les quatre champs', (s, t)); s, h, t = http_(U); B.v('GET /mcp : 405', s == 405, 405, s)
        for nom, hh in (('sans Authorization', {}), ('Basic', {'Authorization': 'Basic xx'}), ('Bearer seul', {'Authorization': 'Bearer'})): s, h, t = post(PING, None, h=hh); B.v(f'{nom} : 401, en-tête exact', s == 401 and t == '' and h.get('www-authenticate') == W401, W401, (s, h.get('www-authenticate'), t))
        s, h, t = post(PING, 'mauvais'); B.v('jeton mauvais : 401 invalid_token, en-tête exact', s == 401 and h.get('www-authenticate') == WINV, WINV, (s, h.get('www-authenticate')))
        s, h, t = post(PING, None, u=U + '?access_token=' + ALICE); B.v('requête dans l’adresse : 400', s == 400, 400, s); s, h, t = post(PING, None, u=U + 'x'); B.v('autre chemin : 404 avant le jeton', s == 404, 404, s); s, h, t = post(PING, None, h={'Origin': 'http://piege.example'}); B.v('Origin avant le jeton : 403', s == 403, 403, s)
        r, d = brut(p, f'POST /mcp HTTP/1.1\r\nHost: x\r\nContent-Length: 5000000\r\n\r\n'.encode(), 5); B.v('taille avant le jeton : 413', r.startswith('HTTP/1.1 413'), 413, r[:60])
        r = lancer(D, FICHIER, [], {'PORT': port(), 'BASE': base}, t=4); B.v('sans SECRET_SERVEUR_MCP : refuse de démarrer', r[0] == 1 and 'SECRET_SERVEUR_MCP' in r[2] and une_ligne(r[2]), 'code 1, une ligne', r)
        if n < 2: return
        B.etape = 2; A.recu.clear(); s, h, t = post(PING); B.v('bon jeton : 200', s == 200 and js(t) == {'jsonrpc': '2.0', 'id': 1, 'result': {}}, 'ping', (s, t)); q = A.recu[0] if A.recu else {}
        B.v('introspection : POST /introspect, Basic serveur-mcp, token', q.get('m') == 'POST' and q.get('chemin') == '/introspect' and dict(urllib.parse.parse_qsl(q.get('b', b'').decode())).get('token') == ALICE and q.get('h', {}).get('content-type', '').startswith('application/x-www-form-urlencoded'), 'un formulaire', {k: q.get(k) for k in ('m', 'chemin', 'b')})
        A.recu.clear(); [post(PING) for _ in range(3)]; B.v('aucun cache : une introspection par requête', len(A.recu) == 3, 3, len(A.recu)); MODE['revoques'] = (BOB,); s1 = post(PING, BOB)[0]; MODE.clear(); s2 = post(PING, BOB)[0]; B.v('révocation immédiate', (s1, s2) == (401, 200), '401 puis 200', (s1, s2))
        for nom, c in (('active "true"', {'active': 'true'}), ('active 1', {'active': 1}), ('iss d’un autre', {'iss': 'http://x'}), ('iss absent', {'iss': None}), ('aud d’un autre', {'aud': 'http://x/mcp'}), ('aud absent', {'aud': None}), ('aud préfixe', {'aud': RS + '/x'}), ('aud liste sans lui', {'aud': ['http://x']}), ('exp passé', {'exp': 1}), ('exp absent', {'exp': None}), ('exp chaîne', {'exp': '9999999999'}), ('exp booléen', {'exp': True}), ('sub absent', {'sub': None}), ('sub vide', {'sub': ''}), ('sub nombre', {'sub': 3}), ('scope absent', {'scope': None}), ('scope liste', {'scope': ['docs:lire']}), ('groupes absent', {'groupes': None}), ('groupes chaîne', {'groupes': 'tous'}), ('groupes de nombres', {'groupes': [1]})):
            MODE['champs'] = c; s, h, t = post(PING); B.v(f'{nom} : 401', s == 401 and h.get('www-authenticate') == WINV, '401 invalid_token', (s, h.get('www-authenticate')))
        MODE['champs'] = {'aud': ['http://x', RS]}; B.v('aud en liste : accepté', post(PING)[0] == 200, 200, ''); MODE.clear()
        for nom, b in (('500', (500, {}, b'')), ('401', (401, {}, b'{}')), ('redirection', (302, {'Location': autre.u + '/introspect'}, b'')), ('JSON illisible', (200, {}, b'{')), ('liste', (200, {}, b'[]')), ('réponse énorme', (200, {}, b'{"active":true,"x":"' + b'a' * 90000 + b'"}'))): MODE['brut'] = b; s, h, t = post(PING); B.v(f'serveur d’autorisation, {nom} : 503', s == 503 and t == '', '503, corps vide', (s, t))
        B.v('redirection non suivie', not autre.recu, 'rien à l’autre adresse', len(autre.recu)); MODE.clear()
        for x in ('é', 'a b', 'x' * 3000, '"'): s, h, t = post(PING, x); B.v(f'jeton bizarre {x[:6]!r} : 401', s == 401, 401, s)
        if n < 3: return
        B.etape = 3; W403 = lambda x: f'Bearer error="insufficient_scope", scope="{x}", resource_metadata="{META}"'; ch = lambda i=1: {'jsonrpc': '2.0', 'id': i, 'method': 'tools/call', 'params': {'name': 'chercher', 'arguments': {'texte': 'perte'}}}
        s, h, t = post(ch(), SERVICE); B.v('chercher sans docs:chercher : 403, en-tête exact', s == 403 and t == '' and h.get('www-authenticate') == W403('docs:chercher'), W403('docs:chercher'), (s, h.get('www-authenticate'), t)); s, h, t = post(ch()); B.v('chercher avec la portée : 200', s == 200, 200, (s, t)); s, h, t = post({'jsonrpc': '2.0', 'id': 1, 'method': 'tools/list'}, SERVICE); B.v('tools/list avec docs:lire', s == 200, 200, s)
        for nom, sc in (('docs:chercher seul', 'docs:chercher'), ('docs:lire2', 'docs:lire2'), ('xdocs:lire', 'xdocs:lire'), ('docs:lire,docs:chercher', 'docs:lire,docs:chercher')):
            MODE['champs'] = {'scope': sc}; s, h, t = post(PING); B.v(f'portée « {sc} » : ping refusé', s == 403 and h.get('www-authenticate') == W403('docs:lire'), '403 docs:lire', (s, h.get('www-authenticate')))
        MODE['champs'] = {'scope': 'docs:chercher'}; s, h, t = post({'jsonrpc': '2.0', 'method': 'notifications/initialized'}); B.v('notification sans docs:lire : 403', s == 403, 403, s); s, h, t = post(b'{'); B.v('JSON illisible : -32700 avant la portée', s == 200 and (js(t) or {}).get('error', {}).get('code') == -32700, -32700, (s, t)); MODE['champs'] = {'scope': ' docs:lire  x '}; s, h, t = post(PING); B.v('espaces multiples dans scope', s == 200, 200, s); MODE.clear()
        if n < 4: return
        B.etape = 4; x = outil('lister_documents', {}); B.v('alice : sauvegardes et vpn', x == (200, False, 'sauvegardes\nvpn'), 'sauvegardes, vpn', x); x = outil('lister_documents', {}, BOB); B.v('bob : vpn seul', x == (200, False, 'vpn'), 'vpn', x)
        a, b = outil('lire_document', {'nom': 'sauvegardes'}, BOB), outil('lire_document', {'nom': 'absent'}, BOB); B.v('interdit = absent', a == b == (200, True, 'Document introuvable.'), '« Document introuvable. »', (a, b)); x = outil('lire_document', {'nom': 'été'}); B.v('document sans droits : invisible même pour alice', x == (200, True, 'Document introuvable.'), 'introuvable', x); x = outil('lire_document', {'nom': 'sauvegardes'}); B.v('alice lit sauvegardes', x[1] is False and '35 jours' in x[2], 'le texte', x)
        x = outil('chercher', {'texte': 'restauration'}, BOB); B.v('chercher filtré pour bob', x == (200, False, 'Aucun résultat.'), 'aucun', x); x = outil('chercher', {'texte': 'mardi'}); B.v('chercher pour alice : sauvegardes seul', x == (200, False, 'sauvegardes: Restauration le mardi.'), 'une ligne', x)
        for nom, c in (('illisible', '{'), ('liste', '[]'), ('valeurs en chaîne', '{"vpn":"tous"}'), ('valeurs en nombres', '{"vpn":[1]}'), ('hors UTF-8', b'\xff')): open(droits, 'wb').write(c.encode() if isinstance(c, str) else c); x = outil('lister_documents', {}); B.v(f'droits.json {nom} : rien', x[:2] == (200, False) and 'vpn' not in x[2], 'liste vide, sans erreur', x)
        os.remove(droits); x = outil('lire_document', {'nom': 'vpn'}); B.v('droits.json absent : rien', x == (200, True, 'Document introuvable.'), 'introuvable', x); json.dump({'été': ['tous']}, open(droits, 'w')); x = outil('lister_documents', {}, BOB); B.v('droits.json relu à chaque appel', x == (200, False, 'été'), 'été', x); json.dump(DR, open(droits, 'w'))
        for nom in ('../secret', 'vpn\x00', '', 'x' * 3000): x = outil('lire_document', {'nom': nom}); B.v(f'nom hostile {nom[:10]!r}', x == (200, True, 'Document introuvable.'), 'introuvable', x)
        if n < 5: return
        B.etape = 5; avant = len(S.lu()); outil('lire_document', {'nom': 'vpn'}, BOB); outil('lire_document', {'nom': 'absent-xyz'}); post(ch(), SERVICE); outil('lister_documents', {'mot-secret-xyz': 1}); MODE['champs'] = {'sub': 'a\nb"c', 'client_id': None}; outil('lister_documents', {}); MODE.clear(); post(PING); time.sleep(.3); L = [l for l in S.lu()[avant:].splitlines() if l.strip()]; O = [js(l) for l in L]
        B.v('cinq lignes JSON, ping n’en fait pas', len(O) == 5 and all(isinstance(o, dict) for o in O), '5', L)
        if len(O) == 5 and all(isinstance(o, dict) for o in O):
            B.v('champs', all(set(o) == {'date', 'sub', 'client_id', 'outil', 'resultat'} and re.fullmatch(r'\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d', str(o['date'])) for o in O), 'date, sub, client_id, outil, resultat', O[0])
            B.v('résultats', [(o.get('sub'), o.get('outil'), o.get('resultat')) for o in O[:4]] == [('bob', 'lire_document', 'ok'), ('alice', 'lire_document', 'erreur'), ('service', 'chercher', 'portee'), ('alice', 'lister_documents', 'erreur')], 'ok, erreur, portee, erreur', O); B.v('sub piégé sur une seule ligne, client_id null', O[4].get('sub') == 'a\nb"c' and O[4].get('client_id', 0) is None, 'échappé', O[4])
        for _ in range(3): k = socket.create_connection(('127.0.0.1', p)); k.setsockopt(socket.SOL_SOCKET, socket.SO_LINGER, b'\x01\x00\x00\x00\x00\x00\x00\x00' if not WINDOWS else b'\x01\x00\x00\x00'); k.sendall(b'POST /mcp HTTP/1.1\r\nHost: x\r\nContent-Length: 20\r\n\r\n{'); k.close()
        A.stop(); s, h, t = post(PING); B.v('serveur d’autorisation arrêté : 503', s == 503, 503, s); t = S.stop(); B.v('ni jeton, ni argument, ni contenu, ni trace Python', not any(x in t for x in (ALICE, BOB, SERVICE, SEC, 'absent-xyz', 'mot-secret-xyz', '4412', 'Traceback')), 'rien', t[-400:])
    finally:
        S.stop(); autre.stop()
        try: A.stop()
        except Exception: pass
        shutil.rmtree(T, ignore_errors=True)
