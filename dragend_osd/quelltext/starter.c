/*
Dragend-OSD: der Starter.

In der MiSTer.ini steht fuer das Menue  main=dragend_osd/start/MiSTer.
Das Original startet dann dieses kleine Programm, noch bevor es sein eigenes
Menue zeigt, und dieses startet das Hauptprogramm des Dragend-OSD.

Warum nicht direkt: laesst sich ein dort genanntes Programm nicht ausfuehren
(kaputte Datei, halb entpackt), startet das Original den MiSTer neu, wieder
und wieder. Der Starter wird nur beim Einschalten der Funktion hingelegt,
vorher geprueft und danach nicht mehr beschrieben. Er raeumt sich selbst aus
dem Weg, wenn etwas nicht stimmt. Dann kommt das normale Menue.

Copyright (C) 2026 Dragrem2K. SPDX-License-Identifier: GPL-3.0-or-later
*/
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <fcntl.h>
#include <unistd.h>
#include <time.h>

#ifndef WURZEL
#define WURZEL "/media/fat"
#endif
#ifndef TMP
#define TMP "/tmp"
#endif
#define D        WURZEL "/dragend_osd"
#define ORIGINAL WURZEL "/MiSTer"
#define ICH      D "/start/MiSTer"
#define RUHT     D "/start/ruht"
#define NEU      D "/MiSTer"
#define LAEUFT   D "/start_laeuft"
#define AUTO     D "/autostart"
#define DIREKT   TMP "/dragend_direkt"
#define PROTOKOLL TMP "/dragend_osd_wechsel.log"
#ifndef BOOTID
#define BOOTID   "/proc/sys/kernel/random/boot_id"
#endif

static double hoch(void)
{
	double s = 1e9;
	const char *e = getenv("DOSD_PRUEF_HOCH");
	if (e) return atof(e);
	FILE *f = fopen("/proc/uptime", "r");
	if (f) { if (fscanf(f, "%lf", &s) != 1) s = 1e9; fclose(f); }
	return s;
}

static void sag(const char *t)
{
	FILE *f = fopen(PROTOKOLL, "a");
	if (!f) return;
	fprintf(f, "Starter (%.1f s): %s\n", hoch(), t);
	fclose(f);
}

static int lies(const char *pfad, char *s, int n)
{
	int fd = open(pfad, O_RDONLY | O_CLOEXEC), l = 0;
	s[0] = 0;
	if (fd < 0) return -1;
	l = read(fd, s, n - 1);
	close(fd);
	if (l < 0) l = 0;
	s[l] = 0;
	s[strcspn(s, "\r\n")] = 0;
	return l;
}

static void leer(const char *pfad)
{
	int fd = open(pfad, O_WRONLY | O_CREAT | O_CLOEXEC, 0644);
	if (fd >= 0) close(fd);
}

/* Aus dem Weg gehen. Nur wenn das klappt, darf das Original starten: es
   wuerde sonst sofort wieder hier landen. */
static void zurueck(char **a)
{
	if (rename(ICH, RUHT)) { sag("kann mich nicht wegraeumen"); return; }
	sync();
	unlink(DIREKT);
	execl(ORIGINAL, ORIGINAL, a[1] ? a[1] : "", a[1] ? a[2] : NULL, NULL);
}

int main(int argc, char **argv)
{
	char *a[3] = { argv[0], argc > 1 ? argv[1] : NULL, argc > 2 ? argv[2] : NULL };
	char id[64], alt[64];

	if (argc > 1 && !strcmp(argv[1], "--probe")) { puts("dragend-starter 1"); return 0; }

	/* Nur beim Einschalten und nur mit Autostart. Spaeter (Rueckkehr aus
	   einem Kern mit eigenem Hauptprogramm) geht es einfach weiter. */
	if (hoch() < 60 && !access(AUTO, F_OK) && lies(BOOTID, id, sizeof(id)) > 8)
	{
		if (lies(LAEUFT, alt, sizeof(alt)) >= 0 && strcmp(alt, id))
		{
			sag("das letzte Einschalten kam nicht zu Ende, diesmal das Original");
			zurueck(a);
		}
		else if (strcmp(alt, id))
		{
			int fd = open(LAEUFT, O_WRONLY | O_CREAT | O_TRUNC | O_CLOEXEC, 0644);
			if (fd >= 0)
			{
				if (write(fd, id, strlen(id)) < 0) {}
				fsync(fd);
				close(fd);
			}
			if (!access(WURZEL "/frontend/dragend_frontend.py", F_OK) &&
				!access(D "/zwei_frontend.py", F_OK) &&
				access(WURZEL "/frontend/disable", F_OK)) leer(DIREKT);
			sag("das Dragend-OSD startet sofort");
		}
	}

	/* Nach aussen heisst das Hauptprogramm immer /media/fat/MiSTer */
	execl(NEU, ORIGINAL, a[1] ? a[1] : "", a[1] ? a[2] : NULL, NULL);
	sag("das Dragend-OSD laesst sich nicht starten, also das Original");
	zurueck(a);
	/* Karte nur lesbar und Programm kaputt: das Original wenigstens
	   versuchen, langsam, damit man es ausschalten kann */
	sleep(5);
	execl(ORIGINAL, ORIGINAL, "", NULL);
	return 1;
}
