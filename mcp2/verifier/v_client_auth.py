"""Vérifie client_auth.py, étapes 1 à 5, contre un serveur MCP et un serveur d'autorisation factices. Écrit par Claude."""
from commun import *
FICHIER, ETAPES = 'client_auth.py', 5
SECRET = 'secret-du-service-4'
OUTILS = [{'name': 'lire_document', 'description': 'Lit un document.', 'inputSchema': {'type': 'object'}}]


class Monde:
    """Les deux serveurs factices. R : les réponses changées par un cas ; X : ce qui a été observé."""

    def __init__(self): self.M, self.A = Faux(self.mcp), Faux(self.aut); self.neuf()
    def neuf(self, **r): self.R, self.codes, self.nj, self.bons, self.refresh = r, {}, 0, set(), set(); self.M.recu.clear(); self.A.recu.clear()
    U = property(lambda s: s.M.u + '/mcp')

    def mcp(self, q):
        if q['chemin'] == '/.well-known/oauth-protected-resource/mcp': return self.R.get('meta_rs') or J({'resource': self.U, 'authorization_servers': [self.A.u], 'scopes_supported': ['docs:lire'], 'bearer_methods_supported': ['header']})
        a = q['h'].get('authorization', ''); d = js(q['b'].decode('utf-8', 'replace')) or {}; i = d.get('id'); m = d.get('method')
        if a[7:] not in self.bons or self.R.get('toujours401'): return self.R.get('refus') or (401, {'WWW-Authenticate': self.R.get('www') or f'Bearer resource_metadata="{self.M.u}/.well-known/oauth-protected-resource/mcp", scope="docs:lire docs:chercher"'}, b'')
        if m == self.R.get('perime') and not self.R.get('_deja'): self.R['_deja'] = True; self.bons.discard(a[7:]); return self.mcp(q)
        if m == 'tools/call' and self.R.get('appel'): return self.R['appel'](q, i)
        if i is None: return 202, {}, b''
        return J({'jsonrpc': '2.0', 'id': i, 'result': {'initialize': {'protocolVersion': '2025-11-25', 'capabilities': {}, 'serverInfo': {'name': 'f', 'version': '1'}}, 'tools/list': {'tools': OUTILS}, 'ping': {}}.get(m, {'content': [{'type': 'text', 'text': 'contenu é'}], 'isError': False})})

    def jeton(self, refresh):
        self.nj += 1; t = f'acces-{self.nj}-azertyuiop'; self.bons.add(t); r = {'access_token': t, 'token_type': 'Bearer', 'expires_in': 300, 'scope': 'docs:lire'}
        if refresh: r['refresh_token'] = f'refresh-{self.nj}-azertyuiop'; self.refresh.add(r['refresh_token'])
        return r

    def aut(self, q):
        if q['chemin'].startswith('/.well-known/oauth-authorization-server'): return self.R.get('meta_as') or J(META_AS(self.A.u))
        f = dict(urllib.parse.parse_qsl(q['b'].decode('utf-8', 'replace')))
        if q['chemin'] == '/revoke': return self.R.get('revoke') or J({})
        if q['chemin'] != '/token': return J({}, 404)
        if self.R.get('token'): return self.R['token']
        g = f.get('grant_type')
        if g == 'client_credentials' and q['h'].get('authorization') == basic('service', SECRET)['Authorization'] and f.get('resource') == self.U: return J(self.jeton(False))
        if g == 'authorization_code' and f.get('code') in self.codes and self.codes.pop(f['code']) == (defi(f.get('code_verifier', '')), f.get('redirect_uri'), f.get('client_id')) and f.get('resource') == self.U: return J(self.jeton(not self.R.get('sans_refresh')))
        if g == 'refresh_token' and not self.R.get('refresh_refuse') and f.get('refresh_token') in self.refresh and f.get('client_id') == 'client-mcp' and f.get('resource') == self.U: self.refresh.discard(f['refresh_token']); return J(self.jeton(True))
        return J({'error': 'invalid_client' if g == 'client_credentials' else 'invalid_grant'}, 401 if g == 'client_credentials' else 400)

    grants = property(lambda s: [dict(urllib.parse.parse_qsl(q['b'].decode('utf-8', 'replace'))).get('grant_type') for q in s.A.recu if q['chemin'] == '/token'])


def verifier(D, n, B):
    W = Monde(); PR = [0]; autre = Faux(lambda q: J(META_AS(W.A.u))); SV = {'MCP_CLIENT_ID': 'service', 'MCP_CLIENT_SECRET': SECRET}

    def cl(*a, t=20, **e): return lancer(D, FICHIER, a, {'MCP_URL': W.U, 'MCP_EMETTEUR': W.A.u, **e}, t=t)
    sv = lambda *a, **e: cl(*(a or ('outils',)), **{**SV, **e})
    propre = lambda r: r[0] == 1 and r[1] == '' and r[2].strip() and une_ligne(r[2]) and SECRET not in r[2] and 'azertyuiop' not in r[2]
    def refus(nom, r, mot=None): B.v(nom, propre(r) and (mot is None or mot in r[2]), 'code 1, une ligne sur stderr, rien de secret' + (f', avec {mot}' if mot else ''), r)
    sans_secret = lambda: not any('authorization' in q['h'] or b'client_secret' in q['b'] for q in W.A.recu + autre.recu)

    def personne(*a, nav=None, fin=25, env=None):
        """Lance le client en mode « personne », joue le navigateur ; nav(adresse, paramètres, retour) décide."""
        pr = port(); PR[0] = pr; p = subprocess.Popen([sys.executable, FICHIER, *(a or ('outils',))], cwd=D, env=environ(MCP_URL=W.U, MCP_EMETTEUR=W.A.u, MCP_NAVIGATEUR='afficher', PORT_RETOUR=pr, **(env or {})), stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, encoding='utf-8', errors='replace'); err, urls, so = [], [], []

        def lire():
            for l in p.stderr:
                err.append(l)
                if l.strip().startswith(W.A.u + '/authorize?'): urls.append(l.strip()); threading.Thread(target=jouer, args=(l.strip(),), daemon=True).start()

        def jouer(u):
            q = dict(urllib.parse.parse_qsl(urllib.parse.urlsplit(u).query)); ret = q.get('redirect_uri', '')
            def retour(**k): r = {'state': q.get('state'), 'iss': W.A.u, **k}; return http_(ret + '?' + urllib.parse.urlencode({a: b for a, b in r.items() if b is not None}), t=8)
            def code(): c = f'code-{len(W.codes)}-{len(urls)}-azertyuiop'; W.codes[c] = (q.get('code_challenge'), ret, q.get('client_id')); return c
            try: so.append((nav or (lambda q, retour, code, ret: retour(code=code())))(q, retour, code, ret))
            except Exception as e: so.append(repr(e))
        t1 = threading.Thread(target=lire, daemon=True); t1.start(); out = []; t2 = threading.Thread(target=lambda: out.append(p.stdout.read()), daemon=True); t2.start()
        try: p.wait(fin)
        except subprocess.TimeoutExpired: p.kill(); err.append('délai dépassé\n')
        t1.join(3); t2.join(3); return p.returncode, (out or [''])[0], ''.join(l for l in err if not l.strip().startswith(W.A.u + '/authorize?')), urls, so
    try:
        B.etape = 1; W.neuf(); r = sv(); B.v('compte de service : outils', r[0] == 0 and r[1].strip() == 'lire_document : Lit un document.', 'une ligne, code 0', r); r = sv('appeler', 'lire_document', '{"nom":"vpn"}'); B.v('compte de service : appeler', r[0] == 0 and r[1].strip() == 'contenu é', 'contenu é', r)
        W.neuf(); sv(); ch = [(q['m'], q['chemin']) for q in W.M.recu]; B.v('d’abord un POST sans jeton, puis les métadonnées', ch[:2] == [('POST', '/mcp'), ('GET', '/.well-known/oauth-protected-resource/mcp')] and W.M.recu and 'authorization' not in W.M.recu[0]['h'], 'POST /mcp puis GET', ch[:3]); B.v('puis celles du serveur d’autorisation', [q['chemin'] for q in W.A.recu][:1] == ['/.well-known/oauth-authorization-server'], 'GET well-known', [q['chemin'] for q in W.A.recu])
        f = [dict(urllib.parse.parse_qsl(q['b'].decode())) for q in W.A.recu if q['chemin'] == '/token']; B.v('demande de jeton : un formulaire, resource, pas de scope', f == [{'grant_type': 'client_credentials', 'resource': W.U}], 'grant_type et resource', f); W.neuf(); sv(MCP_PORTEES='docs:lire'); f = [dict(urllib.parse.parse_qsl(q['b'].decode())) for q in W.A.recu if q['chemin'] == '/token']; B.v('MCP_PORTEES : scope envoyé', f and f[0].get('scope') == 'docs:lire', 'docs:lire', f)
        W.neuf(www=f'Bearer error="invalid_token", scope="docs:lire", resource_metadata="{W.M.u}/.well-known/oauth-protected-resource/mcp"'); r = sv(); B.v('en-tête dans un autre ordre', r[0] == 0, 'code 0', r); W.neuf(); refus('MCP_EMETTEUR absent', cl('outils', **SV, MCP_EMETTEUR=None), 'MCP_EMETTEUR'); refus('mauvais secret', sv(MCP_CLIENT_SECRET='mauvais-secret')); W.neuf(refus=(200, {}, b'{}')); refus('pas de 401 au premier contact', sv()); W.neuf(refus=(500, {}, b'')); refus('500 au premier contact', sv()); refus('serveur injoignable', sv(MCP_URL=f'http://127.0.0.1:{port()}/mcp')); W.neuf(); refus('commande inconnue', sv('zzz'))
        if n < 2: return
        B.etape = 2; RSM = lambda **k: J({**{'resource': W.U, 'authorization_servers': [W.A.u]}, **k}); ASM = lambda **k: J({a: b for a, b in {**META_AS(W.A.u), **k}.items() if b is not None})
        for nom, k in (('sans resource_metadata', {'www': 'Bearer scope="x"'}), ('resource_metadata ailleurs', {'www': f'Bearer resource_metadata="{autre.u}/.well-known/oauth-protected-resource/mcp"'}), ('même préfixe d’hôte', {'www': f'Bearer resource_metadata="{W.M.u}0/x"'}), ('avec identifiants', {'www': f'Bearer resource_metadata="http://127.0.0.1:{W.M.port}@127.0.0.1:{autre.port}/x"'}), ('resource différent', {'meta_rs': RSM(resource='http://x/mcp')}), ('émetteur absent de la liste', {'meta_rs': RSM(authorization_servers=['http://x'])}), ('liste absente', {'meta_rs': RSM(authorization_servers=None)}), ('issuer différent', {'meta_as': ASM(issuer='http://x')}), ('issuer avec barre finale', {'meta_as': ASM(issuer=W.A.u + '/')}), ('token_endpoint ailleurs', {'meta_as': ASM(token_endpoint=autre.u + '/token')}), ('token_endpoint absent', {'meta_as': ASM(token_endpoint=None)}), ('authorization_endpoint ailleurs', {'meta_as': ASM(authorization_endpoint='https://piege.example/a')}), ('revocation_endpoint ailleurs', {'meta_as': ASM(revocation_endpoint=autre.u + '/r')}), ('S256 absent', {'meta_as': ASM(code_challenge_methods_supported=['plain'])}), ('méthodes PKCE absentes', {'meta_as': ASM(code_challenge_methods_supported=None)}), ('métadonnées illisibles', {'meta_as': (200, {}, b'{')}), ('métadonnées en liste', {'meta_as': J([])}), ('métadonnées énormes', {'meta_as': (200, {'Content-Type': 'application/json'}, json.dumps({**META_AS(W.A.u), 'x': 'a' * 90000}).encode())}), ('métadonnées redirigées', {'meta_as': (302, {'Location': autre.u + '/m'}, b'')}), ('métadonnées MCP redirigées', {'meta_rs': (302, {'Location': autre.u + '/m'}, b'')}), ('métadonnées 404', {'meta_as': (404, {}, b'')})):
            W.neuf(**k); autre.recu.clear(); r = sv(); B.v(nom + ' : refusé, aucun secret envoyé', propre(r) and sans_secret() and not W.grants and not autre.recu, 'code 1, secret gardé, rien envoyé ailleurs', (r, W.grants, len(autre.recu)))
        for nom, k in (('token redirigé', (307, {'Location': autre.u + '/token'}, b'')), ('access_token absent', J({'token_type': 'Bearer'})), ('access_token vide', J({'access_token': '', 'token_type': 'Bearer'})), ('access_token nombre', J({'access_token': 3, 'token_type': 'Bearer'})), ('token_type absent', J({'access_token': 'x-azertyuiop'})), ('token_type MAC', J({'access_token': 'x-azertyuiop', 'token_type': 'mac'}))): W.neuf(token=k); autre.recu.clear(); refus(nom + ' : refusé', sv()); B.v('… rien ailleurs', not autre.recu and not any(q['h'].get('authorization') for q in W.M.recu), 'rien', len(autre.recu)) if nom == 'token redirigé' else None
        W.neuf(); W.bons.add('min'); W.R['token'] = J({'access_token': 'min', 'token_type': 'bearer'}); r = sv(); B.v('token_type « bearer » accepté', r[0] == 0, 'code 0', r); W.neuf(); refus('émetteur en http hors de la machine', sv(MCP_EMETTEUR='http://exemple.invalid'))
        if n < 3: return
        B.etape = 3; W.neuf(); r = personne(); B.v('personne : connexion et outils', r[0] == 0 and r[1].strip() == 'lire_document : Lit un document.' and len(r[3]) == 1, 'code 0', r)
        q = dict(urllib.parse.parse_qsl(urllib.parse.urlsplit(r[3][0]).query)) if r[3] else {}; B.v('adresse : les huit paramètres', set(q) == {'response_type', 'client_id', 'redirect_uri', 'code_challenge', 'code_challenge_method', 'state', 'scope', 'resource'} and q['response_type'] == 'code' and q['client_id'] == 'client-mcp' and q['code_challenge_method'] == 'S256' and len(q['code_challenge']) == 43 and len(q['state']) >= 43 and q['scope'] == 'docs:lire docs:chercher' and q['resource'] == W.U and re.fullmatch(r'http://127\.0\.0\.1:\d+/callback', q['redirect_uri']), 'response_type, client_id, …', q)
        B.v('redirect_uri sur le port donné par la variable PORT_RETOUR', q.get('redirect_uri') == f'http://127.0.0.1:{PR[0]}/callback', 'le port de la variable d’environnement PORT_RETOUR (le vérificateur en donne un autre que 8941)', 'port 8941, la valeur par défaut' if ':8941/' in q.get('redirect_uri', '') else 'un autre port que celui de PORT_RETOUR')
        f = [dict(urllib.parse.parse_qsl(x['b'].decode())) for x in W.A.recu if x['chemin'] == '/token']; B.v('échange : les six champs', f and set(f[0]) == {'grant_type', 'code', 'redirect_uri', 'client_id', 'code_verifier', 'resource'} and len(f[0]['code_verifier']) >= 43, 'six champs', f and sorted(f[0])); st = r[4][0] if r[4] else None; B.v('page de retour', isinstance(st, tuple) and st[0] == 200 and 'fermer cet onglet' in st[2], '200', st)
        W.neuf(); r2 = personne(); q2 = dict(urllib.parse.parse_qsl(urllib.parse.urlsplit(r2[3][0]).query)) if r2[3] else {}; B.v('state et défi neufs à chaque fois', q2.get('state') not in (None, q.get('state')) and q2.get('code_challenge') not in (None, q.get('code_challenge')), 'différents', ''); W.neuf(); r = personne(env={'MCP_PORTEES': 'docs:lire'}); B.v('MCP_PORTEES dans l’adresse', r[3] and 'scope=docs%3Alire&' in r[3][0] + '&', 'docs:lire', r[3])
        def piege(q, retour, code, ret): x = [http_(ret.replace('/callback', '/autre'))[0], retour(code='faux', state='faux')[0], retour(code='faux', state=None)[0], retour(code='faux', state='é')[0], retour(code='faux', iss='http://piege.example')[0], retour(code='faux', iss=None)[0], retour(error='access_denied', state='faux')[0]]; return x, retour(code=code())[0]
        W.neuf(); r = personne(nav=piege); B.v('mauvais chemin 404, state ou iss faux 400, l’attente continue', r[0] == 0 and r[4] == [([404, 400, 400, 400, 400, 400, 400], 200)], '404, 400 six fois, puis 200', r); B.v('… un seul échange de code', W.grants == ['authorization_code'], 1, W.grants)
        W.neuf(); r = personne(nav=lambda q, retour, code, ret: retour(error='access_denied')); B.v('refus de la personne : une ligne, code 1', propre(r[:3]) and 'access_denied' in r[2] and not W.grants, 'access_denied', r)
        def muet(q, retour, code, ret): x = urllib.parse.urlsplit(ret); k = socket.create_connection((x.hostname, x.port)); t0 = time.time(); r = retour(code=code())[0] if False else http_(ret + '?' + urllib.parse.urlencode({'state': q['state'], 'iss': W.A.u, 'code': code()}), t=12)[0]; k.close(); return r, time.time() - t0 < 9
        W.neuf(); r = personne(nav=muet); B.v('un visiteur muet ne bloque pas', r[0] == 0 and r[4] == [(200, True)], '200 en moins de 9 s', r); W.neuf(); t0 = time.time(); r = personne(nav=lambda *a: None, env={'MCP_ATTENTE': '3'}); B.v('attente bornée par MCP_ATTENTE', propre(r[:3]) and time.time() - t0 < 12, 'code 1 en moins de 12 s', (r, round(time.time() - t0))); W.neuf(); r = personne(nav=lambda q, retour, code, ret: retour(code='inconnu')); B.v('code refusé : une ligne, code 1', propre(r[:3]), 'code 1', r)
        if n < 4: return
        B.etape = 4; W.neuf(perime='tools/list'); r = personne(); B.v('401 en route : refresh, sans nouvelle connexion', r[0] == 0 and r[1].strip().startswith('lire_document') and W.grants == ['authorization_code', 'refresh_token'] and len(r[3]) == 1, 'un refresh', (r[:3], W.grants, len(r[3])))
        f = [dict(urllib.parse.parse_qsl(x['b'].decode())) for x in W.A.recu if x['chemin'] == '/token']; B.v('refresh : les quatre champs', len(f) > 1 and set(f[1]) == {'grant_type', 'refresh_token', 'client_id', 'resource'}, 'quatre champs', f[1:] and sorted(f[1])); rv = [dict(urllib.parse.parse_qsl(x['b'].decode())) for x in W.A.recu if x['chemin'] == '/revoke']; B.v('à la fin : le dernier refresh_token est révoqué', rv == [{'token': 'refresh-2-azertyuiop', 'client_id': 'client-mcp'}], 'un POST /revoke', [sorted(x) for x in rv])
        W.neuf(perime='tools/list', refresh_refuse=True); r = personne(); B.v('refresh refusé : une seule nouvelle connexion', r[0] == 0 and len(r[3]) == 2, 'deux adresses', (r[:3], W.grants, len(r[3]))); W.neuf(perime='tools/list', sans_refresh=True); r = personne(); B.v('sans refresh_token : une seule nouvelle connexion, pas de révocation', r[0] == 0 and len(r[3]) == 2 and not any(x['chemin'] == '/revoke' for x in W.A.recu), 'deux adresses', (r[:3], len(r[3])))
        W.neuf(toujours401=True); r = personne(fin=30); B.v('401 sans fin : ErreurAcces, pas de boucle', propre(r[:3]) and len(r[3]) <= 2 and len(W.A.recu) < 12, 'au plus deux connexions', (r[:3], W.grants, len(r[3]))); W.neuf(perime='tools/list'); r = sv(); B.v('compte de service : nouveau jeton', r[0] == 0 and W.grants == ['client_credentials'] * 2, 'deux', (r, W.grants))
        W.neuf(appel=lambda q, i: (403, {'WWW-Authenticate': 'Bearer error="insufficient_scope", scope="docs:chercher", resource_metadata="x"'}, b'')); r = personne('appeler', 'chercher', '{"texte":"x"}'); B.v('403 : la portée manquante est dite, ni refresh ni connexion', propre(r[:3]) and 'docs:chercher' in r[2] and W.grants == ['authorization_code'] and len(r[3]) == 1, 'docs:chercher', (r[:3], W.grants)); B.v('… et le refresh_token est révoqué quand même', any(x['chemin'] == '/revoke' for x in W.A.recu), 'un POST /revoke', '')
        W.neuf(revoke=(500, {}, b'')); r = personne(); B.v('révocation en échec : sortie et code inchangés', r[0] == 0 and r[1].strip().startswith('lire_document') and r[2].strip() == '', 'code 0', r[:3]); W.neuf(); sv(); B.v('compte de service : pas de révocation', not any(x['chemin'] == '/revoke' for x in W.A.recu), 'aucune', '')
        if n < 5: return
        B.etape = 5; W.neuf(appel=lambda q, i: (307, {'Location': autre.u + '/mcp'}, b'')); autre.recu.clear(); refus('redirection MCP refusée', sv('appeler', 'x', '{}')); B.v('… le jeton ne part pas ailleurs', not autre.recu, 'rien', len(autre.recu))
        W.neuf(); personne(); f = lambda q: q['b'].decode() + str(q['h']) + q['chemin']; B.v('chaque secret à sa place', all('refresh-' not in f(q) and 'code-' not in f(q) for q in W.M.recu) and all('acces-' not in f(q) for q in W.A.recu) and all('refresh-' not in f(q) for q in W.A.recu if q['chemin'] not in ('/token', '/revoke')), 'jeton vers MCP, refresh vers /token et /revoke', '')
        W.neuf(); W.R['appel'] = lambda q, i: J({'jsonrpc': '2.0', 'id': i, 'result': {'content': [{'type': 'text', 'text': 'vu ' + q['h']['authorization'][7:] + ' ' + SECRET}], 'isError': False}}); r = sv('appeler', 'x', '{}'); B.v('jeton et secret recopiés dans un résultat : masqués', r[0] == 0 and r[1].strip() == 'vu *** ***', 'vu *** ***', r); W.R['appel'] = lambda q, i: J({'jsonrpc': '2.0', 'id': i, 'error': {'code': -1, 'message': q['h']['authorization'] + SECRET}}); r = sv('appeler', 'x', '{}'); B.v('… dans une erreur : masqués', propre(r) and '***' in r[2], '***', r)
        W.neuf(token=J({'error': 'invalid_grant<script>' + 'x' * 90, 'error_description': SECRET}, 400)); r = sv(); B.v('erreur OAuth : champ error seul, nettoyé', propre(r) and 'invalid_grantscript' in r[2] and '<' not in r[2] and 'x' * 41 not in r[2], 'invalid_grant…', r)
        W.neuf(); pr = socket.socket(); pr.bind(('127.0.0.1', 0)); pr.listen(); r = cl('outils', MCP_NAVIGATEUR='afficher', PORT_RETOUR=pr.getsockname()[1], MCP_ATTENTE=3); pr.close(); B.v('port de retour pris : une ligne, aucun navigateur', propre(r) and '/authorize?' not in r[2], 'code 1', r)
        if WINDOWS: B.saute('Ctrl-C', 'pas de SIGINT fiable sous Windows')
        else:
            import signal; W.neuf(); pr = port(); p = subprocess.Popen([sys.executable, FICHIER, 'outils'], cwd=D, env=environ(MCP_URL=W.U, MCP_EMETTEUR=W.A.u, MCP_NAVIGATEUR='afficher', PORT_RETOUR=pr), stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, preexec_fn=lambda: signal.signal(signal.SIGINT, signal.default_int_handler)); l = p.stderr.readline(); time.sleep(.5); p.send_signal(signal.SIGINT)
            try: o, e = p.communicate(timeout=8)
            except subprocess.TimeoutExpired: p.kill(); o, e = p.communicate(); e = 'délai dépassé ' + e
            B.v('Ctrl-C : une ligne, code 1', p.returncode == 1 and e.strip() and une_ligne(e), 'code 1, une ligne', (p.returncode, e))
    finally: W.M.stop(); W.A.stop(); autre.stop()
