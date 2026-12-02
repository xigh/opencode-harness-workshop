"""Les vrais programmes ensemble : client et serveur (étape 1), puis les trois programmes d'authentification (étape 2). Écrit par Claude."""
from commun import *
from v_autorisation import champs
FICHIER, ETAPES = 'client.py', 2


def verifier(D, n, B):
    T = tempfile.mkdtemp(); base = base_hostile(T); p, pa, pr = port(), port(), port(); U, EM = f'http://127.0.0.1:{p}/mcp', f'http://127.0.0.1:{pa}'; L = []
    try:
        B.etape = 1; S = Prog(D, 'serveur.py', {'PORT': p, 'BASE': base, 'MCP_JETON': 'jeton-ensemble'}); L.append(S); B.v('serveur.py démarre', S.pret(p), 'écoute', S.lu()); e = {'MCP_URL': U, 'MCP_JETON': 'jeton-ensemble'}
        r = lancer(D, 'client.py', ['outils'], e); B.v('client.py liste les trois outils', r[0] == 0 and {l.split(' ')[0] for l in r[1].splitlines()} == {'lister_documents', 'lire_document', 'chercher'}, 'trois', r); r = lancer(D, 'client.py', ['appeler', 'lire_document', '{"nom":"été"}'], e); B.v('lit un document accentué', r[0] == 0 and 'Horaires' in r[1], 'le texte', r)
        r = lancer(D, 'client.py', ['appeler', 'lire_document', '{"nom":"absent"}'], e); B.v('document absent : code 1', r[0] == 1 and 'Document introuvable.' in r[2], 'code 1', r); r = lancer(D, 'client.py', ['outils'], {**e, 'MCP_JETON': 'faux-jeton'}); B.v('mauvais jeton : code 1', r[0] == 1 and une_ligne(r[2]) and 'faux-jeton' not in r[2], 'code 1', r); S.stop()
        if n < 2: return
        B.etape = 2; cl = {'client-mcp': {'type': 'public', 'retours': [f'http://127.0.0.1:{pr}/callback'], 'portees': ['docs:lire', 'docs:chercher']}, 'service': {'type': 'confidentiel', 'secret_env': 'SECRET_SERVICE', 'portees': ['docs:lire'], 'groupes': ['tous']}, 'serveur-mcp': {'type': 'introspection', 'secret_env': 'SECRET_SERVEUR_MCP'}}
        for f, d in (('clients', cl), ('droits', {'vpn': ['tous'], 'sauvegardes': ['infra']})): json.dump(d, open(os.path.join(T, f + '.json'), 'w'))
        c = {'COMPTES': os.path.join(T, 'comptes.json'), 'CLIENTS': os.path.join(T, 'clients.json'), 'DROITS': os.path.join(T, 'droits.json'), 'PORT_AUTH': pa, 'PORT': p, 'EMETTEUR': EM, 'RESSOURCE': U, 'BASE': base}; SM = {'SECRET_SERVEUR_MCP': 'secret-ensemble-1'}; SS = {'SECRET_SERVICE': 'secret-ensemble-2'}; MP = 'mot-de-passe-ensemble'
        for nom, g in (('alice', 'infra,tous'), ('bob', 'tous')): lancer(D, 'autorisation.py', ['creer-compte', nom, g], c, MP + '\n' + MP + '\n')
        A = Prog(D, 'autorisation.py', {**c, **SM, **SS}); M = Prog(D, 'serveur_auth.py', {**c, **SM}); L += [A, M]; B.v('les deux serveurs démarrent', A.pret(pa) and M.pret(p), 'écoutent', A.lu() + M.lu())

        def client(nom, *a):
            q = subprocess.Popen([sys.executable, 'client_auth.py', *a], cwd=D, env=environ(MCP_URL=U, MCP_EMETTEUR=EM, MCP_NAVIGATEUR='afficher', PORT_RETOUR=pr, MCP_ATTENTE=15), stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, encoding='utf-8', errors='replace'); err, st = [], []

            def lire():
                for l in q.stderr:
                    if not l.strip().startswith(EM + '/authorize?'): err.append(l); continue
                    s, h, t = http_(l.strip()); d = {a: b[1] for a, b in champs(t).items() if b[0] == 'hidden'}; d.update(compte=nom, mot_de_passe=MP, accord='oui'); s, h, t = http_(EM + '/authorize', 'POST', d); st.append(s)
                    if s == 302: st.append(http_(h['location'])[0])
                    else: q.kill()
            th = threading.Thread(target=lire, daemon=True); th.start(); o = q.stdout.read(); q.wait(); th.join(3); return q.returncode, o, ''.join(err), st
        r = client('alice', 'appeler', 'lister_documents'); B.v('alice voit sauvegardes et vpn', r[0] == 0 and r[1].split() == ['sauvegardes', 'vpn'], 'deux', r); r = client('bob', 'appeler', 'lister_documents'); B.v('bob voit vpn seul', r[0] == 0 and r[1].split() == ['vpn'], 'vpn', r)
        r = client('bob', 'appeler', 'lire_document', '{"nom":"sauvegardes"}'); B.v('bob, document interdit', r[0] == 1 and 'Document introuvable.' in r[2], 'introuvable', r); r = client('alice', 'appeler', 'chercher', '{"texte":"rétention"}'); B.v('alice cherche', r[0] == 0 and '35 jours' in r[1], '35 jours', r)
        sv = {'MCP_URL': U, 'MCP_EMETTEUR': EM, 'MCP_CLIENT_ID': 'service', 'MCP_CLIENT_SECRET': SS['SECRET_SERVICE']}; r = lancer(D, 'client_auth.py', ['appeler', 'lire_document', '{"nom":"vpn"}'], sv); B.v('compte de service lit vpn', r[0] == 0 and '4412' in r[1], 'le texte', r); r = lancer(D, 'client_auth.py', ['appeler', 'chercher', '{"texte":"x"}'], sv); B.v('compte de service : portée manquante', r[0] == 1 and 'docs:chercher' in r[2], 'docs:chercher', r)
        lancer(D, 'autorisation.py', ['desactiver-compte', 'bob'], c); r = client('bob', 'outils'); B.v('bob désactivé : connexion refusée', r[3] == [401], '401', r); A.stop(); s, h, t = http_(U, 'POST', '{}', {'Authorization': 'Bearer x', 'Content-Type': 'application/json'}); B.v('serveur d’autorisation arrêté : 503', s == 503, 503, s)
        t = A.lu() + M.stop(); B.v('ni secret ni trace Python dans les sorties', not any(x in t for x in (MP, 'secret-ensemble', 'Traceback')), 'rien', t[-300:])
    finally:
        for x in L: x.stop()
        shutil.rmtree(T, ignore_errors=True)
