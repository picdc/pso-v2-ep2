import sys
p=sys.argv[1]; t=open(p).read()
a='''void WriteSample(s16 r, s16 l)
{
'''
assert t.count(a)==1
t=t.replace(a,'''// Phase 500 : niveau sonore (moyenne quadratique) tous les dixièmes de seconde de jeu, dans le fichier PSO_SON
#include <cstdio>
#include <cstdlib>
#include <cmath>
static void p500_son(s16 r, s16 l)
{
	static const char *nom = getenv("PSO_SON");
	static FILE *f = nom ? fopen(nom, "w") : nullptr;
	static double somme;
	static int n, k;
	if (!f)
		return;
	somme += (double)r * r + (double)l * l;
	if (++n == 4410)
	{
		fprintf(f, "%d %.0f\\n", k++, std::sqrt(somme / (2 * n)));
		fflush(f);
		n = 0;
		somme = 0;
	}
}

void WriteSample(s16 r, s16 l)
{
	p500_son(r, l);
''')
open(p,'w').write(t)
