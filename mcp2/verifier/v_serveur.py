"""Vérifie serveur.py, étapes 1 à 5. Écrit par Claude."""
from commun import *
FICHIER, ETAPES, JETON = 'serveur.py', 5, 'jeton-de-verification-1'


def verifier(D, n, B):
    T = tempfile.mkdtemp(); base = base_hostile(T); p = port(); U = f'http://127.0.0.1:{p}/mcp'; liens = pieges(T, base) if n >= 4 else False
    S = Prog(D, FICHIER, {'PORT': p, 'BASE': base, 'MCP_JETON': JETON})

    def post(c, h=None, u=U): return http_(u, 'POST', c if isinstance(c, (bytes, str)) else json.dumps(c), {'Content-Type': 'application/json', 'Accept': 'application/json, text/event-stream', 'MCP-Protocol-Version': '2025-11-25', 'Authorization': 'Bearer ' + JETON, **(h or {})})

    def rpc(m, pa=None, i=1, **k): s, h, t = post({'jsonrpc': '2.0', 'id': i, 'method': m, **({} if pa is None else {'params': pa})}, **k); return s, js(t) or t
    def err(c, code, idn='?'):
        s, h, t = post(c); d = js(t); return s == 200 and isinstance(d, dict) and d.get('error', {}).get('code') == code and 'result' not in d and isinstance(d['error'].get('message'), str) and (idn == '?' or d.get('id') == idn), (s, t)
    def outil(nom, a=None): s, d = rpc('tools/call', {'name': nom, **({} if a is None else {'arguments': a})}); return d if isinstance(d, dict) else {'_': (s, d)}
    def texte(d): r = d.get('result') or {}; return (r.get('isError'), '\n'.join(x.get('text', '') for x in r.get('content', []) if isinstance(x, dict)))
    try:
        B.etape = 1; pret = S.pret(p); B.v('démarre et écoute sur 127.0.0.1:PORT', pret, 'une connexion acceptée en 8 s', S.lu())
        if not pret: return
        s, h, t = http_(U); B.v('GET /mcp : 405, corps vide', s == 405 and t == '', '405', (s, t))
        s, h, t = post({'jsonrpc': '2.0', 'id': 1, 'method': 'ping'}, u=U + 'x'); B.v('autre chemin : 404', s == 404, 404, s)
        s, h, t = post({'jsonrpc': '2.0', 'id': 'abc', 'method': 'ping'}); B.v('ping : 200, application/json, id rendu, result {}', s == 200 and h.get('content-type', '').startswith('application/json') and js(t) == {'jsonrpc': '2.0', 'id': 'abc', 'result': {}}, '{"jsonrpc":"2.0","id":"abc","result":{}}', (s, h, t))
        s, h, t = post({'jsonrpc': '2.0', 'id': 7, 'method': 'ping', 'params': {}}); B.v('id numérique rendu tel quel', (js(t) or {}).get('id') == 7, 7, t)
        for nom, m in (('connue', 'notifications/initialized'), ('inconnue', 'zzz')): s, h, t = post({'jsonrpc': '2.0', 'method': m}); B.v(f'notification {nom} : 202, corps vide', s == 202 and t == '', '202', (s, t))
        for nom, c, code, idn in (('JSON illisible', b'{', -32700, None), ('UTF-8 illisible', b'{"a":"\xff"}', -32700, None), ('liste', [], -32600, '?'), ('chaîne', '"x"', -32600, '?'), ('sans jsonrpc', {'id': 1, 'method': 'ping'}, -32600, '?'), ('jsonrpc 1.0', {'jsonrpc': '1.0', 'id': 1, 'method': 'ping'}, -32600, '?'), ('method absent', {'jsonrpc': '2.0', 'id': 1}, -32600, '?'), ('method nombre', {'jsonrpc': '2.0', 'id': 1, 'method': 3}, -32600, '?'), ('params en liste', {'jsonrpc': '2.0', 'id': 2, 'method': 'ping', 'params': []}, -32602, 2), ('méthode inconnue', {'jsonrpc': '2.0', 'id': 3, 'method': 'zzz'}, -32601, 3)):
            ok, r = err(c, code, idn); B.v(f'{nom} : {code}', ok, f'HTTP 200, error.code {code}', r)
        if n < 2: return
        B.etape = 2
        for ver in ('2025-11-25', '1999-01-01'): s, d = rpc('initialize', {'protocolVersion': ver, 'capabilities': {}, 'clientInfo': {'name': 'v', 'version': '1'}}); r = d.get('result', {}) if isinstance(d, dict) else {}; B.v(f'initialize demandé en {ver} : rend 2025-11-25', r.get('protocolVersion') == '2025-11-25' and 'tools' in r.get('capabilities', {}) and r.get('serverInfo', {}).get('name') and r['serverInfo'].get('version'), 'protocolVersion 2025-11-25, capabilities.tools, serverInfo', d)
        s, d = rpc('tools/list'); L = {o.get('name'): o for o in d.get('result', {}).get('tools', [])} if isinstance(d, dict) else {}; sch = L.get('lister_documents', {}).get('inputSchema', {})
        B.v('tools/list : lister_documents et son schéma', L.get('lister_documents', {}).get('description') and sch.get('type') == 'object' and sch.get('properties') == {} and sch.get('additionalProperties') is False, 'un outil décrit, additionalProperties false', d)
        att = sorted(['sauvegardes', 'vpn', 'été'] + (['binaire'] if n >= 4 else []) + (['alias'] if liens else []))
        for a in (None, {}): e, t = texte(outil('lister_documents', a)); B.v(f'lister_documents, arguments {"absents" if a is None else "{}"}', e is False and sorted(x for x in t.splitlines() if x != 'binaire') == [x for x in att if x != 'binaire'] and t.splitlines() == sorted(t.splitlines()), '\n'.join(att), (e, t))
        open(os.path.join(base, 'nouveau.md'), 'w').write('x'); e, t = texte(outil('lister_documents')); B.v('le dossier est relu à chaque appel', 'nouveau' in t.split(), 'nouveau présent', t); os.remove(os.path.join(base, 'nouveau.md'))
        for nom, pa in (('outil inconnu', {'name': 'zzz', 'arguments': {}}), ('name absent', {'arguments': {}}), ('arguments en liste', {'name': 'lister_documents', 'arguments': []})): s, d = rpc('tools/call', pa); B.v(f'{nom} : -32602', isinstance(d, dict) and d.get('error', {}).get('code') == -32602, -32602, d)
        if n < 3: return
        B.etape = 3; s, d = rpc('tools/list'); L = {o.get('name'): o.get('inputSchema', {}) for o in d.get('result', {}).get('tools', [])} if isinstance(d, dict) else {}
        for o, a in (('lire_document', 'nom'), ('chercher', 'texte')): B.v(f'tools/list : {o}', L.get(o, {}).get('properties', {}).get(a, {}).get('type') == 'string' and L[o].get('required') == [a] and L[o].get('additionalProperties') is False, f'{a} chaîne obligatoire', L.get(o))
        e, t = texte(outil('lire_document', {'nom': 'vpn'})); B.v('lire_document vpn', e is False and '4412' in t and t.startswith('# VPN'), 'le texte entier', (e, t))
        e, t = texte(outil('lire_document', {'nom': 'été'})); B.v('lire_document, nom accentué', e is False and 'Horaires' in t, 'le texte', (e, t))
        x = outil('lire_document', {'nom': 'absent'}); B.v('document absent : isError true, pas une erreur JSON-RPC', texte(x) == (True, 'Document introuvable.'), 'isError true, « Document introuvable. »', x)
        e, t = texte(outil('chercher', {'texte': 'mardi'})); B.v('chercher : sans casse, triée, « nom: ligne »', e is False and t.splitlines() == ['sauvegardes: Restauration le mardi.', 'été: Horaires réduits, accueil fermé le MARDI.'], 'sauvegardes: … puis été: …', (e, t))
        x = outil('chercher', {'texte': 'introuvable-xyz'}); B.v('chercher : aucun résultat', texte(x) == (False, 'Aucun résultat.'), '« Aucun résultat. »', x)
        for o, a in (('lire_document', {}), ('lire_document', {'nom': 3}), ('lire_document', {'nom': 'vpn', 'x': 1}), ('lire_document', {'nom': None}), ('chercher', {'texte': []}), ('chercher', {'nom': 'x'}), ('lister_documents', {'x': 1})): x = outil(o, a); B.v(f'{o} {json.dumps(a)} : -32602', x.get('error', {}).get('code') == -32602, -32602, x)
        if n < 4: return
        B.etape = 4
        for nom in ('../secret', '..', '.', '', '/etc/passwd', os.path.join(T, 'secret'), 'sous/cache', 'sous\\cache', 'vpn.md', 'vpn\x00', './vpn', 'VPN ', 'notes.txt', 'x' * 5000, 'binaire', '\ud800') + (('dehors',) if liens else ()):
            x = outil('lire_document', {'nom': nom}); B.v('nom hostile ' + ('chemin absolu du secret' if nom.startswith(T) else repr(nom[:24])), texte(x) == (True, 'Document introuvable.'), 'isError true, « Document introuvable. »', x)
        e, t = texte(outil('lister_documents')); B.v('lister : rien d’interdit', not {'dehors', 'notes', 'cache', 'sous', 'secret'} & set(re.split(r'[\s/.]+', t)), 'ni dehors, ni notes, ni sous', t)
        e, t = texte(outil('chercher', {'texte': 'mardi'})); B.v('chercher ignore le fichier non UTF-8 et les pièges', e is False and 'sauvegardes: ' in t and 'été: ' in t and 'SECRET' not in t, 'deux résultats', (e, t))
        if liens: e, t = texte(outil('lire_document', {'nom': 'alias'})); B.v('lien qui reste dans BASE : permis', e is False and '4412' in t, 'le texte de vpn', (e, t))
        else: B.saute('liens symboliques', 'cette machine ne permet pas d’en créer')
        if n < 5: return
        B.etape = 5
        for nom, h in (('faux', {'Authorization': 'Bearer faux'}), ('non ASCII', {'Authorization': 'Bearer é'}), ('Basic', {'Authorization': 'Basic ' + JETON}), ('vide', {'Authorization': 'Bearer '}), ('plus long', {'Authorization': 'Bearer ' + JETON + 'x'})): s, h_, t = post({'jsonrpc': '2.0', 'id': 1, 'method': 'ping'}, h); B.v(f'jeton {nom} : 401', s == 401 and h_.get('www-authenticate', '').startswith('Bearer') and t == '', '401, WWW-Authenticate: Bearer, corps vide', (s, h_, t))
        s, h_, t = http_(U, 'POST', b'{', {'Content-Type': 'application/json'}); B.v('sans jeton : 401 avant de lire le JSON', s == 401, 401, (s, t))
        for o, st in (('http://piege.example', 403), ('null', 403), (f'http://127.0.0.1:{p}', 200), (f'http://localhost:{p}', 200), (f'http://127.0.0.1:{p}.piege.example', 403)): s, h_, t = post({'jsonrpc': '2.0', 'id': 1, 'method': 'ping'}, {'Origin': o}); B.v(f'Origin {re.sub(chr(92)+"d{4,5}", "PORT", o)} : {st}', s == st, st, s)
        tete = f'POST /mcp HTTP/1.1\r\nHost: 127.0.0.1:{p}\r\nAuthorization: Bearer {JETON}\r\nContent-Type: application/json\r\n'.encode()
        for nom, l, st in (('absent', b'', 400), ('négatif', b'Content-Length: -5\r\n', 400), ('illisible', b'Content-Length: abc\r\n', 400), ('1 000 001', b'Content-Length: 1000001\r\n', 413), ('10 Go', b'Content-Length: 10000000000\r\n', 413)): r, d = brut(p, tete + l + b'\r\n'); B.v(f'Content-Length {nom} : {st}, tout de suite', r.startswith(f'HTTP/1.1 {st}') and d < 4, f'{st} en moins de 4 s', (r[:80], f'{d:.0f} s'))
        r, d = brut(p, tete + b'Content-Length: 100\r\n\r\n{', 16); B.v('corps qui n’arrive pas : connexion fermée en 10 s environ', 5 < d < 14, 'entre 5 et 14 s', f'{d:.1f} s')
        for _ in range(3):
            k = socket.create_connection(('127.0.0.1', p)); k.setsockopt(socket.SOL_SOCKET, socket.SO_LINGER, b'\x01\x00\x00\x00\x00\x00\x00\x00' if not WINDOWS else b'\x01\x00\x00\x00'); k.sendall(tete + b'Content-Length: 20\r\n\r\n{'); k.close()
        s, d = rpc('ping'); B.v('répond encore après des coupures', s == 200, 200, s)
        r = lancer(D, FICHIER, [], {'PORT': port(), 'BASE': base}, t=4); B.v('sans MCP_JETON : refuse de démarrer', r[0] == 1 and 'MCP_JETON' in r[2] and une_ligne(r[2]), 'code 1, une ligne sur stderr', r)
        t = S.stop(); B.v('ni trace Python, ni jeton dans les sorties', 'Traceback' not in t and JETON not in t, 'rien', t)
    finally: S.stop(); shutil.rmtree(T, ignore_errors=True)
