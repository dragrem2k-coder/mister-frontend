# -*- coding: utf-8 -*-
"""Downloads der Skripte auf dem MiSTer - robust und ehrlich (Build 415).

NUTZER (Foto von "Spieledaten nachladen"): ueberall "nicht abrufbar
(<urlopen error [Errno 97] Address family not supported by protocol>)" -
"Machen".

WAS DA PASSIERT. Python fragt fuer raw.githubusercontent.com nach allen
Adressen und probiert sie der Reihe nach: IPv4 und IPv6. Der MiSTer-Kernel
kann kein IPv6 - der Versuch scheitert immer mit Errno 97. Gezeigt wird
nur der LETZTE Fehler; der eigentliche (beim IPv4-Versuch) war dahinter
versteckt. Deshalb hier:

  1. NUR IPv4 (nur_ipv4()) - gibt es fuer einen Namen keine IPv4-Adresse,
     bleibt es beim Alten.
  2. DER ECHTE GRUND (grund()): DNS kaputt, von einem DNS-/Werbeblocker
     gesperrt (Antwort 0.0.0.0), abgewiesen, Zeitueberschreitung,
     Zertifikat, HTTP-Status.
  3. ZERTIFIKATE: zuerst mit den Stammzertifikaten, die MiSTer bzw. Update
     All mitbringen (CA_DATEIEN); nur wenn die Pruefung scheitert, ohne -
     wie bisher, aber einmal gesagt.
  4. RUECKFALL CURL: scheitert Python an der Verbindung, holt curl die
     Datei (der Installer kommt damit seit jeher durch). Was fuer einen
     Rechner geklappt hat, wird gemerkt.

Nur Standardbibliothek - laeuft in mister_gameinfo.py und mister_boxart.py.
"""
import os
import socket
import ssl
import subprocess
import urllib.error
import urllib.parse
import urllib.request

CA_DATEIEN = ("/etc/ssl/certs/cacert.pem",
              "/etc/ssl/certs/ca-certificates.crt",
              "/etc/ssl/cert.pem",
              "/etc/pki/tls/certs/ca-bundle.crt")
CURL = "curl"

_echt_getaddrinfo = socket.getaddrinfo


class NetzFehler(Exception):
    """Ein Abruf ging nicht - mit dem Grund in Worten. http: der HTTP-
    Status, wenn der Server geantwortet hat (dann ist das Netz in
    Ordnung)."""

    def __init__(self, text, http=None):
        Exception.__init__(self, text)
        self.http = http


def _nur_ipv4(host, port, family=0, type=0, proto=0, flags=0):
    if family in (0, socket.AF_UNSPEC):
        try:
            r = _echt_getaddrinfo(host, port, socket.AF_INET, type, proto,
                                  flags)
            if r:
                return r
        except socket.gaierror:
            pass
    return _echt_getaddrinfo(host, port, family, type, proto, flags)


def nur_ipv4():
    """socket.getaddrinfo so umstellen, dass bei "egal welche Familie"
    nur IPv4 kommt. Nur in den eigenen Skript-Prozessen aufrufen."""
    socket.getaddrinfo = _nur_ipv4


def ca_datei():
    for p in CA_DATEIEN:
        try:
            if os.path.getsize(p) > 0:
                return p
        except OSError:
            pass
    return None


_stand = {"ctx": None, "ungeprueft": False, "curl_zuerst": set(),
          "curl_hilft_nicht": set(), "gesagt": set()}


def _ctx():
    if _stand["ungeprueft"]:
        return ssl._create_unverified_context()
    if _stand["ctx"] is None:
        ca = ca_datei()
        try:
            _stand["ctx"] = ssl.create_default_context(cafile=ca) if ca \
                else ssl.create_default_context()
        except (OSError, ssl.SSLError):
            _stand["ctx"] = ssl.create_default_context()
    return _stand["ctx"]


def _ist_zertifikat(e):
    r = getattr(e, "reason", e)
    return isinstance(r, ssl.SSLError) or isinstance(e, ssl.SSLError)


def _ist_adresse(host):
    """Ist der "Name" schon eine IP-Adresse? Dann ist 127.0.0.1 kein
    Blocker, sondern gewollt."""
    try:
        socket.inet_aton(host)
        return host.count(".") == 3
    except (OSError, TypeError, ValueError):
        return ":" in str(host)


def grund(url, fehler):
    """Der Fehler in Worten - was der Nutzer pruefen kann."""
    if isinstance(fehler, urllib.error.HTTPError):
        return "Server antwortet mit HTTP %d" % fehler.code
    host = urllib.parse.urlsplit(url).hostname or url
    r = getattr(fehler, "reason", fehler)
    if _ist_zertifikat(fehler):
        return ("Zertifikat nicht pruefbar (%s) - stimmt die Uhrzeit des "
                "MiSTer?" % (getattr(r, "reason", None) or "SSL"))
    try:
        adressen = {a[4][0] for a in _echt_getaddrinfo(
            host, 443, socket.AF_INET, socket.SOCK_STREAM)}
    except socket.gaierror:
        return ("%s laesst sich nicht aufloesen (DNS) - Netz/Router "
                "pruefen" % host)
    except OSError:
        adressen = set()
    if adressen and not _ist_adresse(host) and all(
            a.startswith("0.") or a.startswith("127.") for a in adressen):
        return ("%s wird von einem DNS- oder Werbeblocker gesperrt "
                "(Antwort %s) - dort freigeben" % (host, sorted(adressen)[0]))
    if isinstance(r, socket.timeout) or "timed out" in str(r):
        return "Zeitueberschreitung bei %s" % host
    if isinstance(r, ConnectionRefusedError):
        return "%s weist die Verbindung ab" % host
    if isinstance(r, OSError) and r.strerror:
        return "%s: %s" % (host, r.strerror)
    return "%s: %s" % (host, r)


def _curl(url, timeout, kopf, ungeprueft):
    befehl = [CURL, "-4", "-fsSL", "--connect-timeout", "15",
              "--max-time", str(int(max(timeout, 20)))]
    for k, v in (kopf or {}).items():
        befehl += ["-H", "%s: %s" % (k, v)]
    ca = ca_datei()
    if ungeprueft:
        befehl.append("-k")
    elif ca:
        befehl += ["--cacert", ca]
    befehl.append(url)
    p = subprocess.run(befehl, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                       timeout=max(timeout, 20) + 10)
    return p.returncode, p.stdout, p.stderr.decode("utf-8", "replace")


# curl-Rueckgaben, bei denen es am Zertifikat liegt
CURL_SSL = (35, 51, 53, 54, 58, 59, 60, 64, 66, 77, 80, 82, 83, 90, 91)


def _per_curl(url, timeout, kopf):
    """-> Bytes oder None (curl fehlt oder kommt auch nicht durch)."""
    try:
        rc, daten, _err = _curl(url, timeout, kopf, _stand["ungeprueft"])
        if rc in CURL_SSL and not _stand["ungeprueft"]:
            rc, daten, _err = _curl(url, timeout, kopf, True)
    except (OSError, subprocess.SubprocessError):
        return None
    if rc == 22:
        raise NetzFehler("Server lehnt ab (HTTP-Fehler)", http=404)
    return daten if rc == 0 else None


def holen(url, timeout=60, kopf=None, sagen=print):
    """Die Datei als Bytes - oder NetzFehler mit dem Grund. Ein HTTP-
    Fehler (404: gibt es nicht) kommt sofort, ohne Rueckfall."""
    host = urllib.parse.urlsplit(url).hostname or ""
    if host in _stand["curl_zuerst"]:
        daten = _per_curl(url, timeout, kopf)
        if daten is not None:
            return daten
    req = urllib.request.Request(url, headers=dict(kopf or {}))
    try:
        try:
            with urllib.request.urlopen(req, timeout=timeout,
                                        context=_ctx()) as r:
                return r.read()
        except urllib.error.URLError as e:
            if isinstance(e, urllib.error.HTTPError) \
                    or not _ist_zertifikat(e) or _stand["ungeprueft"]:
                raise
            if "ssl" not in _stand["gesagt"]:
                _stand["gesagt"].add("ssl")
                sagen("  (%s - fahre ohne Pruefung fort)" % grund(url, e))
            _stand["ungeprueft"] = True
            with urllib.request.urlopen(req, timeout=timeout,
                                        context=_ctx()) as r:
                return r.read()
    except urllib.error.HTTPError as e:
        raise NetzFehler(grund(url, e), http=e.code)
    except (urllib.error.URLError, OSError, ssl.SSLError) as e:
        fehler = e
    text = grund(url, fehler)
    if host not in _stand["curl_hilft_nicht"]:
        daten = _per_curl(url, timeout, kopf)
        if daten is not None:
            _stand["curl_zuerst"].add(host)
            if "curl:" + host not in _stand["gesagt"]:
                _stand["gesagt"].add("curl:" + host)
                sagen("  (Python kommt nicht zu %s durch: %s - lade per "
                      "curl)" % (host, text))
            return daten
        _stand["curl_hilft_nicht"].add(host)
    raise NetzFehler(text)
