"""Fabrique en.html, la version anglaise, à partir de index.html et de traduction/en.json.

    python3 traduction/traduire.py

À relancer après chaque modification de index.html. Le script s’arrête si un texte français n’a pas de traduction.
en.json contient « code » (remplacements exacts), « textes » (français vers anglais), « garder » (textes laissés tels quels)
et « donnees » (vocabulaire des fiches, traduit dans le navigateur). Dans les textes, {1} est une valeur calculée,
<a1> un lien, ~ une espace insécable.
"""
import json, re, sys
from pathlib import Path

ICI = Path(__file__).parent
ENLIGNE = {'b', 'i', 'em', 'strong', 'br', 'a', 'span', 'code'}
ATTRIBUTS = re.compile(r'(\s(?:title|alt|aria-label|placeholder|content)=")([^"]*)(")')
BALISE = re.compile(r'<!--.*?-->|</?([a-zA-Z][\w-]*)[^<>]*>', re.S)
EXPR = 0xE000  # une expression ${…} tient dans un caractère à usage privé le temps du découpage


class Traduction:
    def __init__(self, textes, garder=()):
        self.textes, self.garder, self.vus, self.manque = textes, set(garder), set(), []

    def texte(self, brut):
        """Traduit un morceau de texte, balises en ligne comprises."""
        coeur = brut.strip()
        if not coeur:
            return brut
        pieces = []
        def jeton(m):
            pieces.append(m.group(0))
            return '{%d}' % len(pieces) if len(m.group(0)) == 1 else '<a%d>' % len(pieces)
        cle = re.sub('[\ue000-\uf8ff]|<(?:a|span|i|b) [^<>]*>', jeton, coeur)
        cle = re.sub(r'\s+', ' ', cle.replace('&nbsp;', '~').replace('\u00a0', '~').replace('\u202f', '~'))
        if cle in self.textes:
            self.vus.add(cle)
            en = self.textes[cle]
            if sorted(re.findall(r'\{\d+\}|<a\d+>', cle)) != sorted(re.findall(r'\{\d+\}|<a\d+>', en)):
                sys.exit(f'valeurs différentes : {cle!r} / {en!r}')
            en = re.sub(r'\{(\d+)\}|<a(\d+)>', lambda m: pieces[int(m.group(1) or m.group(2)) - 1], en).replace('~', '&nbsp;')
        else:
            if cle not in self.garder and re.search('[A-Za-zÀ-ÿ]', re.sub(r'<[^<>]*>|&\w+;', '', cle)):
                self.manque.append(cle)
            en = re.sub(r'(?:\s|&nbsp;)+([%:;?!])(?=\s|<|$)', r'\1', coeur)
            if coeur[0] in '%:;?!':
                return en + brut[len(brut.rstrip()):]
        return brut[:len(brut) - len(brut.lstrip())] + en + brut[len(brut.rstrip()):]

    def html(self, s):
        """Découpe aux balises de bloc ; les attributs lisibles sont traduits à part."""
        s = BALISE.sub(lambda m: ATTRIBUTS.sub(lambda a: a.group(1) + self.texte(a.group(2)) + a.group(3), m.group(0)), s)
        sortie, debut = [], 0
        for m in BALISE.finditer(s):
            pastille = m.group(1) == 'i' and (s.startswith('</i>', m.end()) or m.group(0) == '</i>' and s[m.start() - 1] == '>')
            if m.group(1) in ENLIGNE and not pastille:
                continue
            sortie += [self.texte(s[debut:m.start()]), m.group(0)]
            debut = m.end()
        return ''.join(sortie) + self.texte(s[debut:])

    def js(self, s, i=0, fin=None):
        """Recopie le script en traduisant ses chaînes. Renvoie (texte, position)."""
        out, avant = [], '('
        while i < len(s):
            c = s[i]
            if fin and c == fin:
                return ''.join(out), i
            if s.startswith('//', i) or s.startswith('/*', i):
                j = s.find('\n', i) if s[i + 1] == '/' else s.index('*/', i) + 2
                out.append(s[i:j]); i = j; continue
            if c == '/' and (avant in '(,=:[!&|?{;' or re.search(r'return\s*$', s[max(0, i - 8):i])):
                m = re.compile(r'/(?:\\.|\[(?:\\.|[^\]\\])*\]|[^/\\\[])+/\w*').match(s, i)
                out.append(m.group(0)); i = m.end(); avant = '/'; continue
            if c in '\'"':
                j = i + 1
                while s[j] != c:
                    j += 2 if s[j] == '\\' else 1
                out.append(c + self.html(s[i + 1:j].replace("\\'", "'")).replace(c, '\\' + c) + c if '<' not in s[i:j]
                           else c + self.html(s[i + 1:j]) + c)
                i = j + 1; avant = c; continue
            if c == '`':
                t, exprs, j = '', [], i + 1
                while s[j] != '`':
                    if s.startswith('${', j):
                        e, j = self.js(s, j + 2, '}')
                        t += chr(EXPR + len(exprs)); exprs.append('${' + e + '}'); j += 1
                    else:
                        t += s[j]; j += 1
                t = self.html(t)
                out.append('`' + re.sub('[\ue000-\uf8ff]', lambda m: exprs[ord(m.group(0)) - EXPR], t) + '`')
                i = j + 1; avant = '`'; continue
            if c == '{' :
                bloc, j = self.js(s, i + 1, '}')
                out.append('{' + bloc + '}'); i = j + 1; avant = '}'; continue
            out.append(c)
            if not c.isspace():
                avant = c
            i += 1
        return ''.join(out), i

    def page(self, source):
        sortie = []
        for bloc in re.split(r'(<style>.*?</style>|<script>.*?</script>)', source, flags=re.S):
            if bloc.startswith('<style>'):
                sortie.append(bloc)
            elif bloc.startswith('<script>'):
                sortie.append('<script>' + self.js(bloc[8:-9])[0] + '</script>')
            else:
                sortie.append(self.html(bloc))
        return ''.join(sortie)


def main():
    regles = json.loads((ICI / 'en.json').read_text('utf-8'))
    source = (ICI.parent / 'index.html').read_text('utf-8')
    for fr, en in regles['code']:
        if source.count(fr) != 1:
            sys.exit(f'remplacement trouvé {source.count(fr)} fois au lieu d’une : {fr}')
        source = source.replace(fr, en)
    t = Traduction(regles['textes'], regles['garder'])
    page = t.page(source).replace('@DONNEES@', json.dumps(regles['donnees'], ensure_ascii=False, separators=(',', ':')))
    francais = re.compile(r"[À-ÿœ’«»]|^(?=.*\s).*(?<![\w-])(?:de|du|des|la|le|les|un|une|et|ou|en|sur|par|pas|au|aux|dans|avec|sans)(?![\w-])", re.I)
    oublis = [m for m in dict.fromkeys(t.manque) if francais.search(m)]
    if oublis:
        sys.exit('Sans traduction dans en.json :\n  ' + '\n  '.join(oublis))
    inutiles = set(regles['textes']) - t.vus
    if inutiles:
        print('Traductions qui ne servent plus :\n  ' + '\n  '.join(sorted(inutiles)))
    (ICI.parent / 'en.html').write_text(page, 'utf-8')
    print('en.html écrit,', len(t.vus), 'textes traduits')


if __name__ == '__main__':
    main()
