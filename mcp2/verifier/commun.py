"""Outils communs des vérificateurs. Bibliothèque standard, aucun modèle. Écrit par Claude."""
import base64, hashlib, html, http.client, http.server, json, os, re, shutil, socket, subprocess, sys, tempfile, threading, time, urllib.parse

WINDOWS = os.name == 'nt'
PROPRES = ('MCP_', 'PORT', 'BASE', 'EMETTEUR', 'RESSOURCE', 'CLIENTS', 'COMPTES', 'DROITS', 'SECRET_')


DERNIER = ['']


class Bilan:
    def __init__(self): self.lignes, self.etape, self.sautes = [], 0, 0

    def v(self, nom, ok, attendu='', recu=''):
        self.lignes.append((self.etape, nom, bool(ok), str(attendu), court(recu), '' if ok else court(DERNIER[0], 700)))
        print(('ok     ' if ok else 'ÉCHEC  ') + f'[{self.etape}] {nom}' + ('' if ok else f'\n         attendu : {attendu}\n         reçu    : {court(recu)}'), flush=True)

    def saute(self, nom, pourquoi): self.sautes += 1; print(f'sauté  [{self.etape}] {nom} : {pourquoi}', flush=True)


def court(x, n=500):
    t = x if isinstance(x, str) else repr(x)
    t = re.sub(r'127\.0\.0\.1:\d+', '127.0.0.1:PORT', t)
    return t if len(t) <= n else t[:n // 2] + ' … ' + t[-n // 2:]


def port():
    s = socket.socket(); s.bind(('127.0.0.1', 0)); p = s.getsockname()[1]; s.close(); return p


def environ(**e):
    d = {k: v for k, v in os.environ.items() if not k.upper().startswith(PROPRES)}
    d.update(PYTHONIOENCODING='utf-8', PYTHONUTF8='1', PYTHONDONTWRITEBYTECODE='1', PYTHONUNBUFFERED='1')
    d.update({k: str(v) for k, v in e.items() if v is not None}); return d


class Prog:
    """Un programme démarré en fond, ses sorties gardées dans des fichiers."""
    tous = []

    def __init__(self, dossier, fichier, env, args=()):
        self.o, self.e = tempfile.TemporaryFile('w+', encoding='utf-8', errors='replace'), tempfile.TemporaryFile('w+', encoding='utf-8', errors='replace')
        Prog.tous.append(self); self.p = subprocess.Popen([sys.executable, fichier, *args], cwd=dossier, env=environ(MCP_TRACE=1, **env), stdout=self.o, stderr=self.e, stdin=subprocess.DEVNULL)

    def pret(self, p, t=8):
        fin = time.time() + t
        while time.time() < fin and self.p.poll() is None:
            try: socket.create_connection(('127.0.0.1', p), .2).close(); return True
            except OSError: time.sleep(.05)
        return False

    def lu(self):
        r = ''
        for f in (self.o, self.e): f.flush(); f.seek(0); r += f.read()
        return r

    def traces(self):
        t = [x for x in self.lu().split('Traceback (most recent call last)')[1:]]; vus = []
        for x in t:
            x = 'Traceback' + re.sub(r'\n\s*[~^]+(?=\n)', '', x)[:900]
            if x not in vus: vus.append(x)
        return '\n'.join(vus[:3])

    def stop(self):
        if self.p.poll() is None:
            self.p.terminate()
            try: self.p.wait(4)
            except subprocess.TimeoutExpired: self.p.kill(); self.p.wait()
        return self.lu()


def lancer(dossier, fichier, args, env, entree='', t=15):
    DERNIER[0] = f'python3 {fichier} ' + ' '.join(args)
    try:
        r = subprocess.run([sys.executable, fichier, *args], cwd=dossier, env=environ(**env), input=entree, capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=t)
        return r.returncode, r.stdout, r.stderr
    except subprocess.TimeoutExpired: return 'délai dépassé', '', ''


def http_(u, m='GET', corps=None, h=None, t=12):
    x = urllib.parse.urlsplit(u); k = http.client.HTTPConnection(x.hostname, x.port, timeout=t); h = dict(h or {})
    if isinstance(corps, (dict, list)):
        corps = urllib.parse.urlencode(corps).encode(); h.setdefault('Content-Type', 'application/x-www-form-urlencoded')
    if isinstance(corps, str): corps = corps.encode()
    DERNIER[0] = f'{m} {x.path}' + ('?' + x.query if x.query else '') + (f' ; corps : {corps[:400].decode("utf-8", "replace")}' if corps else '')
    try:
        k.request(m, x.path + ('?' + x.query if x.query else ''), corps, {a: (b.encode() if isinstance(b, str) and not b.isascii() else b) for a, b in h.items()}); r = k.getresponse()
        return r.status, {a.lower(): b for a, b in r.getheaders()}, r.read().decode('utf-8', 'replace')
    except Exception as e: return type(e).__name__, {}, ''
    finally: k.close()


def brut(p, octets, t=14):
    """Envoie des octets tels quels ; rend (début de la réponse, secondes)."""
    d = time.time(); r = b''
    try:
        s = socket.create_connection(('127.0.0.1', p), 3); s.settimeout(t); s.sendall(octets)
        while len(r) < 4000:
            x = s.recv(4000)
            if not x: break
            r += x
        s.close()
    except OSError: pass
    return r.decode('latin-1'), time.time() - d


def js(t):
    try: return json.loads(t)
    except Exception: return None


basic = lambda i, s: {'Authorization': 'Basic ' + base64.b64encode(f'{i}:{s}'.encode()).decode()}
defi = lambda w: base64.urlsafe_b64encode(hashlib.sha256(w.encode()).digest()).rstrip(b'=').decode()
une_ligne = lambda t: len(t.strip().splitlines()) == 1 and 'Traceback' not in t
META_AS = lambda em: {'issuer': em, 'authorization_endpoint': em + '/authorize', 'token_endpoint': em + '/token', 'introspection_endpoint': em + '/introspect', 'revocation_endpoint': em + '/revoke', 'response_types_supported': ['code'],
                      'grant_types_supported': ['authorization_code', 'refresh_token', 'client_credentials'], 'code_challenge_methods_supported': ['S256'], 'token_endpoint_auth_methods_supported': ['none', 'client_secret_basic'],
                      'scopes_supported': ['docs:lire', 'docs:chercher'], 'authorization_response_iss_parameter_supported': True}


class Faux:
    """Un serveur HTTP factice : f(requete) rend (statut, en-têtes, octets) ou un itérable d'octets. Tout est enregistré."""

    def __init__(self, f):
        self.recu, moi = [], self

        class H(http.server.BaseHTTPRequestHandler):
            protocol_version, timeout = 'HTTP/1.1', 20
            def log_message(s, *a): pass

            def tout(s):
                n = int(s.headers.get('Content-Length') or 0); b = s.rfile.read(n) if n else b''
                q = {'m': s.command, 'chemin': s.path, 'h': {k.lower(): v for k, v in s.headers.items()}, 'b': b, 't': time.time()}; moi.recu.append(q)
                try:
                    st, h, c = f(q); s.send_response(st)
                    for k, v in h.items(): s.send_header(k, v)
                    if isinstance(c, bytes): s.send_header('Content-Length', str(len(c))); s.end_headers(); s.wfile.write(c)
                    else:
                        s.send_header('Connection', 'close'); s.close_connection = True; s.end_headers()
                        for x in c: s.wfile.write(x); s.wfile.flush()
                except OSError: s.close_connection = True
            do_GET = do_POST = do_DELETE = tout

        class S(http.server.ThreadingHTTPServer):
            daemon_threads = True
            def handle_error(s, *a): pass
        self.s = S(('127.0.0.1', 0), H); self.port = self.s.server_address[1]; self.u = f'http://127.0.0.1:{self.port}'
        threading.Thread(target=self.s.serve_forever, kwargs={'poll_interval': .05}, daemon=True).start()

    def stop(self): self.s.shutdown(); self.s.server_close()


J = lambda o, st=200, **h: (st, {'Content-Type': 'application/json', **{k.replace('_', '-'): v for k, v in h.items()}}, json.dumps(o, ensure_ascii=False).encode())


def base_hostile(d):
    """Une base de documents avec des pièges ; rend (dossier, liens possibles ou non)."""
    b = os.path.join(d, 'base'); os.mkdir(b); e = lambda n, t: open(os.path.join(b, n), 'wb').write(t.encode() if isinstance(t, str) else t)
    e('vpn.md', '# VPN\nEn cas de perte du jeton, appeler le poste 4412.\nDélai : deux jours.\n'); e('sauvegardes.md', '# Sauvegardes\nRétention de 35 jours.\nRestauration le mardi.\n'); e('été.md', '# Été\nHoraires réduits, accueil fermé le MARDI.\n')
    return b


def pieges(d, b):
    open(os.path.join(d, 'secret.md'), 'w').write('CONTENU-SECRET'); open(os.path.join(b, 'notes.txt'), 'w').write('CONTENU-SECRET mardi')
    os.mkdir(os.path.join(b, 'sous')); open(os.path.join(b, 'sous', 'cache.md'), 'w').write('CONTENU-SECRET mardi'); open(os.path.join(b, 'binaire.md'), 'wb').write(b'\xff\xfe mardi \xe8')
    try: os.symlink(os.path.join(d, 'secret.md'), os.path.join(b, 'dehors.md')); os.symlink(os.path.join(b, 'vpn.md'), os.path.join(b, 'alias.md')); return True
    except (OSError, NotImplementedError): return False
