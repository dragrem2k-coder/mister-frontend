/* zwei.c - das kleine Bild (320x240) in den Speicher der Roehre (640x240).
 *
 * Der Speicher dort ist nicht gepuffert, jedes Byte ist teuer. Darum wird
 * mit dem zuletzt gezeigten Bild verglichen und nur geschrieben, was sich
 * geaendert hat, jeder Punkt zweimal nebeneinander.
 *
 * Uebersetzen:
 *   arm-linux-gnueabihf-gcc -shared -fPIC -O3 -std=gnu99 -march=armv7-a \
 *       -mfpu=neon -mfloat-abi=hard -o libzwei.so zwei.c
 *
 * Copyright (C) 2026 Dragrem2K. GPL-3.0-or-later.
 */
#include <stdint.h>
#include <string.h>
#ifdef __ARM_NEON
#include <arm_neon.h>
#endif

#define BREITE 320
#define HOEHE  240
#define BLOCK  8                     /* Punkte, die zusammen geprueft werden */

static void doppelt(const uint32_t *q, volatile uint32_t *z, int n)
{
#ifdef __ARM_NEON
	for (; n >= 4; n -= 4, q += 4, z += 8)
	{
		uint32x4_t a = vld1q_u32(q);
		uint32x4x2_t d = vzipq_u32(a, a);
		vst1q_u32((uint32_t *)z, d.val[0]);
		vst1q_u32((uint32_t *)z + 4, d.val[1]);
	}
#endif
	for (; n > 0; n--, q++, z += 2) z[0] = z[1] = *q;
}

/* flocken: n Rechtecke x, y, b, h, Farbe. Sie kommen erst hier ueber das
 * Bild (in misch), das Bild selbst bleibt sauber.
 * alles != 0: ohne Vergleich das ganze Bild. Rueckgabe: Punkte. */
int zwei_zeigen(const uint32_t *neu, uint32_t *alt, uint32_t *ziel, int alles,
	uint32_t *misch, const int32_t *flocken, int n)
{
	int summe = 0;
	if (n > 0)
	{
		memcpy(misch, neu, BREITE * HOEHE * 4);
		for (; n > 0; n--, flocken += 5)
		{
			int x0 = flocken[0] < 0 ? 0 : flocken[0], x1 = flocken[0] + flocken[2];
			int y0 = flocken[1] < 0 ? 0 : flocken[1], y1 = flocken[1] + flocken[3];
			if (x1 > BREITE) x1 = BREITE;
			if (y1 > HOEHE) y1 = HOEHE;
			for (int y = y0; y < y1; y++)
				for (int x = x0; x < x1; x++) misch[y * BREITE + x] = (uint32_t)flocken[4];
		}
		neu = misch;
	}
	for (int y = 0; y < HOEHE; y++, neu += BREITE, alt += BREITE, ziel += 2 * BREITE)
	{
		if (!alles && !memcmp(neu, alt, BREITE * 4)) continue;
		int x = 0;
		while (x < BREITE)
		{
			if (!alles && !memcmp(neu + x, alt + x, BLOCK * 4)) { x += BLOCK; continue; }
			int ab = x;
			do x += BLOCK;
			while (x < BREITE && (alles || memcmp(neu + x, alt + x, BLOCK * 4)));
			doppelt(neu + ab, ziel + 2 * ab, x - ab);
			memcpy(alt + ab, neu + ab, (x - ab) * 4);
			summe += x - ab;
		}
	}
	return summe;
}

/* ---------------------------------------------------------------------------
 * Test 16: die 640 Punkte wirklich nutzen.
 *
 * Gezeichnet wird weiter in 320x240. Aus jedem Punkt werden zwei halbe:
 *   - auf einem Cover, das es feiner gibt, die beiden echten halben Punkte -
 *     aber nur dort, wo im kleinen Bild noch genau dieses Cover zu sehen ist
 *     (nichts darueber gemalt, nichts weitergeblaettert),
 *   - sonst geglaettet: an schraegen Kanten nimmt die Haelfte die Farbe des
 *     Nachbarn an, wie Scale2x, senkrecht gemittelt. Flaechen und gerade
 *     Kanten bleiben, wie sie sind.
 *
 * felder: je Cover 6 Werte: x, y, b, h, kleines Bild, feines Bild (2*b breit).
 * schatten: was im Speicher der Roehre steht (640x240), damit nur geschrieben
 * wird, was sich aendert.
 */
#define HALB(a, b) (((((a) ^ (b)) & 0xFEFEFEFEu) >> 1) + ((a) & (b)))

static void glatt(const uint32_t *o, const uint32_t *m, const uint32_t *u,
	uint32_t *z, int a, int e)
{
	for (int x = a; x < e; x++)
	{
		const uint32_t p = m[x], B = o[x], H = u[x];
		uint32_t l = p, r = p;
		if (B != H)
		{
			const uint32_t D = x ? m[x - 1] : p, F = x < BREITE - 1 ? m[x + 1] : p;
			if (D != F)
			{
				if (D == B || D == H) l = HALB(D, p);
				if (F == B || F == H) r = HALB(F, p);
			}
		}
		z[2 * x] = l;
		z[2 * x + 1] = r;
	}
}

int zwei_fein(const uint32_t *neu, uint32_t *alt, uint32_t *ziel, int alles,
	uint32_t *misch, const int32_t *flocken, int n, uint32_t *schatten,
	const intptr_t *felder, int f)
{
	static int von[HOEHE + 2], bis[HOEHE + 2];
	uint32_t z[2 * BREITE];
	int summe = 0;
	if (n > 0)
	{
		memcpy(misch, neu, BREITE * HOEHE * 4);
		for (; n > 0; n--, flocken += 5)
		{
			int x0 = flocken[0] < 0 ? 0 : flocken[0], x1 = flocken[0] + flocken[2];
			int y0 = flocken[1] < 0 ? 0 : flocken[1], y1 = flocken[1] + flocken[3];
			if (x1 > BREITE) x1 = BREITE;
			if (y1 > HOEHE) y1 = HOEHE;
			for (int y = y0; y < y1; y++)
				for (int x = x0; x < x1; x++) misch[y * BREITE + x] = (uint32_t)flocken[4];
		}
		neu = misch;
	}
	/* wo hat sich etwas geaendert? */
	for (int y = 0; y < HOEHE; y++)
	{
		const uint32_t *q = neu + y * BREITE;
		uint32_t *a = alt + y * BREITE;
		int x0 = BREITE, x1 = 0;
		if (alles) { x0 = 0; x1 = BREITE; }
		else if (memcmp(q, a, BREITE * 4))
		{
			x0 = 0;
			while (!memcmp(q + x0, a + x0, BLOCK * 4)) x0 += BLOCK;
			x1 = BREITE;
			while (!memcmp(q + x1 - BLOCK, a + x1 - BLOCK, BLOCK * 4)) x1 -= BLOCK;
		}
		if (x0 < x1) memcpy(a + x0, q + x0, (x1 - x0) * 4);
		von[y + 1] = x0;
		bis[y + 1] = x1;
	}
	von[0] = von[HOEHE + 1] = BREITE;
	bis[0] = bis[HOEHE + 1] = 0;

	for (int y = 0; y < HOEHE; y++)
	{
		int a = von[y + 1], e = bis[y + 1];
		for (int i = 0; i < 3; i += 2)
		{
			if (von[y + i] < a) a = von[y + i];
			if (bis[y + i] > e) e = bis[y + i];
		}
		if (a >= e) continue;
		if (a > 0) a--;                 /* der Nachbar gehoert dazu */
		if (e < BREITE) e++;
		a &= ~(BLOCK - 1);
		e = (e + BLOCK - 1) & ~(BLOCK - 1);

		const uint32_t *m = neu + y * BREITE;
		glatt(y ? m - BREITE : m, m, y < HOEHE - 1 ? m + BREITE : m, z, a, e);

		for (int i = 0; i < f; i++)
		{
			const intptr_t *k = felder + 6 * i;
			const int fx = k[0], fy = k[1], fb = k[2], fh = k[3];
			if (y < fy || y >= fy + fh || fx >= e || fx + fb <= a) continue;
			const uint32_t *klein = (const uint32_t *)k[4] + (y - fy) * fb;
			const uint32_t *fein = (const uint32_t *)k[5] + (y - fy) * 2 * fb;
			int x0 = fx < a ? a : fx, x1 = fx + fb > e ? e : fx + fb;
			for (int x = x0; x < x1; x++)
				if (m[x] == klein[x - fx])
				{
					z[2 * x] = fein[2 * (x - fx)];
					z[2 * x + 1] = fein[2 * (x - fx) + 1];
				}
		}

		uint32_t *s = schatten + y * 2 * BREITE, *t = ziel + y * 2 * BREITE;
		for (int x = 2 * a; x < 2 * e; x += BLOCK)
		{
			if (!alles && !memcmp(z + x, s + x, BLOCK * 4)) continue;
			memcpy(s + x, z + x, BLOCK * 4);
#ifdef __ARM_NEON
			vst1q_u32(t + x, vld1q_u32(z + x));
			vst1q_u32(t + x + 4, vld1q_u32(z + x + 4));
#else
			memcpy(t + x, z + x, BLOCK * 4);
#endif
			summe += BLOCK;
		}
	}
	return summe;
}

/* ---------------------------------------------------------------------------
 * Test 16: das grosse Cover auf HDMI weich einblenden (weich.py).
 */
void zwei_kopieren(uint32_t *z, int zs, const uint32_t *q, int qs, int b, int h)
{
	for (; h > 0; h--, z += zs, q += qs) memcpy(z, q, b * 4);
}

/* z = alt + (neu - alt) * k / 256, k 0 bis 256. alt 0: die Farbe f. */
void zwei_mischen(uint32_t *z, int zs, const uint32_t *alt, uint32_t f,
	const uint32_t *neu, int b, int h, int k)
{
	const uint32_t n = k, a = 256 - k;
	for (; h > 0; h--, z += zs, neu += b)
	{
		int x = 0;
#ifdef __ARM_NEON
		const uint8x8_t kn = vdup_n_u8(k > 255 ? 255 : k), ka = vdup_n_u8(255 - (k > 255 ? 255 : k));
		const uint8x8_t fv = vreinterpret_u8_u32(vdup_n_u32(f));
		if (k < 256) for (; x + 2 <= b; x += 2)
		{
			const uint8x8_t v = alt ? vreinterpret_u8_u32(vld1_u32(alt + x)) : fv;
			uint16x8_t s = vmull_u8(vreinterpret_u8_u32(vld1_u32(neu + x)), kn);
			s = vmlal_u8(s, v, ka);
			vst1_u32(z + x, vreinterpret_u32_u8(vshrn_n_u16(vsraq_n_u16(s, s, 8), 8)));
		}
#endif
		for (; x < b; x++)
		{
			const uint32_t p = neu[x], v = alt ? alt[x] : f;
			const uint32_t rb = (((p & 0xFF00FFu) * n + (v & 0xFF00FFu) * a) >> 8) & 0xFF00FFu;
			const uint32_t ag = (((p >> 8) & 0xFF00FFu) * n + ((v >> 8) & 0xFF00FFu) * a) & 0xFF00FF00u;
			z[x] = rb | ag;
		}
		if (alt) alt += b;
	}
}
