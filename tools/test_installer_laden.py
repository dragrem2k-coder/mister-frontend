#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Downloads mit Zertifikat, IPv4 und dem echten Grund (Build 415).

NUTZER: "Warum immer noch SSL Fehler, was hat das zu bedeuten, ist ja
schon ewig so" und (Foto von "Spieledaten nachladen") "[Errno 97] Address
family not supported by protocol" - "Machen".

GEPRUEFT WIRD:
  1. Installer (dragend_laden in Frontend_Install.sh und
     Frontend_Install_Remote.sh, wortgleich) mit einer curl-Attrappe:
     erster Versuch MIT Zertifikat (--cacert/--capath) und -4; geklappt ->
     kein zweiter; Zertifikatsfehler -> Grund, ohne Stammzertifikate ein
     Hinweis, falsche Uhr ein Hinweis, zweiter Versuch mit -k; DNS/keine
     Verbindung -> Grund, zweiter Versuch OHNE -k; zweimal nichts -> 1;
     wget wie bisher; unter "set -e" (Remote) laeuft es durch.
  2. fe/netzabruf.py: nur IPv4, wenn es welche gibt; der Grund in Worten
     (HTTP, DNS, Werbeblocker 0.0.0.0, abgewiesen, Zeit, Zertifikat);
     holen(): echter Abruf, 404 sofort ohne curl, Verbindung weg -> curl
     (gemerkt: danach curl zuerst), curl hilft nicht -> Grund (gemerkt:
     kein curl mehr), Zertifikat -> einmal gesagt, dann ohne Pruefung.
  3. mister_gameinfo.py: ist GitHub weg, steht es EINMAL da, und keine
     weitere Anfrage; 404 still; beide Skripte rufen nur_ipv4().
"""
import http.server
import os
import socket
import ssl
import subprocess
import sys
import tempfile
import threading
import urllib.error

_HIER = os.path.dirname(os.path.abspath(__file__))
_ROOT = os.path.dirname(_HIER)
sys.path.insert(0, os.path.join(_ROOT, "frontend"))
import fe.netzabruf as NA                                # noqa: E402

fails = []


def check(label, cond, extra=""):
    print(("  OK   " if cond else "  FEHL ") + label
          + (("  " + str(extra)) if extra else ""))
    if not cond:
        fails.append(label)


def block(pfad):
    s = open(os.path.join(_ROOT, "Scripts", pfad), encoding="utf-8").read()
    a = s.index("# >>> dragend_laden")
    e = s.index("# <<< dragend_laden")
    return s[a:e]


print("Test 1: Installer")
B1 = block("Frontend_Install.sh")
B2 = block("Frontend_Install_Remote.sh")
check("in beiden Installern wortgleich", B1 == B2 and len(B1) > 1000)
for name in ("Frontend_Install.sh", "Frontend_Install_Remote.sh"):
    s = open(os.path.join(_ROOT, "Scripts", name), encoding="utf-8").read()
    check("%s: laedt ueber dragend_laden, kein alter curl -k-Weg mehr"
          % name, 'if dragend_laden "$REPO_ZIP" build.zip; then' in s
          and s.count("curl -L --fail --show-error -k") == 0
          and s.index("dragend_laden() {") < s.index(
              'if dragend_laden "$REPO_ZIP"'))

TMP = tempfile.mkdtemp(prefix="laden_")
BIN = os.path.join(TMP, "bin")
os.makedirs(BIN)
LOG = os.path.join(TMP, "aufrufe.txt")
for prog in ("curl", "wget"):
    with open(os.path.join(BIN, prog), "w") as f:
        f.write('#!/bin/bash\necho "%s $*" >> "%s"\n'
                'n=$(cat "%s/zaehler" 2>/dev/null || echo 0)\n'
                'rcs=($RCS)\necho $((n+1)) > "%s/zaehler"\n'
                'exit ${rcs[$n]:-0}\n' % (prog, LOG, TMP, TMP))
with open(os.path.join(BIN, "sleep"), "w") as f:
    f.write("#!/bin/bash\nexit 0\n")
with open(os.path.join(BIN, "date"), "w") as f:
    f.write('#!/bin/bash\nif [ "$1" = "+%Y" ]; then echo "${JAHR:-2026}";'
            ' else echo "01.01.${JAHR:-2026} 00:00"; fi\n')
for p in os.listdir(BIN):
    os.chmod(os.path.join(BIN, p), 0o755)
CA = os.path.join(TMP, "ssl")


def lauf(rcs, tool="curl", ca=True, jahr="2026", set_e=False):
    for f in (LOG, os.path.join(TMP, "zaehler")):
        if os.path.exists(f):
            os.remove(f)
    if os.path.isdir(CA):
        for f in os.listdir(os.path.join(CA, "certs")):
            os.remove(os.path.join(CA, "certs", f))
    os.makedirs(os.path.join(CA, "certs"), exist_ok=True)
    if ca:
        open(os.path.join(CA, "certs", "cacert.pem"), "w").write("x")
    text = B1.replace("/etc/ssl/", CA + "/").replace(
        "/etc/pki/", CA + "/pki/")
    skript = ("%s\n%s\nTOOL=%s\ncd %s\nif dragend_laden http://x/a.zip "
              "ziel.zip; then echo ERGEBNIS=0; else echo ERGEBNIS=1; fi\n"
              % ("set -e" if set_e else "", text, tool, TMP))
    env = dict(os.environ, PATH=BIN + ":" + os.environ["PATH"],
               RCS=" ".join(str(r) for r in rcs), JAHR=jahr)
    p = subprocess.run(["bash", "-c", skript], capture_output=True,
                       text=True, env=env, timeout=30)
    aufrufe = open(LOG).read().splitlines() if os.path.exists(LOG) else []
    return p.stdout, aufrufe


out, a = lauf([0])
check("klappt sofort: ein Aufruf, -4 und --cacert, kein -k",
      "ERGEBNIS=0" in out and len(a) == 1 and " -4 " in a[0]
      and "--cacert %s/certs/cacert.pem" % CA in a[0] and " -k " not in a[0]
      and "fehlgeschlagen" not in out, (out, a))
out, a = lauf([60, 0], ca=False)
check("Zertifikat: Grund, keine Stammzertifikate, dann -k",
      "ERGEBNIS=0" in out and "Zertifikat konnte nicht geprueft" in out
      and "keine Stammzertifikate" in out and len(a) == 2
      and " -k " in a[1] and "--cacert" not in a[0], (out, a))
out, a = lauf([60, 0], jahr="2000")
check("falsche Uhr: wird genannt", "Uhr des MiSTer steht auf 01.01.2000"
      in out and "keine Stammzertifikate" not in out, out)
out, a = lauf([6, 6])
check("DNS: Grund, zweiter Versuch OHNE -k, dann 1",
      "ERGEBNIS=1" in out and "nicht aufloesen (DNS)" in out
      and len(a) == 2 and " -k " not in a[1] and "--cacert" in a[1]
      and "Auch der zweite Versuch" in out, (out, a))
out, a = lauf([7, 0])
check("keine Verbindung, beim zweiten Mal geht es",
      "ERGEBNIS=0" in out and "keine Verbindung zu GitHub" in out
      and " -k " not in a[1], (out, a))
out, a = lauf([28, 60, 0])
check("Zeitueberschreitung: kein -k (zweiter Versuch gepruefte Verbindung)",
      "Zeitueberschreitung" in out and len(a) == 2 and "ERGEBNIS=1" in out)
out, a = lauf([1, 0], tool="wget")
check("wget wie bisher (zweiter Versuch ohne Pruefung)",
      "ERGEBNIS=0" in out and len(a) == 2 and a[0].startswith("wget")
      and "--no-check-certificate" in a[1], (out, a))
os.remove(os.path.join(CA, "certs", "cacert.pem")) if os.path.exists(
    os.path.join(CA, "certs", "cacert.pem")) else None
out, a = lauf([60, 0], set_e=True)
check("unter set -e (Remote): laeuft durch", "ERGEBNIS=0" in out, out)

print("Test 2: fe/netzabruf.py")
alle = [(socket.AF_INET6, 1, 6, "", ("::1", 443, 0, 0)),
        (socket.AF_INET, 1, 6, "", ("1.2.3.4", 443))]
_echt = NA._echt_getaddrinfo
try:
    NA._echt_getaddrinfo = lambda h, p, fam=0, *a: [
        x for x in alle if fam in (0, x[0])]
    check("nur IPv4", [x[0] for x in NA._nur_ipv4("h", 443)]
          == [socket.AF_INET])
    check("ausdruecklich IPv6: bleibt",
          [x[0] for x in NA._nur_ipv4("h", 443, socket.AF_INET6)]
          == [socket.AF_INET6])
    NA._echt_getaddrinfo = lambda h, p, fam=0, *a: (
        [alle[0]] if fam in (0, socket.AF_INET6)
        else (_ for _ in ()).throw(socket.gaierror(-2, "x")))
    check("keine IPv4-Adresse: wie bisher", [x[0] for x in NA._nur_ipv4(
        "h", 443)] == [socket.AF_INET6])
    NA._echt_getaddrinfo = lambda *a, **k: [
        (socket.AF_INET, 1, 6, "", ("0.0.0.0", 443))]
    check("Werbeblocker erkannt", "Werbeblocker" in NA.grund(
        "https://raw.githubusercontent.com/x", urllib.error.URLError(
            OSError(97, "Address family not supported by protocol"))))
    NA._echt_getaddrinfo = lambda *a, **k: (_ for _ in ()).throw(
        socket.gaierror(-2, "Name or service not known"))
    check("DNS erkannt", "(DNS)" in NA.grund(
        "https://raw.githubusercontent.com/x", urllib.error.URLError("x")))
    NA._echt_getaddrinfo = lambda *a, **k: [
        (socket.AF_INET, 1, 6, "", ("185.199.108.133", 443))]
    check("abgewiesen", "weist die Verbindung ab" in NA.grund(
        "https://h/x", urllib.error.URLError(ConnectionRefusedError(
            111, "Connection refused"))))
    check("Zeitueberschreitung", "Zeitueberschreitung" in NA.grund(
        "https://h/x", urllib.error.URLError(socket.timeout("timed out"))))
    check("Zertifikat", "Zertifikat" in NA.grund(
        "https://h/x", urllib.error.URLError(
            ssl.SSLCertVerificationError(1, "verify failed"))))
    check("HTTP", NA.grund("https://h/x", urllib.error.HTTPError(
        "https://h/x", 404, "nf", {}, None)) == "Server antwortet mit HTTP 404")
finally:
    NA._echt_getaddrinfo = _echt


class Dienst(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/da":
            self.send_response(200)
            self.end_headers()
            self.wfile.write(b"INHALT")
        else:
            self.send_response(404)
            self.end_headers()

    def log_message(self, *a):
        pass


srv = http.server.HTTPServer(("127.0.0.1", 0), Dienst)
threading.Thread(target=srv.serve_forever, daemon=True).start()
port = srv.server_address[1]
frei = socket.socket()
frei.bind(("127.0.0.1", 0))
zu = frei.getsockname()[1]
frei.close()


def neu():
    NA._stand.update(ctx=None, ungeprueft=False, curl_zuerst=set(),
                     curl_hilft_nicht=set(), gesagt=set())


curl_rufe = []
_curl = NA._curl
gesagt = []
try:
    neu()
    NA._curl = lambda *a: (curl_rufe.append(a[0]), (0, b"CURL", ""))[1]
    check("echter Abruf", NA.holen("http://127.0.0.1:%d/da" % port)
          == b"INHALT" and curl_rufe == [])
    try:
        NA.holen("http://127.0.0.1:%d/fehlt" % port)
        ok = False
    except NA.NetzFehler as e:
        ok = e.http == 404
    check("404: sofort, ohne curl", ok and curl_rufe == [])
    url = "http://127.0.0.1:%d/da" % zu
    check("Verbindung weg: curl springt ein, einmal gesagt",
          NA.holen(url, sagen=gesagt.append) == b"CURL"
          and len(curl_rufe) == 1 and len(gesagt) == 1
          and "weist die Verbindung ab" in gesagt[0], gesagt)
    py_versuche = []
    _uo0 = NA.urllib.request.urlopen
    NA.urllib.request.urlopen = lambda *a, **k: (
        py_versuche.append(1), _uo0(*a, **k))[1]
    try:
        NA.holen(url, sagen=gesagt.append)
    finally:
        NA.urllib.request.urlopen = _uo0
    check("danach curl zuerst (kein zweiter Python-Versuch, nichts mehr "
          "gesagt)", len(curl_rufe) == 2 and len(gesagt) == 1
          and py_versuche == [], py_versuche)
    neu()
    curl_rufe[:] = []
    NA._curl = lambda *a: (curl_rufe.append(1), (7, b"", "x"))[1]
    try:
        NA.holen(url)
        text = None
    except NA.NetzFehler as e:
        text = str(e)
    check("curl hilft nicht: Grund", text and "weist die Verbindung ab"
          in text and len(curl_rufe) == 1, text)
    try:
        NA.holen(url)
    except NA.NetzFehler:
        pass
    check("danach kein curl mehr fuer diesen Rechner", len(curl_rufe) == 1)
    neu()
    NA._curl = lambda *a: (0, b"", "")
    _uo = NA.urllib.request.urlopen
    versuche = []

    class Antwort(object):
        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

        def read(self):
            return b"OHNE"

    def urlopen(req, timeout=None, context=None):
        versuche.append(context.verify_mode)
        if context.verify_mode != ssl.CERT_NONE:
            raise urllib.error.URLError(
                ssl.SSLCertVerificationError(1, "verify failed"))
        return Antwort()
    NA.urllib.request.urlopen = urlopen
    gesagt[:] = []
    try:
        a1 = NA.holen("https://h/x", sagen=gesagt.append)
        a2 = NA.holen("https://h/y", sagen=gesagt.append)
    finally:
        NA.urllib.request.urlopen = _uo
    check("Zertifikat: einmal gesagt, dann ohne Pruefung",
          a1 == a2 == b"OHNE" and len(gesagt) == 1
          and "Zertifikat" in gesagt[0] and versuche[-1] == ssl.CERT_NONE,
          gesagt)
finally:
    NA._curl = _curl
    neu()
    srv.shutdown()
check("Zertifikat zuerst aus den MiSTer-Dateien", "/etc/ssl/certs/cacert.pem"
      in NA.CA_DATEIEN)

print("Test 3: die Skripte")
import mister_gameinfo as G                              # noqa: E402
gefragt = []


class Weg(object):
    NetzFehler = NA.NetzFehler

    @staticmethod
    def holen(url, timeout=60, kopf=None):
        gefragt.append(url)
        raise NA.NetzFehler("raw.githubusercontent.com wird von einem DNS- "
                            "oder Werbeblocker gesperrt")

    @staticmethod
    def nur_ipv4():
        pass


G.NA = Weg
G.CACHE_BASE = os.path.join(TMP, "cache")
G.NETZ_WEG[0] = None
import contextlib                                        # noqa: E402
import io                                                # noqa: E402
puffer = io.StringIO()
with contextlib.redirect_stdout(puffer):
    for kind in G.DB_KINDS:
        G.fetch_dat("Nintendo - Super Nintendo Entertainment System", kind,
                    False)
text = puffer.getvalue()
check("GitHub weg: einmal gesagt, dann keine Anfrage mehr",
      len(gefragt) == 1 and text.count("GitHub nicht erreichbar") == 1
      and "Werbeblocker" in text and "nicht abrufbar" not in text, text)


class Fehlt(Weg):
    @staticmethod
    def holen(url, timeout=60, kopf=None):
        gefragt.append(url)
        raise NA.NetzFehler("HTTP 404", http=404)


G.NA = Fehlt
G.NETZ_WEG[0] = None
gefragt[:] = []
puffer = io.StringIO()
with contextlib.redirect_stdout(puffer):
    for kind in G.DB_KINDS:
        G.fetch_dat("Amstrad - CPC", kind, False)
check("404: still, jede Datenbank gefragt", puffer.getvalue() == ""
      and len(gefragt) == 6 and G.NETZ_WEG[0] is None, puffer.getvalue())
for name in ("mister_gameinfo.py", "mister_boxart.py"):
    s = open(os.path.join(_ROOT, "frontend", name), encoding="utf-8").read()
    check("%s: nur IPv4 und netzabruf" % name,
          "NA.nur_ipv4()" in s and "import fe.netzabruf as NA" in s
          and "return NA.holen(url" in s)

print()
if fails:
    print("FEHLGESCHLAGEN: %d" % len(fails))
    for x in fails:
        print("  - " + x)
    sys.exit(1)
print("ALLES GRUEN")
