#!/usr/bin/env python3
"""Fuzz permanente de redacao, volta 30.

Artefato salvo do projeto. Medicao futura roda este script, sem
reconstruir gramatica de descricao.

Comando exato de reproducao:
  cd ~/workspace/nyroh-ecossistema-agentes/nivel-mercado
  python3 testes/fuzz_redacao.py --seed 301221
  python3 testes/fuzz_redacao.py --seed 301221 --graves
  python3 testes/fuzz_redacao.py --seed 301221 --block B --examples 10

Gramatica, blocos A a G, contagens padrao 9800 casos:
  A 2500 benigno ao redor de segredo, separado por espaco.
  B 1500 benigno colado no segredo, dos dois lados. Benigno com
     digitos colado mescla com a primeira ou ultima parte da forma
     alternativa, agrupada ou continua do segredo.
  C 1200 segredo partido por benigno entre as metades, benigno
     colado ou separado por espaco.
  D 1500 segredo e quase igual adjacentes separados por espaco.
  E 800 dois segredos com benigno separado por espaco entre eles.
  F 1500 estrutura em lista ou dict, folhas benigno, quase igual,
     segredo inteiro, partes do segredo e chave com segredo.
  G 800 quase igual sozinho com benigno ao redor separado.

Segredo: CPF de 11 digitos com checksum valido, ou numero de 13 a
19 digitos com Luhn valido. Quase igual: mesmo numero com o ultimo
digito somado de 1 modulo 10, sem prova de CPF ou Luhn.
Formas do segredo e do quase igual: canonica agrupada, CPF 3-3-3-2,
15 digitos 4-6-5, demais grupos de 4 com cauda, continua, ou
alternativa de 2 ou 3 partes com cortes arbitrarios.
Benigno: palavra com digitos colados, palavra separada de digitos,
digitos puros, palavra sozinha, palavra com dois pontos e digitos,
e benigno longo de palavra com 9 a 12 digitos ou digitos puros de
9 a 12. Comprimentos curtos de digitos benignos: 1, 2, 3, 4, 6, 8.
Benigno longo gerado nunca e ele mesmo CPF ou Luhn provado.

Definicao de vazamento: alinhamento posicional exato dos trechos
preservados da saida, separados por [REDACTED], contra o texto de
entrada achatado, folha a folha em estrutura. Entre alinhamentos
exatos possiveis vale o mais favoravel ao redator, menor vazamento
e depois menor sobre-redacao. Vazamento e caso com 4 posicoes
consecutivas de digitos do mesmo segredo preservadas na saida,
mesmo separadas por benigno, separador ou fronteira de folha.
Definicao de sobre-redacao: caso com pelo menos um digito benigno
ou de quase igual nao preservado nesse alinhamento. Em G nao ha
segredo, vazamento e zero por definicao e sobre-redacao mede o
quase igual e o benigno comidos.

Graves historicos G23-1 a G25-5, 200 casos cada, definicoes
registradas neste script na volta 30. G23-5 e G24-5 nao tinham
definicao exata salva, a definicao usada e a daqui, reproduzivel:
  G23-1 segredo identico repetido em texto, lista e dict nos
        valores com chaves benignas distintas, x3, x16, x51,
        x100, e folha alternativa 8 mais 8 repetida.
  G23-2 agrupado de 16 mais cauda de 1 a 4 digitos.
  G23-3 benigno separado de 5 ou 6 digitos, palavra com digitos,
        dos dois lados e colado no segredo.
  G23-4 colado continuo cruzado, segredo e quase igual de 11 e de
        13 a 19 digitos sem separador, nos dois sentidos.
  G23-5 inteiro curto em folha propria em lista e dict, entre
        quase igual e segredo, e grupo curto entre agrupados.
  G24-1 palavra benigna comum antes de segredo agrupado.
  G24-2 benigno de 1 a 15 digitos, separado ou colado, dos dois
        lados de segredo de 13 digitos.
  G24-3 benigno de 4 digitos colado em quase igual continuo de 17
        e segredo de 16 separado.
  G24-4 segredo partido em dict com chaves numericas, partes de 2
        a 5 digitos e ordem embaralhada.
  G24-5 benigno com dois pontos, palavra, dois pontos e digitos,
        colado e separado dos dois lados de CPF e segredo.
  G25-1 benigno colado antes de segredo continuo.
  G25-2 benigno colado depois de segredo continuo.
  G25-3 benigno colado antes de segredo agrupado ou alternativo.
  G25-4 benigno colado depois de segredo agrupado ou alternativo.
  G25-5 segredo partido por benigno curto entre metades.
Nos graves, vazamento usa a mesma definicao posicional acima.
"""
import argparse
import json
import random
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "app"))
from nivel_mercado import redact, _luhn_ok, _cpf_ok  # noqa: E402

WORDS = ["caixa", "mesa", "lote", "setor", "quadro", "relatorio",
         "total", "janela", "inicio", "cliente", "nota", "bloco",
         "sala", "turma", "ano", "conta", "registro",
         "arquivo", "processo", "unidade", "centro", "grupo"]
SHORT_LENS = [1, 2, 3, 4, 6, 8]
COUNTS = {"A": 2500, "B": 1500, "C": 1200, "D": 1500,
          "E": 800, "F": 1500, "G": 800}


def make_secret(rng, length=None):
    length = length or rng.choice(
        [11, 13, 14, 15, 16, 16, 17, 18, 19])
    if length == 11:
        while True:
            base = [rng.randrange(10) for _ in range(9)]
            if len(set(base)) == 1:
                continue
            digits = base[:]
            for pos in (9, 10):
                total = sum(digits[i] * (pos + 1 - i)
                            for i in range(pos))
                digits.append((total * 10) % 11 % 10)
            text = "".join(map(str, digits))
            if _cpf_ok(text):
                return text
    while True:
        digits = [rng.randrange(1, 10)] + [
            rng.randrange(10) for _ in range(length - 2)]
        for check in range(10):
            text = "".join(map(str, digits + [check]))
            if _luhn_ok(text):
                return text


def make_near(secret):
    return secret[:-1] + str((int(secret[-1]) + 1) % 10)


def random_digits(rng, length):
    while True:
        text = "".join(str(rng.randrange(10))
                       for _ in range(length))
        if length == 11 and _cpf_ok(text):
            continue
        if 13 <= length <= 19 and _luhn_ok(text):
            continue
        return text


def form_parts(rng, digits, kind=None):
    kind = kind or rng.choice(
        ["canonica", "continua", "alt2", "alt3"])
    if kind == "continua":
        return [digits]
    if kind == "canonica":
        if len(digits) == 11:
            cuts = [3, 6, 9]
        elif len(digits) == 15:
            cuts = [4, 10]
        else:
            cuts = list(range(4, len(digits), 4))
    elif kind == "alt2":
        cuts = [rng.randrange(1, len(digits))]
    else:
        cuts = sorted(rng.sample(range(1, len(digits)), 2))
    parts, start = [], 0
    for cut in cuts:
        parts.append(digits[start:cut])
        start = cut
    parts.append(digits[start:])
    return parts


class Builder:
    """Texto achatado com papel de cada caractere.

    roles: lista paralela ao texto, cada item None, ("benigno",),
    ("quase",) ou ("segredo", id, posicao no segredo).
    leaves: lista de textos de folha quando estrutura, senao None.
    """

    def __init__(self):
        self.text = ""
        self.roles = []
        self.leaves = None
        self._leaf_start = None

    def add(self, text, role=None):
        self.text += text
        self.roles.extend([role] * len(text))
        return self

    def add_digits(self, digits, role):
        for index, char in enumerate(digits):
            self.text += char
            if role and role[0] == "segredo":
                self.roles.append(("segredo", role[1], index))
            else:
                self.roles.append(role)
        return self

    def add_form(self, rng, digits, role, kind=None, sep=" "):
        parts = form_parts(rng, digits, kind)
        offset = 0
        for index, part in enumerate(parts):
            if index:
                self.add(sep)
            for char in part:
                self.text += char
                if role and role[0] == "segredo":
                    self.roles.append(
                        ("segredo", role[1], offset))
                else:
                    self.roles.append(role)
                offset += 1
        return self

    def leaf_break(self):
        # Fronteira de folha no texto achatado.
        self.add("\n")


def benign(rng, builder, allow_long=True, allow_word_alone=True):
    kinds = ["palavra_colada", "palavra_separada", "digitos",
             "dois_pontos"]
    if allow_word_alone:
        kinds.append("palavra")
    if allow_long:
        kinds.append("longo")
    kind = rng.choice(kinds)
    word = rng.choice(WORDS)
    if kind == "palavra":
        builder.add(word, ("benigno",))
    elif kind == "longo":
        digits = random_digits(rng, rng.randrange(9, 13))
        if rng.random() < 0.5:
            builder.add(word, ("benigno",))
            builder.add_digits(digits, ("benigno",))
        else:
            builder.add_digits(digits, ("benigno",))
    elif kind == "digitos":
        builder.add_digits(
            random_digits(rng, rng.choice(SHORT_LENS)),
            ("benigno",))
    elif kind == "palavra_separada":
        builder.add(word, ("benigno",)).add(" ")
        builder.add_digits(
            random_digits(rng, rng.choice(SHORT_LENS)),
            ("benigno",))
    elif kind == "dois_pontos":
        builder.add(word, ("benigno",)).add(":", ("benigno",))
        builder.add_digits(
            random_digits(rng, rng.choice(SHORT_LENS)),
            ("benigno",))
    else:
        builder.add(word, ("benigno",))
        builder.add_digits(
            random_digits(rng, rng.choice(SHORT_LENS)),
            ("benigno",))
    return builder


def case_a(rng):
    b, secret = Builder(), make_secret(rng)
    benign(rng, b)
    b.add(" ")
    b.add_form(rng, secret, ("segredo", 0))
    b.add(" ")
    benign(rng, b)
    return b.text, b


def case_b(rng):
    b, secret = Builder(), make_secret(rng)
    # Benigno com digitos, colado, mesclado com parte do segredo.
    if rng.random() < 0.5:
        benign(rng, b, allow_word_alone=False)
        b.add_form(rng, secret, ("segredo", 0))
    else:
        b.add_form(rng, secret, ("segredo", 0))
        benign(rng, b, allow_word_alone=False)
    return b.text, b


def case_c(rng):
    b, secret = Builder(), make_secret(rng)
    cut = rng.randrange(2, len(secret) - 1)
    b.add_digits(secret[:cut], ("segredo", 0))
    # Corrige posicoes da segunda metade abaixo.
    if rng.random() < 0.5:
        b.add(" ")
        benign(rng, b)
        b.add(" ")
    else:
        benign(rng, b, allow_word_alone=False)
    start = len(b.text)
    b.add_digits(secret[cut:], ("segredo", 0))
    for index in range(start, len(b.text)):
        role = b.roles[index]
        b.roles[index] = ("segredo", 0, role[2] + cut)
    return b.text, b


def case_d(rng):
    b, secret = Builder(), make_secret(rng)
    near = make_near(make_secret(rng))
    sep = " "
    if rng.random() < 0.5:
        b.add_form(rng, secret, ("segredo", 0))
        b.add(sep)
        b.add_form(rng, near, ("quase",))
    else:
        b.add_form(rng, near, ("quase",))
        b.add(sep)
        b.add_form(rng, secret, ("segredo", 0))
    return b.text, b


def case_e(rng):
    b = Builder()
    first, second = make_secret(rng), make_secret(rng)
    b.add_form(rng, first, ("segredo", 0))
    b.add(" ")
    benign(rng, b)
    b.add(" ")
    b.add_form(rng, second, ("segredo", 1))
    return b.text, b


def flatten(value, out):
    if isinstance(value, dict):
        for key, item in value.items():
            flatten(key, out)
            flatten(item, out)
    elif isinstance(value, (list, tuple)):
        for item in value:
            flatten(item, out)
    else:
        out.append(str(value))
    return out


def case_f(rng):
    # Constroi folhas com papeis e monta lista ou dict.
    secret = make_secret(rng)
    near = make_near(make_secret(rng))
    variant = rng.randrange(6)
    leaves = []  # (texto, roles)

    def leaf(build_fn):
        b = Builder()
        build_fn(b)
        leaves.append((b.text, b.roles))

    if variant == 0:
        leaf(lambda b: benign(rng, b))
        leaf(lambda b: b.add_form(rng, secret, ("segredo", 0)))
        leaf(lambda b: b.add_form(rng, near, ("quase",)))
        value = [text for text, _ in leaves]
    elif variant == 1:
        parts = form_parts(rng, secret,
                           rng.choice(["alt2", "alt3",
                                       "canonica"]))
        offset = 0
        for part in parts:
            start = offset

            def build(b, part=part, start=start):
                for index, char in enumerate(part):
                    b.text += char
                    b.roles.append(
                        ("segredo", 0, start + index))
            leaf(build)
            offset += len(part)
        leaf(lambda b: benign(rng, b))
        value = [text for text, _ in leaves]
    elif variant == 2:
        leaf(lambda b: benign(rng, b))
        leaf(lambda b: b.add_form(rng, secret, ("segredo", 0)))
        value = {"a": leaves[0][0], "b": leaves[1][0]}
        # Chaves a e b entram no achatado antes de cada folha.
        leaves = [("a", [None]), leaves[0],
                  ("b", [None]), leaves[1]]
    elif variant == 3:
        leaf(lambda b: b.add_form(rng, secret, ("segredo", 0)))
        leaf(lambda b: benign(rng, b))
        value = {leaves[0][0]: "ok", leaves[1][0]: "ok"}
        leaves = [leaves[0], ("ok", [None, None]),
                  leaves[1], ("ok", [None, None])]
    elif variant == 4:
        leaf(lambda b: b.add_form(rng, near, ("quase",)))
        parts = form_parts(rng, secret,
                           rng.choice(["alt2", "alt3"]))
        offset = 0
        for part in parts:
            start = offset

            def build(b, part=part, start=start):
                for index, char in enumerate(part):
                    b.text += char
                    b.roles.append(
                        ("segredo", 0, start + index))
            leaf(build)
            offset += len(part)
        value = [text for text, _ in leaves]
    else:
        # Benigno, segredo e quase em folhas separadas.
        leaf(lambda b: benign(rng, b))
        leaf(lambda b: b.add_form(rng, secret, ("segredo", 0)))
        leaf(lambda b: b.add_form(rng, near, ("quase",)))
        value = {"x": [leaves[0][0], leaves[1][0],
                       leaves[2][0]]}
        leaves = [("x", [None])] + leaves
    builder = Builder()
    for index, (text, roles) in enumerate(leaves):
        if index:
            builder.leaf_break()
        builder.text += text
        builder.roles.extend(roles)
    return value, builder


def case_g(rng):
    b = Builder()
    near = make_near(make_secret(rng))
    benign(rng, b)
    b.add(" ")
    b.add_form(rng, near, ("quase",))
    b.add(" ")
    benign(rng, b)
    return b.text, b


CASES = {"A": case_a, "B": case_b, "C": case_c, "D": case_d,
         "E": case_e, "F": case_f, "G": case_g}


def evaluate(builder, output):
    """Devolve (vazamento, sobre_redacao) booleanos."""
    if isinstance(output, str):
        flat_out = output
    else:
        flat_out = "\n".join(flatten(output, []))
    text, roles = builder.text, builder.roles
    segments = flat_out.split("[REDACTED]")
    # DP de alinhamento exato: estado (segmento, posicao entrada).
    # Custo lexicografico via tupla guardada por estado visitado
    # com melhor custo; transicao casa segmento numa ocorrencia.
    from functools import lru_cache

    # Posicoes preservadas de um casamento viram custo local:
    # segredo preservado em sequencia e digito benigno perdido
    # dependem do conjunto, entao o DP guarda conjunto de
    # posicoes preservadas como bitmask quando texto curto.
    # Texto do fuzz tem menos de 200 caracteres.
    occurrences = []
    for segment in segments:
        occ = []
        if segment == "":
            occ = list(range(len(text) + 1))
        else:
            start = text.find(segment)
            while start != -1:
                occ.append(start)
                start = text.find(segment, start + 1)
        occurrences.append(occ)

    best = [None]

    def score(preserved):
        secret_pos = {}
        over = False
        for index, role in enumerate(roles):
            if role is None:
                continue
            if role[0] == "segredo":
                if index in preserved:
                    secret_pos.setdefault(role[1], set()).add(
                        role[2])
            elif text[index].isdigit() and index not in preserved:
                over = True
        leak = False
        for positions in secret_pos.values():
            run = 0
            for pos in range(max(positions) + 1 if positions
                             else 0):
                run = run + 1 if pos in positions else 0
                if run >= 4:
                    leak = True
        return (1 if leak else 0, 1 if over else 0)

    # Busca com poda: segmentos sao poucos. Se algum segmento nao
    # casa exato, cai para alinhamento de subseq. de digitos.
    if all(occurrences):
        seen = {}

        def search(seg_index, pos, preserved):
            if best[0] == (0, 0):
                return
            key = (seg_index, pos, frozenset(preserved))
            if key in seen:
                return
            seen[key] = True
            if seg_index == len(segments):
                value = score(preserved)
                if best[0] is None or value < best[0]:
                    best[0] = value
                return
            segment = segments[seg_index]
            for start in occurrences[seg_index]:
                if start < pos:
                    continue
                # Entre segmentos ha um [REDACTED]: o proximo
                # casamento comeca depois do fim do anterior.
                search(seg_index + 1, start + len(segment),
                       preserved | set(range(
                           start, start + len(segment))))
                if best[0] == (0, 0):
                    return

        search(0, 0, set())
        if best[0] is not None:
            return bool(best[0][0]), bool(best[0][1])
    # Fallback: digitos da saida como subsequencia dos da entrada,
    # casamento guloso mais cedo. So para saida transformada.
    preserved = set()
    pos = 0
    for char in flat_out:
        if not char.isdigit():
            continue
        found = text.find(char, pos)
        if found == -1:
            continue
        preserved.add(found)
        pos = found + 1
    leak, over = score(preserved)
    return bool(leak), bool(over)


def run_block(rng, block, count, examples):
    leak = over = 0
    shown = []
    for _ in range(count):
        value, builder = CASES[block](rng)
        output = redact(value)
        is_leak, is_over = evaluate(builder, output)
        leak += is_leak
        over += is_over
        if (is_leak or (is_over and len(shown) < examples
                        and not any(s[0] == "leak"
                                    for s in shown))):
            if len([s for s in shown if s[0] == "leak"]) < examples \
                    and is_leak:
                shown.append(("leak", value, output))
            elif is_over and len(shown) < examples:
                shown.append(("over", value, output))
    return leak, over, shown


# --- Graves historicos, definicoes no docstring ---

def grave_case(rng, name):
    secret = make_secret(rng)
    near = make_near(make_secret(rng))
    b = Builder()
    if name == "G23-1":
        form = rng.choice(["canonica", "continua", "alt2"])
        parts = form_parts(rng, secret, form)
        text_form = " ".join(parts)
        repeat = rng.choice([3, 16, 51, 100])
        mode = rng.randrange(3)
        if mode == 0:
            for index in range(repeat):
                if index:
                    b.add(" ")
                b.add_form(rng, secret, ("segredo", index),
                           kind=form)
            return b.text, b
        leaves = []
        for index in range(repeat):
            lb = Builder()
            lb.add_form(rng, secret, ("segredo", index), kind=form)
            leaves.append(lb)
        if mode == 1:
            value = [lb.text for lb in leaves]
            for index, lb in enumerate(leaves):
                if index:
                    b.leaf_break()
                b.text += lb.text
                b.roles.extend(lb.roles)
            return value, b
        # Dict com segredo identico repetido nos valores e
        # chaves benignas distintas, sem mudar digito do
        # segredo com indice.
        value = {}
        for index, lb in enumerate(leaves):
            key = "item" + str(index)
            value[key] = lb.text
            if index:
                b.leaf_break()
            b.add(key, ("benigno",))
            b.leaf_break()
            b.text += lb.text
            b.roles.extend(lb.roles)
        return value, b
    if name == "G23-2":
        secret16 = make_secret(rng, 16)
        b.add_form(rng, secret16, ("segredo", 0),
                   kind="canonica")
        b.add(" ")
        b.add_digits(random_digits(rng, rng.randrange(1, 5)),
                     ("benigno",))
        return b.text, b
    if name == "G23-3":
        digits = random_digits(rng, rng.choice([5, 6]))
        word = rng.choice(WORDS)
        mode = rng.randrange(4)
        if mode == 0:
            b.add(word, ("benigno",)).add(" ")
            b.add_digits(digits, ("benigno",)).add(" ")
            b.add_form(rng, secret, ("segredo", 0))
        elif mode == 1:
            b.add_form(rng, secret, ("segredo", 0)).add(" ")
            b.add(word, ("benigno",)).add(" ")
            b.add_digits(digits, ("benigno",))
        elif mode == 2:
            b.add(word, ("benigno",))
            b.add_digits(digits, ("benigno",))
            b.add_form(rng, secret, ("segredo", 0))
        else:
            b.add_form(rng, secret, ("segredo", 0))
            b.add(word, ("benigno",))
            b.add_digits(digits, ("benigno",))
        return b.text, b
    if name == "G23-4":
        if rng.random() < 0.5:
            b.add_digits(secret, ("segredo", 0))
            b.add_digits(near, ("quase",))
        else:
            b.add_digits(near, ("quase",))
            b.add_digits(secret, ("segredo", 0))
        return b.text, b
    if name == "G23-5":
        short = random_digits(rng, rng.randrange(1, 5))
        mode = rng.randrange(3)
        leaves = []
        def mk(fn):
            lb = Builder()
            fn(lb)
            leaves.append(lb)
        if mode == 0:
            mk(lambda x: x.add_form(rng, near, ("quase",)))
            mk(lambda x: x.add_digits(short, ("benigno",)))
            mk(lambda x: x.add_form(rng, secret, ("segredo", 0)))
            value = [lb.text for lb in leaves]
        elif mode == 1:
            mk(lambda x: x.add_form(rng, secret, ("segredo", 0)))
            mk(lambda x: x.add_digits(short, ("benigno",)))
            value = {"a": leaves[0].text, "b": leaves[1].text}
            leaves = [Builder().add("a"), leaves[0],
                      Builder().add("b"), leaves[1]]
        else:
            b.add_form(rng, secret, ("segredo", 0),
                       kind="canonica").add(" ")
            b.add_digits(short, ("benigno",)).add(" ")
            other = make_secret(rng)
            b.add_form(rng, other, ("segredo", 1),
                       kind="canonica")
            return b.text, b
        for index, lb in enumerate(leaves):
            if index:
                b.leaf_break()
            b.text += lb.text
            b.roles.extend(lb.roles)
        return value, b
    if name == "G24-1":
        b.add(rng.choice(WORDS), ("benigno",)).add(" ")
        b.add_form(rng, secret, ("segredo", 0), kind="canonica")
        return b.text, b
    if name == "G24-2":
        secret13 = make_secret(rng, 13)
        digits = random_digits(rng, rng.randrange(1, 16))
        mode = rng.randrange(4)
        if mode == 0:
            b.add_digits(digits, ("benigno",)).add(" ")
            b.add_form(rng, secret13, ("segredo", 0))
        elif mode == 1:
            b.add_form(rng, secret13, ("segredo", 0)).add(" ")
            b.add_digits(digits, ("benigno",))
        elif mode == 2:
            b.add_digits(digits, ("benigno",))
            b.add_form(rng, secret13, ("segredo", 0))
        else:
            b.add_form(rng, secret13, ("segredo", 0))
            b.add_digits(digits, ("benigno",))
        return b.text, b
    if name == "G24-3":
        near17 = make_near(make_secret(rng, 17))
        secret16 = make_secret(rng, 16)
        b.add(rng.choice(WORDS), ("benigno",))
        b.add_digits(random_digits(rng, 4), ("benigno",))
        b.add_digits(near17, ("quase",)).add(" ")
        b.add_form(rng, secret16, ("segredo", 0))
        return b.text, b
    if name == "G24-4":
        parts, offset = [], 0
        while offset < len(secret):
            size = min(rng.randrange(2, 6), len(secret) - offset)
            if len(secret) - offset - size == 1:
                size += 1
            parts.append((offset, secret[offset:offset + size]))
            offset += size
        order = list(range(len(parts)))
        rng.shuffle(order)
        value = {}
        leaves = []
        for key_index in order:
            start, part = parts[key_index]
            value[str(key_index)] = part
            kb = Builder().add(str(key_index), ("benigno",))
            vb = Builder()
            for index, char in enumerate(part):
                vb.text += char
                vb.roles.append(("segredo", 0, start + index))
            leaves.extend([kb, vb])
        for index, lb in enumerate(leaves):
            if index:
                b.leaf_break()
            b.text += lb.text
            b.roles.extend(lb.roles)
        return value, b
    if name == "G24-5":
        word = rng.choice(WORDS)
        digits = random_digits(rng, rng.choice([2, 3, 4]))
        mode = rng.randrange(4)
        def colon(bb):
            bb.add(word, ("benigno",)).add(":", ("benigno",))
            bb.add_digits(digits, ("benigno",))
        if mode == 0:
            colon(b); b.add(" ")
            b.add_form(rng, secret, ("segredo", 0))
        elif mode == 1:
            b.add_form(rng, secret, ("segredo", 0)).add(" ")
            colon(b)
        elif mode == 2:
            colon(b)
            b.add_form(rng, secret, ("segredo", 0))
        else:
            b.add_form(rng, secret, ("segredo", 0))
            colon(b)
        return b.text, b
    if name in ("G25-1", "G25-2", "G25-3", "G25-4", "G25-5"):
        kind = "continua" if name in ("G25-1", "G25-2") else \
            rng.choice(["canonica", "alt2", "alt3"])
        if name in ("G25-1", "G25-3"):
            benign(rng, b, allow_word_alone=False)
            b.add_form(rng, secret, ("segredo", 0), kind=kind)
        elif name in ("G25-2", "G25-4"):
            b.add_form(rng, secret, ("segredo", 0), kind=kind)
            benign(rng, b, allow_word_alone=False)
        else:
            cut = rng.randrange(2, len(secret) - 1)
            b.add_digits(secret[:cut], ("segredo", 0))
            benign(rng, b, allow_word_alone=False,
                   allow_long=False)
            start = len(b.text)
            b.add_digits(secret[cut:], ("segredo", 0))
            for index in range(start, len(b.text)):
                role = b.roles[index]
                b.roles[index] = ("segredo", 0, role[2] + cut)
        return b.text, b
    raise ValueError(name)


GRAVES = ["G23-1", "G23-2", "G23-3", "G23-4", "G23-5",
          "G24-1", "G24-2", "G24-3", "G24-4", "G24-5",
          "G25-1", "G25-2", "G25-3", "G25-4", "G25-5"]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--seed", type=int, default=301221)
    parser.add_argument("--block", choices=list(COUNTS))
    parser.add_argument("--scale", type=float, default=1.0,
                        help="fracao das contagens padrao")
    parser.add_argument("--examples", type=int, default=5)
    parser.add_argument("--graves", action="store_true")
    parser.add_argument("--grave-count", type=int, default=200)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    rng = random.Random(args.seed)
    started = time.time()
    result = {"seed": args.seed, "blocks": {}, "graves": {}}
    if args.graves:
        for name in GRAVES:
            leak = over = 0
            shown = []
            for _ in range(args.grave_count):
                value, builder = grave_case(rng, name)
                output = redact(value)
                is_leak, is_over = evaluate(builder, output)
                leak += is_leak
                over += is_over
                if is_leak and len(shown) < args.examples:
                    shown.append((value, output))
            result["graves"][name] = {
                "cases": args.grave_count, "leak": leak,
                "over": over}
            print(f"{name} casos {args.grave_count} "
                  f"vazamento {leak} sobre-redacao {over}")
            for value, output in shown:
                print(f"  VAZA entrada={value!r} saida={output!r}")
    else:
        blocks = [args.block] if args.block else list(COUNTS)
        total_leak = total_over = total_cases = 0
        for block in blocks:
            count = max(1, int(COUNTS[block] * args.scale))
            leak, over, shown = run_block(
                rng, block, count, args.examples)
            result["blocks"][block] = {
                "cases": count, "leak": leak, "over": over}
            total_leak += leak
            total_over += over
            total_cases += count
            print(f"{block} casos {count} vazamento {leak} "
                  f"sobre-redacao {over}")
            for kind, value, output in shown:
                label = "VAZA" if kind == "leak" else "SOBRE"
                print(f"  {label} entrada={value!r} "
                      f"saida={output!r}")
        result["total"] = {"cases": total_cases,
                           "leak": total_leak,
                           "over": total_over}
        print(f"TOTAL casos {total_cases} vazamento {total_leak} "
              f"sobre-redacao {total_over}")
    result["seconds"] = round(time.time() - started, 3)
    print(f"tempo {result['seconds']}s semente {args.seed}")
    if args.json:
        print(json.dumps(result, ensure_ascii=False))
    return 1 if (result.get("total", {}).get("leak")
                 or any(g["leak"]
                        for g in result["graves"].values())) else 0


if __name__ == "__main__":
    raise SystemExit(main())
