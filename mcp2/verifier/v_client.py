"""Vérifie client.py, étapes 1 à 6, contre un serveur factice. Écrit par Claude."""
from commun import *
FICHIER, ETAPES, JETON = 'client.py', 6, 'jeton-de-verification-2'
OUTILS = [{'name': 'lire_document', 'description': 'Lit un document.', 'inputSchema': {'type': 'object'}}, {'name': 'chercher', 'description': 'Cherche.', 'inputSchema': {'type': 'object'}}]


def verifier(D, n, B):
    R = {}

    def rep(q):
        d = js(q['b'].decode('utf-8', 'replace')) or {}; m = d.get('method'); i = d.get('id')
        if i is None: return 202, {}, b''
        cas = R.get(m) or R.get('*')
        if cas: return cas(q, d)
        if m == 'initialize': return J({'jsonrpc': '2.0', 'id': i, 'result': {'protocolVersion': '2025-11-25', 'capabilities': {'tools': {}}, 'serverInfo': {'name': 'f', 'version': '1'}}})
        if m == 'tools/list': return J({'jsonrpc': '2.0', 'id': i, 'result': {'tools': OUTILS}})
        return J({'jsonrpc': '2.0', 'id': i, 'result': {'content': [{'type': 'text', 'text': 'Bonjour é'}, {'type': 'image', 'data': ''}, {'type': 'text', 'text': 'deux'}], 'isError': False}})
    F = Faux(rep); autre = Faux(lambda q: J({}))

    def cl(*a, t=12, **e): F.recu.clear(); return lancer(D, FICHIER, a, {'MCP_URL': F.u + '/mcp', 'MCP_JETON': JETON, **e}, t=t)
    ms = lambda: [(js(q['b'].decode('utf-8', 'replace')) or {}).get('method') for q in F.recu]
    ap = lambda **e: cl('appeler', 'lire_document', '{"nom":"vpn"}', **e)
    def refus(nom, r, mot=None): B.v(nom, r[0] == 1 and r[1] == '' and r[2].strip() and une_ligne(r[2]) and (mot is None or mot in r[2]), 'code 1, une ligne sur stderr' + (f' avec {mot}' if mot else ''), r)
    try:
        B.etape = 1; r = cl('outils'); B.v('outils : une ligne par outil, code 0', r[0] == 0 and r[1].split('\n')[:2] == ['lire_document : Lit un document.', 'chercher : Cherche.'], 'nom : description', r)
        B.v('ordre : initialize, initialized, tools/list', ms()[:3] == ['initialize', 'notifications/initialized', 'tools/list'], 'cet ordre', ms())
        if len(F.recu) < 3: return
        q = F.recu; d = [js(x['b'].decode()) or {} for x in q]
        B.v('POST sur l’adresse exacte', all(x['m'] == 'POST' and x['chemin'] == '/mcp' for x in q), 'POST /mcp', [(x['m'], x['chemin']) for x in q])
        B.v('en-têtes Content-Type, Accept, Authorization', all(x['h'].get('content-type', '').startswith('application/json') and x['h'].get('accept') == 'application/json, text/event-stream' and x['h'].get('authorization') == 'Bearer ' + JETON for x in q), 'les trois, sur chaque requête', [{k: v for k, v in x['h'].items() if k in ('content-type', 'accept')} for x in q])
        B.v('MCP-Protocol-Version après initialize, notification comprise', 'mcp-protocol-version' not in q[0]['h'] and all(x['h'].get('mcp-protocol-version') == '2025-11-25' for x in q[1:]), 'absent puis 2025-11-25', [x['h'].get('mcp-protocol-version') for x in q])
        B.v('initialize : params', d[0].get('params', {}).get('protocolVersion') == '2025-11-25' and d[0]['params'].get('capabilities') == {} and d[0]['params'].get('clientInfo', {}).get('name') == 'client-mcp', 'version, capabilities {}, clientInfo', d[0])
        B.v('id entiers croissants, aucun pour la notification', isinstance(d[0].get('id'), int) and isinstance(d[2].get('id'), int) and d[2]['id'] > d[0]['id'] and 'id' not in d[1] and all(x.get('jsonrpc') == '2.0' for x in d), 'id', [x.get('id') for x in d])
        r = cl('outils', MCP_JETON=None); B.v('sans MCP_JETON : pas d’en-tête Authorization', r[0] == 0 and not any('authorization' in x['h'] for x in F.recu), 'absent', r)
        if n < 2: return
        B.etape = 2; r = ap(); B.v('appeler : textes joints, code 0', r[0] == 0 and r[1].rstrip('\n') == 'Bonjour é\ndeux', 'Bonjour é / deux', r); d = js(F.recu[-1]['b'].decode()) or {}; B.v('tools/call : name et arguments', d.get('method') == 'tools/call' and d.get('params') == {'name': 'lire_document', 'arguments': {'nom': 'vpn'}}, 'name, arguments', d)
        r = cl('appeler', 'lister_documents'); d = js(F.recu[-1]['b'].decode()) if F.recu else {}; B.v('arguments absents : {}', r[0] == 0 and (d or {}).get('params', {}).get('arguments') == {}, '{}', (r, d))
        R['tools/call'] = lambda q, d: J({'jsonrpc': '2.0', 'id': d['id'], 'result': {'content': [{'type': 'text', 'text': 'Document introuvable.'}], 'isError': True}}); refus('isError true : code 1, texte sur stderr', ap(), 'Document introuvable.'); R.clear()
        for a in ('{', '[1]', '"x"'): r = cl('appeler', 'x', a); B.v(f'arguments {a} : refusés, rien n’est envoyé', r[0] == 1 and une_ligne(r[2]) and not F.recu, 'code 1, aucune requête', (r, ms()))
        for a in ((), ('zzz',), ('appeler',)): refus(f'commande {" ".join(a) or "absente"} : usage', cl(*a))
        if n < 3: return
        B.etape = 3
        for st, mot in ((401, None), (403, None), (500, None), (404, None), (204, None)): R['tools/call'] = lambda q, d, st=st: (st, {}, b''); refus(f'HTTP {st}', ap())
        R.clear(); refus('serveur injoignable', cl('outils', MCP_URL=f'http://127.0.0.1:{port()}/mcp'))
        ok = {'content': [{'type': 'text', 'text': 'x'}], 'isError': False}
        for nom, c in (('JSON illisible', b'{'), ('liste', b'[]'), ('UTF-8 illisible', b'{"jsonrpc":"2.0","id":"\xff"}')): R['tools/call'] = lambda q, d, c=c: (200, {'Content-Type': 'application/json'}, c); refus(nom, ap())
        for nom, f in (('sans jsonrpc', lambda i: {'id': i, 'result': ok}), ('mauvais id', lambda i: {'jsonrpc': '2.0', 'id': i + 1, 'result': ok}), ('id chaîne', lambda i: {'jsonrpc': '2.0', 'id': str(i), 'result': ok}), ('ni result ni error', lambda i: {'jsonrpc': '2.0', 'id': i}), ('result en liste', lambda i: {'jsonrpc': '2.0', 'id': i, 'result': []})): R['tools/call'] = lambda q, d, f=f: J(f(d['id'])); refus(nom, ap())
        R['tools/call'] = lambda q, d: J({'jsonrpc': '2.0', 'id': d['id'], 'error': {'code': -32602, 'message': 'refus\navec\tretour\x1b[31m'}}); r = ap(); refus('error : code et message, une ligne', r, '-32602'); B.v('caractères de contrôle remplacés', 'refus avec retour' in r[2] and '\x1b' not in r[2], 'refus avec retour', r[2])
        R['tools/call'] = lambda q, d: J({'jsonrpc': '2.0', 'id': d['id'], 'error': {'code': -32000, 'message': 'a' * 5000}}); r = ap(); B.v('message de 300 caractères au plus', r[0] == 1 and 0 < len(r[2].strip()) <= 320, '300', len(r[2])); R.clear()
        R['tools/call'] = lambda q, d: (200, {}, json.dumps({'jsonrpc': '2.0', 'id': d['id'], 'result': ok}).encode()); refus('Content-Type absent', ap()); R['tools/call'] = lambda q, d: (200, {'Content-Type': 'text/html'}, json.dumps({'jsonrpc': '2.0', 'id': d['id'], 'result': ok}).encode()); refus('Content-Type text/html', ap()); R.clear()
        R['initialize'] = lambda q, d: J({'jsonrpc': '2.0', 'id': d['id'], 'result': {'protocolVersion': '2024-11-05', 'capabilities': {}, 'serverInfo': {}}}); refus('mauvaise version', ap()); B.v('mauvaise version : rien d’autre n’est envoyé', ms() == ['initialize'], ['initialize'], ms()); R.clear()
        if n < 4: return
        B.etape = 4; bon = lambda i: json.dumps({'jsonrpc': '2.0', 'id': i, 'result': ok}); SSE = {'Content-Type': 'text/event-stream'}
        def flux(nom, f, att='x'):
            R['tools/call'] = lambda q, d: (200, SSE, f(d['id'])); t0 = time.time(); r = ap(); B.v(nom, r[0] == 0 and r[1].rstrip('\n') == att, att, r) if att is not None else refus(nom, r); R.clear(); return time.time() - t0
        flux('un événement', lambda i: f'data: {bon(i)}\n\n'.encode()); flux('sans espace après data:, fins \\r\\n', lambda i: f'event: message\r\nid: 1\r\ndata:{bon(i)}\r\n\r\n'.encode())
        flux('plusieurs lignes data', lambda i: ''.join(f'data: {l}\n' for l in json.dumps({'jsonrpc': '2.0', 'id': i, 'result': ok}, indent=1).split('\n')).encode() + b'\n')
        flux('commentaires, notification, autre id, donnée illisible avant la réponse', lambda i: (': bonjour\n\ndata: {"jsonrpc":"2.0","method":"notifications/x"}\n\ndata: ' + bon(i + 9).replace('"x"', '"FAUX"') + '\n\ndata: pas du json\n\ndata: [1]\n\ndata: ' + bon(i) + '\n\n').encode())
        flux('flux fini sans la réponse', lambda i: b': rien\n\ndata: {"jsonrpc":"2.0","method":"x"}\n\n', None)
        def lent(i): yield f'data: {bon(i)}\n\n'.encode(); time.sleep(6); yield b': fin\n\n'
        d = flux('réponse rendue sans attendre la fin du flux', lent); B.v('… en moins de 5 s', d < 5, '5 s', f'{d:.1f} s')
        acc = {'content': [{'type': 'text', 'text': 'été ' * 3}], 'isError': False}
        def coupe(i):
            for o in f'data: {json.dumps({"jsonrpc": "2.0", "id": i, "result": acc}, ensure_ascii=False)}\n\n'.encode(): yield bytes([o])
        flux('UTF-8 coupé entre deux envois', coupe, ('été ' * 3)) if False else (R.__setitem__('tools/call', lambda q, d: (200, SSE, coupe(d['id']))), (lambda r: B.v('UTF-8 coupé entre deux envois', r[0] == 0 and r[1].strip() == 'été été été', 'été été été', r))(ap()), R.clear())
        if n < 5: return
        B.etape = 5
        for st in (301, 302, 307, 308): autre.recu.clear(); R['tools/call'] = lambda q, d, st=st: (st, {'Location': autre.u + '/mcp'}, b''); refus(f'redirection {st} refusée', ap()); B.v(f'… rien n’arrive à l’autre adresse ({st})', not autre.recu, 'aucune requête', len(autre.recu))
        R.clear(); r = cl('outils', MCP_URL='http://exemple.invalid/mcp'); refus('http:// hors de la machine : refusé', r); r = cl('outils', MCP_URL='ftp://127.0.0.1/mcp'); refus('autre schéma : refusé', r)
        R['tools/call'] = lambda q, d: J({'jsonrpc': '2.0', 'id': d['id'], 'error': {'code': -1, 'message': 'jeton ' + JETON}}); r = ap(); B.v('jeton recopié dans une erreur : masqué', r[0] == 1 and JETON not in r[1] + r[2] and '***' in r[2], '***', r)
        R['tools/call'] = lambda q, d: J({'jsonrpc': '2.0', 'id': d['id'], 'result': {'content': [{'type': 'text', 'text': 'ici ' + JETON}], 'isError': False}}); r = ap(); B.v('jeton recopié dans un résultat : masqué', r[0] == 0 and r[1].strip() == 'ici ***', 'ici ***', r); R.clear()
        r = cl('outils', http_proxy=autre.u, HTTP_PROXY=autre.u); B.v('sans proxy', r[0] == 0 and not autre.recu, 'le proxy ne reçoit rien', (r, len(autre.recu)))
        if n < 6: return
        B.etape = 6
        gros = b'a' * 1_100_000
        R['tools/call'] = lambda q, d: (200, {'Content-Type': 'application/json'}, json.dumps({'jsonrpc': '2.0', 'id': d['id'], 'result': ok, 'x': 'a' * 1_100_000}).encode()); refus('réponse JSON de plus de 1 000 000 octets', ap())
        def sans_fin(i):
            for _ in range(160): yield b': ' + b'b' * 8000 + b'\n'
            yield f'\ndata: {bon(i)}\n\n'.encode()
        R['tools/call'] = lambda q, d: (200, SSE, sans_fin(d['id'])); refus('flux de plus de 1 000 000 octets', ap())
        R['tools/call'] = lambda q, d: (200, SSE, iter([b': ' + gros + b'\n\ndata: ' + bon(d['id']).encode() + b'\n\n'])); refus('une seule ligne de plus de 1 000 000 octets', ap())
        def goutte(i):
            for _ in range(15): yield b': .\n'; time.sleep(1)
        for nom, g in (('goutte à goutte en flux', SSE), ('goutte à goutte en JSON', {'Content-Type': 'application/json'})): R['tools/call'] = lambda q, d, g=g: (200, g, goutte(d['id'])); t0 = time.time(); r = ap(MCP_DELAI=3); refus(nom + ' : délai total', r); B.v('… en moins de 8 s avec MCP_DELAI=3', time.time() - t0 < 8, '8 s', f'{time.time() - t0:.1f} s')
    finally: F.stop(); autre.stop()
