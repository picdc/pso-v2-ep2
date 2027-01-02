import sys,re
p=sys.argv[1]; t=open(p).read()
def r(a,b):
    global t; assert t.count(a)==1,(a,t.count(a)); t=t.replace(a,b)
r('static void maple_DoDma()\n{','''// Phase 500 : journal des commandes (PSO_MAPLE_JOURNAL) et réponses faussées (fichier PSO_MAPLE_FAUTE, relu à chaque commande).
// Ligne du fichier : port commande genre valeur ; port 0 carte 1, 1 carte 2, 5 manette, -1 tous ; commande -1 toutes.
#include <cstdio>
#include <cstdlib>
static u32 p500_retard;                                    // millisecondes ajoutées à ce DMA ; 0xFFFFFFFF : jamais fini
static void p500(u32 bus, u32 port, u32 cmd, const u32 *in, u32 inlen, u32 *out, u32& outlen)
{
	static const char *jn = getenv("PSO_MAPLE_JOURNAL"), *fn = getenv("PSO_MAPLE_FAUTE");
	static FILE *j = jn ? fopen(jn, "w") : nullptr;
	u32 avant = out[0];
	char genre[16] = "";
	int p, c, v = 0;
	if (fn && bus == 0)
		if (FILE *f = fopen(fn, "r"))
		{
			while (fscanf(f, "%d %d %15s %i", &p, &c, genre, &v) == 4)
			{
				if ((p == -1 || p == (int)port) && (c == -1 || c == (int)cmd))
				{
					std::string g = genre;
					if (g == "muet") { out[0] = 0xFFFFFFFF; outlen = 4; }
					else if (g == "erreur") { out[0] = (out[0] & 0x00FFFF00) | (v & 0xFF); outlen = 4; }	// code de réponse v, sans données
					else if (g == "brut") { out[0] = v; outlen = 4; }
					else if (g == "long") { for (u32 i = outlen / 4; i < (u32)v + 1; i++) out[i] = 0xA5A50000 + i; out[0] = (out[0] & 0x00FFFFFF) | (v << 24); outlen = (v + 1) * 4; }
					else if (g == "court") { out[0] = (out[0] & 0x00FFFFFF) | (v << 24); outlen = (v + 1) * 4; }
					else if (g == "fonction") { if (outlen > 4) out[1] = v; }
					else if (g == "lent") p500_retard = std::max(p500_retard, (u32)v);
					else if (g == "jamais") p500_retard = 0xFFFFFFFF;
					break;
				}
				genre[0] = 0;
			}
			fclose(f);
		}
	if (j && (cmd != 9 || port != 5 || genre[0]))
	{
		fprintf(j, "%llu bus%d port%d cmd=%d in=%d %08x %08x rep=%08x->%08x out=%d %s\\n", (unsigned long long)(sh4_sched_now64() / 200000), bus, port, cmd, inlen,
				inlen > 4 ? in[1] : 0, inlen > 8 ? in[2] : 0, avant, out[0], outlen, genre);
		fflush(j);
	}
}

static void maple_DoDma()
{
	p500_retard = 0;''')
r('''RawDma(&p_data[0], inlen, outbuf);
''','''RawDma(&p_data[0], inlen, outbuf);
				p500(bus, port, command, p_data, inlen, outbuf, outlen);
''')
r('''		sh4_sched_request(maple_schid, cycles);
''','''		if (p500_retard == 0xFFFFFFFF)
			return;
		if (p500_retard)
			cycles = std::min<u64>((u64)cycles + (u64)p500_retard * (SH4_MAIN_CLOCK / 1000), 0x70000000);
		sh4_sched_request(maple_schid, cycles);
''')
open(p,'w').write(t)
