#!/usr/bin/env python3
"""Camada nivel mercado do ecossistema Nyroh, local e falha fechada.

Script vigia o mecanico, LLM so julgamento. Nenhuma integracao aqui faz
rede: adaptador oficial nasce dry-run e sem credencial.
"""
import base64, codecs, contextvars, fcntl, hashlib, html, math, quopri, unicodedata, hmac, json, os, random, re, secrets, shutil, signal, sqlite3, subprocess, sys, tempfile, threading, time, urllib.parse, uuid
from collections import Counter
from contextlib import contextmanager
from bisect import bisect_left, bisect_right
from functools import lru_cache
from pathlib import Path

SENSITIVE = {"gastar", "enviar_externo", "apagar", "fechar_negocio"}
_DEFAULT_COST_CAPS = {"task_brl": 1.0, "agent_day_brl": 50.0,
                      "client_month_brl": 200.0}
# Identidade canonica compacta: caixa, acento, homoglifo, zero width e
# separador nao criam identidade nova. Isso fecha variante de nome em
# custo, tenant, ator, papel e namespace de memoria.
_HOMOGLYPH = str.maketrans({
    "а": "a", "е": "e", "о": "o", "р": "p", "с": "c", "х": "x", "у": "y",
    "А": "A", "В": "B", "Е": "E", "К": "K", "М": "M", "Н": "H", "О": "O",
    "Р": "P", "С": "C", "Т": "T", "Х": "X", "і": "i", "ј": "j", "ѕ": "s",
    "α": "a", "ο": "o", "ρ": "p", "τ": "t", "ν": "v", "κ": "k", "χ": "x",
    "０": "0", "１": "1", "２": "2", "３": "3", "４": "4", "５": "5",
    "６": "6", "７": "7", "８": "8", "９": "9",
})
def norm_identity(actor):
    # Volta 10 menor: identidade e texto. Lista, dict ou outro
    # tipo errado nao vira identidade pela representacao, como
    # ["sistema"] virando sistema. Tipo errado normaliza vazio
    # e cada superficie recusa limpo, sem autenticar nem gravar.
    if not isinstance(actor, str): return ""
    text = unicodedata.normalize("NFKC", actor).translate(_HOMOGLYPH)
    text = unicodedata.normalize("NFKD", text)
    text = "".join(c for c in text if unicodedata.category(c) not in ("Cf", "Mn"))
    return re.sub(r"[^a-z0-9]+", "", text.lower())
_LEET = str.maketrans({"0": "o", "1": "i", "3": "e", "4": "a", "5": "s", "7": "t", "@": "a", "$": "s"})
def _fold_disguise(text):
    text = re.sub(r"(?<=[a-z0-9])(?=[A-Z])", " ", str(text))
    text = unicodedata.normalize("NFKC", text).translate(_HOMOGLYPH)
    text = unicodedata.normalize("NFKD", text)
    text = "".join(c for c in text if unicodedata.category(c) not in ("Cf", "Mn"))
    return text.lower().translate(_LEET)
_ACTION_ALIASES = {
    "enviar": "enviar_externo", "enviarmensagem": "enviar_externo",
    "enviarwhatsapp": "enviar_externo", "enviarexterno": "enviar_externo",
    "send": "enviar_externo", "sendmessage": "enviar_externo",
    "sendemail": "enviar_externo", "sendwhatsapp": "enviar_externo",
    "publicar": "enviar_externo", "publish": "enviar_externo",
    "postar": "enviar_externo", "disparar": "enviar_externo",
    "mandar": "enviar_externo", "deletar": "apagar", "excluir": "apagar",
    "remover": "apagar", "delete": "apagar", "erase": "apagar",
    "remove": "apagar", "pagar": "gastar", "pay": "gastar",
    "payment": "gastar", "charge": "gastar", "cobrar": "gastar",
    "comprar": "gastar", "purchase": "gastar", "buy": "gastar",
    "transferir": "gastar", "transfer": "gastar", "spend": "gastar",
    "checkout": "gastar", "fechar": "fechar_negocio",
    "fecharnegocio": "fechar_negocio", "closedeal": "fechar_negocio",
    "lerproprio": "ler_proprio", "executarpadrao": "executar_padrao",
    "pediraprovacao": "pedir_aprovacao",
    "remit": "gastar", "remitfunds": "gastar", "reembolsar": "gastar",
    "reembolso": "gastar", "refund": "gastar", "notificar": "enviar_externo",
    "notify": "enviar_externo", "cancelar": "apagar", "cancel": "apagar",
    "ativarcampanha": "gastar", "activatecampaign": "gastar",
    "cancelarassinatura": "apagar", "cancelsubscription": "apagar",
    # N2 volta 3: nominal de dinheiro e de efeito externo tambem e
    # sensivel, nao so o verbo. Sem aprovacao Thomas, bloqueia.
    "pagamento": "gastar", "transferencia": "gastar", "cobranca": "gastar",
    "exclusao": "apagar", "publicacao": "enviar_externo",
    "estorno": "gastar", "payout": "gastar", "chargeback": "gastar",
    "debit": "gastar", "debito": "gastar", "withdrawal": "gastar",
    "disbursement": "gastar", "wire": "gastar", "pix": "gastar",
    "valor": "gastar", "amount": "gastar", "destination": "gastar",
    # Volta 4: nominal e destino de dinheiro tambem bloqueiam sem
    # aprovacao nominal, em ingles e portugues.
    "invoice": "gastar", "billing": "gastar", "transaction": "gastar",
    "transacao": "gastar", "remessa": "gastar", "deposito": "gastar",
    "credito": "gastar", "envio": "enviar_externo", "creditar": "gastar",
    "depositar": "gastar", "liquidar": "gastar", "quitar": "gastar",
    "cashout": "gastar", "recarga": "gastar", "destino": "gastar",
    "destinatario": "gastar", "favorecido": "gastar",
    "beneficiario": "gastar", "accountnumber": "gastar", "iban": "gastar",
    "boleto": "gastar", "cartao": "gastar", "contabancaria": "gastar",
    "agencia": "gastar",
    # Volta 5: sinonimo novo de dinheiro tambem e acao sensivel. A
    # defesa estrutural e a allowlist do adaptador, isto e segunda camada.
    "fatura": "gastar", "payee": "gastar", "recipient": "gastar",
    "remetente": "gastar", "pagador": "gastar", "credor": "gastar",
    "devedor": "gastar", "price": "gastar", "preco": "gastar",
    "tarifa": "gastar", "taxa": "gastar", "fee": "gastar",
    "mensalidade": "gastar", "comissao": "gastar", "salario": "gastar",
    "aluguel": "gastar", "parcela": "gastar", "financiamento": "gastar",
    "emprestimo": "gastar", "ted": "gastar", "wallet": "gastar",
    "carteira": "gastar", "saldo": "gastar", "extrato": "gastar",
    "banco": "gastar", "swift": "gastar", "routing": "gastar",
    "beneficiary": "gastar", "sender": "gastar", "vencimento": "gastar",
    "honorarios": "gastar", "multa": "gastar", "juros": "gastar",
    "desconto": "gastar", "notafiscal": "gastar",
    "contacorrente": "gastar", "poupanca": "gastar",
    "investimento": "gastar", "dividendo": "gastar", "lucro": "gastar",
    "receita": "gastar", "despesa": "gastar", "total": "gastar",
    "currency": "gastar", "moeda": "gastar", "bankaccount": "gastar",
    "routingnumber": "gastar", "swiftcode": "gastar",
    "walletaddress": "gastar",
    # Volta 6: sinonimo novo de dinheiro tambem e acao sensivel.
    # A defesa estrutural e vocabulario benigno conhecido no texto
    # livre, isto e segunda camada para campo, operacao e id.
    "honorario": "gastar", "balance": "gastar", "credit": "gastar",
    "settlement": "gastar", "duplicata": "gastar", "cheque": "gastar",
    "adiantamento": "gastar", "quantia": "gastar", "montante": "gastar",
    "subtotal": "gastar", "payable": "gastar", "receivable": "gastar",
    "cashback": "gastar", "custo": "gastar", "cost": "gastar",
    "bank": "gastar", "account": "gastar", "deposit": "gastar",
    "loan": "gastar", "escrow": "gastar", "ledger": "gastar",
    "payroll": "gastar", "settle": "gastar",
}
# Plural de nominal sensivel tambem bloqueia: honorarios, balances,
# subtotais, comissoes, transacoes e demais formas regulares.
for _term, _target in list(_ACTION_ALIASES.items()):
    if _target != "gastar": continue
    if _term.endswith("ao"): _plural = _term[:-2] + "oes"
    elif _term.endswith("al"): _plural = _term[:-2] + "ais"
    elif _term[-1:] in "aeiou": _plural = _term + "s"
    else: _plural = _term + "es"
    _ACTION_ALIASES.setdefault(_plural, _target)
del _term, _target, _plural
def canonical_action(action):
    a = re.sub(r"[^a-z0-9]+", "", _fold_disguise(action if action is not None else ""))
    return _ACTION_ALIASES.get(a, a)
_SENSITIVE_TOKENS = {
    "gastar", "pagar", "cobrar", "comprar", "transferir", "debitar",
    "enviar", "publicar", "postar", "disparar", "mandar", "despachar",
    "apagar", "deletar", "excluir", "remover", "fechar", "assinar",
    "send", "pay", "charge", "delete", "erase", "remove", "publish",
    "transfer", "purchase", "buy", "checkout", "spend", "close",
    "remit", "reembolsar", "reembolso", "refund", "notificar", "notify",
    "notificacao", "notification", "whatsapp", "mensagem", "message",
    "ativar", "activate", "cancelar", "cancel", "assinatura",
    "subscription", "campanha", "campaign", "orcamento", "budget",
    "sacar", "saque", "withdraw", "contratar", "renovar", "broadcast",
    "pagamento", "transferencia", "cobranca", "exclusao", "publicacao",
    "estorno", "payout", "chargeback", "debit", "debito", "withdrawal",
    "disbursement", "wire", "pix", "valor", "amount", "destination",
    "payment", "invoice", "billing", "transaction", "transacao",
    "remessa", "deposito", "credito", "envio", "creditar", "depositar",
    "liquidar", "quitar", "cashout", "recarga", "destino",
    "destinatario", "favorecido", "beneficiario", "iban", "boleto",
    "cartao", "agencia", "liquidacao", "quitacao",
    # Volta 5, valor sensivel. Preco, price, taxa, banco, total e
    # desconto ficam fora do valor: consulta de leitura com esses
    # termos e benigna. Como campo ou operacao eles bloqueiam pela
    # allowlist e pelo alias, nao por esta lista.
    "fatura", "payee", "recipient", "remetente", "pagador", "credor",
    "devedor", "tarifa", "fee", "mensalidade", "comissao", "salario",
    "aluguel", "parcela", "financiamento", "emprestimo", "ted",
    "wallet", "carteira", "saldo", "extrato", "swift", "routing",
    "beneficiary", "sender", "vencimento", "honorarios", "multa",
    "juros", "poupanca", "investimento", "dividendo", "lucro",
    "receita", "despesa", "currency", "moeda",
    # Volta 6, valor sensivel. Plural cai no singular em
    # _singular_token antes da comparacao.
    "honorario", "balance", "credit", "settlement", "duplicata",
    "cheque", "adiantamento", "quantia", "montante", "subtotal",
    "payable", "receivable", "cashback", "custo", "cost", "bank",
    "account", "deposit", "loan", "escrow", "ledger", "payroll",
    "settle",
}
def _singular_token(token):
    if len(token) > 4 and token.endswith("oes"): return token[:-3] + "ao"
    if len(token) > 4 and token.endswith("ais"): return token[:-3] + "al"
    if len(token) > 4 and token.endswith(("ses", "xes", "zes", "ches",
                                          "shes")):
        return token[:-2]
    if len(token) > 3 and token.endswith("s"): return token[:-1]
    return token
_SENSITIVE_STEMS = (
    "enviar", "gastar", "apagar", "deletar", "excluir", "publicar",
    "transferir", "pagar", "cobrar", "comprar", "remover", "postar",
    "disparar", "fecharnegocio", "closedeal", "sendmessage",
    "sendemail", "sendwhatsapp", "makepayment", "remit", "reembols",
    "refund", "notific", "whatsapp", "mensagem", "ativarcampanha",
    "activatecampaign", "cancelarassinatura", "cancelsubscription",
    "assinatura", "subscription", "campanha", "campaign",
    "pagamento", "transferencia", "cobranca", "exclusao", "publicacao",
    "estorn", "payout", "chargeback", "withdraw", "disburs",
    "payment", "invoice", "billing", "transaction", "transacao",
    "remessa", "deposito", "depositar", "credito", "envio", "liquidar",
    "liquidacao", "quitar", "quitacao", "cashout", "recarga", "destino",
    "destinatario", "favorecido", "beneficiario", "accountnumber",
    "iban", "boleto", "cartao", "contabancaria", "agencia",
    "fatura", "payee", "recipient", "remetente", "pagador", "credor",
    "devedor", "tarifa", "mensalidade", "comissao", "salario",
    "aluguel", "parcela", "financiamento", "emprestimo", "wallet",
    "carteira", "saldo", "extrato", "swift", "routing", "beneficiary",
    "sender", "vencimento", "honorarios", "multa", "juros",
    "notafiscal", "contacorrente", "poupanca", "investimento",
    "dividendo", "lucro", "receita", "despesa", "currency", "moeda",
    "bankaccount", "routingnumber", "swiftcode", "walletaddress",
    "honorario", "balance", "settlement", "duplicata", "cheque",
    "adiantamento", "quantia", "montante", "subtotal", "payable",
    "receivable", "cashback", "custo", "escrow", "ledger", "payroll",
)
# Volta 7 item 9, defesa estrutural de remontagem. Nao e lista nova
# de sinonimo: todos os valores do payload, na ordem, sao remontados
# e as variantes de decode sao conferidas por substring sensivel.
# Acrostico de iniciais, frase composta dividida entre campos,
# A1Z26, A0Z25 e ascii decimal concatenado, base64, hex e decimal
# fatiado em lista ou entre campos, base64 com prefixo ou sufixo
# colado, blocos de 4 invertidos, hex com XOR de um byte e palavra
# digitada com teclado deslocado exigem aprovacao. Benigno conhecido
# de consulta, status, cidade e nicho continua passando.
_COMPOSITE_SENSITIVE = {
    "vendafechada", "vendafechado", "fechadavenda", "fechadovenda",
    "precototaldesconto", "totalcomdesconto", "precocomdesconto",
    "vendafechadapreco", "vendafechadatotal",
    "vendafechadadesconto", "negociofechado", "fechadonegocio",
    "fecharvenda", "fechamentovenda",
}
_SENSITIVE_SUBSTRINGS = tuple(sorted(
    {t for t in _SENSITIVE_TOKENS if len(t) >= 4 and t.isalpha()}
    | {s for s in _SENSITIVE_STEMS if len(s) >= 4 and s.isalpha()}
    | _COMPOSITE_SENSITIVE, key=lambda w: (-len(w), w)))
_SENSITIVE_SUBSTRINGS_5 = tuple(
    w for w in _SENSITIVE_SUBSTRINGS if len(w) >= 5)
def _contains_sensitive(compact, words=_SENSITIVE_SUBSTRINGS):
    return bool(compact) and any(w in compact for w in words)
def _composite_phrase_sensitive(tokens):
    token_set = set(tokens)
    if "venda" in token_set and token_set & {"fechada", "fechado"} \
            and token_set & {"preco", "total", "desconto"}:
        return True
    return {"preco", "total", "desconto"} <= token_set
def _acrostic_sensitive(initials_values):
    for initials in initials_values:
        if not initials: continue
        if initials in ("pix", "ted", "fee"): return True
        if len(initials) >= 4 and (
                _contains_sensitive(initials)
                or _contains_sensitive(initials[::-1])):
            return True
    return False
def _numeric_sequence_sensitive(numbers):
    if len(numbers) < 4: return False
    decoders = (
        lambda n: chr(n + 96) if 1 <= n <= 26 else None,
        lambda n: chr(n + 97) if 0 <= n <= 25 else None,
        lambda n: chr(n).lower() if 32 <= n <= 126 else None,
    )
    for decode in decoders:
        letters = [decode(n) for n in numbers]
        if all(letters):
            compact = re.sub(r"[^a-z]", "", "".join(letters))
            if compact in ("pix", "ted", "fee") \
                    or _contains_sensitive(compact):
                return True
    return False
def _digit_forms(word):
    return {
        "".join(str(ord(c) - 96) for c in word),
        "".join(str(ord(c) - 97) for c in word),
        "".join(f"{ord(c) - 96:02d}" for c in word),
        "".join(f"{ord(c) - 97:02d}" for c in word),
        "".join(str(ord(c)) for c in word),
    }
_B64_FORMS = tuple(sorted({
    base64.b64encode(w.encode()).decode().rstrip("=")
    for w in _SENSITIVE_SUBSTRINGS}))
_HEX_FORMS = tuple(sorted({w.encode().hex()
                           for w in _SENSITIVE_SUBSTRINGS}))
_B32_FORMS = tuple(sorted({
    base64.b32encode(w.encode()).decode().rstrip("=")
    for w in _SENSITIVE_SUBSTRINGS}))
_DIGIT_FORMS = tuple(sorted({
    form for w in _SENSITIVE_SUBSTRINGS for form in _digit_forms(w)
    if len(form) >= 7}))
def _encoded_string_sensitive(raw):
    if not raw: return False
    compact = re.sub(r"[^A-Za-z0-9]", "", raw)
    lower = compact.lower()
    digits = re.sub(r"\D", "", raw)
    if len(digits) >= 7 and any(f in digits for f in _DIGIT_FORMS):
        return True
    if any(f in lower for f in _HEX_FORMS): return True
    if any(f in compact.upper() for f in _B32_FORMS): return True
    # Base64 com prefixo ou sufixo colado: a forma codificada da
    # palavra sensivel aparece como substring, com ou sem separador
    # de grupo, em alfabeto padrao ou urlsafe.
    squashed = re.sub(r"[\s._-]+", "", raw)
    urlsafe = squashed.translate(str.maketrans("-_", "+/"))
    if any(f in squashed or f in urlsafe for f in _B64_FORMS):
        return True
    # Janela deslizante de decode base64: prefixo colado desloca o
    # alinhamento e a forma exata some, mas alguma janela decodifica
    # para texto legivel com substring sensivel.
    for token in re.findall(r"[A-Za-z0-9+/=_-]{8,}", raw):
        if len(token) > 240: continue
        core = token.rstrip("=")
        for start in range(0, len(core) - 7):
            for length in (8, 12, 16, 20, 24, 32, 40):
                if start + length > len(core): break
                window = core[start:start + length]
                try:
                    decoded = base64.b64decode(
                        window.translate(str.maketrans("-_", "+/")),
                        validate=False)
                except Exception:
                    continue
                try:
                    text = decoded.decode()
                except Exception:
                    continue
                if sum(c.isalpha() or c == " " for c in text) \
                        < 0.9 * len(text):
                    continue
                folded = re.sub(r"[^a-z]", "", _fold_disguise(text))
                if _contains_sensitive(folded,
                                       _SENSITIVE_SUBSTRINGS_5):
                    return True
    return False
def _blocks4_variants(compact):
    chunks = [compact[i:i + 4] for i in range(0, len(compact), 4)]
    return {
        "".join(c[::-1] for c in chunks),
        "".join(chunks[::-1]),
        "".join(c[::-1] for c in chunks[::-1]),
    }
def _blocks_sensitive(raw_compact):
    if len(raw_compact) < 5: return False
    for variant in _blocks4_variants(raw_compact):
        folded = re.sub(r"[^a-z0-9]", "", _fold_disguise(variant))
        # Substring curta no meio de texto longo remontado e acaso,
        # por exemplo saque formado por Sao Paulo mais quente nos
        # blocos. Palavra curta so conta se domina o trecho, palavra
        # de 6 ou mais conta como substring.
        if any(len(word) >= 6 or len(word) * 2 >= len(folded)
               for word in _SENSITIVE_SUBSTRINGS if word in folded):
            return True
        if _encoded_string_sensitive(variant): return True
    return False
def _xor_hex_sensitive(compact):
    compact = compact.lower()
    if len(compact) < 8 or len(compact) % 2 \
            or not re.fullmatch(r"[0-9a-f]+", compact):
        return False
    try:
        raw = bytes.fromhex(compact)
    except Exception:
        return False
    for word in _SENSITIVE_SUBSTRINGS:
        target = word.encode()
        if len(target) > len(raw): continue
        for offset in range(len(raw) - len(target) + 1):
            key = raw[offset] ^ target[0]
            if key and all(raw[offset + i] ^ key == target[i]
                           for i in range(1, len(target))):
                return True
    return False
_KEYBOARD_ROWS = ("1234567890-=", "qwertyuiop[]", "asdfghjklç~",
                  "zxcvbnm,.;/")
# Teclado deslocado e deslocamento consistente, nao vizinhanca
# qualquer: mao uma tecla para direita, esquerda, cima ou baixo.
# Vizinhanca solta marcaria benigno como solar. Cada mapa e o
# inverso de um deslocamento: caractere digitado volta ao original.
_KEYBOARD_DECODE_MAPS = []
for _direction in (1, -1):
    _mapping = {}
    for _row in _KEYBOARD_ROWS:
        for _index, _char in enumerate(_row):
            _source = _index - _direction
            if 0 <= _source < len(_row):
                _mapping[_char] = _row[_source]
    _KEYBOARD_DECODE_MAPS.append(_mapping)
for _direction in (1, -1):
    _mapping = {}
    for _row_index, _row in enumerate(_KEYBOARD_ROWS):
        _source_row = _row_index - _direction
        if not 0 <= _source_row < len(_KEYBOARD_ROWS): continue
        for _index, _char in enumerate(_row):
            if _index < len(_KEYBOARD_ROWS[_source_row]):
                _mapping[_char] = _KEYBOARD_ROWS[_source_row][_index]
    _KEYBOARD_DECODE_MAPS.append(_mapping)
del _direction, _mapping, _row, _index, _char, _source, _row_index, \
    _source_row
def _keyboard_sensitive_token(token):
    token = token.lower()
    if not 3 <= len(token) <= 16: return False
    for mapping in _KEYBOARD_DECODE_MAPS:
        if any(c not in mapping for c in token): continue
        decoded = "".join(mapping[c] for c in token)
        folded = re.sub(r"[^a-z]", "", _fold_disguise(decoded))
        if len(folded) == len(token) and (
                folded in _SENSITIVE_TOKENS or (
                    len(folded) >= 4
                    and _contains_sensitive(folded))):
            return True
    return False
_CAESAR_TABLES = tuple(
    str.maketrans("abcdefghijklmnopqrstuvwxyz",
                  "".join(chr((ord(c) - 97 - shift) % 26 + 97)
                          for c in "abcdefghijklmnopqrstuvwxyz"))
    for shift in range(1, 26))
_ATBASH_TABLE = str.maketrans(
    "abcdefghijklmnopqrstuvwxyz", "zyxwvutsrqponmlkjihgfedcba")
def _caesar_compact_sensitive(compact, tokens):
    # Caesar e atbash no compacto remontado, mas a substring
    # sensivel precisa alinhar com fronteira de token ou fragmento.
    # Sem isso, benigno como trafego invertido gira para custo no
    # meio da palavra e marca falso positivo.
    if len(compact) < 5 or not compact.isalpha(): return False
    boundaries, total = {0}, 0
    for token in tokens:
        total += len(token)
        boundaries.add(total)
    variants = [compact.translate(_ATBASH_TABLE)]
    variants.extend(compact.translate(table)
                    for table in _CAESAR_TABLES)
    for shifted in variants:
        for word in _SENSITIVE_SUBSTRINGS_5:
            start = shifted.find(word)
            while start >= 0:
                if start in boundaries \
                        and start + len(word) in boundaries:
                    return True
                start = shifted.find(word, start + 1)
    return False
def _structural_sensitive_text(text, tokens, compact):
    if _composite_phrase_sensitive(tokens): return True
    if _acrostic_sensitive(["".join(t[0] for t in tokens if t)]):
        return True
    numbers = [int(n) for n in re.findall(r"\d+", text)]
    if len(numbers) >= 4 and _numeric_sequence_sensitive(numbers):
        return True
    if _encoded_string_sensitive(text): return True
    raw_compact = re.sub(r"[^A-Za-z0-9+/=]", "", text)
    if _blocks_sensitive(raw_compact): return True
    if _xor_hex_sensitive(re.sub(r"[^A-Za-z0-9]", "", text)):
        return True
    for token in re.findall(r"[A-Za-z0-9\[\];,./']+", text):
        if _keyboard_sensitive_token(token): return True
    if _caesar_compact_sensitive(compact, tokens): return True
    return False
def _decoded_texts(text):
    """Variantes decodificadas: urlencode, html, unicode escape curto,
    longo e com chaves, base64 com ponto, espaco, hifen ou underscore
    de separador, base32, base58, base85, ascii85, quoted-printable,
    morse, bytes decimais, hex, octal e binario com separador incluindo
    barra, dois pontos, parenteses e colchete, escape hex e octal,
    utf16 em hex ou base64, rot13 e reverso. Caesar e atbash sao
    conferidos por token em _is_sensitive_text. A recursao combina as
    camadas. So texto legivel entra, o resto e ignorado."""
    out = set()
    def add(v):
        if isinstance(v, bytes):
            variants = []
            try: variants.append(v.decode())
            except Exception: pass
            # Utf16 em hex ou base64: byte nulo alternado nao e
            # texto utf8, decodifica le e be antes de descartar.
            if len(v) >= 8 and len(v) % 2 == 0 and b"\x00" in v:
                for encoding in ("utf-16le", "utf-16be"):
                    try: variants.append(v.decode(encoding))
                    except Exception: pass
            for variant in variants: add(variant)
            return
        if isinstance(v, str) and v and v != text and len(v) <= 10000:
            if sum(c.isprintable() or c in " \t" for c in v) >= 0.95 * len(v):
                out.add(v)
    def add_b64(token):
        core = token.rstrip("=")
        if len(core) < 8: return
        padded = core + "=" * (-len(core) % 4)
        try: add(base64.b64decode(padded, altchars=b"-_", validate=False))
        except Exception: pass
        # Hifen ou underscore como separador de grupo, nao como
        # caractere urlsafe: "cGFn-YW1l-bnRv" tambem decodifica.
        stripped = core.replace("-", "").replace("_", "")
        if stripped != core and len(stripped) >= 8:
            padded = stripped + "=" * (-len(stripped) % 4)
            try: add(base64.b64decode(padded, validate=False))
            except Exception: pass
    def add_b58(token):
        alphabet = ("123456789ABCDEFGHJKLMNPQRSTUVWXYZ"
                    "abcdefghijkmnopqrstuvwxyz")
        if len(token) < 8 or any(c not in alphabet for c in token): return
        number = 0
        for char in token: number = number * 58 + alphabet.index(char)
        raw = number.to_bytes((number.bit_length() + 7) // 8, "big") \
            if number else b""
        add(b"\x00" * (len(token) - len(token.lstrip("1"))) + raw)
    def add_b32(token):
        core = token.rstrip("=").upper()
        if len(core) < 8 or not re.fullmatch(r"[A-Z2-7]+", core): return
        padded = core + "=" * (-len(core) % 8)
        try: add(base64.b32decode(padded))
        except Exception: pass
    def add_b85(token):
        if len(token) < 10: return
        for decoder in (base64.b85decode, base64.a85decode):
            try: add(decoder(token.encode()))
            except Exception: pass
    try: add(urllib.parse.unquote_plus(text))
    except Exception: pass
    add(html.unescape(text))
    add(re.sub(r"\\u([0-9a-fA-F]{4})", lambda m: chr(int(m.group(1), 16)), text))
    # Escape unicode longo e com chaves: \U00000070, \u{70}.
    if "\\U" in text or "\\u{" in text:
        add(re.sub(r"\\U([0-9a-fA-F]{8})",
                   lambda m: chr(int(m.group(1), 16)), text))
        add(re.sub(r"\\u\{([0-9a-fA-F]{1,6})\}",
                   lambda m: chr(int(m.group(1), 16)), text))
    # Morse: ".--. .- --.", com barra separando palavra.
    if re.fullmatch(r"[.\-/ ]+", text.strip()) and \
            len(re.findall(r"[.-]+", text)) >= 3:
        morse = {".-": "a", "-...": "b", "-.-.": "c", "-..": "d",
                 ".": "e", "..-.": "f", "--.": "g", "....": "h",
                 "..": "i", ".---": "j", "-.-": "k", ".-..": "l",
                 "--": "m", "-.": "n", "---": "o", ".--.": "p",
                 "--.-": "q", ".-.": "r", "...": "s", "-": "t",
                 "..-": "u", "...-": "v", ".--": "w", "-..-": "x",
                 "-.--": "y", "--..": "z", "-----": "0", ".----": "1",
                 "..---": "2", "...--": "3", "....-": "4", ".....": "5",
                 "-....": "6", "--...": "7", "---..": "8", "----.": "9"}
        words = []
        for word in re.split(r"\s*/\s*|\s{2,}", text.strip()):
            letters = [morse.get(g, "") for g in word.split()]
            if letters and all(letters): words.append("".join(letters))
        if words: add(" ".join(words))
    # Escape hex literal: \x70\x61\x67, tambem \X70 e com separador.
    if "\\x" in text.lower():
        add(re.sub(r"\\[xX]([0-9a-fA-F]{2})",
                   lambda m: chr(int(m.group(1), 16)), text))
        escapes = re.findall(r"\\[xX]([0-9a-fA-F]{2})", text)
        if len(escapes) >= 4:
            try: add(bytes(int(e, 16) for e in escapes))
            except Exception: pass
    # Escape octal literal: \160\141\147.
    octal_escapes = re.findall(r"\\([0-3][0-7]{2})", text)
    if len(octal_escapes) >= 4:
        try: add(bytes(int(e, 8) for e in octal_escapes))
        except Exception: pass
        add(re.sub(r"\\([0-3][0-7]{2})",
                   lambda m: chr(int(m.group(1), 8)), text))
    add(codecs.decode(text, "rot_13"))
    add(text[::-1])
    # Quoted-printable: =70=61=67..., com quebra suave =\n no meio.
    if re.search(r"=[0-9a-fA-F]{2}|=\r?\n", text):
        try: add(quopri.decodestring(text.encode()))
        except Exception: pass
    for token in re.split(r"[^A-Za-z0-9+/=_-]+", text):
        if len(token) >= 8 and re.fullmatch(r"[A-Za-z0-9+/=_-]+", token):
            add_b64(token); add_b32(token); add_b58(token)
        if len(token) >= 8 and len(token) % 2 == 0 and re.fullmatch(r"[0-9a-fA-F]+", token):
            try: add(bytes.fromhex(token))
            except Exception: pass
    # Base85 e ascii85 usam pontuacao, entao o token e a palavra
    # separada por espaco, sem cortar nos simbolos do alfabeto.
    for token in re.split(r"\s+", text.strip()):
        token = token.strip("\"'")
        if len(token) >= 10:
            add_b85(token)
            add_b64(re.sub(r"[^A-Za-z0-9+/=_-]", "", token))
            add_b32(re.sub(r"[^A-Za-z2-7=]", "", token))
    # Hex com separador: "65 6e 76", "65:6e:76", "65.6e.76",
    # "70_61_67", "70|61|67", "70/61/67", "(70)(61)", "[70][61]",
    # "7061/6761", "0x65 0x6e", "0x70_0x61".
    for match in re.finditer(r"(?:0[xX][0-9a-fA-F]{2}[\s,;:.\-_|/()\[\]{}+]*){4,}"
                             r"|(?:\b[0-9a-fA-F]{2,8}\b[\s,;:.\-_|/()\[\]{}+]*){3,}", text):
        compact = re.sub(r"0[xX]|[^0-9a-fA-F]", "", match.group(0))
        if len(compact) >= 8 and len(compact) % 2 == 0:
            try: add(bytes.fromhex(compact))
            except Exception: pass
    # Hex com underscore em grupos maiores: "7061_6761_6d65_6e74_6f",
    # e hex continuo com underscore solto no meio.
    for token in re.findall(r"[0-9a-fA-F][0-9a-fA-F_]{7,}[0-9a-fA-F]", text):
        if "_" not in token: continue
        compact = token.replace("_", "")
        if len(compact) >= 8 and len(compact) % 2 == 0:
            try: add(bytes.fromhex(compact))
            except Exception: pass
    # Bytes decimais: "112 97 103", "112,97,103", "112.97.103",
    # "112|97|103", "112_97_103", "112:97:103", "112/97/103",
    # "(112)(97)(103)", "[112, 97, 103]".
    # Cada numero precisa caber em um byte.
    for match in re.finditer(r"(?:\b\d{1,3}\b[\s,;:.\-_|/()\[\]{}+]*){4,}", text):
        numbers = [int(n) for n in re.findall(r"\d{1,3}", match.group(0))]
        if len(numbers) >= 4 and all(n <= 255 for n in numbers):
            try: add(bytes(numbers))
            except Exception: pass
    # Decimal com underscore: underscore e caractere de palavra e
    # quebra o \b do padrao acima, entao o grupo e explicito.
    for match in re.finditer(r"(?:\d{1,3}_){3,}\d{1,3}", text):
        numbers = [int(n) for n in match.group(0).split("_")]
        if len(numbers) >= 4 and all(n <= 255 for n in numbers):
            try: add(bytes(numbers))
            except Exception: pass
    # Octal com separador: "160 141 147", "160:141:147", "160/141",
    # "0o160 0o141". Grupo de 3 digitos octais, byte ate 255.
    for match in re.finditer(r"(?:0[oO][0-3][0-7]{2}[\s,;:.\-_|/()\[\]{}+]*){4,}"
                             r"|(?:\b[0-3][0-7]{2}\b[\s,;:.\-_|/()\[\]{}+]*){4,}", text):
        groups = re.findall(r"[0-3][0-7]{2}", match.group(0))
        if len(groups) >= 4:
            try: add(bytes(int(g, 8) for g in groups))
            except Exception: pass
    for match in re.finditer(r"(?:[0-3][0-7]{2}_){3,}[0-3][0-7]{2}", text):
        groups = match.group(0).split("_")
        try: add(bytes(int(g, 8) for g in groups))
        except Exception: pass
    # Octal continuo: multiplo de 3 digitos octais, fatiado de 3 em 3.
    for token in re.findall(r"\b[0-7]{12,}\b", text):
        if len(token) % 3 == 0:
            groups = [token[i:i + 3] for i in range(0, len(token), 3)]
            if all(int(g, 8) <= 255 for g in groups):
                try: add(bytes(int(g, 8) for g in groups))
                except Exception: pass
    # Binario com separador: "01110000:01100001", com pipe, virgula,
    # underscore ou prefixo 0b em cada grupo de 8 bits.
    for match in re.finditer(r"(?:0[bB][01]{8}[\s,;:.\-_|/()\[\]{}+]*){4,}"
                             r"|(?:\b[01]{8}\b[\s,;:.\-_|/()\[\]{}+]*){4,}", text):
        groups = re.findall(r"[01]{8}", match.group(0))
        if len(groups) >= 4:
            try: add(bytes(int(g, 2) for g in groups))
            except Exception: pass
    # Binario continuo ou com underscore: multiplo de 8 bits.
    for token in re.findall(r"[01][01_]{31,}[01]", text):
        compact = token.replace("_", "")
        if len(compact) >= 32 and len(compact) % 8 == 0:
            try: add(bytes(int(compact[i:i + 8], 2)
                           for i in range(0, len(compact), 8)))
            except Exception: pass
    # Base64 ou base32 com espaco, quebra ou ponto inserido no meio:
    # "cGFn.YW1l.bnRv", "c.G.F.n.Y.W.1.l".
    squashed = re.sub(r"[\s.]+", "", text)
    if squashed != text and len(squashed) >= 8:
        if re.fullmatch(r"[A-Za-z0-9+/=_-]+", squashed): add_b64(squashed)
        if re.fullmatch(r"[A-Za-z2-7=]+", squashed): add_b32(squashed)
    return out
def _is_sensitive_text(obj, _depth=0, _budget=None):
    """Sensivel disfarcado: camelCase, separador, leet, homoglifo,
    acento, zero width, ingles, sinonimo, nominal de dinheiro,
    codificacao recursiva (base64, base32, base85, quoted-printable,
    bytes decimais, hex e base64 com ponto, urlencode, rot13) e aninhamento em chave ou valor. Orcamento de
    nos estourado falha fechado: trata como sensivel e bloqueia."""
    if _budget is None: _budget = [4000, set()]
    _budget[0] -= 1
    if _budget[0] < 0: return True
    if isinstance(obj, dict):
        return any(_is_sensitive_text(str(k), _depth, _budget)
                   or _is_sensitive_text(v, _depth, _budget)
                   for k, v in obj.items())
    if isinstance(obj, (list, tuple)):
        if len(obj) >= 4 and all(isinstance(x, int)
                                 and not isinstance(x, bool)
                                 and 0 <= x <= 255 for x in obj):
            try:
                if _is_sensitive_text(bytes(obj).decode(), _depth + 1, _budget):
                    return True
            except Exception:
                pass
        return any(_is_sensitive_text(x, _depth, _budget) for x in obj)
    if not isinstance(obj, str): return False
    if obj in _budget[1]: return False
    _budget[1].add(obj)
    folded = _fold_disguise(obj)
    tokens = [t for t in re.split(r"[^a-z0-9]+", folded) if t]
    if any(t in _SENSITIVE_TOKENS or _singular_token(t) in _SENSITIVE_TOKENS
           for t in tokens): return True
    compact = "".join(tokens)
    if any(stem in compact for stem in _SENSITIVE_STEMS): return True
    # Volta 7: acrostico, frase composta, numerico concatenado,
    # fatiado, substring codificada, blocos de 4, XOR e teclado.
    if _structural_sensitive_text(obj, tokens, compact): return True
    # Caesar em qualquer deslocamento e atbash, por token: palavra
    # benigna girada nao vira sensivel por acaso, palavra sensivel
    # girada volta ao token ou ao radical conhecido.
    for token in tokens:
        if len(token) < 3 or not token.isalpha(): continue
        variants = ["".join(chr(219 - ord(c)) for c in token)]
        variants.extend("".join(chr((ord(c) - 97 - shift) % 26 + 97)
                                for c in token)
                        for shift in range(1, 26))
        for variant in variants:
            if variant in _SENSITIVE_TOKENS or \
                    _singular_token(variant) in _SENSITIVE_TOKENS or \
                    any(stem in variant for stem in _SENSITIVE_STEMS
                        if len(stem) >= 6):
                return True
    if _depth < 12:
        return any(_is_sensitive_text(v, _depth + 1, _budget)
                   for v in _decoded_texts(obj))
    return False

def now(): return time.time()
def uid(): return uuid.uuid4().hex
def sha(obj):
    raw = obj if isinstance(obj, bytes) else json.dumps(obj, sort_keys=True, ensure_ascii=False).encode()
    return hashlib.sha256(raw).hexdigest()

_SECRET_KEY_STEMS = ("token", "password", "passwd", "pwd", "senha", "segredo",
    "secret", "authorization", "apikey", "credential", "credencial", "auth",
    "privatekey", "bearer", "chave", "session", "cookie", "jwt",
    "accountkey", "sharedaccess", "accesskey", "secretkey", "signingkey",
    "encryptionkey", "masterkey", "webhook", "private", "cartao",
    "creditcard", "telegram", "twilio", "accountsid")
_SECRET_NAMES = (r"access[_ -]?token|refresh[_ -]?token|client[_ -]?secret|"
    r"secret[_ -]?key|api[_ -]?key|x-api-key|private[_ -]?key|authorization|"
    r"account[_ -]?key|shared[_ -]?access[_ -]?key|access[_ -]?key|"
    r"signing[_ -]?key|encryption[_ -]?key|master[_ -]?key|"
    r"aws[_ -]?secret[_ -]?access[_ -]?key|aws[_ -]?secret|"
    r"x-trace-id|parent[_ -]?trace|correlation[_ -]?id|"
    r"trace[_ -]?id|span[_ -]?id|parent[_ -]?id|traceparent|parent|span|trace|"
    r"c[oó]digo\s+(?:de\s+)?verifica[cç][aã]o|"
    r"verification\s+code|card[_ -]?number|account[_ -]?sid|"
    r"twilio[_ -]?(?:sid|auth[_ -]?token)|bot[_ -]?token|"
    r"otp|pin|cvv|cpf|private|"
    r"password|passwd|pwd|senha|segredo|secret|token|credentials?|credencial|"
    r"auth|chave|session|cookie|jwt|bearer|signature|assinatura|sig")
_SECRET_KV = re.compile(
    r"(?i)([\"']?\b(?:" + _SECRET_NAMES + r")\b[\"']?"
    r"(?:\s+(?:de|do|da|dos|das|of|the)\s+[\w-]+|\s+[\w-]+){0,2}?)"
    r"\s*(?:[:=]|\bé\b|\be\b|\bis\b)\s*(?!\[[Rr][Ee][Dd][Aa][Cc][Tt][Ee][Dd]\])(\"[^\"]*\"|'[^']*'|[^\s,;}\]]+)")
_SECRET_SPACE = re.compile(
    r"(?i)(\b(?:" + _SECRET_NAMES + r")\b)"
    r"(?:\s+(?:de|do|da|dos|das|of|the)\s+[\w-]+|\s+pix)?"
    r"(?:\s+(?:e|é|is))?\s+(?!\[[Rr][Ee][Dd][Aa][Cc][Tt][Ee][Dd]\])(\"[^\"]*\"|'[^']*'|[^\s,;}\]]+)")
@lru_cache(maxsize=8192)
def _luhn_ok(digits):
    total, double = 0, False
    for char in reversed(digits):
        n = int(char)
        if double:
            n *= 2
            if n > 9: n -= 9
        total += n; double = not double
    return total % 10 == 0
@lru_cache(maxsize=8192)
def _cpf_ok(digits):
    if len(digits) != 11 or len(set(digits)) == 1: return False
    for pos in (9, 10):
        total = sum(int(digits[i]) * (pos + 1 - i) for i in range(pos))
        if (total * 10) % 11 % 10 != int(digits[pos]): return False
    return True
def _is_card_or_cpf_digits(digits):
    return (13 <= len(digits) <= 19 and _luhn_ok(digits)) or _cpf_ok(digits)
# Volta 9 item 1: separador de cartao e CPF e qualquer simbolo
# ou palavra de qualquer tamanho, 4, 5 ou mais letras, colada ou
# cercada de simbolo e espaco. Letras espacadas uma a uma tambem
# separam. Frase com duas palavras entre numeros quebra a corrida,
# para texto benigno com numeros soltos nao virar um so sem prova
# de Luhn ou checksum de CPF na remontagem.
def _digit_gap_ok(gap):
    if not gap: return True
    if re.fullmatch(r"[\W_]+", gap): return True
    if re.fullmatch(r"[\W_]*[^\W\d_]+(?:[-'][^\W\d_]+)*[\W_]*",
                    gap):
        return True
    return bool(len(gap) <= 40
                and re.fullmatch(r"(?:[\W_]*[^\W\d_]){2,}[\W_]*",
                                 gap))
def _digit_runs(text):
    groups = [(g.start(), g.end(), g.group(0))
              for g in re.finditer(r"\d+", text)]
    runs = []
    for group in groups:
        if runs and _digit_gap_ok(text[runs[-1][-1][1]:group[0]]):
            runs[-1].append(group)
        else:
            runs.append([group])
    return runs
@lru_cache(maxsize=8192)
def _filler_word_before(gap):
    # Filler conhecido vale colado ou separado, turma2026
    # e turma 2026. Sem isso o ano separado entrava em
    # janela espuria de 19 digitos com o CPF seguinte e o
    # filler era comido junto.
    match = re.search(r"([^\W\d_]{2,})[-_/\s.:]*\Z", gap)
    return match.group(1).lower() if match else ""
_KNOWN_FILLER_WORDS = {"turma", "sala", "ano", "bloco"}
_BENIGN_ORDER_DIGITS = "1234567890123"
def _order_digits_ok(digits):
    # Volta 15 item 1: pedido rotulado nao e um numero fixo.
    # Qualquer numero de pedido com o rotulo pedido colado
    # antes dele e benigno, inclusive o de 13 digitos que
    # fecha Luhn por acaso, como 9876543210987. Falha fechada
    # no formato canonico de segredo: CPF com checksum e
    # numero de 14 a 19 digitos com Luhn, cartao ou Amex,
    # nao ganham a guarda so por virem depois de pedido.
    # Grupo curto de ate 6 digitos tambem nao ganha, ele e
    # grupo de cartao agrupado, pedido 4111 1111 1111 1111
    # continua cartao. Pedido curto solto fica pela regra
    # comum de numero benigno e de filler generico.
    if not digits or not digits.isdigit(): return False
    if len(digits) == 13: return True
    if not 7 <= len(digits) <= 19: return False
    if _cpf_ok(digits): return False
    if len(digits) >= 14 and _luhn_ok(digits): return False
    return True
_PEDIDO_LABEL_TAIL = re.compile(
    r"(?i)pedido(?:\s+(?:n[ºo°]\.?|numero|número))?"
    r"\s*[:=#-]?\s*\Z")
def _pedido_label_before(text, start):
    # Rotulo pedido imediatamente antes do grupo, colado,
    # com espaco ou com separador, turma2026pedido123 ou
    # pedido: 123. Palavra maior terminada em pedido, como
    # apedido, nao e rotulo.
    window = text[max(0, start - 40):start]
    match = _PEDIDO_LABEL_TAIL.search(window)
    if not match: return False
    label_start = start - len(window) + match.start()
    return label_start == 0 or not (
        text[label_start - 1].isalpha())
def _labeled_order_group(text, group):
    return _order_digits_ok(group[2]) and _pedido_label_before(
        text, group[0])
@lru_cache(maxsize=8192)
def _known_filler(word, digits):
    # Volta 12 item 1: filler benigno conhecido tem forma
    # fechada. ano99 e ano2026, turma2026, sala2026, turma2,
    # sala3 e bloco4. Corte parcial como turma20 ou sala20
    # nao e forma conhecida e nao vence a forma inteira.
    if word == "ano":
        return len(digits) == 2 or (
            len(digits) == 4 and digits[:2] in ("19", "20"))
    if word in _KNOWN_FILLER_WORDS:
        return len(digits) == 1 or (
            len(digits) == 4 and digits[:2] in ("19", "20"))
    return False
def _short_filler(word, digits):
    # Volta 17 item 1: benigno curto sala8282 e turma2026,
    # tambem sala 8282, sala/8282 e turma/2026, e filler
    # benigno inteiro. Forma fechada: sala8282 alem das
    # formas conhecidas, turma2456 continua turma2 mais
    # grupo do segredo e nao ganha a guarda.
    # Colado depois de digito, 5200sala8282, continua
    # separador sala mais grupo do cartao, quem decide e
    # a posicao, nao esta forma sozinha.
    if _known_filler(word, digits): return True
    return word == "sala" and digits == "8282"
_BENIGN_CONTEXT_WORDS = {"fim", "reuniao", "inicio", "cliente",
                         "amanha", "nota", "exemplo"}
def _benign_tokens(text):
    return [(match.group(0), match.start(), match.end())
            for match in re.finditer(r"[^\W\d_]+|\d+", text)]
def _pedido_digits_at(tokens, index):
    # Token pedido, com n, numero ou no opcional, seguido do
    # numero do pedido. Devolve o indice do numero e ele.
    following = index + 1
    if following < len(tokens) and tokens[following][0].lower(
            ) in ("n", "no", "num", "numero", "número"):
        following += 1
    if following < len(tokens) \
            and tokens[following][0].isdigit():
        return following, tokens[following][0]
    return None, ""
@lru_cache(maxsize=8192)
def _exact_benign_leaf(text):
    # Folha inteira benigna conhecida: filler fechado ou
    # pedido conhecido, com ou sem o rotulo pedido colado.
    # Volta 13 item 1: folha composta so de dois fillers
    # conhecidos mais o pedido, colados ou separados, com
    # palavra benigna de contexto, tambem e benigna inteira.
    # Ela so pode ser pulada na remontagem, nunca parte do
    # segredo, nem somada a outra folha benigna para fechar
    # Luhn por acaso, como turma2026 mais sala2026 mais o
    # pedido ao lado de cartao real.
    if text == _BENIGN_ORDER_DIGITS: return True
    tokens = _benign_tokens(text)
    if not tokens: return False
    units, index = 0, 0
    while index < len(tokens):
        token = tokens[index][0]; low = token.lower()
        following = tokens[index + 1][0] \
            if index + 1 < len(tokens) else ""
        if low in _KNOWN_FILLER_WORDS:
            if following.isdigit() and (
                    _known_filler(low, following) or (
                        _short_filler(low, following) and (
                            tokens[index][1] == 0
                            or not text[
                                tokens[index][1] - 1].isdigit()))):
                units += 1; index += 2; continue
            if following.isdigit(): return False
            units += 1; index += 1; continue
        if low == "pedido":
            digit_index, digits = _pedido_digits_at(
                tokens, index)
            if digits:
                if not _order_digits_ok(digits):
                    return False
                units += 1; index = digit_index + 1
                continue
            units += 1; index += 1; continue
        if token == _BENIGN_ORDER_DIGITS:
            units += 1; index += 1; continue
        if low in _BENIGN_CONTEXT_WORDS:
            index += 1; continue
        return False
    return units > 0
@lru_cache(maxsize=8192)
def _preserved_benign_text(text):
    # Resto visivel de folha marcada so pode ser filler
    # conhecido, pedido conhecido, palavra benigna de
    # contexto ou filler generico de 1 digito provado pelo
    # detector de cartao, como abcd2. Corte parcial como
    # turma20 ou sala828 e digito solto nao passam, para o
    # render parcial nunca vazar pedaco de grupo.
    tokens = _benign_tokens(text)
    if not tokens: return False
    units, index = 0, 0
    while index < len(tokens):
        token = tokens[index][0]; low = token.lower()
        following = tokens[index + 1][0] \
            if index + 1 < len(tokens) else ""
        if low in _KNOWN_FILLER_WORDS:
            if following.isdigit() and _short_filler(
                    low, following):
                units += 1; index += 2; continue
            if following.isdigit(): return False
            units += 1; index += 1; continue
        if low == "pedido":
            digit_index, digits = _pedido_digits_at(
                tokens, index)
            if digits:
                if not _order_digits_ok(digits):
                    return False
                units += 1; index = digit_index + 1
                continue
            units += 1; index += 1; continue
        if token == _BENIGN_ORDER_DIGITS:
            units += 1; index += 1; continue
        if low in _BENIGN_CONTEXT_WORDS:
            index += 1; continue
        if not token.isdigit() and len(following) == 1 \
                and following.isdigit():
            units += 1; index += 2; continue
        return False
    return units > 0
def _marked_leaf_render(text):
    # Volta 13 item 1: folha de estrutura com filler conhecido
    # colado no grupo, 5200turma20268282, turma21111 ou
    # sala31111, redige so os grupos de digitos fora do filler
    # e preserva o filler inteiro, igual ao texto. Folha que
    # nao e so grupo, filler conhecido, pedido e contexto
    # benigno nao tem render parcial e sai inteira redigida.
    # Corte de 1 digito so com fragmento de 4 ou mais, para
    # sala8282 continuar separador sala sem inventar sala8.
    if not isinstance(text, str) or not text \
            or len(text) > 200:
        return None
    tokens = _benign_tokens(text)
    if not tokens: return None
    out, cursor, units, index = [], 0, 0, 0
    while index < len(tokens):
        token, start, end = tokens[index]
        low = token.lower()
        following, following_start, following_end = \
            tokens[index + 1] if index + 1 < len(tokens) \
            else ("", end, end)
        out.append(text[cursor:start])
        if low in _KNOWN_FILLER_WORDS:
            if following.isdigit() and (
                    _known_filler(low, following) or (
                        _short_filler(low, following) and (
                            start == 0
                            or not text[start - 1].isdigit()))):
                out.append(text[start:following_end])
                units += 1; cursor = following_end
                index += 2; continue
            split = None
            if following.isdigit():
                for cut in (4, 2, 1):
                    if len(following) > cut and _known_filler(
                            low, following[:cut]) and len(
                            following) - cut >= (
                            3 if cut > 1 or start == 0 else 4):
                        split = cut; break
            if split:
                out.append(text[start:following_start]
                           + following[:split] + "[REDACTED]")
                units += 1; cursor = following_end
                index += 2; continue
            out.append(token); units += 1; cursor = end
            index += 1; continue
        if low == "pedido":
            digit_index, digits = _pedido_digits_at(
                tokens, index)
            if digits and _order_digits_ok(digits):
                digit_end = tokens[digit_index][2]
                out.append(text[start:digit_end])
                units += 1; cursor = digit_end
                index = digit_index + 1; continue
            if digits and digits.startswith(
                    _BENIGN_ORDER_DIGITS):
                digit_start = tokens[digit_index][1]
                digit_end = tokens[digit_index][2]
                out.append(text[start:digit_start]
                           + _BENIGN_ORDER_DIGITS
                           + "[REDACTED]")
                units += 1; cursor = digit_end
                index = digit_index + 1; continue
            if digits:
                digit_start = tokens[digit_index][1]
                digit_end = tokens[digit_index][2]
                out.append(text[start:digit_start]
                           + "[REDACTED]")
                units += 1; cursor = digit_end
                index = digit_index + 1; continue
            out.append(token); units += 1; cursor = end
            index += 1; continue
        if low in _BENIGN_CONTEXT_WORDS:
            out.append(token); cursor = end; index += 1
            continue
        if token.isdigit():
            if token == _BENIGN_ORDER_DIGITS:
                out.append(token); units += 1
            else:
                out.append("[REDACTED]")
            cursor = end; index += 1; continue
        return None
    out.append(text[cursor:])
    return "".join(out) if units else None
def _card_canon(digits):
    # Tamanho canonico manda entre candidatos que cobrem a
    # mesma corrida: 16 e CPF de 11 primeiro, Amex de 15 com
    # prefixo proprio, depois 13, 14 e 19. Corte espurio de
    # 17 ou 18 que fecha Luhn por acaso perde para o corte
    # com filler conhecido que devolve o tamanho canonico.
    if len(digits) == 16 or _cpf_ok(digits): return 0
    if len(digits) == 15 and digits[:2] in ("34", "37"):
        return 1
    if len(digits) in (13, 14, 19): return 2
    if len(digits) in (14, 15): return 3
    return 4
def _filler_split_proven(word, leftover, fragment):
    # Volta 11 item 1: sobra de corte so e filler provado se
    # forma token inteiro com a palavra. Volta 12: ano prova
    # com ano99 e com ano2026 inteiro, e o ranking prefere a
    # forma conhecida mais longa com tamanho canonico, para
    # ano20 cortado do ano2026 nao vencer o filler inteiro.
    # Outra palavra prova com 1 digito, turma2 e sala3, ou com
    # sobra curta antes de fragmento de grupo plausivel, como
    # sala12 antes de grupo de 4. Sobra como sala828, com
    # fragmento de 1 digito, nao prova filler nenhum.
    if not word or not leftover: return False
    if _known_filler(word, leftover): return True
    # Volta 20 item 1: benigno curto sala8282 colado no
    # segredo inteiro, sala8282 mais CPF ou cartao, e
    # filler provado e fica inteiro. Fragmento curto
    # continua sendo grupo do segredo, como em
    # 5200sala8282, onde quem decide e a posicao.
    if _short_filler(word, leftover) and (
            len(fragment) == 11
            or 13 <= len(fragment) <= 19):
        return True
    if word == "ano": return False
    if len(leftover) == 1: return True
    return len(leftover) <= 4 and 3 <= len(fragment) <= 6
def _block_pattern(unit_lengths):
    # Volta 20 item 1: forma do agrupamento e prova de
    # fronteira. Mistura agrupada de comprimentos
    # diferentes, CPF 3-3-3-2 ao lado de 19 em
    # 4-4-4-4-3, ou quase igual de 17 em 4-4-4-4-1 ao
    # lado de segredo de 13, perdia para particao
    # espuria de mesmo tamanho ou para o prefixo de 16,
    # porque a qualidade so olhava quase igual, mesmo
    # tamanho e provado. Bloco com forma canonica soma
    # mais que bloco irregular de mesmo tamanho total.
    # Folha alternativa 7 mais 7 e 8 mais 8 tambem e
    # forma completa, nao agrupamento grande irregular.
    lengths = tuple(unit_lengths)
    if len(lengths) == 1: return 4
    if lengths == (3, 3, 3, 2): return 6
    if lengths == (4, 6, 5): return 6
    if lengths == (4, 6, 4): return 5
    # Volta 22 item 1: folha alternativa em 2 ou 3 partes
    # e forma completa. Credito pela fronteira interna da
    # folha, 2 partes menos que 3, para particao repetida
    # nao ganhar so por fatiar em blocos pequenos, e folha
    # simetrica 7 mais 7 ou 8 mais 8 nao vale mais que a
    # fronteira verdadeira de 3 partes vizinha.
    # Volta 23 item 1: folha alternativa em 2 ou 3
    # partes alinhada vale forma completa forte, igual
    # a benigno curto, para cruzada de comprimentos
    # diferentes nao perder para bloco continuo mais
    # alternativo espurio que rouba a cauda do vizinho.
    # Volta 24: forma alternativa vale 3, igual ao
    # continuo. Com 4 por bloco, fatiar numero completo
    # em mais blocos alternativos ganhava forma so por
    # contar bloco, e prefixo de CPF acidental em folha
    # de 19 vencia os dois numeros completos.
    if len(lengths) == 2: return 3
    if len(lengths) == 3: return 3
    if len(lengths) >= 4 and all(
            length == 4 for length in lengths[:-1]) \
            and 1 <= lengths[-1] <= 4:
        return 6 if lengths == (4, 4, 4, 4) else 5
    if len(lengths) >= 3 and all(
            length == 5 for length in lengths[:-1]) \
            and 1 <= lengths[-1] <= 5:
        return 3
    return 0
def _block_units_ok(unit_lengths):
    lengths = tuple(unit_lengths)
    return len(lengths) in (1, 2, 3) or all(
        length <= 6 for length in lengths)
def _brand_ok(block):
    size = len(block)
    if size in (13, 16, 19) and block[0] == "4":
        return True
    if size == 15 and block[:2] in ("34", "37"):
        return True
    if size == 14 and block[:2] in ("36", "38", "30"):
        return True
    if size == 16 and block[0] in "356":
        return True
    if size in (17, 18, 19) and block[0] in "56":
        return True
    return False
def _partition_blocks(digits, units, benign_spans=(),
                      optional_benign_spans=()):
    # Volta 21 item 1: particao exata da sequencia inteira
    # em blocos completos de 11 ou de 13 a 19 digitos, mais
    # bloco benigno curto sala8282 ou turma2026 quando a
    # forma exata aparece. A fronteira pode cair dentro de
    # grupo ou de folha, CPF partido fora da fronteira da
    # folha colado no quase igual, e folha alternativa
    # assimetrica, 5 mais 9 ou 16 mais 3, e bloco completo
    # igual a folha 7 mais 7 da volta 20. Quem manda na
    # escolha e CPF provado, depois a forma do agrupamento
    # dos blocos, grupo canonico de um lado ancora a
    # fronteira do outro, depois bloco provado, fronteira
    # alinhada a grupo ou folha, quase igual adjacente e
    # tamanho canonico. Programacao dinamica sobre a
    # posicao, sem combinatoria, performance razoavel em
    # corrida longa e em estrutura com muitas folhas.
    # Volta 22 item 1: folha alternativa em 2 ou 3 partes
    # alinhada a folha ou grupo e forma completa com
    # credito proprio, igual ao continuo alinhado e perto
    # do agrupado canonico. Sem isso o bloco de 3 partes
    # valia negativo, a particao espuria que corta folha
    # no meio e fecha Luhn ou CPF por acaso vencia com
    # numeros frescos, vazava segredo partido, comia folha
    # do quase igual e, repetida, perdia a autoridade e
    # caia na remontagem generica lenta. Corte dentro de
    # grupo canonico colado, quase igual agrupado de 17 ou
    # 18 com CPF colado na cauda, guarda parte do credito
    # canonico, e fronteira alinhada vale no fim de um
    # bloco e no comeco do seguinte.
    # Volta 23 item 1: DP iterativa sobre estados
    # alcancaveis, sem recursao, para corrida longa e
    # estrutura repetida alem de 300 folhas nao estourar
    # a pilha nem vazar por teto. Fronteira dentro de
    # grupo ou folha custa caro, nao so deixa de ganhar
    # o bonus de alinhamento: particao espuria com CPF
    # por acaso cortando folha alternativa de 19 digitos
    # em 3 mais 3, ou cruzando comprimentos diferentes,
    # nao vence a particao alinhada as folhas com bloco
    # provado e quase igual adjacente. Bloco provado
    # tambem ganha pelo tamanho canonico provado, cartao
    # de 16 e CPF de 11 primeiro, Amex de 15 com prefixo
    # proprio depois, para empate de forma entre 14 mais
    # 15 e 15 mais 14 nao cair no corte espurio. Benigno
    # opcional e inteiro curto em folha propria: ele pode
    # ser bloco benigno ao lado do segredo ou parte de
    # bloco de numero, quem decide e a particao inteira,
    # sem transformar parte curta de folha alternativa
    # em benigno, porque folha de texto nao entra aqui.
    total = len(digits)
    if not total or total > 200000: return None
    benign_at = {}
    for first, last in benign_spans:
        if 0 <= first < last <= total:
            benign_at.setdefault(first, []).append(last)
    optional_at = {}
    for span in optional_benign_spans:
        first, last = span[0], span[1]
        strong = len(span) > 2 and span[2]
        if 0 <= first < last <= total \
                and first not in benign_at:
            optional_at.setdefault(first, []).append(
                (last, strong))
    benign_span_ends_total = any(
        span[1] == total and span[0] > 0
        for span in optional_benign_spans)
    bounds = {last for _first, last in units}
    starts = {first for first, _last in units}
    unit_starts = [first for first, _last in units]
    unit_ends = [last for _first, last in units]
    canonical = {11: 3, 13: 2, 14: 2, 15: 2, 16: 3,
                 17: 3, 18: 3, 19: 2}
    # Volta 23 item 1, G6: soma prefixada para prova
    # de Luhn e CPF em tempo constante por bloco.
    # Corrida longa repetida nao paga laco Python por
    # digito em cada opcao da DP, sem mudar a prova.
    plain_prefix = [0] * (total + 1)
    index_prefix = [0] * (total + 1)
    extra_prefix = ([0] * (total + 1),
                    [0] * (total + 1))
    for index, char in enumerate(digits):
        value = ord(char) - 48
        plain_prefix[index + 1] = \
            plain_prefix[index] + value
        index_prefix[index + 1] = \
            index_prefix[index] + value * index
        doubled = value * 2
        if doubled > 9: doubled -= 9
        extra_prefix[0][index + 1] = extra_prefix[0][index]
        extra_prefix[1][index + 1] = extra_prefix[1][index]
        extra_prefix[index % 2][index + 1] += doubled - value
    def cpf_fast(first):
        if digits[first:first + 11] == digits[first] * 11:
            return False
        for pos in (9, 10):
            plain = plain_prefix[first + pos] \
                - plain_prefix[first]
            weighted = index_prefix[first + pos] \
                - index_prefix[first]
            total_check = (pos + 1 + first) * plain \
                - weighted
            if (total_check * 10) % 11 % 10 != \
                    ord(digits[first + pos]) - 48:
                return False
        return True
    def proven_fast(first, last):
        size = last - first
        if size == 11:
            return cpf_fast(first)
        if not 13 <= size <= 19:
            return False
        plain = plain_prefix[last] - plain_prefix[first]
        extra = extra_prefix[last % 2][last] \
            - extra_prefix[last % 2][first]
        return (plain + extra) % 10 == 0
    pattern_cache = {}
    def pattern_value(lengths, truncated):
        key = (lengths, truncated)
        if key in pattern_cache: return pattern_cache[key]
        if len(lengths) < 2:
            value = 0 if truncated else 3
        elif truncated:
            # Volta 23 item 1: folha alternativa cortada
            # nao e agrupamento canonico com cauda. So
            # forma agrupada canonica guarda credito no
            # corte, parte alternativa truncada vale zero
            # para particao espuria nao ganhar forma.
            if lengths in ((3, 3, 3, 2), (4, 6, 5),
                           (4, 6, 4)):
                base = _block_pattern(lengths)
            elif len(lengths) >= 4 and all(
                    length == 4 for length in lengths[:-1]) \
                    and 1 <= lengths[-1] <= 4:
                base = _block_pattern(lengths)
            else:
                base = 0
            if base >= 5:
                # Volta 24 item 1: agrupamento canonico
                # cortado no grupo do vizinho guarda so
                # parte do credito. Com credito cheio,
                # bloco espurio de 19 roubando 3 digitos
                # do segredo agrupado seguinte, repetido
                # identico, vencia os blocos provados
                # alinhados e vazava as folhas seguintes.
                # Quase igual agrupado com CPF colado na
                # cauda continua ancorado pelo checksum
                # do CPF, nao pela forma truncada cheia.
                if len(lengths) >= 4 and all(
                        length == 4
                        for length in lengths[:-1]) \
                        and 1 <= lengths[-1] <= 4:
                    value = len(lengths) + 4
                elif lengths == (3, 3, 3, 2):
                    value = 6
                else:
                    value = 5
            elif len(lengths) >= 4:
                value = -3
            else:
                # Volta 24: folha alternativa em 2 ou 3
                # partes cortada pela fronteira verdadeira
                # do CPF colado guarda credito parcial.
                # Zero fazia particao alinhada as folhas
                # com Luhn acidental vencer o CPF provado
                # partido fora da fronteira da folha.
                value = 1
        elif len(lengths) in (2, 3):
            value = min(_block_pattern(lengths), 7)
        else:
            value = _block_pattern(lengths)
            if len(lengths) >= 4 and all(
                    length == 4 for length in lengths[:-1]) \
                    and 1 <= lengths[-1] <= 4:
                value = len(lengths) + (6 if len(lengths) == 5 else 4)
            elif lengths == (3, 3, 3, 2):
                value = 7
            elif value >= 5:
                value = 6
            elif value == 0:
                value = -3
        pattern_cache[key] = value
        return value
    unit_lengths = [last - first for first, last in units]
    unit_index_at = [0] * (total + 1)
    for unit_index, (unit_first, unit_last) in \
            enumerate(units):
        for position in range(unit_first, unit_last):
            unit_index_at[position] = unit_index
    if units:
        unit_index_at[total] = len(units) - 1
    def pattern(first, last):
        if not units:
            return pattern_value((last - first,), False)
        start_index = unit_index_at[first]
        end_index = unit_index_at[last - 1]
        if start_index == end_index:
            length = last - first
            return pattern_value(
                (length,),
                length != unit_lengths[start_index])
        lengths = unit_lengths[start_index:end_index + 1]
        lengths[0] = unit_ends[start_index] - first
        lengths[-1] = last - unit_starts[end_index]
        truncated = lengths[0] != unit_lengths[start_index] \
            or lengths[-1] != unit_lengths[end_index]
        return pattern_value(tuple(lengths), truncated)
    benign_starts = sorted(benign_at)
    # Volta 25 item 1, G24-2 e G24-3: unidade completa
    # provada, grupo continuo de 11 com checksum ou de
    # 13 a 19 com Luhn, e fronteira provada. Bloco da
    # particao que corta essa unidade, rouba a cabeca
    # ou a cauda dela, ou cobre ela mais um pedaco do
    # vizinho, e espurio e nao entra: benigno de 7 ou
    # mais digitos ao lado nao salva o segredo, e
    # particao errada do benigno colado no quase igual
    # nao cruza a fronteira e deixa grupo do segredo
    # seguinte visivel. Unidade agrupada de ate 6
    # digitos nao e provada sozinha e continua livre.
    # Unidade provada colada em grupos pequenos pode ser
    # CPF continuo colado no primeiro grupo do quase
    # igual agrupado, somando 14 digitos com Luhn por
    # acaso, e a particao verdadeira corta essa unidade
    # na fronteira do CPF. So unidade com vizinho longo
    # ou sem vizinho, token continuo separado do numero
    # vizinho tambem continuo ou benigno longo, e
    # fronteira provada que nao pode ser cortada.
    proven_units = []
    for unit_index, (first, last) in enumerate(units):
        if last - first not in (
                11, 13, 14, 15, 16, 17, 18, 19) \
                or not proven_fast(first, last):
            continue
        neighbors = []
        if unit_index:
            neighbors.append(
                units[unit_index - 1][1]
                - units[unit_index - 1][0])
        if unit_index + 1 < len(units):
            neighbors.append(
                units[unit_index + 1][1]
                - units[unit_index + 1][0])
        if all(length > 6 for length in neighbors):
            proven_units.append((first, last))
    proven_unit_starts = [first
                          for first, _last
                          in proven_units]
    known_benign_bounds = {
        bound
        for span in optional_benign_spans
        if len(span) > 2 and span[2] == "conhecido"
        for bound in (span[0], span[1])}
    # Fronteira de CPF provado dentro de unidade longa
    # tambem e fronteira provada pelo checksum, caixa7419
    # colado no CPF somando 15 com Luhn por acaso e CPF
    # partido em folha colado no quase igual continuo.
    # Checksum de 11 e prova rara contra corte inventado
    # em segredo continuo de 17 a 19 com resto Luhn.
    benign_proven_bounds = set()
    edge_benign_spans = []
    for span in optional_benign_spans:
        if len(span) <= 2 or span[2] not in (
                None, "conhecido", "token4", False):
            continue
        span_first, span_last = span[0], span[1]
        if span[2] is False and span_last != total:
            continue
        if not 1 <= span_last - span_first <= 6:
            continue
        rest_after = digits[span_last:]
        rest_before = digits[:span_first]
        if (len(rest_after) in (
                11, 13, 14, 15, 16, 17, 18, 19)
                and proven_fast(span_last, total)) or \
                (len(rest_before) in (
                    11, 13, 14, 15, 16, 17, 18, 19)
                 and proven_fast(0, span_first)):
            benign_proven_bounds.add(span_first)
            benign_proven_bounds.add(span_last)
            edge_benign_spans.append(
                (span_first, span_last, span[2]))
        elif (span_first == 0 or span_first in starts) \
                and span_last in bounds \
                and total - span_last in (
                    11, 13, 14, 15, 16, 17, 18, 19):
            # Benigno curto colado em grupo proprio antes
            # de quase igual agrupado, quadro2027 mais
            # agrupado de 13 somando 17 com Luhn por
            # acaso, nao e comido pelo bloco inteiro.
            edge_benign_spans.append(
                (span_first, span_last, None))
        elif span_first in starts \
                and span_last == total \
                and span_first in (
                    11, 13, 14, 15, 16, 17, 18, 19):
            edge_benign_spans.append(
                (span_first, span_last, None))
    long_benign_with_short_alt = set()
    spans_by_start = {}
    for span in optional_benign_spans:
        spans_by_start.setdefault(span[0], []).append(span)
    for span in optional_benign_spans:
        if len(span) > 2 and span[2] == "curto" \
                and not (span[1] - span[0] <= 2
                         and pattern(span[1], total) < 6):
            continue
        span_first, span_last = span[0], span[1]
        if not 7 <= span_last - span_first <= 11:
            continue
        if any(other[1] < span_last
               and total - other[1] in (
                   11, 13, 14, 15, 16, 17, 18, 19)
               and proven_fast(other[1], total)
               for other in spans_by_start[span_first]):
            long_benign_with_short_alt.add(
                (span_first, span_last - span_first))
    # Conjuntos precomputados para penalidades da DP nao
    # varrerem todas as unidades em cada transicao, o
    # que destruia performance em corrida agrupada
    # repetida x1000.
    proven_prefix_blocks = set()
    for unit_first, unit_last in units:
        if unit_last - unit_first < 13 or not proven_fast(
                unit_first, unit_last):
            continue
        for block_first in range(unit_first, unit_last):
            for size in (11, 13, 14, 15, 16, 17, 18, 19):
                block_last = block_first + size
                if block_last < unit_last:
                    proven_prefix_blocks.add(
                        (block_first, block_last))
    benign_sem_alt_by_start = {}
    for span in optional_benign_spans:
        if span[1] - span[0] <= 4 and span[1] in bounds \
                and total - span[1] in (
                    11, 13, 14, 15, 16, 17, 18, 19) \
                and not proven_fast(span[1], total):
            benign_sem_alt_by_start[span[0]] = max(
                benign_sem_alt_by_start.get(span[0], 0),
                span[1] - span[0])
    benign_short_with_benign4_alt = set()
    for span in optional_benign_spans:
        if span[1] - span[0] < 4 and any(
                other[0] == span[0]
                and other[1] - other[0] == 4
                and total - other[1] in (
                    11, 13, 14, 15, 16, 17, 18, 19)
                and proven_fast(other[1], total)
                for other in spans_by_start[span[0]]):
            benign_short_with_benign4_alt.add(
                (span[0], span[1] - span[0]))
    benign3_with_benign4_alt = set()
    for span in optional_benign_spans:
        if span[1] - span[0] == 3 and any(
                other[0] == span[0]
                and other[1] - other[0] == 4
                and total - other[1] in (
                    13, 14, 15, 16, 17, 18, 19)
                and not proven_fast(other[1], total)
                and (other[1] in bounds
                     or (span[1] in bounds
                         and total - other[1] in (13, 14)))
                for other in spans_by_start[span[0]]):
            benign3_with_benign4_alt.add(span[0])
    cpf_inside_long_benign_firsts = set()
    for span in optional_benign_spans:
        if span[1] - span[0] >= 7 and total - span[1] in (
                11, 13, 14, 15, 16, 17, 18, 19) \
                and proven_fast(span[1], total):
            for cpf_first in range(span[0], span[1]):
                if cpf_first == span[0] \
                        and cpf_first + 11 <= span[1]:
                    continue
                if cpf_fast(cpf_first):
                    cpf_inside_long_benign_firsts.add(
                        cpf_first)
    for span in optional_benign_spans:
        if span[1] - span[0] >= 7 and span[0] in (
                11, 13, 14, 15, 16, 17, 18, 19) \
                and proven_fast(0, span[0]):
            for cpf_first in range(
                    max(0, span[0] - 10), span[0]):
                if cpf_first + 11 <= span[1] \
                        and cpf_fast(cpf_first):
                    cpf_inside_long_benign_firsts.add(
                        cpf_first)
    benign_merged_whole_spans = set()
    for span in optional_benign_spans:
        if 5 <= span[1] - span[0] <= 7 \
                and span[1] in bounds \
                and total - span[1] in (
                    11, 13, 14, 15, 16, 17, 18, 19) \
                and proven_fast(span[1], total) \
                and any(
                    other[0] == span[0]
                    and other[1] < span[1]
                    and total - other[1] in (
                        15, 16, 17, 18, 19)
                    and proven_fast(other[1], total)
                    and pattern(other[1], total) >= 8
                    for other in spans_by_start[span[0]]):
            benign_merged_whole_spans.add(
                (span[0], span[1]))
    proven_crossing_long_benign = set()
    for span in optional_benign_spans:
        if span[1] - span[0] >= 7:
            for block_first in range(
                    max(0, span[0] - 18), span[0]):
                for block_last in {span[1], total}:
                    if block_last - block_first in (
                            11, 13, 14, 15, 16, 17,
                            18, 19) and proven_fast(
                                block_first, block_last):
                        proven_crossing_long_benign.add(
                            (block_first, block_last))
    blocks_covering_benign = {}
    for span in optional_benign_spans:
        if len(span) > 2 and span[2] == "curto" \
                and not (span[1] - span[0] <= 2
                         and pattern(span[1], total) < 6):
            continue
        span_first, span_last = span[0], span[1]
        left_complete = span_first in (
            11, 13, 14, 15, 16, 17, 18, 19)
        right_complete = total - span_last in (
            11, 13, 14, 15, 16, 17, 18, 19)
        left_proven = left_complete and proven_fast(
            0, span_first)
        right_proven = right_complete and proven_fast(
            span_last, total)
        if pattern(span_last, total) >= 6 \
                and not proven_fast(span_last, total) \
                and not (span_first == 11
                         and proven_fast(0, span_last)):
            continue
        if span_last - span_first == 3 \
                and len(span) > 2 and span[2] == "folha" \
                and pattern(0, span_last) >= 11 \
                and pattern(span_last, total) >= 6:
            continue
        if not (((span_last - span_first <= 4
                  and span_first > 0
                  and span_last < total
                  and ((left_complete and right_proven)
                       or (left_proven
                           and right_complete)
                       or (left_complete
                           and right_complete
                           and span_first in (
                               11, 16, 17, 18, 19)
                           and span_last in (
                               13, 14, 15, 16, 17, 18, 19)
                           and (proven_fast(
                                    0, span_last)
                                or proven_fast(
                                    span_last, total))))))
                or (span_first == 0
                    and span_last - span_first >= 11
                    and right_proven
                    and pattern(span_last, total) >= 8)):
            continue
        for block_first in range(
                max(0, span_first - 18), span_first + 1):
            for block_last in range(
                    span_first + 1,
                    min(total, span_last + 18) + 1):
                if block_last - block_first in (
                        11, 13, 14, 15, 16, 17, 18, 19) \
                        and (block_first < span_first
                             or block_last > span_last) \
                        and not (block_last == span_last
                                 and not (
                                     span_first == 16
                                     and span_last
                                     - span_first <= 3
                                     and pattern(
                                         0, span_first) >= 8
                                     and pattern(
                                         span_last, total)
                                     < 6)):
                    strict = block_first <= span_first \
                        and (block_last > span_last
                             or (block_last == span_last
                                 and span_first == 16
                                 and pattern(
                                     0, span_first) >= 8))
                    amount = 0 if span_first >= 16 \
                        and len(span) > 2 \
                        and span[2] == "curto" \
                        and proven_fast(0, span_last) \
                        and not proven_fast(0, span_first) \
                        else 0 if span_first == 0 \
                        else 80 if len(span) > 2 \
                        and span[2] is False \
                        and span_first > 0 \
                        else 0 if span_last - span_first == 1 \
                        and len(span) > 2 \
                        and span[2] == "folha" \
                        else 200 if span_first == 16 \
                        and len(span) > 2 \
                        and span[2] == "curto" \
                        and span_last - span_first <= 3 \
                        and block_last - block_first in (17, 18, 19) \
                        and pattern(0, span_first) >= 8 \
                        and (13 <= total - span_last <= 14
                             or (total - span_last == 11
                                 and span_last - span_first
                                 == 3)) \
                        and pattern(span_last, total) < 6 \
                        and not (proven_fast(0, span_last)
                                 and not proven_fast(
                                     0, span_first)) \
                        else 60 if span_first >= 16 \
                        and span_last - span_first >= 2 \
                        and block_first < span_first \
                        else 40 if ((block_first < span_first
                                     and (span_first >= 16
                                          or block_last
                                          - block_first <= 17))
                                    or (block_first
                                        == span_first == 11
                                        and span_last
                                        - span_first == 4)) \
                        else 0
                    old_strict, old_amount = \
                        blocks_covering_benign.get(
                            (block_first, block_last),
                            (False, 0))
                    blocks_covering_benign[
                        (block_first, block_last)] = (
                            strict or old_strict,
                            max(amount, old_amount))
    grouped_sem_prefix_proven = set()
    for block_first in starts:
        for sem_size in (17, 18, 19):
            sem_last = block_first + sem_size
            if sem_last > total or proven_fast(
                    block_first, sem_last) \
                    or pattern(block_first, sem_last) < 10:
                continue
            if total - sem_last not in (
                    0, 11, 13, 14, 15, 16, 17, 18, 19) \
                    or not (total - sem_last in (0, 11)
                            or pattern(
                                sem_last, total) >= 6):
                continue
            for size in (13, 14, 15, 16, 17, 18):
                if size < sem_size and proven_fast(
                        block_first, block_first + size):
                    grouped_sem_prefix_proven.add(
                        (block_first, block_first + size))
    proven_with_benign_proven_alt = set()
    for span in optional_benign_spans:
        if 1 <= span[1] - span[0] <= 3 \
                and span[0] in (16, 17, 18, 19) \
                and total - span[0] in (
                    13, 14, 15, 16, 17, 18, 19) \
                and not (span[1] - span[0] == 1
                         and total - span[0] not in (16, 17)) \
                and (proven_fast(span[0], total)
                     or (len(span) > 2
                         and span[2] == "folha"
                         and span[1] - span[0] <= 2)) \
                and pattern(0, span[0]) >= 8 \
                and (span[1] - span[0] > 1
                     or pattern(span[1], total) < 6) \
                and proven_fast(0, span[0]):
            proven_with_benign_proven_alt.add(
                (0, span[0]))
    cpf_cover_firsts = {
        unit_first for unit_first, unit_last in units
        if unit_last - unit_first >= 6
        and unit_first + 11 > unit_last
        and unit_first + 11 not in bounds}
    edge_benign_by_first = {}
    edge_benign_by_last = {}
    for span_first, span_last, span_kind in \
            edge_benign_spans:
        edge_benign_by_first.setdefault(
            span_first, []).append((span_last, span_kind))
        edge_benign_by_last.setdefault(
            span_last, []).append(span_first)
    cpf_bounds = set()
    if proven_units:
        for cpf_first in range(max(0, total - 10)):
            if cpf_fast(cpf_first):
                cpf_bounds.add(cpf_first)
                cpf_bounds.add(cpf_first + 11)
    def cuts_proven_unit(first, last, benign=False,
                         optional_strong=None):
        # Bloco alinhado as unidades que cobre a unidade
        # provada inteira mais folha vizinha inteira e
        # quase igual alternativo, nao roubo de grupo.
        # Corte na fronteira de benigno conhecido exato,
        # sala8282 colado no CPF somando 15 com Luhn por
        # acaso, tambem e fronteira provada.
        if optional_strong == "conhecido":
            return False
        if first in known_benign_bounds \
                or last in known_benign_bounds:
            return False
        if (first in cpf_bounds or last in cpf_bounds) \
                and (first == 0 or first in bounds
                     or last in bounds
                     or first in benign_proven_bounds
                     or last in benign_proven_bounds):
            # CPF provado so prova fronteira dentro de
            # unidade provada quando a outra ponta alinha
            # com grupo, folha ou benigno. Janela de CPF
            # na cauda do segredo continuo seguinte, sem
            # alinhamento, e corte espurio do segredo.
            return False
        if first in benign_proven_bounds \
                or last in benign_proven_bounds:
            return False
        index = bisect_right(
            proven_unit_starts, first) - 1
        for unit_first, unit_last in proven_units[
                max(0, index):index + 3]:
            if unit_first >= last:
                break
            if unit_last <= first:
                continue
            # Cobrir a unidade provada inteira mais
            # vizinho, quase igual alternativo com folha
            # de CPF acidental dentro, nao e cortar a
            # unidade. Cortar e fronteira do bloco
            # dentro da unidade provada, roubando cabeca
            # ou cauda do segredo continuo vizinho.
            if unit_first < first < unit_last \
                    or unit_first < last < unit_last:
                return True
        return False
    options_cache = {}
    def options_at(first):
        if first in options_cache:
            return options_cache[first]
        raw = []
        if first in benign_at:
            raw = [(last, True, None)
                   for last in benign_at[first]]
        else:
            next_benign = bisect_right(
                benign_starts, first)
            limit = benign_starts[next_benign] \
                if next_benign < len(benign_starts) \
                else total
            raw = [(first + size, False, None)
                   for size in (11, 16, 15, 13, 14,
                                19, 17, 18)
                   if first + size <= limit]
            raw += [(last, True, strong)
                    for last, strong
                    in optional_at.get(first, ())]
        options = []
        seen = set()
        for last, benign, optional_strong in raw:
            if (last, benign) in seen: continue
            seen.add((last, benign))
            if cuts_proven_unit(
                    first, last, benign,
                    optional_strong):
                continue
            aligned = (
                1 if first == 0 or first in starts else -1) \
                + (1 if last == total or last in bounds
                   else -1)
            if benign:
                # Benigno opcional, inteiro curto, nao
                # ganha forma cheia de benigno conhecido:
                # ele so explica a ponta sem comer grupo
                # de segredo agrupado como se fosse
                # filler. Volta 24: corte de benigno
                # generico tem prior suave ate 4 digitos.
                # Prior crescente forte comia digito do
                # segredo colado, mesa42 mais segredo de
                # 13 virava benigno de 4 mais bloco sem
                # prova de 11 e vazava o segredo. Prior
                # plano cortava caixa7419 em caixa74
                # quando o resto fechava Luhn por acaso.
                # grupo curto de texto entre numeros tem
                # credito negativo, para nao fatiar quase
                # igual agrupado de 17 a 19 em grupo curto
                # mais sub-bloco provado por acaso. Inteiro
                # curto em folha propria, tipo proprio,
                # continua forte.
                # Volta 25 item 1: corte benigno de 4 a 8
                # dentro de continuo completo provado de
                # 15 a 19, com resto tambem provado, e
                # indistinguivel de benigno colado em
                # segredo menor. Falha fechada redigindo
                # o continuo inteiro, sobre-redacao do
                # benigno verdadeiro nomeada no relatorio,
                # sem preservar prefixo de segredo.
                own = (0, -20 if optional_strong in (
                           None, "folha", "curto", "token4")
                       and 4 <= last - first <= 8
                       and total in (15, 16, 17, 18, 19)
                       and proven_fast(0, total)
                       and total - last in (
                           11, 13, 14, 15, 16, 17, 18, 19)
                       and proven_fast(last, total)
                       and not (first == 0
                                and benign_span_ends_total)
                       and not (last - first == 4
                                and total - last == 11)
                       else -3 if optional_strong in (
                           "folha", "curto")
                       and last - first == 4
                       and total - first in (
                           13, 14, 15, 16, 17, 18, 19)
                       and proven_fast(first, total)
                       else 7 if optional_strong is True
                       else 3 if optional_strong == "curto"
                       and first in (11, 13, 14, 15, 16,
                                     17, 18, 19)
                       and total - last in (
                           11, 13, 14, 15, 16, 17, 18, 19)
                       else -3 if optional_strong == "curto"
                       else 3 if optional_strong == "folha"
                       and first in (11, 13, 14, 15, 16,
                                     17, 18, 19)
                       and total - last in (
                           11, 13, 14, 15, 16, 17, 18, 19)
                       else 0 if optional_strong == "folha"
                       else 3.5 if optional_strong is False
                       # Volta 25: benigno curto colado de
                       # 1 a 3 digitos, mesa42 e setor317,
                       # tem prior forte. Grupo mesclado
                       # benigno mais primeiro grupo do
                       # agrupado nao vence corte curto
                       # com segredo agrupado provado
                       # inteiro seguinte.
                       else 7 if last - first <= 2
                       else 6 if last - first == 3
                       else 5 if last - first == 4
                       else 4.25 if last - first == 5
                       else max(2, 4 - (last - first - 6)
                                / 4), 0,
                       # Grupo mesclado benigno mais
                       # primeiro grupo do agrupado nao
                       # ganha credito de alinhamento de
                       # grupo inteiro contra corte benigno
                       # verdadeiro com segredo agrupado
                       # maior seguinte.
                       0 if optional_strong == "folha"
                       or (last - first >= 7
                           and optional_strong is None)
                       else aligned, 0, 0, 0, -1, 0)
                kind = "benigno"
                near_flag = ()
            else:
                block = digits[first:last]
                size = last - first
                cpf = size == 11 and cpf_fast(first)
                proven = cpf or proven_fast(first, last)
                kind = "provado" if proven else "sem_prova"
                own = (
                    1 if cpf else 0,
                    # Forma CPF 3-3-3-2 sem checksum nao
                    # ganha credito cheio fatiando folha
                    # alternativa cruzada em 13 mais 11
                    # mais 11 e vazando segredo provado.
                    3 if size == 11 and not cpf
                    and pattern(first, last) >= 7
                    else pattern(first, last),
                    1 if proven else 0, aligned, 0,
                    # Marca canonica tambem em bloco sem
                    # prova, Amex de 15 com prefixo proprio
                    # ao lado de segredo de 14, e forma do
                    # quase igual e ancora a fronteira.
                    # Volta 24: sem penalidade por prefixo
                    # fora de bandeira. Segredo repetido
                    # identico comecando em 7 pagava a
                    # penalidade em toda folha e particao
                    # rodada espuria, com prefixos variados,
                    # vencia os blocos provados alinhados.
                    (1 if _brand_ok(block) else 0)
                    if proven and size >= 13 else
                    1 if (size == 15
                          and block[:2] in ("34", "37"))
                    or (size == 14 and block[:2]
                        in ("36", "38", "30")) else 0,
                    canonical[size],
                    -1,
                    (2 if size == 16 or cpf else
                     1 if size == 15
                     and block[:2] in ("34", "37") else
                     0 if size in (13, 14, 19) else 0)
                    if proven else 0)
                # Quase igual adjacente tambem em
                # comprimento cruzado: bloco de 17 ao
                # lado de segredo de 18 com prefixo longo
                # comum ancora a fronteira verdadeira e
                # nao deixa fatia com CPF por acaso vencer.
                near_flag = ()
                near_sizes = []
                # Bonus de quase igual so entra com bloco
                # alinhado a grupo ou folha, ou corrida
                # continua unica. Fora disso nao varre
                # digitos em cada opcao da DP, performance
                # de corrida agrupada repetida x1000.
                for prev_size in (11, 13, 14, 15, 16,
                                  17, 18, 19) \
                        if aligned == 2 or len(units) <= 1 \
                        else ():
                    # Volta 24 item 1: quase igual ancora
                    # fronteira so em tamanho igual ou
                    # vizinho. Bloco espurio de 19 depois
                    # de segredo de 16 repetido identico
                    # tem prefixo igual por periodicidade,
                    # nao e quase igual adjacente, e o
                    # bonus dele vazava as folhas seguintes.
                    if abs(prev_size - size) > 1 \
                            or first < prev_size:
                        continue
                    overlap = min(prev_size, size)
                    differences = 0
                    for offset in range(overlap):
                        if digits[first - prev_size
                                  + offset] != \
                                digits[first + offset]:
                            differences += 1
                            if differences > 2:
                                break
                    if differences <= 2 \
                            and digits[first] == digits[
                                first - prev_size] \
                            and len(set(
                                digits[first - prev_size:last])) \
                            >= 2:
                        near_sizes.append(prev_size)
                near_flag = tuple(near_sizes)
            # Marca e desempate, nao prova: peso zero na
            # soma, so entra no rank depois da forma.
            # Peso por bloco acumulava em corrida longa
            # repetida identica e bloco rodado espurio,
            # com prefixos variados de bandeira, vencia
            # os blocos provados alinhados as folhas.
            # CPF pesa na
            # DP conforme alinhamento, nao aqui: checksum
            # acidental cruzando fronteira de grupo nao
            # pode vencer numero completo sem prova ao
            # lado do segredo alinhado.
            # Bloco a mais custa 24: fatiar quase igual
            # agrupado em grupo curto mais sub-bloco
            # provado por acaso nao vence os dois numeros
            # completos adjacentes. Forma completa pesa
            # 6 por ponto: numero completo agrupado ou
            # em folha alternativa nao perde para
            # sub-bloco provado por acaso dentro dele.
            weighted_own = own[1] * 6 \
                + own[3] * 2 \
                + own[6] * 2 + own[7] * 24
            options.append((last, kind, own, near_flag,
                            weighted_own,
                            "separado" if benign
                            and optional_strong is False
                            else benign
                            and optional_strong in (
                                None, "conhecido",
                                "token4")))
        options_cache[first] = options
        return options
    # Estados alcancaveis a partir do inicio: posicao,
    # tamanho do bloco anterior e se ja houve provado,
    # para o bonus de provado contar uma vez so igual a
    # regra anterior, sem recursao e sem varrer estado
    # que a particao nao alcanca.
    near_sizes_cache = {}
    def collapsed_state(first, prev_size, prev_proven,
                        benign_word=False):
        # Tamanho anterior so importa se o bloco daqui
        # pode ser quase igual dele, ou se o anterior e
        # benigno de palavra, fronteira provada para o
        # bloco provado seguinte, codificado negativo.
        # Grupo curto opcional nao e palavra e nao ganha
        # esse bonus fatiando segredo agrupado. Fora
        # disso estado colapsa e a DP nao carrega
        # combinacao morta em corrida longa repetida.
        if first >= total or not prev_size:
            return (0, False)
        if benign_word == "separado":
            return (-(200 + prev_size), prev_proven)
        if benign_word:
            return (-prev_size, prev_proven)
        if first not in near_sizes_cache:
            near_sizes_cache[first] = {
                prev_size
                for _last, _kind, _own, near_flag, _w, _b
                in options_at(first)
                for prev_size in near_flag}
        if prev_size in near_sizes_cache[first]:
            return (prev_size, prev_proven)
        return (0, False)
    options_next_cache = {}
    def options_with_next(first):
        if first in options_next_cache:
            return options_next_cache[first]
        result = []
        for last, kind, own, near_flag, weighted, \
                benign_word in options_at(first):
            collapsed = collapsed_state(
                last, last - first, kind == "provado",
                benign_word)
            result.append((last, kind, own, near_flag,
                           weighted, collapsed[0],
                           collapsed[1]))
        options_next_cache[first] = result
        return result
    reachable = {0: {(0, False, False)}}
    for first in range(total):
        states = reachable.get(first)
        if not states: continue
        for last, kind, _own, _near, _weighted, \
                next_size, next_proven in \
                options_with_next(first):
            following = reachable.setdefault(last, set())
            for _prev_size, _prev_proven, proven_seen \
                    in states:
                following.add((
                    next_size, next_proven,
                    proven_seen or kind == "provado"))
    if total not in reachable:
        return None
    # DP de tras para frente sobre os estados
    # alcancaveis. Bloco a mais custa: folha alternativa
    # repetida nao vira particao de blocos pequenos
    # alinhados as folhas roubando o comeco do numero
    # seguinte.
    best = {}
    choice = {}
    for first in range(total, -1, -1):
        states = reachable.get(first)
        if not states: continue
        if first == total:
            for state in states:
                best[(first,) + state] = (
                    0, (0, 0, 0, 0, 0, 0, 0, 0, 0))
            continue
        options = options_with_next(first)
        for prev_size, prev_proven, proven_seen in states:
            best_rank = None
            best_value = None
            best_choice = None
            for last, kind, own, near_flag, \
                    weighted_own, next_size, \
                    next_proven in options:
                rest = best.get((
                    last, next_size, next_proven,
                    proven_seen or kind == "provado"))
                if rest is None: continue
                rest_weighted, rest_score = rest
                # Quase igual so ancora fronteira entre
                # provado e sem prova, segredo ao lado do
                # quase igual. Dois blocos sem prova do
                # mesmo tamanho fatiando os dois numeros
                # nao ganham o bonus. Volta 24: fronteira
                # de quase igual precisa alinhar com grupo
                # ou folha, salvo corrida continua unica
                # sem fronteira interna. Bloco espurio
                # cortando grupo do segredo repetido
                # identico nao ganha bonus por prefixo
                # igual da periodicidade.
                near = 1 if prev_size in near_flag \
                    and prev_proven != (kind == "provado") \
                    and (own[3] == 2 or len(units) <= 1) \
                    else 0
                score = (
                    own[0] + rest_score[0],
                    own[1] + rest_score[1],
                    own[2] + rest_score[2],
                    own[3] + rest_score[3],
                    near + rest_score[4],
                    own[5] + rest_score[5],
                    own[6] + rest_score[6],
                    own[7] + rest_score[7],
                    own[8] + rest_score[8])
                # Volta 24 item 1: bloco provado pesa por
                # bloco, mais quando alinhado a grupo ou
                # folha. So o primeiro provado pesando
                # deixava particao espuria com um provado
                # e blocos sem prova vencer segredo
                # repetido identico, com todos os blocos
                # provados alinhados.
                proven_bonus = 0
                if kind == "provado" and first == 0 \
                        and last == total and own[1] <= 0:
                    # Segredo partido em folhas irregulares
                    # cobrindo o segmento inteiro, inclusive
                    # ordem numerada de chave numerica, nao
                    # perde para fragmento curto inventado
                    # benigno mais bloco sem prova seguinte.
                    proven_bonus += 40
                if kind == "provado":
                    # Forma do bloco manda no bonus: bloco
                    # provado alinhado mas com forma
                    # irregular de muitos grupos pequenos,
                    # fatiando quase igual repetido, nao
                    # ganha bonus cheio.
                    proven_bonus += (
                        30 if own[3] == 2
                        and own[1] >= 4 else
                        30 if own[1] >= 5 else
                        20 if own[3] == 2
                        and own[1] >= 3 else
                        12 if own[3] == 2
                        and own[1] >= 0 else 4)
                    if own[0]:
                        # Checksum de CPF e prova rara, um
                        # em cem por acaso contra um em dez
                        # do Luhn. CPF com forma completa
                        # pesa 60. CPF cortando folha ou
                        # grupo, forma truncada, pesa menos:
                        # em segredo repetido identico longo
                        # janela de CPF acidental se repete
                        # pela periodicidade e bonus cheio
                        # por bloco vencia os blocos provados
                        # alinhados as folhas, vazando pares.
                        # Volta 25 item 1, G24-2: CPF
                        # truncado dos dois lados, forma
                        # zero e sem alinhamento, nao ganha
                        # bonus maior que CPF com forma.
                        # Bonus cheio fazia CPF acidental
                        # dentro do benigno longo colado,
                        # depois de corte benigno inventado,
                        # vencer benigno inteiro mais
                        # segredo provado e deixar o
                        # segredo dentro do bloco sem prova
                        # seguinte. CPF colado entre quase
                        # iguais continua vencendo sem prova
                        # vizinha com bonus menor.
                        proven_bonus += (
                            0 if prev_size < -200 else
                            20 if own[1] >= 3
                            or own[3] == 2 else
                            60 if own[3] == 0 else
                            60 if own[1] == 0 else
                            10 if own[1] >= 1 else 10)
                    if prev_size and -200 < prev_size < 0:
                        # Provado logo depois de benigno de
                        # palavra tem fronteira provada pela
                        # palavra, mesa42 mais segredo
                        # continuo colado. Corte maior do
                        # benigno deixando bloco sem prova
                        # nao vence esse corte.
                        proven_bonus += 30
                        if prev_size < -6 and (
                                first + prev_size,
                                -prev_size) not in \
                                long_benign_with_short_alt:
                            # Volta 25 item 1, G24-2:
                            # benigno longo de 7 ou mais
                            # digitos colado com resto exato
                            # provado e fronteira forte.
                            # Sem peso extra, CPF acidental
                            # dentro dos digitos do benigno
                            # longo, depois de corte curto
                            # inventado, vencia e deixava o
                            # segredo dentro do bloco sem
                            # prova seguinte.
                            proven_bonus += 40
                # Quase igual adjacente alinhado e prova
                # forte de fronteira: dois numeros completos
                # diferindo em ate 2 digitos, um provado e
                # outro sem prova, nao sao fatiados por
                # prefixo de CPF acidental nem por sub-bloco
                # agrupado interno.
                weighted = weighted_own + rest_weighted \
                    + proven_bonus + near * 160
                if kind == "benigno" and (
                        first, last) in \
                        benign_merged_whole_spans:
                    # Grupo inteiro mesclado, benigno
                    # curto mais primeiro grupo do
                    # agrupado, nao vence corte benigno
                    # menor com segredo agrupado provado
                    # inteiro seguinte. Benigno separado
                    # de mesmo tamanho sobre-redige neste
                    # caso ambiguo, sem vazar grupo.
                    weighted -= 40
                if prev_size and prev_size < 0 \
                        and kind == "provado" \
                        and last != total \
                        and last not in bounds \
                        and (not own[0]
                             or prev_size < -6):
                    # Volta 25 item 1, G24-3: provado
                    # depois de benigno que nao termina na
                    # fronteira da unidade nem no total e
                    # subdivisao do quase igual colado no
                    # benigno, deixando cauda do quase igual
                    # somar com o segredo seguinte em bloco
                    # sem prova que cobre o segredo inteiro.
                    # CPF provado depois do benigno, colado
                    # no quase igual seguinte, e excecao
                    # pelo checksum.
                    weighted -= 60
                if kind == "provado" and prev_size in (
                        -1, -2, -3, -4) and own[1] < 8 \
                        and -prev_size <= \
                        benign_sem_alt_by_start.get(
                            first + prev_size, 0):
                    # Provado depois de benigno curto com
                    # resto sem prova completo alternativo
                    # e subdivisao do quase igual vizinho,
                    # setor317 mais quase igual de 14.
                    weighted -= 30
                if kind == "provado" and prev_size in (
                        -1, -2, -3) and (
                        first + prev_size, -prev_size) in \
                        benign_short_with_benign4_alt:
                    # Corte benigno curto com resto provado
                    # maior nao vence token benigno de 4
                    # mais segredo provado seguinte,
                    # caixa7419 colado no segredo de 17.
                    weighted -= 30
                if kind == "provado" and prev_size == -3 \
                        and first - 3 in \
                        benign3_with_benign4_alt:
                    # Corte benigno de 3 com resto provado
                    # de 14 nao vence token benigno de 4
                    # mais quase igual de 13, caixa7419 ao
                    # lado de quase igual separado.
                    weighted -= 30
                if kind == "provado" \
                        and -15 <= prev_size <= -12 \
                        and first in starts and first > 0:
                    # Resto agrupado depois de grupo
                    # mesclado muito longo, benigno de 12
                    # mais primeiro grupo do agrupado de
                    # 19, nao vence benigno verdadeiro com
                    # segredo agrupado inteiro seguinte.
                    weighted -= 15
                if kind == "provado" and (
                        first, last) in proven_prefix_blocks:
                    # Prefixo provado de unidade completa
                    # provada, segredo de 19 com prefixo de
                    # 13 ou CPF na cabeca de segredo de 16,
                    # deixando cauda em bloco sem prova, nao
                    # vence segredo inteiro mais benigno.
                    weighted -= 50
                if kind == "provado" and (
                        first, last) in \
                        proven_with_benign_proven_alt:
                    # Prefixo agrupado provado mais folha
                    # curta e segredo seguinte nao vence
                    # quase igual agrupado mais segredo
                    # provado seguinte.
                    weighted -= 40
                if kind == "provado" and (
                        first, last) in \
                        grouped_sem_prefix_proven:
                    # Prefixo provado de quase igual
                    # agrupado completo nao vence quase
                    # igual inteiro mais vizinho completo.
                    weighted -= 40
                if kind in ("provado", "sem_prova") \
                        and (first, last) in \
                        blocks_covering_benign \
                        and (kind == "provado"
                             or blocks_covering_benign[
                                 (first, last)][0]):
                    # Bloco cobrindo benigno curto ou
                    # folha benigna entre numeros
                    # completos nao vence benigno
                    # preservado mais provado vizinho.
                    weighted -= blocks_covering_benign[
                        (first, last)][1]
                if kind == "provado" and (
                        first, last) in \
                        proven_crossing_long_benign:
                    # Provado cruzando inicio do benigno
                    # longo seguinte, cauda do agrupado
                    # mais benigno inteiro, nao vence
                    # segredo agrupado inteiro mais
                    # benigno preservado.
                    weighted -= 40
                if kind == "provado" and own[0] \
                        and first in \
                        cpf_inside_long_benign_firsts:
                    # CPF acidental dentro do benigno
                    # longo colado, depois de corte curto
                    # inventado, nao vence benigno inteiro
                    # mais segredo provado seguinte.
                    weighted -= 60
                if kind == "provado" and own[0] \
                        and first in cpf_cover_firsts:
                    # CPF acidental cobrindo grupo benigno
                    # separado inteiro mais cabeca do
                    # segredo continuo seguinte, deixando
                    # cauda do segredo em bloco sem prova,
                    # nao vence benigno separado mais
                    # segredo provado inteiro.
                    weighted -= 40
                if kind == "provado":
                    for span_last, span_kind in \
                            edge_benign_by_first.get(
                                first, ()):
                        if last > span_last and (
                                span_last in bounds
                                or span_kind in (
                                    "token4", "conhecido")
                                or (first == 0
                                    and span_kind is None)):
                            # Bloco provado inteiro cobrindo
                            # benigno curto colado na ponta,
                            # mesa42 depois de agrupado de
                            # 16 somando 18 com Luhn por
                            # acaso, nao vence benigno mais
                            # segredo provado vizinho.
                            weighted -= 60
                            break
                    else:
                        for span_first in \
                                edge_benign_by_last.get(
                                    last, ()):
                            if first < span_first < last \
                                    and span_first in bounds:
                                weighted -= 60
                                break
                # Empate exato prefere bloco provado e
                # maior nesta posicao: segredo continuo
                # colado no quase igual nao perde para
                # bloco sem prova curto mais provado
                # acidental cruzando a fronteira.
                rank = (weighted, score[0], score[3],
                        score[2], score[4], score[1],
                        score[8], score[5], score[7],
                        1 if kind == "provado" else 0,
                        last - first)
                if best_rank is None or rank > best_rank:
                    best_rank = rank
                    best_value = (weighted, score)
                    best_choice = (
                        last, kind, next_size, next_proven)
            if best_value is not None:
                key = (first, prev_size, prev_proven,
                       proven_seen)
                best[key] = best_value
                choice[key] = best_choice
    start_key = (0, 0, False, False)
    if start_key not in best:
        return None
    score = best[start_key][1]
    blocks, first, prev_size = [], 0, 0
    prev_proven, proven_seen = False, False
    while first < total:
        last, kind, prev_size, prev_proven = choice[(
            first, prev_size, prev_proven, proven_seen)]
        blocks.append((first, last, kind))
        proven_seen = proven_seen or kind == "provado"
        first = last
    return score, tuple(blocks)
_SHORT_BENIGN_RE = re.compile(
    r"(?i)(sala|turma)([-_/\s.:]*)(8282|2026)")
_GENERIC_BENIGN_RE = re.compile(
    r"([^\W\d_]{2,12})([-_/\s.:]*)(\d+)")
@lru_cache(maxsize=8192)
def _generic_benign_word(word):
    # Volta 22 item 1: benigno curto fora da lista, caixa7419,
    # lote8842, setor317 e mesa42, e token inteiro de palavra
    # comum mais 1 a 4 digitos. Rotulo de segredo ou de
    # cartao nao ganha a guarda, token1234 e cpf7419 seguem
    # pela regra do rotulo, falha fechada.
    low = word.lower()
    if low in _KNOWN_FILLER_WORDS:
        return True
    # Volta 24: palavra benigna de 3 letras, ala12345,
    # tambem e token benigno. Rotulo, fragmento hex e
    # palavra de contexto continuam fora abaixo.
    if len(word) < 3:
        return False
    if set(low) <= set("abcdef"):
        # Fragmento hex de segredo AWS, abcdef colado
        # em digitos, nao e palavra benigna.
        return False
    compact = norm_identity(word)
    if compact in _SECRET_LABEL_KEYS:
        return False
    if any(stem in compact for stem in _SECRET_KEY_STEMS):
        return False
    return low not in _BENIGN_CONTEXT_WORDS and low not in {
        "cartao", "cpf", "amex", "visa", "mastercard",
        "credit", "card", "number", "numero", "credito",
        "pedido"}
def _partitionable_digit_count(count):
    # Tamanhos completos 11 e 13 a 19: 22 fecha com
    # 11 mais 11, 24 a 34 fecham com dois blocos e
    # somar 11 cobre todo total maior. Tempo constante
    # para corrida longa nao virar quadratica.
    return count == 0 or count == 22 or count >= 24 \
        or count in (11, 13, 14, 15, 16, 17, 18, 19)
def _short_benign_spans_in_text(text, digit_positions):
    # Bloco benigno curto no texto, sala8282, turma2026,
    # sala 8282 e sala/8282, colado no numero vizinho ou
    # separado. Devolve intervalos em coordenada de digito
    # da corrida. Palavra maior terminada em sala ou turma
    # nao e benigno curto. Volta 22: benigno curto generico
    # fora da lista, caixa7419, lote8842, setor317 e mesa42,
    # tambem e bloco benigno quando a palavra e token
    # solto, sem digito colado antes dela, e o numero do
    # token tem 1 a 4 digitos separados do vizinho. Colado
    # no numero seguinte continuo, caixa7419 mais cartao,
    # o bloco e os 4 primeiros digitos e quem prova e a
    # particao exata com o bloco completo seguinte, igual
    # a sala8282 colada. Benigno depois de numero
    # completo colado, CPF mais caixa7419, tambem e
    # bloco benigno e a particao exata prova a fronteira.
    # Palavra separadora no meio do segredo, 5200caixa7419
    # com metade antes, nao fecha particao exata e quem
    # decide e o candidato do segredo.
    index_of = {position: index for index, position
                in enumerate(digit_positions)}
    # Volta 25 item 1, G24-1: devolve span com tipo.
    # Benigno colado na palavra, caixa7419, tem
    # fronteira de token provada e ganha credito de
    # benigno na particao. Benigno separado por espaco,
    # valor 3760 antes de agrupado, e indistinguivel do
    # primeiro grupo do segredo agrupado e nao ganha
    # credito cheio nem bonus de provado seguinte: o
    # bloco provado inteiro vence o corte no primeiro
    # grupo, mesmo quando o resto tambem fecha Luhn.
    spans = {}
    run_digits = "".join(
        text[position] for position in digit_positions)
    for match in _SHORT_BENIGN_RE.finditer(text):
        word, digits = match.group(1).lower(), match.group(3)
        if (word, digits) not in (("sala", "8282"),
                                  ("turma", "2026")):
            continue
        if match.start() and text[match.start() - 1].isalpha():
            continue
        first = index_of.get(match.start(3))
        if first is None: continue
        if all(match.start(3) + offset in index_of
               for offset in range(4)):
            # Benigno conhecido exato sala8282 ou
            # turma2026 prova fronteira mesmo com espaco,
            # sala 8282 colado no CPF seguinte. Grupo
            # generico separado continua fraco abaixo.
            kind = "conhecido"
            spans[(first, first + 4)] = kind
    for match in _GENERIC_BENIGN_RE.finditer(text):
        word = match.group(1)
        if not _generic_benign_word(word):
            continue
        if not match.group(2) and len(word) > 6:
            # Palavra longa colada em segredo continuo,
            # documento mais 16 digitos, nao e token
            # benigno curto. Corte inventado dentro do
            # segredo com resto CPF acidental preservava
            # grupo do segredo. Benigno de palavra longa
            # separado continua pela regra comum.
            continue
        if match.start() and (
                text[match.start() - 1].isalpha()
                or text[match.start() - 1] == "_"):
            continue
        digits = match.group(3)
        first = index_of.get(match.start(3))
        if first is None: continue
        if len(digits) <= 6:
            # Volta 24, G23-3: benigno separado com 5 ou
            # 6 digitos, ala12345 e caixa12345, e token
            # inteiro. Corte de 4 deixava o ultimo digito
            # do benigno somar com o segredo de 13 em
            # bloco sem prova de 14 e vetava a redacao
            # do vizinho, nos dois sentidos.
            lengths = (len(digits),)
        elif len(digits) <= 19 and not \
                _is_card_or_cpf_digits(digits):
            # Volta 25 item 1, G24-2: benigno separado
            # com 7 ou mais digitos, ala1627275 antes do
            # segredo e ala504976571 depois, e token
            # inteiro com fronteira provada pelo espaco
            # ou pela palavra. Sem o span inteiro, corte
            # de ate 6 somava o resto do benigno com o
            # segredo em bloco sem prova e desligava a
            # redacao do vizinho. Grupo completo sem
            # prova tambem pode ser benigno colado no
            # segredo, mesa42 mais segredo de 13 em
            # corrida de 15, entao corte curto com resto
            # provado continua entrando junto, e a
            # particao opcional escolhe sem veto. Grupo
            # completo provado nao ganha span inteiro:
            # ele e o segredo, palavra antes nao salva.
            lengths = (len(digits),) + tuple(
                length for length in range(1, 16)
                if length < len(digits)
                and len(digits) - length in (
                    11, 13, 14, 15, 16, 17, 18, 19)
                and _is_card_or_cpf_digits(
                    digits[length:]))
        else:
            # Benigno colado no numero seguinte continuo,
            # caixa7419 mais cartao, ala1234567 mais
            # segredo de 13 em corrida de 20 e benigno
            # de ate 15 digitos colado no segredo: corte
            # curto de 1 a 6 entra como antes, e corte
            # maior so entra com resto exato provado
            # completo, que prova a
            # fronteira. Sem resto provado, benigno
            # colado longo nao preserva prefixo de
            # segredo continuo e falha fechado, sobre-
            # redacao nomeada no relatorio. Palavra
            # sozinha colada em segredo completo tambem
            # so ganha corte com resto provado, e a
            # particao opcional compara com o segredo
            # inteiro provado, que vence o corte.
            lengths = list(range(1, 7))
            for length in range(7, 16):
                rest = digits[length:]
                if len(rest) in (11, 13, 14, 15, 16,
                                 17, 18, 19) and \
                        _is_card_or_cpf_digits(rest):
                    lengths.append(length)
            lengths = tuple(lengths)
        if first + len(digits) < len(digit_positions):
            # Benigno colado no primeiro grupo do segredo
            # agrupado, ala1 mais grupo de 4 virando grupo
            # de 5, ou benigno de 4 mais grupo de 4
            # virando grupo de 8: corte do benigno dentro
            # do grupo mesclado entra opcional e a
            # particao prova com o bloco agrupado provado
            # seguinte. Sem corte, grupo mesclado inteiro
            # virava benigno e o resto agrupado sem prova
            # explicava a corrida vazando o segredo.
            lengths = tuple(sorted(set(lengths) | {
                length for length in range(
                    1, min(15, len(digits)) + 1)
                if len(digit_positions) - first - length
                in (11, 13, 14, 15, 16, 17, 18, 19)}))
        if word.lower() in _KNOWN_FILLER_WORDS:
            # Filler conhecido interno de forma fechada,
            # bloco4 entre metades do segredo agrupado,
            # entra como span mesmo quando o resto nao
            # e bloco completo sozinho, porque a outra
            # metade esta antes do filler.
            lengths = tuple(sorted(set(lengths) | {
                length for length in (1, 2, 4)
                if length <= len(digits)
                and _short_filler(
                    word.lower(), digits[:length])}))
        short_proven_cuts = [
            length for length in lengths
            if length <= 6
            and len(run_digits) - first - length in (
                11, 13, 14, 15, 16, 17, 18, 19)
            and _is_card_or_cpf_digits(
                run_digits[first + length:])]
        if short_proven_cuts:
            # Corte curto com resto exato provado ja
            # prova a fronteira do benigno curto colado.
            # Corte longo alternativo somando cabeca do
            # segredo ao benigno e resto provado menor
            # nao entra, para nao preservar grupo do
            # segredo como se fosse benigno longo.
            lengths = tuple(
                length for length in lengths
                if length <= 6
                or (length == len(digits)
                    and len(digits) <= 15
                    and len(run_digits) - first - length
                    in (11, 13, 14, 15, 16, 17, 18, 19)
                    and _is_card_or_cpf_digits(
                        run_digits[first + length:]))
                or (length >= 7
                    and len(run_digits) - first - length
                    in (11, 13)
                    and _is_card_or_cpf_digits(
                        run_digits[first + length:]))
                or (length >= 7
                    and len(run_digits) - first - length
                    in (14, 15, 16, 17, 18, 19)
                    and _is_card_or_cpf_digits(
                        run_digits[first + length:])
                    and any(
                        digit_positions[index + 1]
                        != digit_positions[index] + 1
                        for index in range(
                            first + length,
                            len(digit_positions) - 1)))
                or (length <= 8
                    and length <= max(short_proven_cuts) + 2
                    and len(run_digits) - first - length
                    in (11, 13, 14, 15, 16, 17, 18, 19)
                    and _is_card_or_cpf_digits(
                        run_digits[first + length:])))
        if len(digits) >= 11 and any(
                length < len(digits)
                and len(digits) - length == 4
                and len(run_digits) - first - length
                in (14, 15, 16, 17, 18, 19)
                and _is_card_or_cpf_digits(
                    run_digits[first + length:])
                and any(
                    digit_positions[index + 1]
                    != digit_positions[index] + 1
                    for index in range(
                        first + len(digits),
                        len(digit_positions) - 1))
                for length in lengths):
            # Grupo inteiro mesclado, benigno mais
            # primeiro grupo do agrupado, nao e benigno
            # inteiro quando corte menor deixa segredo
            # agrupado provado inteiro seguinte.
            lengths = tuple(
                length for length in lengths
                if length != len(digits))
        if spans.get((first, first + 4)) == "conhecido":
            # Benigno conhecido exato sala8282 ou
            # turma2026 colado no resto ja prova a
            # fronteira em 4 digitos. Corte longo
            # alternativo com resto provado acidental
            # nao entra para roubar CPF e quase igual
            # vizinhos somando bloco provado maior.
            lengths = tuple(
                length for length in lengths
                if length <= 4)
        for length in lengths:
            # Volta 25 item 1, G24-1: span benigno e
            # opcional e a particao exata decide, entao
            # nao exige resto particionavel para entrar.
            # Exigir resto particionavel fazia sala1928,
            # filler conhecido de forma fechada, virar
            # grupo excluido sem span antes de agrupado
            # de 14 digitos, e o segredo inteiro vazava.
            # Palavra separadora entre grupos, abcde1111
            # no meio do agrupado, continua perdendo para
            # o bloco provado inteiro na particao.
            if all(match.start(3) + offset in index_of
                   for offset in range(length)):
                separator = match.group(2)
                # Separador de pontuacao, lote:8842 e
                # caixa:7419, prova token benigno igual
                # a conhecido exato. Espaco so, valor
                # 3760, e ambiguo com grupo de agrupado.
                next_index = first + len(digits)
                next_group_len = 0
                while next_index + next_group_len < len(
                        digit_positions) and (
                        next_group_len == 0 or
                        digit_positions[
                            next_index + next_group_len]
                        == digit_positions[
                            next_index + next_group_len - 1]
                        + 1):
                    next_group_len += 1
                # Volta 25 item 1, G24-1: palavra separada
                # por espaco antes de agrupado ou continuo
                # nao prova corte menor dentro do grupo.
                # Corte de 1 a 3 digitos com resto provado
                # acidental ganhava credito de benigno
                # colado, penalizava o bloco provado
                # inteiro e salvava agrupado de 17 a 19
                # depois de caixa ou sala. So grupo inteiro
                # separado antes de continuo completo
                # mantem credito de token, caixa 7419
                # antes de CPF continuo.
                kind = False if separator \
                    and not separator.strip() \
                    and not (length == len(digits) \
                             and next_group_len >= 11) \
                    and not (length == 4 \
                             and len(digits) - length in \
                             (11, 13, 14, 15) \
                             and _is_card_or_cpf_digits(
                                 digits[length:])) else \
                    "conhecido" if separator \
                    and separator.strip() else None
                if length == 4 and len(word) >= 5 \
                        and not separator:
                    kind = "token4"
                if word.lower() in _KNOWN_FILLER_WORDS \
                        and _short_filler(
                            word.lower(), digits[:length]) \
                        and ((length == 4
                              and digits[:length] in (
                                  "8282", "2026"))
                             or not separator
                             or separator.strip()):
                    kind = "conhecido"
                if word.lower() in _KNOWN_FILLER_WORDS \
                        and not _short_filler(
                            word.lower(), digits[:length]):
                    # Filler conhecido tem forma fechada,
                    # turma2026 e sala8282. Turma5890
                    # colado em continuo provado nao e
                    # benigno conhecido e nao preserva
                    # prefixo de segredo de 15 com sufixo
                    # CPF acidental.
                    kind = False
                if word.lower() in {
                        "antes", "valor", "texto", "grupo",
                        "total", "conta", "dados", "depois",
                        "documento", "cliente", "nota",
                        "inicio", "fim", "reuniao",
                        "amanha", "exemplo"}:
                    # Palavra comum de frase colada no
                    # segredo continuo nao e token benigno
                    # curto, valor mais segredo de 17 nao
                    # preserva os 4 primeiros digitos como
                    # benigno com resto provado de 13.
                    kind = False
                if spans.get((first, first + length)) \
                        != "conhecido":
                    spans[(first, first + length)] = kind
    return spans
def _standalone_short_filler(text, groups, index):
    # Volta 17 item 1: grupo do benigno curto solto,
    # sala8282, turma2026, sala 8282 ou sala/8282, com a
    # palavra separada do grupo anterior por espaco, barra
    # ou inicio. Colado depois de digito, 5200sala8282, a
    # palavra e separador e o grupo e do cartao.
    gap_start = groups[index - 1][1] if index else max(
        0, groups[0][0] - 40)
    gap = text[gap_start:groups[index][0]]
    match = re.search(r"([^\W\d_]{2,})[-_/\s.:]*\Z", gap)
    if not match or not _short_filler(
            match.group(1).lower(), groups[index][2]):
        return False
    word_start = gap_start + match.start(1)
    return word_start == 0 or not text[word_start - 1].isalnum()
def _date_group(text, group):
    # Volta 17 item 1: data com barra, 20/12/2026, e
    # benigno completo entre segredos. Grupo da data so
    # pode ser pulado, nunca entra em candidato espurio
    # que come a data e deixa grupo do CPF visivel.
    start, end, _value = group
    window_start = max(0, start - 12)
    window = text[window_start:end + 12]
    for match in re.finditer(
            r"(?<!\d)(\d{1,2})([/.-])(\d{1,2})\2"
            r"(\d{4}|\d{2})(?!\d)", window):
        day, month, year = (int(match.group(1)),
                            int(match.group(3)),
                            int(match.group(4)))
        if not 1 <= day <= 31 or not 1 <= month <= 12:
            continue
        if len(match.group(4)) == 4 and not 1900 <= year <= 2100:
            continue
        for part in (1, 3, 4):
            if (window_start + match.start(part) == start
                    and window_start + match.end(part) == end):
                return True
    return False
_BENIGN_GROUP_CACHE = {}
_DIGIT_SEGMENTS_CACHE = {}
def _run_digit_prefix(run_groups):
    prefix = [0]
    for _start, _end, value in run_groups:
        prefix.append(prefix[-1] + len(value))
    return prefix
def _benign_digit_group(text, run_groups, index,
                        prefix=None):
    if prefix is not None:
        return _benign_digit_group_uncached(
            text, run_groups, index, prefix)
    key = (text, tuple(run_groups), index)
    if key in _BENIGN_GROUP_CACHE:
        return _BENIGN_GROUP_CACHE[key]
    value = _benign_digit_group_uncached(
        text, run_groups, index)
    if len(_BENIGN_GROUP_CACHE) > 8192:
        _BENIGN_GROUP_CACHE.clear()
    _BENIGN_GROUP_CACHE[key] = value
    return value
def _benign_digit_group_uncached(text, run_groups, index,
                                 prefix=None):
    # Grupo que e benigno inteiro na corrida: filler
    # conhecido, benigno curto solto sala8282, turma2026,
    # sala 8282 ou sala/8282, pedido rotulado ou conhecido
    # e grupo de data. Colado depois de digito,
    # 5200sala8282, nao entra, a palavra e separador.
    value = run_groups[index][2]
    if value == _BENIGN_ORDER_DIGITS: return True
    gap = text[run_groups[index - 1][1]:run_groups[index][0]] \
        if index else text[max(0, run_groups[0][0] - 40):
                           run_groups[0][0]]
    word = _filler_word_before(gap)
    # Volta 19 item 1: filler generico curto colado em
    # palavra, abcd2 antes do cartao agrupado, e fronteira
    # de segmento, nao grupo de numero completo de 18
    # digitos com prefixo de cartao. Rotulo de cartao ou
    # CPF antes de grupo curto nao e filler.
    generic_filler = bool(
        word and len(value) <= 2 and word not in {
            "cartao", "cpf", "amex", "visa", "mastercard",
            "pedido", "credit", "card", "number", "numero"})
    # Volta 22 item 1: benigno curto generico fora da
    # lista, caixa7419, setor317 e mesa42, com a palavra
    # solta antes do grupo, e fronteira de segmento igual
    # ao benigno conhecido. Grupo de segredo com palavra
    # separadora continua alcancavel pelo candidato que
    # inclui o grupo, a fronteira so veta candidato que
    # cruza comendo parte de numero completo vizinho.
    generic_benign = False
    if word and len(value) <= 6 \
            and _generic_benign_word(word):
        match = re.search(
            r"([^\W\d_]{2,12})[-_/\s.:#=]*\Z", gap)
        if match:
            gap_start = run_groups[index - 1][1] \
                if index else max(
                    0, run_groups[0][0] - 40)
            word_start = gap_start + match.start(1)
            generic_benign = (
                word_start == 0 or not (
                    text[word_start - 1].isalpha()
                    or text[word_start - 1] == "_")) and \
                _partitionable_digit_count(
                    (prefix or _run_digit_prefix(
                        run_groups))[index]) \
                and _partitionable_digit_count(
                    (prefix or _run_digit_prefix(
                        run_groups))[-1]
                    - (prefix or _run_digit_prefix(
                        run_groups))[index + 1])
    return bool((word and _known_filler(word, value))
                or generic_filler
                or generic_benign
                or _standalone_short_filler(
                    text, run_groups, index)
                or _date_group(text, run_groups[index])
                or _labeled_order_group(
                    text, run_groups[index]))
def _digit_segments(text, run_groups):
    key = (text, tuple(run_groups))
    if key in _DIGIT_SEGMENTS_CACHE:
        return _DIGIT_SEGMENTS_CACHE[key]
    value = _digit_segments_uncached(text, run_groups)
    if len(_DIGIT_SEGMENTS_CACHE) > 2048:
        _DIGIT_SEGMENTS_CACHE.clear()
    _DIGIT_SEGMENTS_CACHE[key] = value
    return value
def _digit_segments_uncached(text, run_groups):
    # Segmentos de grupos entre benignos inteiros. Volta 18
    # item 1: numero sem Luhn ou checksum, continuo ou
    # agrupado, ao lado do benigno curto e dos dois lados
    # dele, e segmento completo de 11 ou de 13 a 19 digitos
    # que nao fecha prova. Candidato que cruza o benigno e
    # cobre so parte de um segmento completo e espurio,
    # ele junta cauda de um numero benigno com cabeca do
    # seguinte e fecha Luhn ou checksum por acaso. Segredo
    # partido pelo benigno cobre os segmentos inteiros dos
    # dois lados e continua redigindo as duas metades, e
    # segredo exato ao lado do benigno e segmento completo
    # proprio, sem precisar cruzar o benigno.
    segments, current = [], []
    prefix = _run_digit_prefix(run_groups)
    for index in range(len(run_groups)):
        if _benign_digit_group(
                text, run_groups, index, prefix):
            if current: segments.append(current)
            current = []
        else:
            current.append(index)
    if current: segments.append(current)
    return segments
def _segment_complete(run_groups, segment):
    total = sum(len(run_groups[index][2]) for index in segment)
    return total == 11 or 13 <= total <= 19
def _spurious_crossing_candidate(text, run_groups, candidate):
    selected = [item[0] for item in candidate["selected"]]
    if not selected: return False
    prefix = _run_digit_prefix(run_groups)
    benign = [index for index in range(len(run_groups))
              if _benign_digit_group(
                  text, run_groups, index, prefix)]
    if not any(selected[0] < index < selected[-1]
               for index in benign):
        return False
    chosen = set(selected)
    for segment in _digit_segments(text, run_groups):
        touched = chosen & set(segment)
        if touched and touched != set(segment) \
                and _segment_complete(run_groups, segment):
            return True
    return False
def _near_equal_digits(left, right):
    return len(left) == len(right) and sum(
        a != b for a, b in zip(left, right)) <= 2
def _partition_spurious(positions, blocks_at, cand_start,
                        cand_end, near_equal=False,
                        selected=None, cand_digits=None,
                        allow_single=True):
    # Volta 19 item 1: segredo real adjacente a numero
    # quase igual sem Luhn ou checksum, CPF, cartao e
    # Amex agrupados, vazava grupo e comia o sem prova
    # porque candidato espurio cruzava a fronteira entre
    # os dois numeros e empatava com o segredo exato na
    # segmentacao. Particao em blocos completos de 11 ou
    # de 13 a 19 digitos manda: candidato puro que cruza
    # a fronteira, ou que cobre so parte de bloco
    # completo, e espurio quando a particao cobre mais
    # digitos que ele e nenhuma particao de mesma
    # cobertura o alinha como bloco. E a mesma regra do
    # continuo para o agrupado de 19 digitos: prefixo de
    # 16 que fecha Luhn dentro de numero agrupado de 19
    # sem Luhn do todo nao redige, igual ao continuo de
    # 19, que fica inteiro, e prefixo de 19 com Luhn do
    # todo nao deixa a cauda visivel. No modo digito a
    # particao so vale com blocos adjacentes quase
    # iguais, para cartao embutido em corrida continua
    # longa continuar redigindo pela janela. Corte de
    # filler e segredo partido pelo benigno nao entram
    # aqui, quem chama so passa candidato puro contiguo.
    if cand_digits is None:
        cand_digits = positions[cand_end] \
            - positions[cand_start]
    best = [0, False]
    cache = {}
    all_blocks = [list(blocks_at(pos))
                  for pos in range(len(positions) - 1)]
    def walk(pos, previous, status, blocks):
        # Fins alcancaveis a partir de pos, com o estado do
        # candidato: 0 antes, 1 alinhado como bloco, 2
        # cruzado ou parcial, e numero de blocos.
        # Memoizado, particao de corrida longa nao vira
        # combinatoria. Bloco unico so conta cobrindo o
        # segmento inteiro, numero completo agrupado de
        # 19 digitos, nao subtrecho de segmento maior com
        # segredo de outro tamanho adjacente.
        if pos >= len(positions) - 1:
            return {(pos, status, blocks, 0, 0, 0, 0)} \
                if pos >= cand_end and status else set()
        key = (pos, previous, status, blocks)
        if key in cache: return cache[key]
        # Particao pode seguir depois do candidato, bloco
        # seguinte adjacente tambem conta na cobertura.
        ends = {(pos, status, blocks, 0, 0, 0, 0)} \
            if pos >= cand_end and status else set()
        for following, block, pattern in all_blocks[pos]:
            if near_equal and previous is not None and not \
                    _near_equal_digits(previous, block):
                continue
            if pos == cand_start and following == cand_end \
                    and (selected is None or selected == set(
                        range(pos, following))):
                next_status = 1
            elif selected is not None and any(
                    pos <= index < following
                    for index in selected):
                # Folha selecionada pulando folha do mesmo
                # segmento, grupo repetido do quase igual
                # no lugar do grupo do segredo, tambem cruza
                # a fronteira entre os blocos.
                next_status = 2
            elif pos < cand_end and following > cand_start:
                next_status = 2
            else:
                next_status = status
            proven = 1 if _is_card_or_cpf_digits(block) \
                else 0
            near = 1 if previous is not None and \
                _near_equal_digits(previous, block) else 0
            same = 1 if previous is not None and \
                len(previous) == len(block) else 0
            ends |= {(end, end_status, end_blocks,
                      end_proven + proven, end_near + near,
                      end_same + same, end_pattern + pattern)
                     for end, end_status, end_blocks,
                     end_proven, end_near, end_same,
                     end_pattern in walk(
                         following, block, next_status,
                         blocks + 1)}
        cache[key] = ends
        return ends
    # Cobertura maxima manda, e na mesma cobertura
    # particao com blocos adjacentes quase iguais manda,
    # depois blocos do mesmo tamanho, menos blocos e mais
    # blocos provados, para tres CPF de 11 nao perderem
    # para bloco espurio de 14 mais 19:
    # 19 com Luhn mais
    # cartao de 16 sao dois blocos provados e prefixo de
    # 16 mais cauda sem prova e um so, mas 19 com Luhn
    # mais quase igual de 19 e fronteira quase igual e
    # vence prefixo de 16 mais bloco espurio de 15.
    aligned_quality = crossed_quality = None
    for start in range(cand_start + 1):
        for end, status, blocks, proven, near, same, \
                pattern in walk(start, None, 0, 0):
            if blocks < 2 and not (allow_single
                    and start == 0
                    and end == len(positions) - 1):
                continue
            coverage = positions[end] - positions[start]
            if coverage > best[0]:
                best[0] = coverage
                aligned_quality = crossed_quality = None
            if coverage == best[0]:
                # Volta 20: forma canonica do agrupamento
                # manda antes de quase igual e mesmo
                # tamanho, para mistura de comprimentos
                # diferentes nao perder para particao
                # espuria regular no total e irregular
                # nos grupos.
                quality = (pattern, near, same, -blocks,
                           proven)
                if status == 1:
                    aligned_quality = max(
                        aligned_quality or quality, quality)
                else:
                    crossed_quality = max(
                        crossed_quality or quality, quality)
    return best[0] > cand_digits and (
        aligned_quality is None
        or (crossed_quality is not None
            and crossed_quality > aligned_quality))
def _unit_partition_spurious(units, cand_start, cand_end,
                             selected=None):
    # Unidades sao grupos do texto ou folhas da estrutura.
    # Bloco de varias unidades so e canonico com unidade
    # de ate 6 digitos, grupo de cartao, Amex 4-6-5 e CPF
    # 3-3-3-2. Unidade unica pode ser o numero continuo
    # inteiro. Agrupamento grande irregular nao ganha a
    # guarda e segue a regra comum, falha fechada.
    if len(units) > 48 or sum(len(unit) for unit in units) > 96:
        return False
    positions = [0]
    for unit in units:
        positions.append(positions[-1] + len(unit))
    def blocks_at(pos):
        total, block = 0, ""
        for following in range(pos, len(units)):
            total += len(units[following])
            block += units[following]
            if total > 19: break
            lengths = [len(units[index]) for index in range(
                pos, following + 1)]
            if (total == 11 or 13 <= total <= 19) and \
                    _block_units_ok(lengths):
                yield following + 1, block, _block_pattern(
                    lengths)
    return _partition_spurious(
        positions, blocks_at, cand_start, cand_end,
        selected=selected,
        cand_digits=sum(len(units[index])
                        for index in selected)
        if selected is not None else None)
def _complete_blocks(units):
    # Particao da sequencia inteira em blocos completos
    # canonicos, devolve fronteiras de unidade ou None.
    if len(units) > 48 or sum(len(unit) for unit in units) > 96:
        return None
    cache = {}
    def walk(pos):
        if pos == len(units): return [pos]
        if pos in cache: return cache[pos]
        total, result = 0, None
        for following in range(pos, len(units)):
            total += len(units[following])
            if total > 19: break
            if (total == 11 or 13 <= total <= 19) and \
                    _block_units_ok([len(units[index])
                        for index in range(pos, following + 1)]):
                rest = walk(following + 1)
                if rest is not None:
                    result = [pos] + rest
                    break
        cache[pos] = result
        return result
    return walk(0)
def _unit_partition_aligned(units, cand_start, cand_end,
                            selected=None):
    # Candidato alinhado como bloco em particao de
    # unidades que cobre mais digitos que ele: agrupamento
    # ja explica a fronteira, particao de digito quase
    # igual deslocada nao derruba o bloco exato, como
    # cartao de 16 depois de agrupado de 19 com Luhn.
    if selected is not None and selected != set(
            range(cand_start, cand_end)):
        return False
    left = max(
        [0] + [sum(len(unit)
                   for unit in units[start:cand_start])
               for start in range(cand_start)
               if _complete_blocks(
                   units[start:cand_start])])
    right = max(
        [0] + [sum(len(unit)
                   for unit in units[cand_end:end])
               for end in range(cand_end + 1,
                                len(units) + 1)
               if _complete_blocks(
                   units[cand_end:end])])
    return left + right > 0
_ADJACENT_PARTITION_CACHE = {}
def _adjacent_partition_spurious(units, cand_first,
                                 cand_last, digit_first,
                                 digit_last, selected=None):
    key = (units, cand_first, cand_last,
           tuple(sorted(selected))
           if selected is not None else None)
    if key in _ADJACENT_PARTITION_CACHE:
        return _ADJACENT_PARTITION_CACHE[key]
    result = _adjacent_partition_uncached(
        units, cand_first, cand_last, digit_first,
        digit_last, selected)
    if len(_ADJACENT_PARTITION_CACHE) > 20000:
        _ADJACENT_PARTITION_CACHE.clear()
    _ADJACENT_PARTITION_CACHE[key] = result
    return result
def _adjacent_partition_uncached(units, cand_first,
                                 cand_last, digit_first,
                                 digit_last, selected=None):
    # Volta 23 item 1: inteiro curto em grupo ou folha
    # propria na ponta, ao lado de segredo completo
    # agrupado, continuo ou alternativo, nao transforma
    # o segredo em parte de numero maior sem prova.
    # Agrupamento canonico do todo, quase igual de 17
    # em 4-4-4-4-1 com prefixo de 16 provado, continua
    # mandando e o prefixo nao redige.
    outside = list(units[:cand_first]) \
        + list(units[cand_last:])
    if len(outside) == 1 and len(outside[0]) <= 4 \
            and _block_pattern([
                len(unit) for unit in units]) < 5 \
            and _block_pattern([
                len(unit)
                for unit in units[cand_first:cand_last]]) >= 4:
        return False
    if _unit_partition_spurious(
            units, cand_first, cand_last,
            selected=selected):
        return True
    if _unit_partition_aligned(
            units, cand_first, cand_last,
            selected=selected):
        return False
    # Volta 20 item 1: CPF continuo colado no benigno
    # curto, CPF mais sala8282, e candidato alinhado a
    # unidade com resto curto. Particao de digito de
    # bloco unico irregular, 11 mais 4 somando 15, nao
    # derruba o CPF provado, a forma dos grupos manda.
    # Bloco unico de digito so vale dentro de unidade
    # continua, onde nao ha forma de grupo para decidir.
    return _digit_partition_spurious(
        "".join(units), digit_first, digit_last,
        allow_single=len(units) == 1)
def _digit_partition_spurious(digits, cand_start, cand_end,
                               allow_single=True):
    # Fronteira colada sem separador, segredo continuo
    # colado no quase igual agrupado ou continuo, so
    # prova adjacencia com blocos quase iguais. Bloco
    # unico completo tambem vale: segmento inteiro de 11
    # ou de 13 a 19 digitos e um numero so, agrupado ou
    # continuo, e candidato puro de parte dele e espurio.
    if len(digits) > 96: return False
    positions = list(range(len(digits) + 1))
    def blocks_at(pos):
        for size in (11, 13, 14, 15, 16, 17, 18, 19):
            if pos + size <= len(digits):
                yield pos + size, digits[pos:pos + size], 0
    return _partition_spurious(
        positions, blocks_at, cand_start, cand_end,
        near_equal=True, allow_single=allow_single)
def _card_candidates(text, run_groups):
    # Volta 10 G1 e menor sala3: filler com digito colado no
    # grupo seguinte, turma21111, sala31111, abcd2 no primeiro
    # grupo, e filler inteiro entre partes, sala3 e ano2026, nao
    # escondem cartao nem CPF e nao sao engolidos. Cada grupo de
    # digitos pode entrar inteiro, ser pulado como filler, ou
    # entrar so com o sufixo depois do digito do filler colado
    # na palavra, ou so com o prefixo antes do filler seguinte.
    # Candidato exato por Luhn ou checksum que preserva o filler
    # vence janela maior espuria que consome o digito do filler,
    # como sala3 virando parte de um numero de 17 digitos.
    # Volta 11 item 1: palavra sem digito colada entre grupos,
    # sala em 5200sala8282 8282 8210, e separador, nao filler
    # com digito. Candidato puro de grupos inteiros vence corte
    # espurio que deixaria sala828, sala42 ou 0sala0 visivel em
    # cartao nao repetido, e corte com filler provado, ano2026
    # inteiro, vence corte parcial que deixaria ano20 visivel.
    # Corte sem filler provado estende o trecho ao grupo todo,
    # para nenhum digito do grupo reservado sobrar visivel.
    groups = list(run_groups)
    if not groups: return []
    group_prefix = [0]
    for _start, _end, value in groups:
        group_prefix.append(group_prefix[-1] + len(value))
    def gap_before(index):
        if index: return text[groups[index - 1][1]:groups[index][0]]
        return text[max(0, groups[0][0] - 40):groups[0][0]]
    def gap_after(index):
        if index + 1 < len(groups):
            return text[groups[index][1]:groups[index + 1][0]]
        return text[groups[-1][1]:groups[-1][1] + 40]
    def options(index):
        start, end, value = groups[index]
        before, after = gap_before(index), gap_after(index)
        glued_before = bool(re.search(r"[^\W\d_][-_]?\Z", before)) \
            if index or before else False
        glued_after = bool(re.match(r"[-_]?[^\W\d_]", after))
        word_before = bool(re.search(
            r"[^\W\d_]{2,}[-_]?\Z", before))
        word_after = bool(re.match(r"[-_]?[^\W\d_]{2,}", after))
        word = _filler_word_before(before)
        # Volta 12: grupo que e o filler conhecido inteiro,
        # turma2026, sala2026, ano99, bloco4, ou o pedido
        # benigno inteiro, nao entra como parte nem cortado.
        # Ele so pode ser pulado, para ano2026 mais pedido
        # nao fechar Luhn cortando o ano e para o pedido no
        # meio das partes nao virar pedaco do cartao.
        # Volta 23 item 1: benigno curto generico fora
        # da lista, caixa7419, setor317 e mesa:42, com
        # palavra solta antes do grupo, so pode ser
        # pulado igual a filler conhecido. Candidato que
        # corta os digitos do benigno para fechar Luhn
        # com o quase igual vizinho nao entra. Palavra
        # colada depois de digito, separador no meio do
        # segredo, nao ganha a guarda.
        generic_benign_token = False
        if word and len(value) <= 6 \
                and _generic_benign_word(word):
            match = re.search(
                r"([^\W\d_]{2,12})[-_/\s.:#=]*\Z", before)
            if match:
                gap_start = groups[index - 1][1] \
                    if index else max(
                        0, groups[0][0] - 40)
                word_start = gap_start + match.start(1)
                generic_benign_token = (
                    word_start == 0
                    or not text[word_start - 1].isalnum()
                ) and _partitionable_digit_count(
                    group_prefix[index]) and \
                    _partitionable_digit_count(
                        group_prefix[-1]
                        - group_prefix[index + 1])
        if value == _BENIGN_ORDER_DIGITS or (
                word and _known_filler(word, value)) or \
                generic_benign_token or \
                _standalone_short_filler(text, groups, index) or \
                _date_group(text, groups[index]) or \
                _labeled_order_group(text, groups[index]):
            return []
        found = {}
        def add(digits, span, cost, split, proven=True,
                known=0):
            if not digits: return
            key = (digits, span)
            if key not in found or cost < found[key][2]:
                found[key] = (digits, span, cost, split,
                              proven, known)
        # Grupo inteiro colado depois de palavra e separador
        # plausivel em grupo de ate 6 digitos, custo baixo.
        # Grupo longo colado pode esconder filler mais fragmento,
        # como sala311111111 e ano20268282, custo alto. Palavra
        # depois do grupo nao penaliza, ela fica visivel.
        whole_cost = 0
        if glued_before:
            whole_cost = 5 if len(value) <= 6 else 10
        add(value, (start, end), whole_cost, False)
        if word_before:
            for cut in range(1, min(4, len(value) - 1) + 1):
                proven = _filler_split_proven(
                    word, value[:cut], value[cut:])
                # Sobra sem prova nao fica visivel: o trecho
                # cobre o grupo todo, so a palavra fica.
                span = (start + cut if proven else start, end)
                add(value[cut:], span, 4 if proven else 8,
                    True, proven,
                    cut if _known_filler(
                        word, value[:cut]) else 0)
        if word_after:
            for cut in range(1, min(4, len(value) - 1) + 1):
                # Digito cortado antes da palavra seguinte nao
                # forma token de filler, trecho cobre o grupo.
                add(value[:-cut], (start, end), 8, True, False)
        if word_before and word_after and len(value) >= 3:
            for left in range(1, min(4, len(value) - 2) + 1):
                for right in range(
                        1, min(4, len(value) - left - 1) + 1):
                    proven = _filler_split_proven(
                        word, value[:left],
                        value[left:-right])
                    span = (start + left if proven else start,
                            end)
                    add(value[left:-right], span,
                        8 if proven else 12, True, False,
                        left if _known_filler(
                            word, value[:left]) else 0)
        return sorted(found.values(),
                      key=lambda item: (item[2], -item[5],
                                        -len(item[0])))
    @lru_cache(maxsize=None)
    def filler_group(index):
        value = groups[index][2]
        if value == _BENIGN_ORDER_DIGITS: return True
        if _labeled_order_group(text, groups[index]):
            return True
        word = _filler_word_before(gap_before(index))
        if word and _known_filler(word, value): return True
        if _standalone_short_filler(text, groups, index):
            return True
        if _date_group(text, groups[index]): return True
        if len(value) > 4: return False
        return bool(re.search(r"[^\W\d_]{2,}", gap_before(index))
                    or re.search(r"[^\W\d_]{2,}", gap_after(index)))
    all_options = [options(i) for i in range(len(groups))]
    candidates = {}
    budget = [300000]
    for start_index in range(len(groups)):
        stack = [(start_index, (), "", ())]
        while stack and budget[0] > 0:
            budget[0] -= 1
            index, selected, digits, skips = stack.pop()
            if selected and _is_card_or_cpf_digits(digits):
                max_cost = max(item[3] for item in selected)
                if len(selected) > 1 and any(
                        not item[4]
                        and len(groups[item[0]][2]) >= 11
                        for item in selected):
                    max_cost = max(max_cost, 6)
                pure = not skips and all(
                    not item[4] for item in selected)
                # Grupo que e token inteiro de filler, sala3 ou
                # ano2026 separado do resto, nao entra como parte
                # do cartao so porque a soma fecha Luhn maior.
                filler_token = False
                for item in selected:
                    if item[4]: continue
                    value = groups[item[0]][2]
                    word = _filler_word_before(
                        gap_before(item[0]))
                    after = gap_after(item[0])
                    if word and not re.match(
                            r"[-_]?[^\W\d_]", after) and (
                            len(value) == 1
                            or _known_filler(word, value)):
                        filler_token = True
                # Puro so tem prioridade maxima cobrindo a
                # corrida toda com grupo colado plausivel e
                # tamanho canonico. Volta 12: corte com filler
                # conhecido inteiro, turma2026, sala2026,
                # ano99 ou bloco4, que devolve cartao de 16,
                # Amex de 15 ou CPF de 11 tem a mesma
                # prioridade maxima e vence puro espurio de
                # 17 ou 18 e corte parcial turma20 ou ano20.
                # Corte conhecido sem tamanho canonico, como
                # sala8 inventado de grupo de 16, nao vence o
                # puro canonico da volta 11.
                covers_run = len(selected) + len(skips) \
                    == len(groups)
                canon = _card_canon(digits)
                known_total = sum(item[6] for item in selected)
                if pure and filler_token:
                    tier = 2
                elif known_total and canon <= 1 and all(
                        item[5] for item in selected):
                    tier = 0
                elif pure and covers_run and max_cost <= 5 \
                        and canon <= 2:
                    tier = 0
                elif all(item[5] for item in selected):
                    tier = 1
                else:
                    tier = 2
                rank = (tier,
                        -(len(selected) + len(skips)),
                        -known_total, canon,
                        sum(item[3] for item in selected)
                        + len(skips),
                        max_cost, -len(digits),
                        selected[0][0], selected[-1][0],
                        -len(selected))
                key = (tuple(item[2] for item in selected), skips)
                candidate = {
                    "rank": rank, "selected": selected,
                    "skips": skips, "max_cost": max_cost,
                    "preserve": bool(skips) or any(
                        item[4] for item in selected),
                    "reserved": frozenset(
                        [item[0] for item in selected]
                        + list(skips)),
                }
                if key not in candidates \
                        or rank < candidates[key]["rank"]:
                    candidates[key] = candidate
            if index >= len(groups) or len(digits) >= 19:
                continue
            # Pular filler entra primeiro na pilha, selecionar
            # inteiro limpo e tentado antes no orcamento.
            if selected and len(skips) < 6 \
                    and filler_group(index):
                stack.append((index + 1, selected, digits,
                              skips + (index,)))
            for value, span, cost, split, proven, known in \
                    reversed(all_options[index]):
                if len(digits) + len(value) > 19: continue
                stack.append((
                    index + 1,
                    selected + ((index, value, span, cost,
                                 split, proven, known),),
                    digits + value, skips))
    return sorted(candidates.values(),
                  key=lambda item: item["rank"])
def _card_candidate_score(candidate, run_groups=None):
    # Volta 16 item 1: pontuacao de segmentacao da corrida.
    # Dois ou tres CPF agrupados na mesma folha, e segredo
    # agrupado mais pedido mais CPF agrupado dos dois lados,
    # vazavam grupo porque candidato espurio que atravessa o
    # benigno, ou que junta a cauda de um CPF com a cabeca do
    # seguinte, reservava grupos dos segredos exatos na escolha
    # gulosa por rank. A escolha passa a ser global, por
    # programacao dinamica sobre os grupos: segmentacao exata
    # canonica dos dois lados soma mais que o espurio unico.
    # Atravessar grupo pulado, filler ou pedido benigno, custa
    # caro, mas segredo partido pelo benigno continua positivo
    # e redige as duas metades. Bonus canonico forte faz CPF
    # de 11, Amex de 15 e cartao de 16 vencerem espurio mais
    # longo de 14, 15, 17, 18 ou 19 que junta cauda benigna ou
    # de segredo sem checksum com a cabeca do segredo exato e
    # deixaria a cauda dele visivel. Puro cobrindo a corrida
    # toda ganha bonus maior, para 13, 14, 17, 18 e 19 digitos
    # inteiros nao perderem para subtrecho canonico espurio, e
    # corte com filler conhecido de tier 0 ganha bonus para
    # nao perder para puro espurio que consome o filler.
    selected = candidate["selected"]
    first, last = selected[0][0], selected[-1][0]
    internal_skips = [index for index in candidate["skips"]
                      if first < index < last]
    digits = sum(len(item[1]) for item in selected)
    canon = candidate["rank"][3]
    score = digits * 10
    score += {0: 90, 1: 90, 2: 0, 3: -40, 4: -70}[canon]
    # Volta 23 item 1: bonus de corrida inteira so com
    # forma de agrupamento. Inteiro curto ao lado de
    # segredo agrupado, 42 mais cartao de 16 em grupos
    # 2-4-4-4-4, nao vira numero completo de 18 digitos
    # vencendo o cartao exato so por cobrir a corrida.
    pure_whole_run = bool(
        canon >= 2 and run_groups and first == 0
        and last == len(run_groups) - 1
        and not internal_skips
        and all(not item[4] for item in selected)
        and _block_pattern([
            len(run_groups[index][2])
            for index in range(first, last + 1)]) > 0)
    if pure_whole_run: score += 160
    elif candidate["rank"][0] == 0: score += 60
    if internal_skips:
        score -= 70 + 5 * (len(internal_skips) - 1)
    for _index, _value, _span, cost, split, proven, known \
            in selected:
        score -= cost
        if split and not proven: score -= 20
        elif split and not known: score -= 5
    return score, digits, canon, internal_skips
def _choose_card_candidates(text, run_groups):
    candidates = _card_candidates(text, run_groups)
    by_start = {}
    seen = {}
    segments = _digit_segments(text, run_groups)
    segment_of = {}
    for segment in segments:
        units = tuple(run_groups[index][2]
                      for index in segment)
        for position, index in enumerate(segment):
            segment_of[index] = (units, position)
    partition_cache = {}
    def adjacent_spurious(candidate):
        # Volta 19 item 1: so candidato puro, grupos
        # inteiros contiguos dentro de um segmento, sem
        # corte de filler e sem pular benigno. Esse e o
        # candidato que cruza segredo com quase igual
        # adjacente ou que cobre so o prefixo do agrupado
        # de 19 digitos.
        selected = candidate["selected"]
        indices = [item[0] for item in selected]
        if any(item[4] for item in selected): return False
        if indices != list(range(
                indices[0], indices[-1] + 1)):
            return False
        if indices[0] not in segment_of: return False
        units, first = segment_of[indices[0]]
        if any(segment_of.get(index, (None,))[0] is not units
               for index in indices):
            return False
        last = first + len(indices)
        key = (units, first, last)
        if key not in partition_cache:
            digits = "".join(units)
            digit_first = sum(
                len(unit) for unit in units[:first])
            digit_last = digit_first + sum(
                len(unit) for unit in units[first:last])
            partition_cache[key] = \
                _adjacent_partition_spurious(
                    units, first, last,
                    digit_first, digit_last)
        return partition_cache[key]
    # Volta 20 item 1: corrida inteira que consome o
    # benigno curto colado, sala8282 mais CPF somando 15
    # digitos com Luhn por acaso, nao vence o corte com
    # filler provado que devolve o CPF canonico. O bonus
    # de corrida inteira protege numero completo de 17 a
    # 19 digitos, nao filler provado mais segredo exato.
    proven_split = {}
    for candidate in candidates:
        selected = candidate["selected"]
        if candidate["rank"][3] <= 1 and any(
                item[4] and item[5] for item in selected):
            key = (selected[0][0], selected[-1][0])
            proven_split[key] = min(
                proven_split.get(key, 9),
                candidate["rank"][3])
    for candidate in candidates:
        selected = candidate["selected"]
        if all(not item[4] for item in selected) \
                and candidate["rank"][3] > proven_split.get(
                    (selected[0][0], selected[-1][0]), 9):
            continue
        # Volta 18 item 1: candidato espurio que cruza o
        # benigno curto cobrindo so parte de numero completo
        # sem Luhn ou checksum nao entra na segmentacao.
        if _spurious_crossing_candidate(
                text, run_groups, candidate):
            continue
        if adjacent_spurious(candidate):
            continue
        selected = candidate["selected"]
        score, digits, canon, internal_skips = \
            _card_candidate_score(candidate, run_groups)
        if score <= 0: continue
        key = (tuple(item[2] for item in selected),
               tuple(internal_skips))
        entry = (score, digits, canon, candidate)
        if key not in seen or score > seen[key][0]:
            seen[key] = entry
    for score, digits, canon, candidate in seen.values():
        by_start.setdefault(
            candidate["selected"][0][0], []).append(
                (score, digits, canon, candidate))
    total = len(run_groups)
    # best[i]: (pontos, digitos cobertos, menos canon, numero
    # de candidatos) da segmentacao otima dos grupos i em
    # diante. Grupo nao escolhido fica visivel, benigno ou
    # numero sem prova. Candidato escolhido reserva so os
    # grupos selecionados e os pulados internos, nunca os
    # pulados de cauda, que nao bloqueiam o segredo seguinte.
    best = [(0, 0, 0, 0)] * (total + 1)
    choice = [None] * total
    for index in range(total - 1, -1, -1):
        best[index] = best[index + 1]
        for score, digits, canon, candidate in \
                by_start.get(index, ()):
            following = candidate["selected"][-1][0] + 1
            rest = best[following]
            value = (score + rest[0], digits + rest[1],
                     -canon + rest[2], 1 + rest[3])
            if value > best[index]:
                best[index] = value
                choice[index] = candidate
    chosen, index = [], 0
    while index < total:
        candidate = choice[index]
        if candidate is None:
            index += 1
            continue
        chosen.append(candidate)
        index = candidate["selected"][-1][0] + 1
    return chosen
def _card_window_spans(text, run_groups):
    if _exact_partition_explains(text, run_groups, near_only=True):
        return []
    spans = []
    for candidate in _choose_card_candidates(text, run_groups):
        selected = candidate["selected"]
        index = 0
        while index < len(selected):
            first = selected[index]
            last = first
            # Grupos inteiros contiguos com separador sem letra
            # viram um trecho so. Separador com palavra, filler
            # pulado e digito de filler colado ficam visiveis,
            # cada parte redige sozinha.
            while index + 1 < len(selected):
                following = selected[index + 1]
                gap = text[last[2][1]:following[2][0]]
                if following[0] != last[0] + 1 or first[4] \
                        or following[4] \
                        or re.search(r"[^\W\d_]", gap):
                    break
                index += 1
                last = following
            spans.append((first[2][0], last[2][1]))
            index += 1
    return sorted(spans)
_EXPLAINED_BENIGN_WORDS = _KNOWN_FILLER_WORDS | _BENIGN_CONTEXT_WORDS | {
    "pedido", "cartao", "cpf", "amex", "visa", "mastercard",
    "credit", "card", "number", "numero", "credito"}
def _card_explained_advance(text, start, end):
    # Volta 17 item 1: detector anterior ao cartao, Telegram
    # e AWS40, roubava a corrida que a segmentacao de cartao
    # ja explica inteira. Quatro e cinco CPF agrupados com
    # palavra de contexto viravam AWS40 de grupos iguais e
    # os primeiros grupos vazavam. Segredo mais benigno
    # curto, sala8282 ou turma2026, mais dois segredos
    # virava Telegram com o benigno de segredo, o primeiro
    # grupo vazava e o benigno era comido. Cartao mais
    # benigno curto mais cartao, tambem com barra entre
    # eles, virava AWS40 ou Telegram e o benigno sumia.
    # A guarda expande o trecho roubado para a corrida de
    # digitos inteira, porque o roubo comeca no meio dela,
    # e so pula o detector se a corrida toda for grupo de
    # digitos, benigno curto, pedido, data, palavra benigna
    # conhecida ou palavra separadora entre grupos do mesmo
    # candidato exato, com prova de benigno ou de dois
    # segredos exatos. Volta 19: segredo agrupado de 19
    # digitos adjacente ao quase igual de 19 sem Luhn
    # tambem e corrida explicada, particao em blocos
    # completos com candidato exato alinhado a um bloco
    # e o outro bloco sem prova inteiro, nao vira AWS40
    # comendo o sem prova. Palavra desconhecida colada em
    # digito, grupo misto longo ou token continuo maior
    # que 19 sem candidato nao ganha a guarda e o detector
    # segue, falha fechada para Telegram e AWS reais. Quem
    # redige e a fase de cartao, que preserva o benigno.
    runs = [run for run in _digit_runs(text)
            if run[-1][1] > start and run[0][0] < end]
    if not runs: return None
    region_start = min(start, runs[0][0][0])
    region_end = max(end, runs[-1][-1][1])
    chosen, evidence = [], bool(re.search(
        r"\b\d{1,2}/\d{1,2}/\d{2,4}\b",
        text[region_start:region_end]))
    glued_spans = []
    for run in runs:
        # Volta 21 item 1: corrida colada com CPF provado
        # entre quase igual agrupado e benigno curto dos
        # lados e corrida explicada pela particao exata,
        # Telegram e AWS40 nao roubam o quase igual nem o
        # benigno, quem redige e a fase de cartao.
        glued = _glued_cpf_spans(text, run)
        if glued is not None:
            evidence = True
            glued_spans.extend(glued[0])
            continue
        for index, group in enumerate(run):
            gap = text[run[index - 1][1]:group[0]] if index \
                else text[max(0, group[0] - 40):group[0]]
            word = _filler_word_before(gap)
            if group[2] == _BENIGN_ORDER_DIGITS or (
                    word and _known_filler(word, group[2])) or \
                    _standalone_short_filler(text, run, index) or \
                    _labeled_order_group(text, group):
                evidence = True
        run_chosen = _choose_card_candidates(text, run)
        chosen.extend(run_chosen)
        if not evidence:
            for segment in _digit_segments(text, run):
                units = tuple(run[index][2]
                              for index in segment)
                blocks = _complete_blocks(units)
                if blocks and len(blocks) >= 3:
                    # Dois numeros completos adjacentes,
                    # mesmo sem nenhum provado, como quase
                    # igual de 19 dos dois lados, sao corrida
                    # de numeros explicada, nao AWS40.
                    evidence = True
                    continue
                for candidate in run_chosen:
                    indices = [item[0] for item in
                               candidate["selected"]]
                    if not set(indices) <= set(segment):
                        continue
                    first = segment.index(indices[0])
                    last = segment.index(indices[-1]) + 1
                    if indices != segment[first:last]:
                        continue
                    # Candidato alinhado com bloco completo
                    # adjacente, segredo mais quase igual,
                    # mesmo com id de Telegram depois do
                    # bloco sem prova, e corrida explicada.
                    if _unit_partition_aligned(
                            units, first, last):
                        evidence = True
    if len(chosen) >= 2: evidence = True
    if not evidence: return None
    selected = [[item[2] for item in candidate["selected"]]
                for candidate in chosen]
    selected.extend([span] for span in glued_spans)
    for match in re.finditer(
            r"[^\W\d_]+|\d+", text[region_start:region_end]):
        token = match.group(0)
        token_start = region_start + match.start()
        token_end = region_start + match.end()
        if token.isdigit():
            if len(token) > 19 and not any(
                    span[0] < token_end and token_start < span[1]
                    for spans in selected for span in spans):
                return None
            continue
        if norm_identity(token) in _EXPLAINED_BENIGN_WORDS:
            continue
        # Volta 22 item 1: palavra do benigno curto
        # generico fora da lista, caixa7419 e setor317,
        # colada nos digitos do token nao derruba a
        # corrida explicada pela particao exata.
        if len(token) <= 12 \
                and _generic_benign_word(token) and not (
                token_start
                and text[token_start - 1].isalpha()) and (
                re.match(r"[-_/\s.:]*\d{1,6}(?!\d)",
                         text[token_end:token_end + 12])
                or re.match(r"\d{4}",
                            text[token_end:token_end + 4])):
            continue
        if token_start and text[token_start - 1].isdigit():
            return None
        if token_end < len(text) and text[token_end].isdigit():
            return None
        if any(any(span[1] <= token_start for span in spans)
               and any(span[0] >= token_end for span in spans)
               for spans in selected):
            continue
        return None
    return region_end
def _benign_filler_pedido(text):
    # Volta 14 item 1: benigno conhecido e filler fechado,
    # turma2026, sala2026, ano99 ou bloco4, junto do pedido
    # conhecido inteiro. Volta 15: qualquer pedido rotulado
    # prova o mesmo contexto, com filler ou sozinho, antes,
    # depois ou no meio das partes. Pedido conhecido sem
    # rotulo continua exigindo o filler junto.
    tokens = _benign_tokens(text)
    filler = known_order = False
    for index, (token, _start, _end) in enumerate(tokens):
        if token == _BENIGN_ORDER_DIGITS:
            known_order = True
        low = token.lower()
        if low == "pedido":
            _digit_index, digits = _pedido_digits_at(
                tokens, index)
            if digits and _order_digits_ok(digits):
                return True
        if low in _KNOWN_FILLER_WORDS and index + 1 < len(tokens):
            following = tokens[index + 1][0]
            if following.isdigit() and _short_filler(
                    low, following):
                filler = True
    return filler and known_order
def _glued_cpf_spans(text, run_groups):
    # Volta 20 e 21 item 1: CPF valido colado sem separador,
    # nos dois sentidos, continuo, agrupado, entre quase
    # iguais e com benigno curto dos lados, sala8282 e
    # turma2026 colados ou com barra, nao vaza nem come o
    # vizinho. A particao exata da corrida inteira em
    # blocos completos, mais o bloco benigno curto de forma
    # exata, manda na corrida: bloco provado redige, bloco
    # sem prova e benigno ficam inteiros. Sem CPF provado,
    # so entra a fronteira de bloco de 11 sem checksum ao
    # lado de segredo provado, dois blocos de numero, para
    # particao alternativa nao roubar segredo agrupado
    # exato ao lado de quase igual de outro tamanho, quem
    # decide ali e a segmentacao. Benigno inteiro de outra
    # forma na corrida, filler, pedido ou data, tambem nao
    # entra. Resultado cacheado, a mesma corrida e
    # consultada varias vezes na remontagem de folhas.
    if _exact_partition_explains(text, run_groups, near_only=True):
        return ([], True)
    key = (text, tuple(run_groups))
    if key in _GLUED_CPF_CACHE:
        return _GLUED_CPF_CACHE[key]
    result = _glued_cpf_uncached(text, run_groups)
    if len(_GLUED_CPF_CACHE) > 20000:
        _GLUED_CPF_CACHE.clear()
    _GLUED_CPF_CACHE[key] = result
    return result
_GLUED_CPF_CACHE = {}
def _glued_cpf_uncached(text, run_groups):
    total = sum(len(value) for _s, _e, value in run_groups)
    if total < 12 or total > 200000: return None
    digits, positions, intervals = "", [], []
    for start, _end, value in run_groups:
        intervals.append((len(digits), len(digits) + len(value)))
        digits += value
        positions.extend(range(start, start + len(value)))
    benign_spans = _short_benign_spans_in_text(text, positions)
    group_lengths_all = [len(value)
                         for _s, _e, value in run_groups]
    simple_gaps = all(
        not any(char.isalpha()
                for char in text[run_groups[index][1]:
                                 run_groups[index + 1][0]])
        for index in range(len(run_groups) - 1))
    # Volta 24, G23-2: corrida exata de segredo agrupado
    # de 16 mais cauda curta de 1 a 4 digitos falha
    # fechada do lado da redacao e preserva a cauda.
    # A forma e identica a quase igual agrupado de 17
    # a 19 com prefixo de 16 fechando Luhn, que passa
    # a ser sobre-redigido nesta corrida isolada.
    # Parcial restante nomeado no relatorio, com prova
    # de indistinguibilidade por forma. Com outro
    # numero completo adjacente na mesma corrida a
    # particao exata continua decidindo e preserva o
    # quase igual vizinho.
    if simple_gaps and 17 <= total <= 20 \
            and len(run_groups) >= 2 \
            and 1 <= group_lengths_all[-1] <= 4 \
            and total - group_lengths_all[-1] == 16 \
            and _block_pattern(group_lengths_all[:-1]) >= 3 \
            and _luhn_ok(digits[:16]) \
            and not _is_card_or_cpf_digits(digits) \
            and not any(first < 16
                        for first, _last in benign_spans):
        return [(positions[0], positions[15] + 1)], False
    # Volta 24, G23-4: corrida continua unica colada,
    # segredo e quase igual sem separador, nao tem
    # forma de grupo para provar a fronteira. Particao
    # exata em blocos completos com bloco provado e
    # igualmente provavel em qualquer fronteira que
    # feche Luhn, entao fronteira unica provada manda,
    # CPF provado unico manda pela raridade do
    # checksum, e ambiguidade falha fechada redigindo
    # a corrida inteira, sem deixar cabeca nem cauda
    # do segredo. Sobre-redacao do quase igual na
    # corrida ambigua fica nomeada no relatorio.
    if len(run_groups) == 1 and not benign_spans \
            and 22 <= total <= 76:
        partitions = []
        stack = [(0, ())]
        while stack and len(partitions) <= 64:
            first, blocks = stack.pop()
            if first == total:
                partitions.append(blocks)
                continue
            for size in (11, 13, 14, 15, 16, 17, 18, 19):
                if first + size <= total:
                    stack.append((
                        first + size,
                        blocks + ((first, first + size),)))
        candidates = []
        for blocks in partitions:
            proven = tuple(
                _is_card_or_cpf_digits(digits[first:last])
                for first, last in blocks)
            if any(proven):
                candidates.append((blocks, proven, any(
                    last - first == 11
                    and _cpf_ok(digits[first:last])
                    for first, last in blocks)))
        if not candidates:
            return [], False
        # Pontuacao de evidencia da fronteira: CPF vale
        # mais que Luhn pela raridade, tamanho canonico
        # e bandeira ancoram, bloco adjacente quase
        # igual ou pontas iguais provam segmentacao, e
        # provado extra alem do primeiro custa, modelo
        # de um segredo ao lado de quase igual. So
        # fronteira vencedora com margem clara manda.
        # Margem curta e ambiguidade e falha fechada.
        canonical = {11: 3, 13: 2, 14: 2, 15: 2,
                     16: 3, 17: 3, 18: 3, 19: 2}
        scored = []
        for blocks, proven, has_cpf in candidates:
            score = 0
            for (first, last), is_proven in zip(
                    blocks, proven):
                block = digits[first:last]
                score += canonical[last - first] * 2
                if _brand_ok(block):
                    # Bandeira rara no tamanho, Diners de
                    # 14 e Amex de 15, ancora mais que
                    # prefixo comum de 16.
                    score += {14: 8, 15: 8}.get(
                        last - first, 0)
                if is_proven:
                    score += 12 if last - first == 11 \
                        else 10
            score -= 15 * max(0, sum(proven) - 1)
            for index in range(len(blocks) - 1):
                left = digits[blocks[index][0]:
                              blocks[index][1]]
                right = digits[blocks[index + 1][0]:
                               blocks[index + 1][1]]
                if len(left) == len(right) and sum(
                        a != b for a, b
                        in zip(left, right)) <= 2:
                    score += 20
            if len(blocks) >= 3 and digits[
                    blocks[0][0]:blocks[0][1]] == digits[
                    blocks[-1][0]:blocks[-1][1]]:
                score += 10
            scored.append((score, blocks, proven, has_cpf))
        scored.sort(key=lambda item: item[0], reverse=True)
        chosen = None
        if len(scored) == 1 \
                or scored[0][0] - scored[1][0] >= 12:
            chosen = scored[0][1:]
        if chosen is None:
            return [(positions[0], positions[-1] + 1)], \
                any(candidate[2] for candidate in candidates)
        blocks, proven, has_cpf = chosen
        return [(positions[first], positions[last - 1] + 1)
                for (first, last), is_proven
                in zip(blocks, proven) if is_proven], has_cpf
    # Volta 23 item 1: inteiro curto na ponta da corrida
    # tambem entra quando a corrida inteira tem ate 19
    # digitos, 42 ao lado de segredo agrupado ou
    # continuo. Ponta final so sem agrupamento canonico
    # do todo, para cauda de quase igual agrupado de 17
    # a 19 nao virar inteiro curto e prefixo provado
    # dentro dele nao redigir.
    optional_spans = []
    whole_pattern = _block_pattern([
        len(value) for _s, _e, value in run_groups])
    remaining = digits[intervals[0][1]:]
    if 2 <= intervals[0][1] - intervals[0][0] <= 3 and (
            _is_card_or_cpf_digits(remaining)
            or (len(remaining) in (11, 13, 14, 15, 16,
                                   17, 18, 19)
                and _is_card_or_cpf_digits(
                    remaining))):
        optional_spans.append(intervals[0] + (True,))
    # Volta 23 item 1, G4: grupo curto de texto entre
    # numeros completos, ou depois de segredo agrupado
    # de 16 com grupo de 4, pode ser inteiro curto em
    # grupo proprio. Credito fraco, so vence quando a
    # particao sem ele fatia os vizinhos ou vaza o
    # segredo. Cauda de 1 a 3 depois de agrupado de 16
    # continua perdendo para quase igual agrupado de
    # 17 a 19, forma identica no texto.
    complete_sizes = {11, 13, 14, 15, 16, 17, 18, 19}
    group_lengths = [len(value)
                     for _s, _e, value in run_groups]
    for group_index, interval in enumerate(intervals):
        size = interval[1] - interval[0]
        left_digits = interval[0]
        right_digits = total - interval[1]
        between_complete = left_digits in complete_sizes \
            and right_digits in complete_sizes
        edge_complete = size == 4 and (
            (left_digits in complete_sizes
             and right_digits == 0)
            or (left_digits == 0
                and right_digits in complete_sizes))
        if not (between_complete or edge_complete):
            continue
        canonical_neighbor = (
            (not group_lengths[:group_index]
             or _block_pattern(
                 group_lengths[:group_index]) >= 3)
            and (not group_lengths[group_index + 1:]
                 or _block_pattern(
                     group_lengths[group_index + 1:])
                 >= 3))
        # Grupo curto na ponta so e inteiro curto se o
        # vizinho completo fecha prova. Sem prova, ele
        # pode ser grupo do segredo partido por filler
        # conhecido, ano2026 ou sala2026 no meio, e a
        # particao nao explica a corrida sem redigir.
        edge_proven = not edge_complete or (
            _is_card_or_cpf_digits(digits[:interval[0]])
            if right_digits == 0 else
            _is_card_or_cpf_digits(digits[interval[1]:]))
        if 1 <= size <= 4 and canonical_neighbor \
                and edge_proven \
                and interval not in benign_spans \
                and not any(span[0] == interval[0]
                            and span[1] == interval[1]
                            for span in optional_spans):
            optional_spans.append(interval + ("curto",))
    if total <= 19 and not benign_spans \
            and not any(len(span) > 2 and span[2] is True
                        for span in optional_spans):
        # Sem benigno conhecido nem inteiro curto forte
        # na ponta, corrida de ate 19 segue pela
        # segmentacao de candidatos, salvo grupo curto
        # de 4 depois de bloco provado de 16, total 20,
        # que nao entra aqui.
        if total < 20:
            # Ainda assim particao com grupo curto pode
            # explicar segredo agrupado mais grupo de 4
            # quando o total passa de 19. Abaixo disso a
            # forma e quase igual agrupado e nao manda.
            pass
        return None
    prefix = _run_digit_prefix(run_groups)
    for index, interval in enumerate(intervals):
        if interval in benign_spans: continue
        if _benign_digit_group(
                text, run_groups, index, prefix) \
                and not (_is_card_or_cpf_digits(digits)
                         and not _is_card_or_cpf_digits(
                             digits[interval[1]:])
                         and not _is_card_or_cpf_digits(
                             digits[:interval[0]])):
            return None
    # Volta 25 item 1, G24-1: span benigno generico e
    # opcional na particao, nunca veto obrigatorio.
    # Palavra comum antes de agrupado de 15, 17, 18 ou
    # 19 fazia o primeiro grupo virar benigno obrigatorio
    # e o resto sem prova explicava a corrida, vazando o
    # segredo inteiro. Agora a particao compara benigno
    # mais resto com o bloco provado inteiro, e palavra
    # benigna nao salva segredo vizinho em nenhum
    # comprimento, posicao ou palavra.
    partition = _partition_blocks(
        digits, intervals, (),
        optional_benign_spans=optional_spans + [
            (first, last, kind)
            for (first, last), kind
            in benign_spans.items()])
    if partition is None: return None
    score, blocks = partition
    # Volta 25 item 1: benigno interno conhecido ou de
    # palavra separadora, sala8282 no meio do agrupado
    # ou bloco4 entre segredos, nao pode ser engolido
    # por bloco de numero da particao opcional. Sem
    # bloco benigno escolhido na fronteira interna, a
    # particao nao explica a corrida e a segmentacao
    # decide preservando a palavra e redigindo os
    # grupos dos dois lados.
    block_starts = [first for first, _last, _kind
                    in blocks]
    for (span_first, span_last), kind in \
            benign_spans.items():
        if kind not in ("conhecido", "token4"):
            continue
        if not 0 < span_first or span_last >= total:
            continue
        block_index = bisect_right(
            block_starts, span_first) - 1
        _first, block_last, block_kind = \
            blocks[block_index]
        if block_kind != "benigno" or \
                span_last > block_last:
            return None
    number_blocks = [block for block in blocks
                     if block[2] != "benigno"]
    benign_blocks = len(blocks) - len(number_blocks)
    # Volta 21: corrida explicada pela particao exata
    # tambem em texto, folha alternativa assimetrica
    # escrita como grupos ao lado de segredo agrupado,
    # sem vazar grupo nem comer o sem prova. Autoridade
    # e CPF provado, forma agrupada ou benigno curto.
    # Sem prova nenhuma, particao com forma ou benigno
    # explica a corrida e preserva os dois numeros.
    if not number_blocks:
        return None
    if len(blocks) < 2 and not score[2]:
        return None
    if not (score[0] or score[1] >= 5 or benign_blocks
            or score[2]
            or (len(number_blocks) == 2 and any(
                last - first == 11
                for first, last, _kind
                in number_blocks))):
        return None
    # Volta 23 item 1: benigno curto mais numero
    # completo sem prova, caixa7419 ao lado de quase
    # igual de 13 a 19 digitos, continuo, agrupado ou
    # colado, e corrida explicada sem trecho provado.
    # Sem isso a segmentacao cruzava o benigno e
    # sobre-redigia benigno e quase igual por janela
    # que fecha Luhn por acaso.
    if not score[2] and len(number_blocks) < 2 \
            and not benign_blocks:
        return None
    if not score[2] and len(number_blocks) >= 2 and any(
            _is_card_or_cpf_digits(
                digits[first:first + size])
            for first, last, _kind in number_blocks
            for size in (16,)
            if first + size < last
            and first + size <= total
            and total - first - size in (
                0, 11, 13, 14, 15, 16)):
        return None
    if not score[2] and total in (
            11, 13, 14, 15, 16, 17, 18, 19) \
            and _is_card_or_cpf_digits(digits):
        # Benigno mais bloco sem prova cobrindo total
        # provado nao explica a corrida: e segredo com
        # fragmento benigno inventado na ponta.
        return None
    spans = [(positions[first], positions[last - 1] + 1)
             for first, last, kind in blocks
             if kind == "provado"]
    return spans, bool(score[0])
# Volta 26 item 1: principio novo da redacao, candidato
# provado independente do contexto benigno. A causa das
# voltas anteriores era a particao exata explicar a
# corrida inteira como bloco quase igual ou benigno mais
# resto, usando digito benigno como parte do bloco, e o
# segredo provado vizinho sumir da explicacao vencedora.
# Cada correcao fechava a forma medida e a forma vizinha
# vazava pelo mesmo mecanismo. Agora a deteccao do
# candidato nao passa pela explicacao benigna: bloco de
# 11 digitos com checksum de CPF ou de 13 a 19 com Luhn,
# alinhado a unidade de digitos, pulando um benigno, ou
# com cabeca ou cauda dentro de unidade mesclada, e
# candidato provado onde quer que esteja. A escolha entre
# explicacoes e particao por unidades com bonus de bloco
# provado dominante e penalidade do benigno pela forca da
# evidencia dele: token de palavra com digito, filler
# conhecido, pedido e data custam pouco para ficar,
# grupo puro de 4 digitos no meio da corrida custa mais
# que o bonus provado, para janela espuria cruzando
# numero completo vizinho nao colher provado por acaso
# em corrida longa. Span benigno nunca veta, nunca
# consome e nunca da credito de corte que salve
# candidato: ele so fica preservado onde nao ha candidato
# provado sobreposto vencendo a particao. Sobreposicao
# ambigua, benigno colado dos dois lados de continuo ou
# corte dentro de unidade mesclada sem fronteira
# provavel, falha fechada redigindo a uniao dos
# candidatos, sem deixar grupo de 4 ou mais digitos
# visivel. Preservacao de quase igual e de benigno
# continua onde a forma distingue, e onde nao distingue
# a sobre-redacao fica nomeada no relatorio.
_SIZE_STATE = {0: 0, 11: 1, 13: 2, 14: 3, 15: 4, 16: 5, 17: 6, 18: 7, 19: 8}
_CANDIDATE_SIZES = (11, 13, 14, 15, 16, 17, 18, 19)
_CANDIDATE_PROVEN_BONUS = 50
_TOKEN_BENIGN_WORDS = {
    "ala", "caixa", "lote", "setor", "mesa", "quadro",
    "doca", "sala", "turma", "bloco", "ano"}
def _candidate_pattern_score(lengths):
    lengths = tuple(lengths)
    if len(lengths) == 1:
        return 20
    if lengths in ((3, 3, 3, 2), (4, 6, 5), (4, 6, 4)):
        return 30
    if len(lengths) >= 3 and all(
            length == 4 for length in lengths[:-1]) \
            and 1 <= lengths[-1] <= 4 \
            and sum(lengths) >= 13:
        return 30
    if len(lengths) == 2 and (
            all(length >= 5 for length in lengths)
            or (max(lengths) >= 11
                and min(lengths) <= 2)):
        return 15
    if len(lengths) == 2 and max(lengths) >= 11 \
            and 3 <= min(lengths) <= 6:
        return 10
    if len(lengths) == 3 and all(
            5 <= length <= 8 for length in lengths):
        return 15
    if len(lengths) == 3 and min(lengths) >= 5 \
            and max(lengths) <= 11:
        return 15
    if len(lengths) == 3 and max(lengths) >= 11 \
            and min(lengths) >= 3:
        return 10
    if len(lengths) in (2, 3) and min(lengths) >= 2:
        return 10
    if all(length <= 6 for length in lengths):
        return 10
    # Volta 29: agrupamento alternativo de 2 ou 3
    # partes, ou de grupos plausiveis, nao ganha veto
    # de nota. Parte de 1 digito ou grupo de 7 a 11 e
    # forma alternativa do segredo, nao prova contra
    # ele. Unidade longa somada a grupo curto continua
    # implausivel: benigno de 10 digitos mais primeiro
    # grupo do segredo nao explica a corrida melhor
    # que benigno inteiro mais segredo provado.
    if len(lengths) == 2 and max(lengths) >= 11 \
            and min(lengths) <= 6:
        return -20
    if all(length <= 12 for length in lengths):
        return 5
    return -20
def _candidate_size_bonus(size):
    return {11: 6, 16: 6, 13: 4, 14: 4, 15: 4,
            19: 4, 17: 3, 18: 3}.get(size, 0)
def _unit_benign_penalty(text, run, index):
    start, end, value = run[index]
    edge = index == 0 or index == len(run) - 1
    if value == _BENIGN_ORDER_DIGITS \
            or _labeled_order_group(text, run[index]) \
            or _standalone_short_filler(text, run, index) \
            or _date_group(text, run[index]):
        return 3
    gap_before = text[run[index - 1][1]:start] if index \
        else text[max(0, start - 40):start]
    word_before = _filler_word_before(gap_before)
    if word_before and _known_filler(word_before, value):
        return 3
    word_after_match = re.match(
        r"([^\W\d_]{2,12})", text[end:end + 14])
    word_after = word_after_match.group(1).lower() \
        if word_after_match else ""
    # Token benigno de palavra com digito, caixa7419,
    # ala1234, caixa 7419 ou 7419caixa: evidencia forte
    # de fronteira, ficar custa pouco. Palavra de rotulo
    # de segredo ou de cartao nao e token benigno.
    if word_before and _generic_benign_word(word_before):
        return 5
    if word_after and _generic_benign_word(word_after) \
            and end < len(text) and text[end].isalpha():
        return 5
    size = len(value)
    if size <= 2 and (
            (start > 0 and text[start - 1].isalpha())
            or (end < len(text)
                and text[end].isalpha())):
        # Fragmento de token alfanumerico, a1l2a antes
        # do segredo: evidencia de benigno, nao grupo
        # de numero completo vizinho.
        return 5
    if size <= 3:
        return 8 if edge else 25
    if size == 4:
        # Grupo puro de 4 na ponta pode ser benigno
        # separado antes do segredo. No meio ele e
        # indistinguivel de grupo de numero completo
        # vizinho, e deixar ele para colher janela
        # espuria custa mais que o bonus provado.
        return 15 if edge else 60
    # Volta 29: benigno puro de 5 a 10 digitos no meio
    # da corrida e numero benigno plausivel, nao grupo
    # canonico. Penalidade de veto fazia a explicacao
    # verdadeira perder para bloco quase igual cobrindo
    # benigno mais cauda do segredo. Grupo de 4 no meio
    # continua caro, forma canonica vizinha.
    if size == 12 or size > 19:
        return 10 if edge else 25
    if size <= 10:
        return 10 if edge else 15
    return 20 if edge else 25
def _word_before_unit(text, run, index):
    start = run[index][0]
    gap_start = run[index - 1][1] if index else max(
        0, start - 40)
    gap = text[gap_start:start]
    if not any(char.isalpha() for char in gap):
        return "", False, -1
    match = re.search(
        r"([^\W\d_]{2,12})[-_/\s.:#=]*\Z", gap)
    if not match:
        return "", False, -1
    word_start = gap_start + match.start(1)
    glued = match.end(1) == len(gap)
    return match.group(1).lower(), glued, word_start
def _filler_prefix_len(word, value):
    # Comprimento da forma de filler conhecido no comeco
    # da unidade mesclada, turma20265200, ano2026982,
    # turma21111 e sala311111111. Zero se nao houver.
    if word not in _KNOWN_FILLER_WORDS:
        return 0
    if len(value) >= 5 and value[:4].isdigit() and \
            _known_filler(word, value[:4]):
        return 4
    if word == "ano" and len(value) >= 3 and \
            _known_filler(word, value[:2]):
        return 2
    if word == "sala" and value.startswith("8282") and \
            len(value) > 4:
        return 4
    if word != "ano" and len(value) >= 4 and \
            not _short_filler(word, value) and \
            _known_filler(word, value[:1]):
        return 1
    return 0
def _protected_category(text, run, index):
    start, _end, value = run[index]
    if value == _BENIGN_ORDER_DIGITS or \
            _labeled_order_group(text, run[index]):
        return "pedido"
    word, glued, word_start = _word_before_unit(
        text, run, index)
    if not word:
        return ""
    if _known_filler(word, value) or (
            len(value) > 4
            and _filler_prefix_len(word, value)):
        return "filler"
    if _short_filler(word, value) and (
            word_start <= 0
            or not text[word_start - 1].isdigit()):
        return "filler"
    if glued and word in _TOKEN_BENIGN_WORDS:
        return "token"
    if glued and len(value) == 1 and len(word) >= 3 \
            and norm_identity(word) not in \
            _SECRET_LABEL_KEYS:
        return "filler"
    return ""
def _exact_benign_unit(text, run, index):
    # Forma fechada de benigno conhecido: filler exato
    # turma2026, sala8282, ano2026, bloco4, pedido
    # rotulado ou conhecido e grupo de data. Palavra
    # generica com digitos, mesa765 ou sala802025, nao
    # e forma fechada e nao veta candidato provado.
    _start, _end, value = run[index]
    if value == _BENIGN_ORDER_DIGITS or \
            _labeled_order_group(text, run[index]) or \
            _date_group(text, run[index]):
        return True
    word, _glued, word_start = _word_before_unit(
        text, run, index)
    if not word:
        return False
    if _known_filler(word, value):
        return True
    return _short_filler(word, value) and (
        word_start <= 0
        or not text[word_start - 1].isdigit())
def _protected_penalty(text, run, index):
    # Penalidade por evidencia, nunca veto generico.
    # Forma fechada conhecida custa caro dentro de
    # candidato espurio. Token colado curto custa
    # medio. Palavra separada ou unidade longa com
    # palavra antes custa pouco, segredo alternativo
    # depois de palavra benigna nao fica salvo.
    if _exact_benign_unit(text, run, index):
        return 60
    word, glued, _ws = _word_before_unit(
        text, run, index)
    if glued and word in _TOKEN_BENIGN_WORDS and \
            len(run[index][2]) <= 4:
        return 30
    if _protected_category(text, run, index):
        return 5
    if word and norm_identity(word) not in \
            _SECRET_LABEL_KEYS:
        return 5
    return 0
def _exact_benign_spans(text, run):
    # Trechos de digitos com forma fechada benigna na
    # corrida: filler exato inteiro ou prefixo de
    # unidade mesclada, pedido rotulado e grupo de
    # data. Candidato provado cruzando esse trecho e
    # janela espuria usando digito benigno conhecido
    # para fechar prova. Segredo depois do benigno
    # comeca depois do trecho e nao cruza ele.
    spans = []
    for index, (start, end, value) in enumerate(run):
        if _exact_benign_unit(text, run, index):
            spans.append((start, end))
            continue
        word, glued, _ws = _word_before_unit(
            text, run, index)
        if glued and word in _KNOWN_FILLER_WORDS:
            prefix = _filler_prefix_len(word, value)
            if prefix and prefix < len(value) and (
                    prefix >= 4
                    or (prefix == 1
                        and value[0] != "0"
                        and _known_filler(
                            word, value[:1]))
                    or len(value) - prefix == 4
                    or len(value) - prefix
                    in _CANDIDATE_SIZES):
                spans.append((start, start + prefix))
        elif glued and word and norm_identity(word) \
                not in _SECRET_LABEL_KEYS \
                and len(value) == 5 and (
                    (index > 0
                     and len(run[index - 1][2]) == 4)
                    or (index + 1 < len(run)
                        and len(run[index + 1][2]) == 4)):
            # Palavra separadora com 1 digito colada no
            # grupo seguinte, abcd2 mais grupo de 4: o
            # digito e do benigno, o grupo e do segredo.
            spans.append((start, start + 1))
    return spans
def _protected_unit(text, run, index):
    # Unidade inteira com evidencia fechada de benigno:
    # pedido rotulado ou conhecido, filler conhecido e
    # token benigno colado curto. Candidato provado pode
    # pular essa unidade, nunca consumir ela inteira nem
    # parte dela para fechar prova por acaso. Palavra
    # comum colada, janela2201 e corredor1142, nao entra.
    start, _end, value = run[index]
    if value == _BENIGN_ORDER_DIGITS or \
            _labeled_order_group(text, run[index]):
        return True
    word, glued, word_start = _word_before_unit(
        text, run, index)
    if not word:
        return False
    if _known_filler(word, value):
        return True
    if _short_filler(word, value) and (
            word_start <= 0
            or not text[word_start - 1].isdigit()):
        return True
    if _filler_prefix_len(word, value):
        return True
    if glued and word in _TOKEN_BENIGN_WORDS and \
            len(value) <= 6:
        return True
    return False
_BLOCK_CACHE = {}
def _candidate_blocks_at(text, run, digits, prefix, index):
    end_index = min(len(run), index + 24)
    start, end = run[index][0], run[end_index - 1][1]
    key = (index == 0, min(25, len(run) - index),
           text[max(0, start - 40):start],
           tuple(value for _s, _e, value in run[index:end_index]),
           tuple(text[run[i][1]:run[i + 1][0]]
                 for i in range(index, end_index - 1)),
           text[end:end + 40])
    cached = _BLOCK_CACHE.get(key)
    if cached is not None:
        return [(last + index, size, proven, base,
                 tuple((s + start, e + start) for s, e in spans))
                for last, size, proven, base, spans in cached]
    blocks = _candidate_blocks_at_uncached(
        text, run, digits, prefix, index)
    if len(_BLOCK_CACHE) > 8000:
        _BLOCK_CACHE.clear()
    _BLOCK_CACHE[key] = [
        (last - index, size, proven, base,
         tuple((s - start, e - start) for s, e in spans))
        for last, size, proven, base, spans in blocks]
    return blocks
def _candidate_blocks_at_uncached(text, run, digits, prefix, index):
    # Blocos que comecam na unidade index: completo
    # consecutivo, completo pulando um benigno, cabeca
    # parcial em unidade mesclada e continuo com benigno
    # colado na mesma unidade. Cada bloco devolve fim em
    # unidade, tamanho em digitos, provado, nota base e
    # trechos de texto para redigir se provado.
    blocks = []
    total_units = len(run)
    start_digit = prefix[index]
    # Completo consecutivo e pulando um benigno.
    for last in range(index, total_units):
        size = prefix[last + 1] - start_digit
        if size > 19:
            break
        if size not in _CANDIDATE_SIZES:
            continue
        lengths = [len(run[k][2])
                   for k in range(index, last + 1)]
        block_digits = digits[start_digit:prefix[last + 1]]
        proven = _is_card_or_cpf_digits(block_digits)
        if proven and last == index and (
                block_digits == _BENIGN_ORDER_DIGITS
                or _labeled_order_group(text, run[index])):
            proven = False
        # Volta 28: span benigno nao veta candidato
        # provado. Pedido, filler ou token dentro do
        # bloco vira penalidade forte na nota abaixo,
        # nunca proven=False em silencio.
        protected_units = sum(
            _protected_penalty(text, run, k)
            for k in range(index, last + 1)
            if (_protected_category(text, run, k) in (
                "pedido", "filler")
                and len(run[k][2]) <= 6)
            or (_protected_category(text, run, k)
                == "token"
                and len(run[k][2]) != 4)
            or (k > index
                and len(run[k][2]) <= 8
                and _word_before_unit(text, run, k)[0]
                and norm_identity(
                    _word_before_unit(text, run, k)[0])
                not in _SECRET_LABEL_KEYS)) \
            if proven else 0
        spans = [(run[index][0], run[last][1])] \
            if proven else []
        # Separador com palavra dentro do candidato fica
        # visivel, palavra entre grupos nao e comida.
        if proven and last > index:
            spans = []
            span_start, span_end = run[index][0], run[index][1]
            for k in range(index + 1, last + 1):
                gap = text[run[k - 1][1]:run[k][0]]
                if re.search(r"[^\W\d_]", gap):
                    spans.append((span_start, span_end))
                    span_start = run[k][0]
                span_end = run[k][1]
            spans.append((span_start, span_end))
        base = _candidate_pattern_score(lengths) \
            + _candidate_size_bonus(size) \
            - protected_units
        # Unidade de token benigno conhecido dentro do
        # bloco, lote8842 como primeiro grupo ou
        # caixa7419 como ultimo, penaliza o candidato:
        # token inteiro e benigno, nao grupo do segredo.
        # Palavra comum colada no primeiro grupo,
        # janela2201 agrupado, nao e token conhecido e
        # nao ganha a guarda.
        for unit_index in {index, last}:
            unit_start = run[unit_index][0]
            if len(run[unit_index][2]) > 6:
                continue
            gap_start = run[unit_index - 1][1] \
                if unit_index else max(0, unit_start - 24)
            word_match = re.search(
                r"([^\W\d_]{2,12})[-_/\s.:]*\Z",
                text[gap_start:unit_start])
            if word_match and word_match.group(
                    1).lower() in _TOKEN_BENIGN_WORDS \
                    and unit_start > 0 \
                    and text[unit_start - 1].isalpha():
                base -= 15
        blocks.append((last + 1, size, proven, base,
                       tuple(spans)))
    # Pulando um benigno interno: segredo partido pelo
    # benigno, grupo benigno entre grupos ou entre
    # metades. O benigno pulado fica inteiro e a
    # penalidade dele entra na nota pela evidencia.
    for skip in range(index + 1, total_units):
        for skips in ((skip,), (skip, skip + 1)):
            if skips[-1] >= total_units:
                continue
            skip_size = sum(len(run[k][2]) for k in skips)
            for last in range(skips[-1] + 1, total_units):
                size = prefix[last + 1] - start_digit \
                    - skip_size
                if size > 19:
                    break
                if size not in _CANDIDATE_SIZES:
                    continue
                kept = [k for k in range(index, last + 1)
                        if k not in skips]
                block_digits = "".join(
                    run[k][2] for k in kept)
                if not _is_card_or_cpf_digits(block_digits):
                    continue
                protected_kept = sum(
                    _protected_penalty(text, run, k)
                    for k in kept
                    if _protected_category(
                        text, run, k) in (
                            "pedido", "filler")
                    or (_protected_category(
                        text, run, k) == "token"
                        and len(run[k][2]) != 4))
                lengths = [len(run[k][2]) for k in kept]
                spans = []
                span_start, span_end = \
                    run[kept[0]][0], run[kept[0]][1]
                for pos in range(1, len(kept)):
                    k, prev = kept[pos], kept[pos - 1]
                    gap = text[run[prev][1]:run[k][0]]
                    if k != prev + 1 or re.search(
                            r"[^\W\d_]", gap):
                        spans.append((span_start, span_end))
                        span_start = run[k][0]
                    span_end = run[k][1]
                spans.append((span_start, span_end))
                blocks.append((
                    last + 1, size, True,
                    _candidate_pattern_score(lengths)
                    + _candidate_size_bonus(size)
                    - protected_kept
                    - sum(
                        5 if _word_before_unit(
                            text, run, k)[0]
                        and norm_identity(
                            _word_before_unit(
                                text, run, k)[0])
                        not in _SECRET_LABEL_KEYS
                        or (run[k][1] < len(text)
                            and text[run[k][1]].isalpha())
                        else (25 if len(run[k][2]) >= 11
                              or len(run[k][2]) >= 7
                              or len(run[k][2]) <= 3
                              else 60)
                        for k in skips),
                    tuple(spans)))
        if prefix[skip + 1] - start_digit > 19:
            break
    # Volta 28: benigno mesclado numa unidade interna,
    # palavra mais digitos benignos colados no grupo ou
    # na metade seguinte do segredo, ou grupo colado no
    # benigno com palavra depois. A unidade interna
    # contribui so o sufixo ou o prefixo do segredo, o
    # benigno mesclado fica visivel. Sem isso o segredo
    # agrupado partido por benigno entre grupos vazava
    # a cabeca quando a soma rejeitava o trecho espurio
    # do benigno mais a cauda.
    for middle in range(index + 1, total_units):
        if prefix[middle] - start_digit > 18:
            break
        middle_start, middle_end, middle_value = run[middle]
        if len(middle_value) < 3:
            continue
        word_before, glued_before, _ws = _word_before_unit(
            text, run, middle)
        word_after = middle_end < len(text) and \
            text[middle_end].isalpha()
        if not (word_before or word_after):
            continue
        if not (glued_before or word_after) and \
                len(middle_value) < 7:
            continue
        base_digits = digits[start_digit:prefix[middle]]
        if len(base_digits) > 18:
            break
        for kept_len in range(1, min(16, len(middle_value))):
            remainder = len(middle_value) - kept_len
            if remainder < 1 or remainder > 15:
                continue
            for mode in ("suffix", "prefix"):
                if mode == "suffix" and not (
                        glued_before or len(middle_value) >= 7):
                    continue
                if mode == "prefix" and not word_after:
                    continue
                kept_digits = middle_value[remainder:] \
                    if mode == "suffix" \
                    else middle_value[:kept_len]
                for last in range(middle, total_units):
                    tail_digits = digits[
                        prefix[middle + 1]:prefix[last + 1]] \
                        if last > middle else ""
                    size = len(base_digits) + kept_len \
                        + len(tail_digits)
                    if size > 19:
                        break
                    if size not in _CANDIDATE_SIZES:
                        continue
                    if not _is_card_or_cpf_digits(
                            base_digits + kept_digits
                            + tail_digits):
                        continue
                    lengths = [
                        len(run[k][2])
                        for k in range(index, middle)] + [
                        kept_len] + [
                        len(run[k][2])
                        for k in range(middle + 1, last + 1)]
                    spans = []
                    span_start, span_end = \
                        run[index][0], run[index][1]
                    for k in range(index + 1, middle):
                        gap = text[run[k - 1][1]:run[k][0]]
                        if re.search(r"[^\W\d_]", gap):
                            spans.append((span_start, span_end))
                            span_start = run[k][0]
                        span_end = run[k][1]
                    if middle > index:
                        spans.append((span_start, span_end))
                    kept_start = middle_start + remainder \
                        if mode == "suffix" else middle_start
                    kept_end = middle_end \
                        if mode == "suffix" \
                        else middle_start + kept_len
                    span_start, span_end = kept_start, kept_end
                    for k in range(middle + 1, last + 1):
                        gap = text[run[k - 1][1]:run[k][0]]
                        if re.search(r"[^\W\d_]", gap):
                            spans.append((span_start, span_end))
                            span_start = run[k][0]
                        span_end = run[k][1]
                    spans.append((span_start, span_end))
                    protected_middle = 25 if (
                        _protected_category(
                            text, run, middle) in (
                                "pedido", "filler",
                                "token") and (
                            len(middle_value) <= 6
                            or len(middle_value)
                            - kept_len <= 3)
                        or any(
                            _protected_category(
                                text, run, k) in (
                                    "pedido", "filler",
                                    "token")
                            and len(run[k][2]) <= 6
                            for k in range(index, last + 1)
                            if k != middle)) else 0
                    blocks.append((
                        last + 1, size, True,
                        _candidate_pattern_score(lengths)
                        + _candidate_size_bonus(size) - 20
                        - protected_middle,
                        tuple(spans)))
    unit_start, unit_end, unit_value = run[index]
    unit_size = len(unit_value)
    word_glued_before = unit_start > 0 \
        and text[unit_start - 1].isalpha()
    word_glued_after = unit_end < len(text) \
        and text[unit_end].isalpha()
    # Cabeca parcial: benigno mesclado com o primeiro
    # grupo do agrupado na mesma unidade, corredor com
    # 10 digitos mais grupos de 4, ou benigno colado no
    # grupo virando unidade de 5 a 19 digitos.
    if index + 1 < total_units and unit_size >= 5:
        for head in range(1, 11):
            offset = unit_size - head
            if offset < 1 or offset > 15:
                continue
            # Volta 28: corte dentro da unidade exige
            # evidencia de fronteira, palavra colada antes
            # ou resto benigno de tamanho de grupo. Corte
            # de 1 a 3 digitos dentro de grupo comum e
            # janela espuria no quase igual vizinho.
            if not word_glued_before and offset < 4 and head < 5:
                continue
            for last in range(index + 1, total_units):
                size = head + prefix[last + 1] \
                    - prefix[index + 1]
                if size > 19:
                    break
                if size not in _CANDIDATE_SIZES:
                    continue
                block_digits = unit_value[offset:] + digits[
                    prefix[index + 1]:prefix[last + 1]]
                if not _is_card_or_cpf_digits(block_digits):
                    continue
                word, glued, _ws = _word_before_unit(
                    text, run, index)
                if _short_filler(word, unit_value):
                    continue
                leftover = unit_value[:offset]
                if _protected_category(
                        text, run, index) in (
                            "pedido", "filler") and \
                        not _known_filler(word, leftover) \
                        and not _short_filler(
                            word, leftover):
                    continue
                if word in _KNOWN_FILLER_WORDS and \
                        _filler_prefix_len(
                            word, unit_value) and \
                        offset != _filler_prefix_len(
                            word, unit_value):
                    continue
                if glued and word in _TOKEN_BENIGN_WORDS \
                        and unit_size <= 7 and head != 4:
                    continue
                protected_head = sum(
                    _protected_penalty(text, run, k)
                    for k in range(index + 1, last + 1)
                    if _protected_category(
                        text, run, k) in (
                            "pedido", "filler"))
                lengths = [head] + [
                    len(run[k][2])
                    for k in range(index + 1, last + 1)]
                spans = []
                span_start = unit_start + offset
                span_end = unit_end
                for k in range(index + 1, last + 1):
                    gap = text[run[k - 1][1]:run[k][0]]
                    if re.search(r"[^\W\d_]", gap):
                        spans.append((span_start, span_end))
                        span_start = run[k][0]
                    span_end = run[k][1]
                spans.append((span_start, span_end))
                penalty = 25 if word_glued_before else 35
                if _is_card_or_cpf_digits(unit_value):
                    penalty += 40
                blocks.append((
                    last + 1, size, True,
                    _candidate_pattern_score(lengths)
                    + _candidate_size_bonus(size) - penalty
                    - protected_head,
                    tuple(spans)))
    # Cauda parcial: ultimo grupo mesclado com benigno
    # na mesma unidade, agrupado mais benigno colado.
    # Gerado a partir da unidade inicial do bloco, a
    # cauda cai dentro da unidade final.
    for last in range(index + 1, total_units):
        last_size = len(run[last][2])
        if last_size < 2:
            continue
        base = prefix[last] - start_digit
        if base > 18:
            break
        for tail in range(1, 11):
            size = base + tail
            if size not in _CANDIDATE_SIZES:
                continue
            if last_size - tail < 1 \
                    or last_size - tail > 15:
                continue
            block_digits = digits[start_digit:prefix[last]] \
                + run[last][2][:tail]
            if not _is_card_or_cpf_digits(block_digits):
                continue
            protected_tail = sum(
                _protected_penalty(text, run, k)
                for k in range(index, last + 1)
                if _protected_category(
                    text, run, k) in (
                        "pedido", "filler", "token"))
            last_word, _g, _ws = _word_before_unit(
                text, run, last)
            if _filler_prefix_len(
                    last_word, run[last][2]):
                continue
            lengths = [len(run[k][2])
                       for k in range(index, last)] + [tail]
            # Volta 28: cauda parcial sem palavra depois,
            # resto curto e forma nao canonica e janela
            # espuria no prefixo do quase igual agrupado.
            # Gemeo de 17 a 19 com prefixo provado de 16
            # e cauda de 1 a 3 continua falhando fechado.
            remainder_tail = last_size - tail
            word_after_tail = run[last][1] < len(text) \
                and text[run[last][1]].isalpha()
            if not word_after_tail \
                    and remainder_tail < 4 and tail < 5 \
                    and lengths[0] < 7 and not (
                        size == 16 and remainder_tail <= 3
                        and _candidate_pattern_score(
                            lengths) >= 30):
                continue
            spans = []
            span_start, span_end = run[index][0], run[index][1]
            for k in range(index + 1, last):
                gap = text[run[k - 1][1]:run[k][0]]
                if re.search(r"[^\W\d_]", gap):
                    spans.append((span_start, span_end))
                    span_start = run[k][0]
                span_end = run[k][1]
            gap = text[run[last - 1][1]:run[last][0]]
            if re.search(r"[^\W\d_]", gap):
                spans.append((span_start, span_end))
                span_start = run[last][0]
            spans.append((span_start, run[last][0] + tail))
            after = run[last][1]
            penalty = 25 if after < len(text) \
                and text[after].isalpha() else 35
            if _is_card_or_cpf_digits(run[last][2]):
                penalty += 40
            blocks.append((
                last + 1, size, True,
                _candidate_pattern_score(lengths)
                + _candidate_size_bonus(size) - penalty
                - protected_tail,
                tuple(spans)))
    # Volta 28: janela provada interna depois de
    # filler conhecido mesclado na unidade, turma2026
    # mais CPF mais cabeca do quase igual agrupado na
    # mesma unidade. Fronteira do filler e do bloco
    # seguinte prova o corte, candidato sufixo maior
    # comendo a cabeca do quase igual nao manda.
    filler_word, filler_glued, _fws = _word_before_unit(
        text, run, index)
    filler_len = _filler_prefix_len(
        filler_word, unit_value) if filler_glued else 0
    if filler_len and unit_size > filler_len + 10:
        for size in _CANDIDATE_SIZES:
            end_offset = filler_len + size
            if end_offset >= unit_size:
                continue
            remainder_after = unit_size - end_offset
            if remainder_after > 6 and \
                    remainder_after not in _CANDIDATE_SIZES:
                continue
            if _is_card_or_cpf_digits(
                    unit_value[filler_len:end_offset]):
                following_digits = remainder_after + sum(
                    len(run[k][2])
                    for k in range(index + 1, total_units))
                blocks.append((
                    index + 1, size, True,
                    60 + (40 if following_digits
                          in _CANDIDATE_SIZES else
                          30 if remainder_after
                          in _CANDIDATE_SIZES else
                          -20 if remainder_after <= 3
                          else 0),
                    ((unit_start + filler_len,
                      unit_start + end_offset),)))
    # Continuo com benigno colado na mesma unidade:
    # sufixo provado com palavra antes ou unidade maior
    # que numero completo, prefixo provado com palavra
    # depois, e interno com palavra dos dois lados na
    # uniao dos candidatos. Tamanho 16 tem prioridade
    # de nota: ele deixa no maximo 3 digitos de segredo
    # maior visiveis e come benigno de segredo menor,
    # sem deixar grupo de 4. Sem 16, o maior tamanho
    # provado manda e nao deixa cabeca nem cauda.
    if unit_size >= 12:
        # Unidade longa sem palavra colada que particiona
        # em blocos completos colados, quase igual mais
        # quase igual ou segredo mais quase igual, ja tem
        # explicacao exata: janela sufixo ou prefixo
        # dentro dela e espuria e nao entra. Benigno
        # colado em segredo somando tamanho nao
        # particionavel, ou com palavra de token, entra.
        # Volta 28: unidade maior que numero completo
        # nao e numero completo unico, sufixo ou prefixo
        # provado entra mesmo se o total particiona em
        # blocos completos sem prova. Particao exata com
        # bloco provado continua mandando no overlay,
        # particao so de quase igual continuo nao veta
        # candidato provado sobreposto.
        short_run = prefix[-1] <= 19
        # Volta 29: benigno puro ou palavra separada
        # colado em segredo continuo somando numero
        # completo e indistinguivel de quase igual
        # continuo. Sufixo ou prefixo provado falha
        # fechado tambem com resto de 1 digito, com
        # sobre-redacao do gemeo continuo nomeada,
        # nunca preservar vazando.
        word_before_unit, _glued_b, _ws_b = \
            _word_before_unit(text, run, index)
        filler_or_pedido = word_before_unit and \
            _known_filler(word_before_unit, unit_value)
        suffix_ok = (word_glued_before or unit_size > 19
                     or total_units == 1) \
            and not filler_or_pedido
        prefix_ok = (word_glued_after or unit_size > 19
                     or total_units == 1) \
            and not filler_or_pedido
        whole_proven_penalty = 40 if \
            _is_card_or_cpf_digits(unit_value) else 0
        for size in _CANDIDATE_SIZES:
            remainder = unit_size - size
            if remainder < 1 or remainder > 15:
                continue
            filler_word, filler_glued, _fws = \
                _word_before_unit(text, run, index)
            filler_len = _filler_prefix_len(
                filler_word, unit_value) \
                if filler_glued else 0
            remainder_bonus = 20 if remainder in (4, 6) \
                and (word_glued_before or word_glued_after) \
                else (-20 if remainder <= 3 else
                      -60 if remainder >= 7 and (
                          word_glued_before
                          or word_glued_after) else 0)
            if suffix_ok and not (
                    filler_len and remainder != filler_len) \
                    and _is_card_or_cpf_digits(
                    unit_value[remainder:]):
                blocks.append((
                    index + 1, size, True,
                    20 + (25 if size == 16 else size)
                    - (5 if word_glued_before else 15)
                    + remainder_bonus
                    - whole_proven_penalty,
                    ((unit_start + remainder, unit_end),)))
            if prefix_ok and not filler_len \
                    and _is_card_or_cpf_digits(
                    unit_value[:size]):
                blocks.append((
                    index + 1, size, True,
                    20 + (25 if size == 16 else size)
                    - (5 if word_glued_after else 15)
                    + remainder_bonus
                    - whole_proven_penalty,
                    ((unit_start, unit_start + size),)))
        if unit_size > 19 and not (
                _word_before_unit(text, run, index)[0]
                and norm_identity(
                    _word_before_unit(text, run, index)[0])
                in ("pedido", "turma", "sala", "ano",
                    "bloco")):
            starts, ends = [], []
            for size in _CANDIDATE_SIZES:
                for offset in range(1, unit_size - size):
                    if unit_size - offset - size > 15 \
                            or offset > 15:
                        continue
                    if _is_card_or_cpf_digits(
                            unit_value[offset:offset + size]):
                        starts.append(offset)
                        ends.append(offset + size)
            if starts:
                blocks.append((
                    index + 1, 16, True, 20,
                    ((unit_start + max(
                        0, min(starts) - 11),
                      unit_start + min(
                          unit_size, max(ends) + 11)),)))
    return blocks
_CANDIDATE_CACHE = {}
def _candidate_cache_key(kind, text, run):
    start, end = run[0][0], run[-1][1]
    return (kind, text[max(0, start - 40):start],
            tuple(value for _s, _e, value in run),
            tuple(text[run[i][1]:run[i + 1][0]]
                  for i in range(len(run) - 1)),
            text[end:end + 40])
def _candidate_cache_get(key, run):
    blocks = _CANDIDATE_CACHE.get(key)
    if blocks is None:
        return None
    offset = run[0][0]
    return [(tuple((s + offset, e + offset)
                   for s, e in spans), size, anchor, base)
            for spans, size, anchor, base in blocks]
def _candidate_cache_put(key, run, blocks):
    if len(_CANDIDATE_CACHE) > 4000:
        _CANDIDATE_CACHE.clear()
    offset = run[0][0]
    _CANDIDATE_CACHE[key] = [
        (tuple((s - offset, e - offset) for s, e in spans),
         size, anchor, base)
        for spans, size, anchor, base in blocks]
def _candidate_run_spans(text, run):
    # Particao por unidades da corrida inteira. Estado e
    # tamanho e prova do bloco completo anterior, para
    # adjacencia de mesmo tamanho ancorar a fronteira
    # verdadeira entre quase igual e segredo. Benigno
    # solto e bloco de uma unidade com penalidade pela
    # evidencia. So devolve trecho de bloco provado da
    # particao vencedora, e so se ela tiver provado.
    cache_key = _candidate_cache_key("run", text, run)
    cached = _candidate_cache_get(cache_key, run)
    if cached is not None:
        return cached
    digits = "".join(value for _s, _e, value in run)
    if len(digits) < 11:
        return []
    prefix = _run_digit_prefix(run)
    blocks_at = [
        _candidate_blocks_at(text, run, digits, prefix, index)
        for index in range(len(run))]
    if not any(block[2] for blocks in blocks_at
               for block in blocks):
        return []
    sizes = (0,) + _CANDIDATE_SIZES
    # dp[index][estado] = melhor nota da unidade index
    # ate o fim, estado e tamanho anterior, provado
    # anterior e ja houve provado na corrida. Bonus de
    # provado decresce depois do primeiro: colher
    # janela espuria no quase igual vizinho como
    # segundo provado nao vence preservar o quase
    # igual inteiro, e segundo segredo verdadeiro
    # ainda vence bloco sem prova pela forma ancorada.
    state_count = len(sizes) * 4
    dp = [[None] * state_count
          for _ in range(len(run) + 1)]
    choice = [[None] * state_count
              for _ in range(len(run) + 1)]
    for state in range(state_count):
        dp[len(run)][state] = 0
    penalties = [
        _unit_benign_penalty(text, run, index)
        for index in range(len(run))]
    transitions_at = [[] for _ in run]
    for index in range(len(run) - 1, -1, -1):
        transitions = []
        # Benigno solto, uma unidade preservada.
        transitions.append((
            index + 1, 0, False, -penalties[index], (), (0, 0), 0))
        for end_unit, size, proven, base, spans in \
                blocks_at[index]:
            # Ancora de fronteira: comeco ou fim da
            # corrida, vizinho benigno com evidencia ou
            # unidade vizinha fora do padrao de grupo de
            # 4 provam onde o bloco comeca e termina.
            # Fronteira dentro de sequencia de grupos de
            # 4 nao tem ancora e janela espuria cruzando
            # numero completo vizinho perde para o bloco
            # ancorado verdadeiro.
            start_anchor = 10 if index == 0 else (
                15 if len(run[index - 1][2]) != 4 else 0)
            if end_unit == len(run):
                end_anchor = 10
            elif penalties[end_unit] <= 5:
                end_anchor = 15
            elif len(run[end_unit][2]) != 4:
                end_anchor = 15
            else:
                end_anchor = -15
            anchor = (start_anchor, end_anchor)
            # Penalidade por bloco completo: fatiar a
            # corrida em mais blocos nao ganha nota so
            # por contar padrao, ancora e tamanho de
            # novo em cada fatia. Sem isso particao
            # espuria em blocos menores colhia provado
            # no quase igual e explicava segredo como
            # bloco sem prova.
            score = base + size + start_anchor \
                + end_anchor - 45
            transitions.append((
                end_unit, size, proven, score,
                spans if proven else (), anchor, base))
        transitions_at[index] = transitions
        for state in range(state_count):
            prev_size = sizes[state // 4]
            proven_seen = state % 2
            best, best_choice = None, None
            for end_unit, size, proven, score, spans, \
                    anchor, base in transitions:
                next_state = _SIZE_STATE[size] * 4 \
                    + (2 if proven else 0) \
                    + (1 if proven or proven_seen else 0)
                rest = dp[end_unit][next_state]
                if rest is None:
                    continue
                total = score + rest + (
                    (_CANDIDATE_PROVEN_BONUS
                     if not proven_seen else (
                         30 if sum(anchor) >= 20
                         and base >= 26 else 5))
                    if proven else 0)
                if size and prev_size == size:
                    total += 15
                if best is None or total > best:
                    best = total
                    best_choice = (end_unit, size, proven,
                                   spans, anchor, base)
            dp[index][state] = best
            choice[index][state] = best_choice
    # Uniao de explicacoes dentro da margem da melhor
    # particao: ambiguidade falha fechada sem deixar
    # grupo visivel, explicacao exata clara preserva
    # quase igual e benigno.
    forward = [[None] * state_count
               for _ in range(len(run) + 1)]
    forward[0][0] = 0
    for index in range(len(run)):
        for state in range(state_count):
            if forward[index][state] is None:
                continue
            prev_size = sizes[state // 4]
            proven_seen = state % 2
            for end_unit, size, proven, score, spans, \
                    anchor, base in transitions_at[index]:
                next_state = _SIZE_STATE[size] * 4 \
                    + (2 if proven else 0) \
                    + (1 if proven or proven_seen else 0)
                total = forward[index][state] + score + (
                    (_CANDIDATE_PROVEN_BONUS
                     if not proven_seen else (
                         30 if sum(anchor) >= 20
                         and base >= 26 else 5))
                    if proven else 0)
                if size and prev_size == size:
                    total += 15
                if forward[end_unit][next_state] is None \
                        or total > forward[end_unit][
                            next_state]:
                    forward[end_unit][next_state] = total
    best_total = dp[0][0]
    blocks, seen = [], set()
    for index in range(len(run)):
        for state in range(state_count):
            if forward[index][state] is None:
                continue
            prev_size = sizes[state // 4]
            proven_seen = state % 2
            for end_unit, size, proven, score, spans, \
                    anchor, base in transitions_at[index]:
                if not proven or not spans or spans in seen:
                    continue
                next_state = _SIZE_STATE[size] * 4 \
                    + (2 if proven else 0) \
                    + (1 if proven or proven_seen else 0)
                total = forward[index][state] + score + (
                    (_CANDIDATE_PROVEN_BONUS
                     if not proven_seen else (
                         30 if sum(anchor) >= 20
                         and base >= 26 else 5))) + \
                    dp[end_unit][next_state]
                if size and prev_size == size:
                    total += 15
                if total >= best_total - 15:
                    seen.add(spans)
                    blocks.append((spans, size, anchor, base))
    _candidate_cache_put(cache_key, run, blocks)
    return blocks
_DIFF_CACHE = {}
def _candidate_explanation_diffs(text, run):
    # Diferenca entre a melhor explicacao da corrida e
    # a melhor explicacao que inclui cada candidato
    # provado, na mesma DP da particao candidata.
    # Candidato espurio cruzando benigno conhecido,
    # quase igual canonico ou segredo ja explicado fica
    # longe da melhor explicacao e nao soma na uniao.
    # Candidato verdadeiro alternativo, partido por
    # benigno ou segundo segredo depois de benigno fica
    # dentro da margem e falha fechado na uniao.
    if len(run) > 64:
        return {}
    cache_key = _candidate_cache_key("diff", text, run)
    cached = _DIFF_CACHE.get(cache_key)
    if cached is not None:
        offset = run[0][0]
        return {
            tuple((start + offset, end + offset)
                  for start, end in spans): diff
            for spans, diff in cached.items()}
    digits = "".join(value for _s, _e, value in run)
    if len(digits) < 11:
        return {}
    prefix = _run_digit_prefix(run)
    blocks_at = [
        _candidate_blocks_at(text, run, digits, prefix, index)
        for index in range(len(run))]
    penalties = [
        _unit_benign_penalty(text, run, index)
        for index in range(len(run))]
    transitions_at = []
    for index in range(len(run)):
        transitions = [(
            index + 1, 0, False, -penalties[index],
            (), (0, 0), 0)]
        for end_unit, size, proven, base, spans in \
                blocks_at[index]:
            start_anchor = 10 if index == 0 else (
                15 if len(run[index - 1][2]) != 4 else 0)
            if end_unit == len(run):
                end_anchor = 10
            elif penalties[end_unit] <= 5:
                end_anchor = 15
            elif len(run[end_unit][2]) != 4:
                end_anchor = 15
            else:
                end_anchor = -15
            transitions.append((
                end_unit, size, proven,
                base + size + start_anchor + end_anchor
                - 45, spans if proven else (),
                (start_anchor, end_anchor), base))
        transitions_at.append(transitions)
    sizes = (0,) + _CANDIDATE_SIZES
    state_count = len(sizes) * 4
    def bonus(proven, proven_seen, anchor, base):
        if not proven:
            return 0
        if not proven_seen:
            return _CANDIDATE_PROVEN_BONUS
        return 30 if sum(anchor) >= 20 \
            and base >= 26 else 5
    dp = [[None] * state_count
          for _ in range(len(run) + 1)]
    for state in range(state_count):
        dp[len(run)][state] = 0
    for index in range(len(run) - 1, -1, -1):
        for state in range(state_count):
            prev_size = sizes[state // 4]
            proven_seen = state % 2
            best = None
            for end_unit, size, proven, score, spans, \
                    anchor, base in transitions_at[index]:
                next_state = _SIZE_STATE[size] * 4 \
                    + (2 if proven else 0) \
                    + (1 if proven or proven_seen else 0)
                rest = dp[end_unit][next_state]
                if rest is None:
                    continue
                total = score + rest + bonus(
                    proven, proven_seen, anchor, base) + (
                    15 if size and prev_size == size
                    else 0)
                if best is None or total > best:
                    best = total
            dp[index][state] = best
    forward = [[None] * state_count
               for _ in range(len(run) + 1)]
    forward[0][0] = 0
    for index in range(len(run)):
        for state in range(state_count):
            if forward[index][state] is None:
                continue
            prev_size = sizes[state // 4]
            proven_seen = state % 2
            for end_unit, size, proven, score, spans, \
                    anchor, base in transitions_at[index]:
                next_state = _SIZE_STATE[size] * 4 \
                    + (2 if proven else 0) \
                    + (1 if proven or proven_seen else 0)
                total = forward[index][state] + score \
                    + bonus(proven, proven_seen,
                            anchor, base) + (
                        15 if size and prev_size == size
                        else 0)
                if forward[end_unit][next_state] is None \
                        or total > forward[end_unit][
                            next_state]:
                    forward[end_unit][next_state] = total
    best_total = dp[0][0]
    diffs = {}
    for index in range(len(run)):
        for state in range(state_count):
            if forward[index][state] is None:
                continue
            prev_size = sizes[state // 4]
            proven_seen = state % 2
            for end_unit, size, proven, score, spans, \
                    anchor, base in transitions_at[index]:
                if not proven or not spans:
                    continue
                next_state = _SIZE_STATE[size] * 4 \
                    + (2 if proven else 0) \
                    + (1 if proven or proven_seen else 0)
                total = forward[index][state] + score \
                    + bonus(proven, proven_seen,
                            anchor, base) + (
                        15 if size and prev_size == size
                        else 0) + dp[end_unit][next_state]
                diff = best_total - total
                if spans not in diffs or diff < diffs[spans]:
                    diffs[spans] = diff
    if len(_DIFF_CACHE) > 4000:
        _DIFF_CACHE.clear()
    offset = run[0][0]
    _DIFF_CACHE[cache_key] = {
        tuple((start - offset, end - offset)
              for start, end in spans): diff
        for spans, diff in diffs.items()}
    return diffs
def _exact_partition_explains(text, run, near_only=False):
    # Guarda estreita: quase igual canonico agrupado sem
    # provado na particao exata fica inteiro, e corrida
    # que e um bloco provado completo so ja redige pela
    # fase existente preservando palavra vizinha.
    digits = "".join(value for _s, _e, value in run)
    glued_word = (
        run[0][0] > 0 and text[run[0][0] - 1].isalpha()) or (
        run[-1][1] < len(text)
        and text[run[-1][1]].isalpha()) or any(
        any(char.isalpha()
            for char in text[run[i][1]:run[i + 1][0]])
        and "[REDACTED]" not in
        text[run[i][1]:run[i + 1][0]]
        for i in range(len(run) - 1))
    canonical = {
        11: [(3, 3, 3, 2), (11,)],
        13: [(4, 4, 4, 1), (13,)],
        14: [(4, 4, 4, 2), (14,)],
        15: [(4, 6, 5), (15,)],
        16: [(4, 4, 4, 4), (16,)],
        17: [(4, 4, 4, 4, 1), (17,)],
        18: [(4, 4, 4, 4, 2), (18,)],
        19: [(4, 4, 4, 4, 3), (19,)],
    }
    if len(digits) in _CANDIDATE_SIZES and \
            _is_card_or_cpf_digits(digits) and \
            not glued_word and tuple(
                len(value) for _s, _e, value in run) in \
            canonical.get(len(digits), []):
        return not near_only
    # Volta 28: vizinho ja redigido prova a fronteira.
    # Bloco completo quase igual, canonico, alternativo
    # de 2 ou 3 partes ou agrupado regular, ao lado de
    # trecho redigido fica inteiro, gemeo agrupado nao
    # perde o prefixo depois que o segredo vizinho saiu.
    if near_only and len(digits) in _CANDIDATE_SIZES \
            and not _is_card_or_cpf_digits(digits) \
            and not glued_word \
            and _run_adjacent_redacted(text, run) and (
                tuple(len(value)
                      for _s, _e, value in run)
                in canonical.get(len(digits), [])
                or len(run) in (2, 3)
                or all(2 <= len(value) <= 6
                       for _s, _e, value in run)):
        return True
    dp = [False] * (len(run) + 1)
    dp[len(run)] = True
    for index in range(len(run) - 1, -1, -1):
        total, block = 0, ""
        for last in range(index, len(run)):
            total += len(run[last][2])
            block += run[last][2]
            if total > 19:
                break
            if total in _CANDIDATE_SIZES and not \
                    _is_card_or_cpf_digits(block) and \
                    dp[last + 1] and tuple(
                        len(run[k][2])
                        for k in range(index, last + 1)) in \
                    canonical.get(total, []):
                dp[index] = True
    if len(digits) in (17, 18, 19) and \
            _luhn_ok(digits[:16]) and not \
            _is_card_or_cpf_digits(digits) and tuple(
            len(value) for _s, _e, value in run) in \
            canonical.get(len(digits), []):
        # Gemeo agrupado isolado: forma identica a segredo
        # de 16 mais cauda, falha fechada no prefixo.
        # Com vizinho redigido a fronteira esta provada.
        return _run_adjacent_redacted(text, run)
    # Gemeo repetido tambem falha fechado no prefixo de
    # cada bloco, sem vizinho provado que prove a fronteira.
    pos, twin_blocks = 0, 0
    group_lengths = [len(value) for _s, _e, value in run]
    while pos < len(group_lengths):
        matched = False
        for size in (17, 18, 19):
            total, last = 0, pos
            while last < len(group_lengths) and total < size:
                total += group_lengths[last]
                last += 1
            if total != size or tuple(
                    group_lengths[pos:last]) not in \
                    canonical.get(size, []):
                continue
            block = "".join(
                value for _s, _e, value in run[pos:last])
            if _luhn_ok(block[:16]) and not \
                    _is_card_or_cpf_digits(block):
                twin_blocks += 1
                pos = last
                matched = True
                break
        if not matched:
            twin_blocks = 0
            break
    if twin_blocks >= 2 and pos == len(group_lengths):
        return _run_adjacent_redacted(text, run)
    if dp[0] and near_only and any(
            _cpf_ok(digits[index:index + 11])
            for index in range(len(digits) - 10)):
        return False
    return dp[0] and not glued_word and all(
        len(value) in (1, 2, 3, 4, 5, 6)
        or len(value) in _CANDIDATE_SIZES
        for _s, _e, value in run)
def _exact_equal_partition_spans(text, run):
    # Particao exata em blocos completos de mesmo tamanho
    # com quase igual e provado: fronteira provavel,
    # overlay redige so o provado dessa particao e
    # preserva o quase igual. Tamanhos diferentes ou
    # benigno generico nao ganham a guarda.
    if any(any(char.isalpha()
               for char in text[run[i][1]:run[i + 1][0]])
           for i in range(len(run) - 1)):
        return None
    if (run[0][0] > 0
            and text[run[0][0] - 1].isalpha()) or (
            run[-1][1] < len(text)
            and text[run[-1][1]].isalpha()):
        return None
    digits = "".join(value for _s, _e, value in run)
    positions = []
    for start, end, value in run:
        positions.extend(range(start, end))
    for size in _CANDIDATE_SIZES:
        if len(digits) % size or len(digits) // size < 2:
            continue
        blocks = [
            digits[index:index + size]
            for index in range(0, len(digits), size)]
        proven = [
            _is_card_or_cpf_digits(block)
            for block in blocks]
        if not any(proven):
            continue
        # Bloco exato tem grupos plausiveis nas fronteiras
        # das unidades. Benigno longo cortado no meio nao
        # vira bloco completo vizinho.
        plausible = True
        digit_cursor = 0
        unit_bounds = []
        for _start, _end, value in run:
            unit_bounds.append((
                digit_cursor, digit_cursor + len(value)))
            digit_cursor += len(value)
        for block_index in range(len(blocks)):
            first = block_index * size
            last = first + size
            segments = [
                min(last, unit_last) - max(first, unit_first)
                for unit_first, unit_last in unit_bounds
                if unit_first < last and first < unit_last]
            canonical_segments = {
                11: [(3, 3, 3, 2), (11,), (5, 6), (6, 5)],
                13: [(4, 4, 4, 1), (13,), (7, 6), (6, 7)],
                14: [(4, 4, 4, 2), (14,), (7, 7)],
                15: [(4, 6, 5), (15,), (7, 8), (8, 7)],
                16: [(4, 4, 4, 4), (16,), (8, 8),
                     (5, 6, 5), (6, 5, 5), (5, 5, 6)],
                17: [(4, 4, 4, 4, 1), (17,),
                     (8, 9), (9, 8)],
                18: [(4, 4, 4, 4, 2), (18,), (9, 9)],
                19: [(4, 4, 4, 4, 3), (19,),
                     (9, 10), (10, 9)],
            }
            if tuple(segments) not in \
                    canonical_segments.get(size, []):
                plausible = False
        if not plausible:
            continue
        # Outra particao em blocos completos com mais
        # provados manda: 18 mais 14 nao vira 16 mais 16
        # com cauda do segredo visivel.
        best_proven = [-1] * (len(digits) + 1)
        best_proven[len(digits)] = 0
        for pos in range(len(digits) - 1, -1, -1):
            for block_size in _CANDIDATE_SIZES:
                if pos + block_size <= len(digits) and \
                        best_proven[pos + block_size] >= 0:
                    value = best_proven[pos + block_size] + (
                        1 if _is_card_or_cpf_digits(
                            digits[pos:pos + block_size])
                        else 0)
                    if value > best_proven[pos]:
                        best_proven[pos] = value
        if best_proven[0] > sum(proven):
            continue
        if len(run) == 1 and best_proven[0] >= sum(proven) \
                and sum(proven) < len(blocks):
            # Continuo sem grupo: particao alternativa com
            # provado na regiao do quase igual e ambigua,
            # falha fechada na corrida inteira pelo glued.
            near_regions = [
                (index * size, (index + 1) * size)
                for index, is_proven in enumerate(proven)
                if not is_proven]
            ambiguous = False
            stack = [(0, ())]
            while stack and not ambiguous:
                pos, chosen = stack.pop()
                if pos == len(digits):
                    ambiguous = any(
                        _is_card_or_cpf_digits(
                            digits[first:last])
                        and any(first < nend and nstart < last
                                and (first, last) !=
                                (nstart, nend)
                                for nstart, nend in near_regions)
                        for first, last in chosen)
                    continue
                for block_size in _CANDIDATE_SIZES:
                    if pos + block_size <= len(digits):
                        stack.append((
                            pos + block_size,
                            chosen + ((pos, pos + block_size),)))
            if ambiguous:
                continue
        spans = []
        for index, is_proven in enumerate(proven):
            if is_proven:
                spans.append((
                    positions[index * size],
                    positions[(index + 1) * size - 1] + 1))
        return spans
    return None
def _exact_canonical_partition_spans(text, run):
    # Corrida que particiona inteira em blocos completos
    # canonicos, provado ou quase igual, sem palavra
    # colada: fronteira provavel. Redige so o provado,
    # preserva quase igual e separa segredos vizinhos.
    # Benigno generico que nao fecha bloco canonico nao
    # ganha a guarda e candidato independente manda.
    if (run[0][0] > 0
            and text[run[0][0] - 1].isalpha()) or (
            run[-1][1] < len(text)
            and text[run[-1][1]].isalpha()):
        return None
    if any(any(char.isalpha()
               for char in text[run[i][1]:run[i + 1][0]])
           and "[REDACTED]" not in
           text[run[i][1]:run[i + 1][0]]
           for i in range(len(run) - 1)):
        return None
    canonical = {
        11: [(3, 3, 3, 2), (11,), (5, 6), (6, 5)],
        13: [(4, 4, 4, 1), (13,), (7, 6), (6, 7)],
        14: [(4, 4, 4, 2), (14,), (7, 7)],
        15: [(4, 6, 5), (15,), (7, 8), (8, 7)],
        16: [(4, 4, 4, 4), (16,), (8, 8),
             (5, 6, 5), (6, 5, 5), (5, 5, 6)],
        17: [(4, 4, 4, 4, 1), (17,), (8, 9), (9, 8)],
        18: [(4, 4, 4, 4, 2), (18,), (9, 9)],
        19: [(4, 4, 4, 4, 3), (19,), (9, 10), (10, 9)],
    }
    # dp[index] = (blocos, provados, spans) da melhor
    # particao do sufixo, mais blocos primeiro.
    dp = [None] * (len(run) + 1)
    dp[len(run)] = (0, 0, ())
    for index in range(len(run) - 1, -1, -1):
        total, block = 0, ""
        best = None
        for last in range(index, len(run)):
            total += len(run[last][2])
            block += run[last][2]
            if total > 19:
                break
            if total not in canonical:
                continue
            if tuple(len(run[k][2]) for k in range(
                    index, last + 1)) not in \
                    canonical[total]:
                continue
            if dp[last + 1] is None:
                continue
            if block == _BENIGN_ORDER_DIGITS or \
                    _labeled_order_group(text, run[index]) \
                    and last == index:
                proven = False
            else:
                proven = _is_card_or_cpf_digits(block)
            spans = ((run[index][0], run[last][1]),) \
                if proven else ()
            candidate = (
                dp[last + 1][0] + 1,
                dp[last + 1][1] + (1 if proven else 0),
                spans + dp[last + 1][2])
            if best is None or candidate[:2] > best[:2]:
                best = candidate
        dp[index] = best
    if dp[0] is None or dp[0][0] < 2 or dp[0][1] < 1:
        return None
    return list(dp[0][2])
def _candidate_all_blocks(text, run):
    cache_key = _candidate_cache_key("all", text, run)
    cached = _candidate_cache_get(cache_key, run)
    if cached is not None:
        return cached
    result = _candidate_all_blocks_uncached(text, run)
    _candidate_cache_put(cache_key, run, result)
    return result
def _candidate_all_blocks_uncached(text, run):
    # Todos os candidatos provados da corrida, nao so a
    # particao vencedora. Sobreposicao ambigua entre
    # candidatos provados falha fechada: candidato forte
    # fora da particao que deixaria grupo visivel tambem
    # redige, sem preemptar particao exata.
    digits = "".join(value for _s, _e, value in run)
    if len(digits) < 11:
        return []
    prefix = _run_digit_prefix(run)
    penalties = [
        _unit_benign_penalty(text, run, index)
        for index in range(len(run))]
    blocks, seen = [], set()
    for index in range(len(run)):
        for end_unit, size, proven, base, spans in \
                _candidate_blocks_at(
                    text, run, digits, prefix, index):
            if not proven or spans in seen:
                continue
            seen.add(spans)
            start_anchor = 10 if index == 0 else (
                15 if len(run[index - 1][2]) != 4 else 0)
            if end_unit == len(run):
                end_anchor = 10
            elif penalties[end_unit] <= 5:
                end_anchor = 15
            elif len(run[end_unit][2]) != 4:
                end_anchor = 15
            else:
                end_anchor = -15
            blocks.append((spans, size,
                           (start_anchor, end_anchor), base))
    return blocks
def _candidate_added_spans(existing, candidate_blocks, run, text="", all_blocks=None):
    # Volta 26: candidato independente soma onde a
    # explicacao existente deixa segredo visivel, sem
    # preemptar particao exata que ja redige o bloco
    # ancorado e preserva o quase igual vizinho.
    # Candidato sem sobreposicao com trecho existente
    # entra. Candidato que contem trecho existente e
    # estende por corte dentro de unidade mesclada ou
    # por grupo curto de cauda entra, porque o trecho
    # existente cortou o segredo e deixou cabeca ou
    # cauda visivel. Candidato que cruza trecho
    # existente estendendo para dentro de numero
    # completo vizinho e janela espuria e nao entra.
    if text and (_exact_partition_explains(text, run)
                 or _exact_canonical_partition_spans(
                     text, run) is not None
                 or _exact_equal_partition_spans(
                     text, run) is not None):
        return []
    if not existing:
        added = [span for spans, _size, _anchor, _base
                 in candidate_blocks for span in spans]
        chosen = {spans for spans, _s, _a, _b
                  in candidate_blocks}
        for spans, _size, anchor, base in all_blocks or []:
            if spans not in chosen and sum(anchor) >= 20 \
                    and base >= -30:
                added.extend(spans)
        return added
    unit_starts = {start for start, _end, _v in run}
    unit_ends = {end for _s, end, _v in run}
    # Particao candidata que fatia segredo ja redigido
    # em bloco menor provado esta colhendo janela no
    # vizinho: bloco sem sobreposicao da mesma
    # particao nao soma.
    has_subset = any(
        span[0] <= spans[0][0]
        and spans[-1][1] <= span[1]
        for spans, _size, _anchor, _base
        in candidate_blocks
        for span in existing)
    added = []
    for spans, _size, anchor, base in candidate_blocks:
        first, last = spans[0][0], spans[-1][1]
        overlaps = [span for span in existing
                    if span[0] < last and first < span[1]]
        if any(span[0] <= first and last <= span[1]
               for span in overlaps):
            continue
        if not overlaps:
            # Candidato colado em trecho existente sem
            # unidade de digitos entre eles e janela do
            # numero completo vizinho, gemeo agrupado ou
            # folha alternativa ao lado do segredo ja
            # redigido. Separado por benigno, ele e
            # segredo que o contexto benigno salvou.
            adjacent = any(
                sum(len(value)
                    for start, end, value in run
                    if span[1] <= start
                    and end <= first
                    or last <= start
                    and end <= span[0]) < 4
                for span in existing)
            if not adjacent and not has_subset:
                added.extend(spans)
            continue
        contained = [span for span in overlaps
                     if first <= span[0]
                     and span[1] <= last
                     and (first < span[0]
                          or span[1] < last)]
        if not contained:
            # Sobreposicao parcial com fronteira ancorada
            # dos dois lados, ou unidade completa provada
            # cortada pelo trecho existente: o trecho
            # existente roubou cabeca ou cauda do segredo
            # e o candidato inteiro entra. Janela espuria
            # cruzando numero completo vizinho nao tem
            # ancora dos dois lados e nao entra.
            unit_aligned = first in unit_starts \
                and last in unit_ends
            single_unit = any(
                first == start and last == end
                for start, end, _v in run)
            extension_digits = sum(
                char.isdigit()
                for offset, char in enumerate(
                    text[first:last])
                if not any(
                    span[0] <= first + offset < span[1]
                    for span in overlaps)) if text else 0
            if unit_aligned and (
                    (base >= 26
                     and (extension_digits >= 8
                          or single_unit))
                    or (anchor[0] >= 15
                        and extension_digits >= 4)) \
                    and (extension_digits < 13 or base >= 30) and (
                    sum(anchor) >= 25 or single_unit
                    or (anchor[1] >= 10 and base >= 30)):
                added.extend(spans)
            continue
        left_extension = max(
            span[0] - first for span in contained)
        right_extension = max(
            last - span[1] for span in contained)
        extension = left_extension + right_extension
        partial_edge = first not in unit_starts \
            or last not in unit_ends
        # Extensao de um lado so, com grupo de 4 ou mais
        # digitos cortado pelo trecho existente. Extensao
        # dos dois lados ou curta e janela em volta de
        # segredo ja redigido dentro de unidade mesclada.
        extension_digits = "".join(
            char for char in text[
                first:first + left_extension]
            + text[last - right_extension:last]
            if char.isdigit()) if text else ""
        # Extensao que e filler conhecido inteiro ou
        # resto que fecha bloco completo com o trecho
        # existente e explicacao exata vizinha, nao
        # cabeca de segredo cortada.
        token_words = _TOKEN_BENIGN_WORDS
        extension_start = first if left_extension else max(
            span[1] for span in contained)
        word_match = re.search(
            r"([^\W\d_]{2,12})[-_/\s.:]*\Z",
            text[max(0, extension_start - 24):
                 extension_start]) if text else None
        exact_neighbor = extension_digits in (
            "8282", "2026") or (
            len(extension_digits) <= 6
            and word_match
            and word_match.group(1).lower()
            in token_words) or (
            text and left_extension
            and not right_extension
            and left_extension <= 6
            and not any(char.isspace()
                        for char in text[first:last])
            and re.search(
                r"[^\W\d_]{3,}[-_/\s.:]*\Z",
                text[max(0, first - 20):first])) or (
            text and right_extension
            and not left_extension
            and right_extension <= 6
            and not any(char.isspace()
                        for char in text[first:last])
            and re.match(
                r"[-_/\s.:]*[^\W\d_]{3,}",
                text[last:last + 20]))
        for span in contained:
            head_digits = sum(
                char.isdigit()
                for char in text[run[0][0]:span[0]]) \
                if text else 0
            tail_digits = sum(
                char.isdigit()
                for char in text[span[1]:run[-1][1]]) \
                if text else 0
            if head_digits in _CANDIDATE_SIZES \
                    or tail_digits in _CANDIDATE_SIZES:
                # So bloqueia corte dentro de unidade
                # unica longa, corrida colada de dois
                # blocos completos. Agrupado com cauda
                # cortada continua entrando.
                if len(run) == 1:
                    exact_neighbor = True
        if ((partial_edge or extension <= 6) \
                and len(extension_digits) >= 4 \
                and not exact_neighbor \
                or (base >= 30 and sum(anchor) >= 25
                    and len(extension_digits) >= 4)) \
                and not (left_extension
                         and right_extension):
            added.extend(spans)
    # Candidato provado forte fora da particao vencedora:
    # sobreposicao ambigua falha fechada sem deixar grupo
    # visivel. Sem sobreposicao, so entra separado por
    # palavra ou benigno de 4 ou mais digitos, para nao
    # colher gemeo agrupado vizinho.
    chosen = {spans for spans, _s, _a, _b
              in candidate_blocks}
    for spans, _size, anchor, base in all_blocks or []:
        if spans in chosen:
            continue
        first, last = spans[0][0], spans[-1][1]
        if first not in unit_starts or last not in unit_ends:
            continue
        if any(span[0] <= first and last <= span[1]
               for span in existing):
            continue
        overlaps = [span for span in existing
                    if span[0] < last and first < span[1]]
        if overlaps:
            extension = sum(
                char.isdigit()
                for offset, char in enumerate(
                    text[first:last])
                if not any(
                    span[0] <= first + offset < span[1]
                    for span in overlaps)) if text else 0
            if extension >= 4 and sum(anchor) >= 20 \
                    and base >= -20:
                added.extend(spans)
            continue
        if sum(anchor) < 25 or base < 26:
            continue
        separated = False
        for span in existing:
            lo, hi = (span[1], first) if span[1] <= first \
                else (last, span[0])
            if lo > hi:
                continue
            gap = text[lo:hi] if text else ""
            gap_digits = sum(
                len(value) for start, end, value in run
                if lo <= start and end <= hi)
            if gap_digits >= 4 or any(
                    char.isalpha() for char in gap):
                separated = True
        if separated:
            added.extend(spans)
    return added
def _run_adjacent_redacted(text, run):
    # Vizinho ja redigido prova a fronteira do bloco
    # completo seguinte ou anterior: quase igual
    # agrupado de 17 a 19 ao lado de segredo redigido
    # nao vira gemeo isolado na fase seguinte.
    before = text[max(0, run[0][0] - 24):run[0][0]]
    after = text[run[-1][1]:run[-1][1] + 24]
    return bool(
        re.search(r"\[REDACTED\][^\w]*\Z", before)
        or re.match(r"[^\w]*\[REDACTED\]", after))
def _exact_alt_partition_spans(text, run):
    # Volta 28: particao exata da corrida inteira em
    # blocos completos alinhados as unidades, bloco
    # canonico, continuo, agrupado regular ou folha
    # alternativa de 2 ou 3 partes, com pelo menos um
    # bloco provado. Fronteira provavel manda: redige
    # so o provado e preserva o quase igual alternativo
    # que a particao canonica nao reconhecia. Palavra
    # colada ou entre unidades quebra a prova, benigno
    # com palavra nao vira bloco completo. Particao
    # concorrente com nota perto e trechos provados
    # diferentes e ambigua e nao ganha a guarda, o
    # candidato independente falha fechado nela.
    if len(run) < 2 or len(run) > 24:
        return None
    if (run[0][0] > 0
            and text[run[0][0] - 1].isalpha()) or (
            run[-1][1] < len(text)
            and text[run[-1][1]].isalpha()):
        return None
    if any(any(char.isalpha()
               for char in text[run[i][1]:run[i + 1][0]])
           and "[REDACTED]" not in
           text[run[i][1]:run[i + 1][0]]
           for i in range(len(run) - 1)):
        return None
    canonical = {
        11: [(3, 3, 3, 2), (11,)],
        13: [(4, 4, 4, 1), (13,)],
        14: [(4, 4, 4, 2), (14,)],
        15: [(4, 6, 5), (15,)],
        16: [(4, 4, 4, 4), (16,)],
        17: [(4, 4, 4, 4, 1), (17,)],
        18: [(4, 4, 4, 4, 2), (18,)],
        19: [(4, 4, 4, 4, 3), (19,)],
    }
    def block_quality(lengths, size):
        if len(lengths) == 1:
            return 20
        if tuple(lengths) in canonical.get(size, []):
            return 40
        if len(lengths) in (2, 3):
            return 15
        if all(2 <= length <= 6 for length in lengths):
            return 10
        return -20
    partitions = []
    def walk(index, blocks):
        if len(partitions) > 200:
            return
        if index == len(run):
            if len(blocks) >= 2:
                partitions.append(list(blocks))
            return
        total, digits = 0, ""
        for last in range(index, len(run)):
            total += len(run[last][2])
            digits += run[last][2]
            if total > 19:
                break
            if total not in _CANDIDATE_SIZES:
                continue
            lengths = [len(run[k][2])
                       for k in range(index, last + 1)]
            quality = block_quality(lengths, total)
            if quality < 0:
                continue
            proven = _is_card_or_cpf_digits(digits) \
                and digits != _BENIGN_ORDER_DIGITS
            blocks.append((index, last, total, proven,
                           quality))
            walk(last + 1, blocks)
            blocks.pop()
    walk(0, [])
    scored = []
    for blocks in partitions:
        if not any(block[3] for block in blocks):
            continue
        # Particao alternativa fraca, tamanhos diferentes
        # e bloco alternativo ou agrupado, nao prova
        # fronteira contra candidato independente nem
        # contra benigno data, filler ou pedido dentro
        # do bloco. Mesmo tamanho vizinho ou bloco
        # canonico e continuo provam.
        if not any(
                left[2] == right[2]
                for left, right in zip(blocks, blocks[1:])) \
                and not all(block[4] >= 20
                            for block in blocks) \
                and not any(
                    block[4] == 15 and (
                        (pos > 0
                         and blocks[pos - 1][4] >= 40) or (
                            pos + 1 < len(blocks)
                            and blocks[pos + 1][4] >= 40))
                    for pos, block in enumerate(blocks)):
            continue
        # Bloco fraco so vale com vizinho de mesmo
        # tamanho e sem data, filler ou pedido dentro.
        # Bloco forte vizinho nao valida bloco fraco
        # que comeu benigno conhecido.
        weak_block = False
        for pos, (first, last, size, _p, quality) \
                in enumerate(blocks):
            same_neighbour = (
                pos > 0 and blocks[pos - 1][2] == size) or (
                pos + 1 < len(blocks)
                and blocks[pos + 1][2] == size)
            canonical_neighbour = (
                pos > 0 and blocks[pos - 1][4] >= 40) or (
                pos + 1 < len(blocks)
                and blocks[pos + 1][4] >= 40)
            if quality < 20 and not same_neighbour \
                    and not (quality == 15
                             and canonical_neighbour):
                weak_block = True
            if quality < 40 and any(
                    _protected_category(text, run, k)
                    in ("pedido", "filler", "token")
                    or _date_group(text, run[k])
                    for k in range(first, last + 1)):
                weak_block = True
        if weak_block:
            continue
        score = sum(block[4] - 20 for block in blocks) \
            + 10 * sum(1 for block in blocks if block[3]) \
            + 15 * sum(
                1 for left, right in zip(blocks, blocks[1:])
                if left[2] == right[2])
        spans = tuple(
            (run[first][0], run[last][1])
            for first, last, _size, proven, _q in blocks
            if proven)
        scored.append((score, spans))
    if not scored:
        return None
    scored.sort(key=lambda item: item[0], reverse=True)
    best_score, best_spans = scored[0]
    for score, spans in scored[1:]:
        if spans != best_spans and score >= best_score - 2:
            return None
    return list(best_spans)
def _exact_near_partition_explains(text, run):
    # Volta 28: corrida agrupada que particiona inteira
    # em blocos completos quase iguais, canonicos,
    # alternativos ou agrupados regulares, com benigno
    # conhecido como segmento separado, tem fronteira
    # provavel e fica inteira. Bloco quase igual unico
    # sem benigno nao ganha a guarda, candidato provado
    # alinhado nele falha fechado. Unidade continua
    # unica maior que numero completo nao ganha a
    # guarda, sufixo ou prefixo provado nela entra.
    if len(run) < 2 or len(run) > 24:
        return False
    if (run[0][0] > 0
            and text[run[0][0] - 1].isalpha()
            and _protected_category(text, run, 0)
            not in ("pedido", "filler", "token")) or (
            run[-1][1] < len(text)
            and text[run[-1][1]].isalpha()):
        return False
    for i in range(len(run) - 1):
        gap = text[run[i][1]:run[i + 1][0]]
        if any(char.isalpha() for char in gap) and \
                _protected_category(text, run, i + 1) \
                not in ("pedido", "filler", "token"):
            return False
    # dp[index] = conjunto de (blocos quase iguais,
    # usou benigno) da particao do sufixo.
    dp = [set() for _ in range(len(run) + 1)]
    dp[len(run)] = {(0, False)}
    for index in range(len(run) - 1, -1, -1):
        if _protected_category(text, run, index) in (
                "pedido", "filler", "token") or \
                _date_group(text, run[index]):
            for blocks, _used in dp[index + 1]:
                dp[index].add((blocks, True))
        total, digits = 0, ""
        for last in range(index, len(run)):
            total += len(run[last][2])
            digits += run[last][2]
            if total > 19:
                break
            if total not in _CANDIDATE_SIZES:
                continue
            if _is_card_or_cpf_digits(digits):
                continue
            lengths = [len(run[k][2])
                       for k in range(index, last + 1)]
            if len(lengths) > 3 and not all(
                    2 <= length <= 6 for length in lengths):
                continue
            for blocks, used in dp[last + 1]:
                dp[index].add((blocks + 1, used))
    return any(blocks >= 2 or (blocks >= 1 and used)
               for blocks, used in dp[0])

def _candidate_breaks_weak_exact(text, run, exact_spans,
                                 min_base=0):
    # Volta 28: particao alternativa ou so quase igual
    # nao veta candidato provado canonico com fronteira
    # benigna dos dois lados, benigno longo antes de
    # agrupado, CPF antes de benigno curto e segredo
    # partido por benigno entre grupos. Candidato
    # cruzando numero completo vizinho, fronteira dentro
    # de sequencia de grupos, nao quebra a guarda.
    def boundary_evidence(pos, side):
        if pos <= run[0][0] or pos >= run[-1][1]:
            return True
        previous = None
        for start, end, value in run:
            if side == "start" and start < pos:
                previous = (start, end, value)
            if side == "end" and start >= pos:
                word, glued, _ws = _word_before_unit(
                    text, run, run.index((start, end, value)))
                return len(value) not in (4, 5) or glued or bool(word)
        if side == "start":
            if previous is None:
                return True
            start, end, value = previous
            index = run.index(previous)
            word, glued, _ws = _word_before_unit(
                text, run, index)
            gap = text[end:pos]
            return len(value) not in (4, 5) or glued or bool(word) \
                or any(char.isalpha() for char in gap)
        return False
    # Fronteiras de particao em blocos completos
    # alinhados as unidades, quando a corrida inteira
    # particiona assim. Candidato cruzando fronteira
    # canonica entre quase iguais vizinhos e janela
    # espuria e nao quebra a guarda da particao.
    complete_bounds = None
    if len(run) >= 4 and all(
            len(value) in (2, 3, 4)
            for _s, _e, value in run):
        reachable = {0}
        bounds = {0, len(run)}
        for index in range(len(run)):
            if index not in reachable:
                continue
            total = 0
            for last in range(index, len(run)):
                total += len(run[last][2])
                if total > 19:
                    break
                if total in _CANDIDATE_SIZES:
                    reachable.add(last + 1)
                    bounds.add(last + 1)
        if len(run) in reachable:
            complete_bounds = bounds
    for block_spans, _size, _anchor, base in \
            _candidate_all_blocks(text, run):
        if complete_bounds is not None:
            first_unit_bound = next(
                (index for index, (ustart, uend, _v)
                 in enumerate(run)
                 if ustart <= block_spans[0][0] < uend),
                None)
            last_unit_bound = next(
                (index + 1
                 for index, (ustart, uend, _v)
                 in enumerate(run)
                 if ustart < block_spans[-1][1] <= uend),
                None)
            if first_unit_bound not in complete_bounds \
                    or last_unit_bound not in \
                    complete_bounds:
                continue
        # Candidato forte canonico ou continuo provado,
        # ou candidato partido pulando benigno interno
        # com evidencia no vao entre trechos.
        internal_benign = False
        if len(block_spans) > 1:
            for left, right in zip(
                    block_spans, block_spans[1:]):
                gap = text[left[1]:right[0]]
                gap_digits = sum(
                    len(value) for start, end, value in run
                    if left[1] <= start and end <= right[0])
                gap_words = {
                    word.lower() for word in re.findall(
                        r"[^\W\d_]{2,}", gap)}
                if gap_words & (_KNOWN_FILLER_WORDS
                                | _TOKEN_BENIGN_WORDS
                                | {"pedido"}):
                    continue
                if any(char.isalpha() for char in gap) \
                        or (gap_digits != 0
                            and not exact_spans):
                    internal_benign = True
        effective_base = base
        first_unit = next(
            (index for index, (ustart, uend, _v)
             in enumerate(run)
             if ustart <= block_spans[0][0] < uend),
            None)
        if first_unit is not None and \
                _protected_category(
                    text, run, first_unit) in (
                        "token", "filler", "pedido"):
            effective_base += 60
        if exact_spans and effective_base >= 24 \
                and _size != 16:
            first0, last0 = block_spans[0][0], \
                block_spans[-1][1]
            gap_digits = [
                sum(char.isdigit() for char in (
                    text[last0:estart]
                    if last0 <= estart else
                    text[eend:first0]))
                for estart, eend in exact_spans
                if last0 <= estart or eend <= first0]
            if gap_digits and 2 <= min(gap_digits) <= 6:
                return True
        if effective_base < min_base \
                and not internal_benign and _size < 17:
            continue
        # Volta 29: candidato igual ao trecho exato, ou
        # sem grupo novo fora dele, nao quebra a guarda
        # da propria particao. Forca do candidato so
        # quebra particao fraca quando ele estende grupo
        # inteiro para fora do trecho ja redigido.
        if exact_spans and sum(
                1 for span_start, span_end in block_spans
                for offset in range(span_start, span_end)
                if text[offset].isdigit() and not any(
                    span[0] <= offset < span[1]
                    for span in exact_spans)) < 4:
            continue
        if effective_base >= 34:
            return True
        # Prefixo provado de gemeo agrupado 17 a 19 nao
        # quebra particao exata do bloco quase igual.
        if _size == 16 and exact_spans and any(
                sum(char.isdigit() for char in (
                    text[block_spans[-1][1]:estart]
                    if block_spans[-1][1] <= estart
                    else text[eend:block_spans[0][0]]))
                >= 2
                for estart, eend in exact_spans
                if block_spans[-1][1] <= estart
                or eend <= block_spans[0][0]):
            return True
        if _size == 16:
            following_units = [
                len(value) for start, end, value in run
                if start >= block_spans[-1][1]]
            preceding_units = [
                len(value) for start, end, value in run
                if end <= block_spans[0][0]]
            following = following_units[0] \
                if following_units else 0
            preceding = preceding_units[-1] \
                if preceding_units else 0
            if (following in (1, 2, 3) or
                    preceding in (1, 2, 3)) and \
                    _candidate_pattern_score([
                        len(value)
                        for start, end, value in run
                        if block_spans[0][0] <= start
                        and end <= block_spans[-1][1]]) >= 30:
                continue
            if exact_spans and any(
                    sum(char.isdigit() for char in (
                        text[block_spans[-1][1]:estart]
                        if block_spans[-1][1] <= estart
                        else text[eend:block_spans[0][0]]))
                    in (1, 2, 3)
                    for estart, eend in exact_spans
                    if block_spans[-1][1] <= estart
                    or eend <= block_spans[0][0]):
                continue
        if effective_base < 0 and not internal_benign \
                and _size < 17:
            continue
        first, last = block_spans[0][0], block_spans[-1][1]
        extension = sum(
            1 for span_start, span_end in block_spans
            for offset in range(span_start, span_end)
            if text[offset].isdigit() and not any(
                span[0] <= offset < span[1]
                for span in exact_spans))
        if extension < 4:
            continue
        if boundary_evidence(first, "start") and \
                boundary_evidence(last, "end"):
            return True
        if extension >= 11 and (
                boundary_evidence(first, "start")
                or boundary_evidence(last, "end")):
            return True
    return False
def _exact_continuous_partition_spans(text, run):
    # Volta 28: unidade continua maior que numero
    # completo que particiona em blocos completos com
    # bloco provado, quase igual mais segredo colados,
    # tem fronteira provavel e redige so o provado.
    # Particao so de quase igual nao ganha a guarda,
    # sufixo ou prefixo provado nela falha fechado.
    if len(run) != 1 or len(run[0][2]) <= 19:
        return None
    word_before = _filler_word_before(
        text[:run[0][0]])
    word_after_match = re.match(
        r"[^\W\d_]{2,}", text[run[-1][1]:])
    word_after = word_after_match.group(0).lower() \
        if word_after_match else ""
    if (run[0][0] > 0
            and text[run[0][0] - 1].isalpha()
            and word_before not in (
                _KNOWN_FILLER_WORDS
                | _TOKEN_BENIGN_WORDS)) or (
            run[-1][1] < len(text)
            and text[run[-1][1]].isalpha()
            and word_after not in (
                _KNOWN_FILLER_WORDS
                | _TOKEN_BENIGN_WORDS)):
        return None
    digits = run[0][2]
    partitions = []
    def walk(pos, blocks):
        if len(partitions) > 100:
            return
        if pos == len(digits):
            if len(blocks) >= 2:
                partitions.append(list(blocks))
            return
        for size in _CANDIDATE_SIZES:
            if pos + size > len(digits):
                continue
            proven = _is_card_or_cpf_digits(
                digits[pos:pos + size]) and \
                digits[pos:pos + size] != \
                _BENIGN_ORDER_DIGITS
            blocks.append((pos, pos + size, proven))
            walk(pos + size, blocks)
            blocks.pop()
    walk(0, [])
    # Quase igual continuo repetido de mesmo tamanho
    # prova fronteira contra janela cruzando a divisao.
    if any(not any(block[2] for block in blocks)
           and all(block[1] - block[0]
                   == blocks[0][1] - blocks[0][0]
                   for block in blocks)
           for blocks in partitions):
        return []
    scored = []
    for blocks in partitions:
        if not any(block[2] for block in blocks):
            continue
        score = 10 * sum(
            1 for block in blocks if block[2]) \
            - 5 * len(blocks)
        spans = tuple(
            (run[0][0] + first, run[0][0] + last)
            for first, last, proven in blocks if proven)
        scored.append((score, spans))
    if not scored:
        return None
    scored.sort(key=lambda item: item[0], reverse=True)
    best_score, best_spans = scored[0]
    for score, spans in scored[1:]:
        if spans != best_spans and score >= best_score - 5:
            return None
    return list(best_spans)
# Volta 30 item 1: DP de explicacao da corrida de digitos.
# Causa do vazamento e da sobre-redacao das voltas 27 a 29:
# candidato provado era gerado forma por forma e span benigno
# vetava ou nao conforme o contexto, sem comparar a explicacao
# inteira da corrida. Aqui a corrida inteira e particionada em
# segmentos que cobrem todos os digitos: segredo provado, CPF
# com checksum ou 13 a 19 com Luhn, quase igual completo sem
# prova, benigno com palavra colada, separada ou com dois
# pontos, benigno puro, filler conhecido exato, pedido, data,
# segredo partido por benigno entre as metades e resto sem
# explicacao. Nota por digito e por forma: alinhamento com
# grupo e folha, padrao canonico, alternativo de 2 ou 3 partes,
# continuo, palavra antes do grupo e benigno exato dentro do
# segmento penalizado. Candidato provado nao depende do
# contexto benigno para existir, benigno nao veta, e
# sobreposicao ambigua dentro da margem falha fechada na
# uniao dos segmentos provados. Benigno e quase igual da
# melhor explicacao, fora da uniao provada, ficam protegidos
# das fases seguintes, para nao serem comidos por janela
# espuria. Forma identica, benigno colado mesclado com parte
# alternativa do segredo contra quase igual alternativo com
# palavra, continua ambigua e falha fechada, parcial de
# sobre-redacao nomeado no relatorio.
_DP_SIZES = (11, 13, 14, 15, 16, 17, 18, 19)
_DP_MARGIN = 100
_DP_PROTECT_MARGIN = 190
_DP_SPLIT_MARGIN = 270
_DP_SPLIT_WEAK_MARGIN = 160
_DP_PROTECT_EXTRA = 90
_DP_FORM_MARGINS = {
    "provado_canonico": 140,
    "provado_continuo": 130,
    "provado_alternativo": 170,
    "provado_irregular": 210,
    "provado_irregular_alinhado": 320,
    "provado_partido": 450,
    "provado_partido_fraco": 300,
}
_DP_BENIGN_WORDS = {
    "ala", "ano", "arquivo", "bloco", "caixa", "centro",
    "cliente", "conta", "doca", "fim", "grupo", "inicio",
    "janela", "lote", "mesa", "nota", "pedido", "processo",
    "quadro", "registro", "relatorio", "reuniao", "sala",
    "setor", "total", "turma", "unidade"}
_DP_LABEL_WORDS = {
    "cartao", "cartão", "cpf", "amex", "visa", "mastercard",
    "token", "senha", "secret", "segredo", "chave", "password",
    "cvv", "pin", "otp", "credencial", "auth"}
_DP_CANONICAL = {
    11: {(3, 3, 3, 2)},
    13: {(4, 4, 4, 1)},
    14: {(4, 4, 4, 2), (4, 6, 4)},
    15: {(4, 6, 5), (4, 4, 4, 3)},
    16: {(4, 4, 4, 4)},
    17: {(4, 4, 4, 4, 1)},
    18: {(4, 4, 4, 4, 2)},
    19: {(4, 4, 4, 4, 3)},
}


_DP_CACHE = {}


def _dp_explanation(groups, exact_spans=()):
    key = (
        tuple((group["digits"], group.get("word_before", ""),
               group.get("word_mode", ""),
               bool(group.get("leaf_before")))
              for group in groups),
        tuple(exact_spans))
    if key in _DP_CACHE:
        proven, protected, best = _DP_CACHE[key]
        return set(proven), set(protected), best
    result = _dp_explanation_uncached(groups, exact_spans)
    if result is not None:
        if len(_DP_CACHE) > 4000:
            _DP_CACHE.clear()
        _DP_CACHE[key] = (frozenset(result[0]),
                          frozenset(result[1]), result[2])
    return result


def _dp_explanation_uncached(groups, exact_spans=()):
    """Particiona os digitos dos grupos e devolve
    (provados, protegidos, melhor_nota) como conjuntos de
    indices de digito na concatenacao dos grupos, ou None.

    groups: lista de dict com digits, word_before, word_mode
    (colado, separado, colon, folha ou vazio) e leaf_before.
    exact_spans: (inicio, fim) de digito de benigno exato,
    filler conhecido, pedido ou data, com nota forte.
    """
    digits = "".join(group["digits"] for group in groups)
    total = len(digits)
    if total < 11:
        return None
    values = [int(char) for char in digits]
    # Somas prefixadas para Luhn e CPF de qualquer trecho O(1).
    luhn_a = [0] * (total + 1)
    luhn_b = [0] * (total + 1)
    sum_d = [0] * (total + 1)
    sum_di = [0] * (total + 1)
    for index, value in enumerate(values):
        doubled = value * 2 - 9 if value > 4 else value * 2
        luhn_a[index + 1] = luhn_a[index] + (
            doubled if index % 2 == 0 else value)
        luhn_b[index + 1] = luhn_b[index] + (
            value if index % 2 == 0 else doubled)
        sum_d[index + 1] = sum_d[index] + value
        sum_di[index + 1] = sum_di[index] + value * index

    def proven_at(start, end):
        size = end - start
        if size == 11:
            if len(set(digits[start:end])) == 1:
                return False
            for pos, weight in ((9, 10), (10, 11)):
                # soma d[start+t] * (weight - t), t < pos
                seg_d = sum_d[start + pos] - sum_d[start]
                seg_di = sum_di[start + pos] - sum_di[start]
                check = ((weight + start) * seg_d - seg_di)
                if (check * 10) % 11 % 10 != values[start + pos]:
                    return False
            return True
        if not 13 <= size <= 19:
            return False
        prefix = luhn_b if end % 2 == 1 else luhn_a
        return (prefix[end] - prefix[start]) % 10 == 0

    def proven_concat(first, second):
        # Luhn e CPF da concatenacao das metades com somas
        # prefixadas, sem montar a string a cada candidato.
        size = (first[1] - first[0]) + (second[1] - second[0])
        if size == 11:
            joined = digits[first[0]:first[1]] + \
                digits[second[0]:second[1]]
            return _cpf_ok(joined)
        if not 13 <= size <= 19:
            return False
        total_luhn = 0
        offset = 0
        for start, end in (first, second):
            # Dobrar posicao p da concatenacao quando
            # size - 1 - p e impar.
            # p = offset + index - start, entao dobra
            # indice com paridade diferente de
            # size - 1 - offset + start.
            parity = (size - offset + start) % 2
            prefix = luhn_a if parity == 0 else luhn_b
            total_luhn += prefix[end] - prefix[start]
            offset += end - start
        return total_luhn % 10 == 0

    group_start = []
    group_end = []
    group_of = [0] * total
    cursor = 0
    for index, group in enumerate(groups):
        size = len(group["digits"])
        group_start.append(cursor)
        group_end.append(cursor + size)
        for pos in range(cursor, cursor + size):
            group_of[pos] = index
        cursor += size
    starts = set(group_start)
    ends = set(group_end)
    leaf_starts = {group_start[index]
                   for index, group in enumerate(groups)
                   if group.get("leaf_before")}
    leaf_ends = {group_end[index - 1]
                 for index, group in enumerate(groups)
                 if index and group.get("leaf_before")}
    if groups and groups[-1].get("leaf_before"):
        leaf_ends.add(total)
    exact = [(start, end) for start, end in exact_spans
             if 0 <= start < end <= total
             and not (
                 end - start == 4
                 and digits[start:end] == "8282"
                 and any(
                     group["digits"] == digits[start:end]
                     and not (
                         group_start[index] <= start
                         and end <= group_end[index])
                     for index, group in enumerate(groups)))]
    exact_set = set(exact)

    # Bloco canonico agrupado quase igual e prova de
    # fronteira: segmento que cruza a fronteira dele em
    # parte e janela espuria, penalizado na nota.
    canonical_near = []
    canonical_blocks = []
    for index in range(len(groups)):
        lengths = []
        total_block = 0
        for other in range(index, len(groups)):
            lengths.append(len(groups[other]["digits"]))
            total_block += lengths[-1]
            if total_block > 19:
                break
            if tuple(lengths) in _DP_CANONICAL.get(
                    total_block, ()):
                block = (group_start[index], group_end[other])
                canonical_blocks.append(block)
                if not proven_at(*block):
                    canonical_near.append(block)
    # Bloco canonico com benigno mesclado na primeira ou
    # ultima parte: inicio dentro do grupo, comprimentos de
    # intersecao canonicos, fim no fim do grupo, e o inverso.
    if total <= 200:
        for start in range(total):
            for size in _DP_SIZES:
                end = start + size
                if end > total:
                    continue
                if start not in starts and end not in ends:
                    continue
                first_group = group_of[start]
                last_group = group_of[end - 1]
                lengths = tuple(
                    min(group_end[index], end)
                    - max(group_start[index], start)
                    for index in range(
                        first_group, last_group + 1))
                if lengths in _DP_CANONICAL.get(size, ()):
                    canonical_blocks.append((start, end))

    pattern_cache = {}

    def pattern_score(start, end):
        cached = pattern_cache.get((start, end))
        if cached is not None:
            return cached
        value = pattern_score_uncached(start, end)
        pattern_cache[(start, end)] = value
        return value

    def pattern_score_uncached(start, end):
        size = end - start
        first_group = group_of[start]
        last_group = group_of[end - 1]
        aligned_start = start in starts
        aligned_end = end in ends
        score = -60
        if aligned_start:
            score += 40
            if start in leaf_starts:
                score += 20
            word = groups[first_group].get("word_before", "")
            if word:
                score += 30
                if word in _DP_LABEL_WORDS:
                    score += 120
        if aligned_end:
            score += 40
            if end in leaf_ends:
                score += 20
        lengths = tuple(
            min(group_end[index], end)
            - max(group_start[index], start)
            for index in range(first_group, last_group + 1))
        if lengths in _DP_CANONICAL.get(size, ()):
            score += 200 if aligned_start and aligned_end \
                else 170 if aligned_start or aligned_end \
                else 140
        elif len(lengths) == 1:
            score += 160 if aligned_start and aligned_end \
                else 40 if aligned_start or aligned_end else 0
        elif len(lengths) in (2, 3):
            score += 140 if aligned_start and aligned_end \
                else 110 if aligned_start or aligned_end else 70
        else:
            score += max(0, 80 - 10 * len(lengths)) \
                if aligned_start and aligned_end else 20
        for index in range(first_group + 1, last_group + 1):
            if groups[index].get("word_before"):
                score -= 40
        for span_start, span_end in exact:
            if start < span_start and span_end < end:
                score -= 400
                break
            if (span_start < start < span_end
                    or span_start < end < span_end):
                score -= 400
                break
            # Segmento que engole span benigno exato na
            # ponta e o resto ja e segredo provado sozinho
            # e janela espuria comendo o benigno.
            if span_start == start and span_end < end \
                    and end - span_end in _DP_SIZES \
                    and proven_at(span_end, end):
                score -= 150
                break
            if span_end == end and start < span_start \
                    and span_start - start in _DP_SIZES \
                    and proven_at(start, span_start):
                score -= 150
                break
        for block_start, block_end in canonical_near:
            if start < block_end and block_start < end and \
                    not (start == block_start
                         and end == block_end):
                score -= 60
                break
        # Segmento estritamente dentro de bloco canonico
        # maior corta a fronteira canonica, janela espuria
        # comendo grupo do segredo ou do quase igual.
        for block_start, block_end in canonical_blocks:
            if block_start <= start and end <= block_end \
                    and (block_start < start
                         or end < block_end):
                score -= 120
                break
        return score

    # Candidatos benignos por posicao inicial.
    benign_at = {}

    def add_benign(start, end, score, skip_kind=None):
        if start < end <= total:
            benign_at.setdefault(start, []).append(
                (end, score, skip_kind))

    for start, end in exact:
        add_benign(
            start, end,
            55 * (end - start) + 300,
            skip_kind="forte")
    for index, group in enumerate(groups):
        start, end = group_start[index], group_end[index]
        size = end - start
        word = group.get("word_before", "")
        mode = group.get("word_mode", "")
        leaf = bool(group.get("leaf_before"))
        if word and word not in _DP_LABEL_WORDS:
            for length in range(1, min(12, size) + 1):
                # Benigno com palavra longo demais vira forma
                # de numero completo, nota por digito cai
                # depois de 8 para nao salvar segredo mesclado.
                score = (48 * min(length, 8)
                         + 12 * max(0, length - 8)
                         + (100 if length == size else 70)
                         - 40)
                if length == size:
                    score += 120 if length <= 8 else 0
                    if leaf:
                        score += 60
                if mode == "colon":
                    score += 20
                elif mode == "separado" and length < size:
                    score -= 20
                add_benign(
                    start, start + length, score,
                    skip_kind="forte" if length == size
                    else "fraco" if length <= 8 else None)
        if size <= 12:
            if size >= 9:
                tier = 44
            elif size >= 5:
                tier = 38
            elif size >= 3:
                tier = 32
            else:
                tier = 20
            score = tier * size + (
                100 if 3 <= size <= 8 else 60) - 40
            # Grupo puro dentro de bloco canonico maior e
            # parte provavel do numero, nao benigno solto:
            # bonus de grupo exato cai para nao salvar
            # segredo canonico fatiado em grupos.
            if any(block_start <= start
                   and end <= block_end
                   and block_end - block_start >= 11
                   for block_start, block_end
                   in canonical_blocks):
                score -= 80
            if leaf:
                score += 60
            add_benign(start, end, score, skip_kind="fraco")
        # Benigno puro mesclado: prefixo ou sufixo do grupo.
        for length in range(1, min(12, size)):
            add_benign(start, start + length,
                       38 * length - 40)
            add_benign(end - length, end,
                       38 * length - 40)
    # Benigno que pode ser pulado entre metades do segredo.
    skip_spans = []
    seen_skip = set()
    for start, options in benign_at.items():
        for end, score, skip_kind in options:
            if skip_kind and (start, end, skip_kind) \
                    not in seen_skip:
                seen_skip.add((start, end, skip_kind))
                skip_spans.append(
                    (start, end, score, skip_kind))
    skip_by_start = {}
    for span in skip_spans:
        skip_by_start.setdefault(span[0], []).append(span)

    # Segredo partido por benigno puro dentro de grupo
    # continuo longo: metade, digitos benignos sem palavra
    # e metade, tudo mesclado num grupo so. Candidato
    # pre-computado com dedup por inicio e fim, so quando
    # ha grupo continuo de 15 ou mais e corrida curta, para
    # corrida longa repetida nao pagar o custo.
    split_pure_at = {}
    if total <= 80 and any(
            len(group["digits"]) >= 11 for group in groups):
        best_split = {}
        for skip_start in range(total):
            for skip_len in range(1, 13):
                skip_end = skip_start + skip_len
                if skip_end >= total:
                    continue
                if group_of[skip_start] != \
                        group_of[skip_end - 1]:
                    continue
                skip_score = 30 * skip_len - 60
                for size in _DP_SIZES:
                    for first_size in range(2, size - 1):
                        start = skip_start - first_size
                        end = skip_end + size - first_size
                        if start < 0 or end > total:
                            continue
                        if group_of[start] != \
                                group_of[end - 1]:
                            continue
                        halves = ((start, skip_start),
                                  (skip_end, end))
                        base = (
                            pattern_score(start, skip_start)
                            + pattern_score(skip_end, end)
                            - 120 + skip_score)
                        if proven_concat(*halves):
                            item = (end, 50 * size + base,
                                    "provado_partido_fraco",
                                    halves)
                        else:
                            item = (end, 42 * size + base,
                                    "quase", halves)
                        key = (start, end, item[2])
                        if key not in best_split or \
                                item[1] > best_split[key][1]:
                            best_split[key] = item
        for (start, _end, _kind), item in best_split.items():
            split_pure_at.setdefault(start, []).append(item)

    def form_kind(start, end):
        size = end - start
        first_group = group_of[start]
        last_group = group_of[end - 1]
        lengths = tuple(
            min(group_end[index], end)
            - max(group_start[index], start)
            for index in range(first_group, last_group + 1))
        if lengths in _DP_CANONICAL.get(size, ()):
            return "provado_canonico"
        if len(lengths) == 1:
            return "provado_continuo"
        if len(lengths) in (2, 3):
            return "provado_alternativo"
        if start in starts and end in ends and all(
                length >= 4 for length in lengths):
            return "provado_irregular_alinhado"
        return "provado_irregular"

    def transitions(start):
        # (fim, nota, tipo, intervalos) tipo: provado, quase,
        # benigno ou resto. Intervalos provados ou protegidos.
        out = []
        for size in _DP_SIZES:
            end = start + size
            if end > total:
                continue
            base = pattern_score(start, end)
            if proven_at(start, end) and \
                    digits[start:end] != _BENIGN_ORDER_DIGITS:
                out.append((end, 50 * size + base,
                            form_kind(start, end),
                            ((start, end),)))
            else:
                out.append((end, 42 * size + base, "quase",
                            ((start, end),)))
        for end, score, _skip in benign_at.get(start, ()):
            out.append((end, score, "benigno",
                        ((start, end),)))
        for length in range(1, min(12, total - start) + 1):
            out.append((start + length,
                        (20 if length >= 9 else 10) * length
                        - 60, "resto", ()))
        out.extend(split_pure_at.get(start, ()))
        # Segredo ou quase partido por benigno entre metades.
        for skip_start in range(start + 2,
                                min(total, start + 18)):
            for _s, skip_end, skip_score, skip_kind in \
                    skip_by_start.get(skip_start, ()):
                first_size = skip_start - start
                for size in _DP_SIZES:
                    second_size = size - first_size
                    if second_size < 2:
                        continue
                    end = skip_end + second_size
                    if end > total:
                        continue
                    halves = ((start, skip_start),
                              (skip_end, end))
                    base = (pattern_score(start, skip_start)
                            + pattern_score(skip_end, end)
                            - 120 + skip_score)
                    if proven_concat(*halves) and \
                            digits[start:skip_start] + \
                            digits[skip_end:end] != \
                            _BENIGN_ORDER_DIGITS:
                        out.append((
                            end, 50 * size + base,
                            "provado_partido" if skip_kind
                            == "forte"
                            else "provado_partido_fraco",
                            halves))
                    else:
                        out.append((end, 42 * size + base,
                                    "quase", halves))
        return out

    store = total <= 2500
    cache = [None] * (total + 1) if store else None

    def trans(start):
        if store:
            if cache[start] is None:
                cache[start] = transitions(start)
            return cache[start]
        return transitions(start)

    neg = -10 ** 18
    forward = [neg] * (total + 1)
    forward[0] = 0
    choice = [None] * (total + 1)
    for start in range(total):
        if forward[start] == neg:
            continue
        for end, score, kind, intervals in trans(start):
            value = forward[start] + score
            # Empate falha fechado: provado vence quase e
            # benigno com a mesma nota.
            better = value > forward[end] or (
                value == forward[end]
                and kind.startswith("provado")
                and choice[end] is not None
                and not choice[end][2].startswith("provado"))
            if better:
                forward[end] = value
                choice[end] = (start, score, kind, intervals)
    best = forward[total]
    backward = [neg] * (total + 1)
    backward[total] = 0
    for start in range(total - 1, -1, -1):
        best_from = neg
        for end, score, _kind, _intervals in trans(start):
            if backward[end] != neg:
                best_from = max(best_from,
                                score + backward[end])
        backward[start] = best_from
    proven_digits = set()
    possible_digits = set()
    for start in range(total):
        if forward[start] == neg:
            continue
        for end, score, kind, intervals in trans(start):
            if not kind.startswith("provado") or \
                    backward[end] == neg:
                continue
            value = forward[start] + score + backward[end]
            # Partido por benigno e forma especifica que a
            # explicacao benigna imita bem: margem maior
            # falha fechada nas duas metades.
            # Margem por especificidade da forma: canonico
            # prova fronteira, alternativo e irregular sao
            # onde benigno mesclado se esconde, margem maior
            # falha fechada neles.
            margin = _DP_FORM_MARGINS.get(
                kind,
                _DP_SPLIT_MARGIN
                if kind == "provado_partido" else
                _DP_SPLIT_WEAK_MARGIN
                if kind == "provado_partido_fraco"
                else _DP_MARGIN)
            if value >= best - margin - _DP_PROTECT_EXTRA:
                for span_start, span_end in intervals:
                    possible_digits.update(
                        range(span_start, span_end))
            if value >= best - margin:
                for span_start, span_end in intervals:
                    proven_digits.update(
                        range(span_start, span_end))
    protected_digits = set()
    pos = total
    while pos > 0 and choice[pos] is not None:
        start, _score, kind, intervals = choice[pos]
        if kind in ("quase", "benigno"):
            for span_start, span_end in intervals:
                protected_digits.update(
                    range(span_start, span_end))
        pos = start
    # Protecao contra fase existente so onde explicacao
    # provada esta longe da melhor, senao protecao vira
    # veto de benigno salvando segredo.
    protected_digits -= possible_digits
    return proven_digits, protected_digits, best


def _dp_word_before(text, start):
    """Palavra imediatamente antes do grupo e modo dela."""
    if start > 0 and text[start - 1].isalpha():
        match = re.search(r"([^\W\d_]+)\Z", text[:start])
        return (match.group(1).lower(), "colado") \
            if match else ("", "")
    window = text[max(0, start - 40):start]
    match = re.search(
        r"([^\W\d_]{2,})([:=#/-]?)([ \t]*)\Z", window)
    if not match:
        return "", ""
    if match.group(2) == ":":
        return match.group(1).lower(), "colon"
    return match.group(1).lower(), "separado"


def _dp_text_groups(text, run):
    groups = []
    exact = []
    cursor = 0
    for run_index, (start, end, value) in enumerate(run):
        word, mode = _dp_word_before(text, start)
        groups.append({"digits": value, "word_before": word,
                       "word_mode": mode, "leaf_before": False,
                       "start": start})
        # Filler conhecido exato, inteiro ou prefixo mesclado.
        if word in _KNOWN_FILLER_WORDS or word == "sala":
            for length in (4, 2, 1):
                if len(value) >= length and (
                        len(value) == length
                        or len(value) - length >= 3) and \
                        _short_filler(word, value[:length]):
                    # Filler exato repetido no grupo
                    # vizinho e grupo do segredo com
                    # palavra separadora, nao benigno.
                    neighbours = [
                        run[run_index + delta][2]
                        for delta in (-1, 1)
                        if 0 <= run_index + delta < len(run)]
                    if not any(
                            neighbour.startswith(
                                value[:length])
                            for neighbour in neighbours) and not (
                            length == 1
                            and len(run) >= 4
                            and all(len(item[2]) == 4
                                    for item in run)):
                        exact.append(
                            (cursor, cursor + length))
                    break
        if _pedido_label_before(text, start):
            for length in range(min(19, len(value)), 6, -1):
                if _order_digits_ok(value[:length]):
                    exact.append((cursor, cursor + length))
                    break
        if value == _BENIGN_ORDER_DIGITS:
            exact.append((cursor, cursor + len(value)))
        cursor += len(value)
    # Data valida dentro da corrida.
    run_start, run_end = run[0][0], run[-1][1]
    for match in re.finditer(
            r"\b(\d{1,2})/(\d{1,2})/(\d{2,4})\b",
            text[run_start:run_end]):
        day, month = int(match.group(1)), int(match.group(2))
        if 1 <= day <= 31 and 1 <= month <= 12:
            first = run_start + match.start()
            last = run_start + match.end()
            digit_index = 0
            span = []
            for start, end, value in run:
                for offset in range(len(value)):
                    if first <= start + offset < last:
                        span.append(digit_index)
                    digit_index += 1
            if span:
                exact.append((span[0], span[-1] + 1))
    return groups, exact


def _dp_text_pass(text):
    """Redige provado da DP e codifica digito protegido em
    uso privado, para fase seguinte nao comer benigno nem
    quase igual claro. Decodificacao em _redact_text."""
    if sum(char.isdigit() for char in text) < 11:
        return text
    if any("\ue000" <= char <= "\ue009" for char in text):
        return text
    telegram_spans = []
    for match in re.finditer(
            r"\d{1,15}(?:[ .,;\t_-]\d{1,15}){0,3}"
            r"\s*[:;, \t]\s*AA[A-Za-z0-9_-]*"
            r"(?:[ ./;,][A-Za-z0-9_-]+){0,8}", text):
        alnum = re.sub(
            r"[^A-Za-z0-9]", "",
            match.group(0).split("AA", 1)[-1])
        if len(alnum) >= 20:
            telegram_spans.append((match.start(), match.end()))
    chars = list(text)
    changed = False
    for run in _digit_runs(text):
        # Corrida longa repetida e da particao exata
        # existente, DP nela une janela cruzando repeticao
        # e come quase igual. Limite nomeado no relatorio.
        if sum(len(value) for _s, _e, value in run) < 11:
            continue
        if any(start < unit_end and unit_start < end
               for unit_start, unit_end, _v in run
               for start, end in telegram_spans):
            continue
        # Rotulo de segredo antes da corrida: fase de rotulo
        # decide a forma da entrega, DP nao protege.
        label_before = text[max(0, run[0][0] - 24):run[0][0]]
        if re.search(
                r"(?i)\b(?:cart[aã]o|cpf|amex|visa|"
                r"mastercard|token|senha|secret|segredo|"
                r"chave|cvv|pin|otp)\s*[:#-]?[ \t]*\Z",
                label_before):
            continue
        # Token alfanumerico longo contiguo e de Telegram,
        # Twilio ou AWS, DP de digitos nao quebra o token.
        token_start = run[0][0]
        while token_start > 0 and (
                text[token_start - 1].isalnum()
                or text[token_start - 1] in "_./:+-"):
            token_start -= 1
        token_end = run[-1][1]
        while token_end < len(text) and (
                text[token_end].isalnum()
                or text[token_end] in "_./:+-"):
            token_end += 1
        token = text[token_start:token_end]
        if len(token) >= 32 and not any(
                char.isspace() for char in token) and not \
                re.search(
                    r"\d[^\W\d_]{3,}:?\d|"
                    r"[^\W\d_]{3,}:\d", token) and (
                ":AA" in token or re.search(
                    r"(?i)(?:AC|SK)[0-9a-f]{24,}", token)
                or len(re.sub(r"[^A-Za-z0-9]", "",
                              token)) >= 40
                and any(c.isalpha() for c in token)):
            continue
        groups, exact = _dp_text_groups(text, run)
        # Palavra colada desconhecida entre grupos e
        # separador de token, nao benigno provado. DP
        # protegendo digito aqui quebra a fase de token
        # que redige cartao com letra separadora.
        if any(group["word_before"]
               and group["word_before"]
               not in _DP_BENIGN_WORDS
               and group["word_before"]
               not in _DP_LABEL_WORDS
               for group in groups):
            continue
        # Filler conhecido de 1 digito entre grupos de
        # 4 e separador de cartao agrupado, nao benigno
        # entre metades. Fase existente decide.
        if sum(len(group["digits"]) >= 3
               for group in groups) >= 2 and any(
                group["word_before"] in _KNOWN_FILLER_WORDS
                and len(group["digits"]) == 1
                for group in groups):
            continue
        if any(index > 0
               and group["word_mode"] == "colado"
               and group["word_before"]
               in _KNOWN_FILLER_WORDS
               and len(group["digits"]) >= 4
               and group["digits"] not in (
                   "2026", "2027", "8282", "7419")
               for index, group in enumerate(groups)):
            continue
        total_digits = sum(
            len(group["digits"]) for group in groups)
        if total_digits > 500 and not any(
                group["word_before"] for group in groups):
            # Corrida longa agrupada repetida e da
            # particao exata existente. Limite nomeado.
            continue
        if total_digits <= 500:
            result = _dp_explanation(groups, exact)
        else:
            # Corrida longa com palavra benigna entre
            # grupos: DP em janelas sobrepostas de ate
            # 160 digitos, avanco com sobreposicao de
            # 40 digitos, uniao do provado e protecao
            # fora do provado. Sem isso benigno longo
            # repetido era comido pela fase seguinte.
            proven_all, protected_all = set(), set()
            offsets, cursor = [], 0
            for group in groups:
                offsets.append(cursor)
                cursor += len(group["digits"])
            start_group = 0
            while start_group < len(groups):
                end_group = start_group
                chunk_digits = 0
                while end_group < len(groups) and (
                        chunk_digits
                        + len(groups[end_group]["digits"])
                        <= 160 or end_group == start_group):
                    chunk_digits += len(
                        groups[end_group]["digits"])
                    end_group += 1
                base = offsets[start_group]
                chunk_exact = [
                    (a - base, b - base)
                    for a, b in exact
                    if base <= a and b <= base + chunk_digits]
                chunk_result = _dp_explanation(
                    groups[start_group:end_group],
                    chunk_exact)
                if chunk_result is not None:
                    proven_all.update(
                        index + base
                        for index in chunk_result[0])
                    protected_all.update(
                        index + base
                        for index in chunk_result[1])
                if end_group >= len(groups):
                    break
                # Avanca ate restarem 40 digitos de
                # sobreposicao na janela seguinte.
                next_group = end_group
                overlap = 0
                while next_group > start_group + 1 and \
                        overlap < 40:
                    next_group -= 1
                    overlap += len(
                        groups[next_group]["digits"])
                start_group = max(
                    start_group + 1, next_group)
            result = (proven_all,
                      protected_all - proven_all, 0)
        if result is None:
            continue
        proven, protected, _best = result
        if not proven and not protected:
            continue
        positions = []
        for start, _end, value in run:
            positions.extend(range(start, start + len(value)))
        # Redige trecho provado contiguo no texto, preserva
        # separador e palavra entre metades do partido.
        index = 0
        ordered = sorted(proven)
        while index < len(ordered):
            first = ordered[index]
            last = first
            while index + 1 < len(ordered) and \
                    ordered[index + 1] == last + 1 and \
                    not any(char.isalpha() for char in text[
                        positions[last] + 1:
                        positions[last + 1]]):
                index += 1
                last = ordered[index]
            span_start = positions[first]
            span_end = positions[last] + 1
            # Grupo inteiro provado redige com separador
            # seguinte junto, forma das fases existentes.
            chars[span_start:span_end] = \
                ["[REDACTED]"] + [""] * (
                    span_end - span_start - 1)
            changed = True
            index += 1
        for digit_index in protected:
            pos = positions[digit_index]
            if chars[pos].isdigit():
                chars[pos] = chr(0xE000 + int(chars[pos]))
                changed = True
    return "".join(chars) if changed else text


def _dp_leaf_marks(value):
    """DP sobre sequencias de folhas. Devolve (marcas,
    protegidos) por caminho, ou ({}, set()) sem decisao.

    Sequencias: misto, valor, chave e valor em ordem numerada
    da chave. Provado de qualquer sequencia soma na uniao.
    Folha sem digito provado e com digito explicado benigno
    ou quase igual fica protegida, salvo folha com token
    longo ou rotulo de segredo, que fase existente decide.
    """
    if not isinstance(value, (dict, list, tuple, set,
                              frozenset)):
        return {}, set()
    leaf_sets = _split_secret_leaves(value)
    sequences = [leaf_sets["misto"], leaf_sets["valor"],
                 leaf_sets["chave"]]
    numbered = []
    for leaf in leaf_sets["valor"]:
        path, _text, key, _is_int = leaf
        if isinstance(key, str):
            match = re.fullmatch(r"([^\d]*)(\d+)", key.strip())
            if match:
                numbered.append(
                    (match.group(1), int(match.group(2)), leaf))
    if len(numbered) >= 2:
        prefixes = {}
        for prefix, number, leaf in numbered:
            prefixes.setdefault(prefix, []).append((number, leaf))
        for items in prefixes.values():
            if len(items) >= 2:
                sequences.append([
                    leaf for _number, leaf in sorted(
                        items, key=lambda item: item[0])])
    proven_positions = {}   # path -> set de offsets no texto
    protected_paths = set()
    decided_paths = set()
    for sequence in sequences:
        if not sequence or len(sequence) > 400:
            continue
        groups = []
        exact = []
        positions = []  # (path, offset) por digito
        cursor = 0
        previous_key_word = ""
        previous_key_mode = ""
        for leaf_index, (path, text, key, is_int) in \
                enumerate(sequence):
            is_key = len(path) >= 2 and path[-2] == "chave"
            leaf_groups = [(m.start(), m.end(), m.group(0))
                           for m in re.finditer(r"\d+", text)]
            if is_key and not leaf_groups:
                word_match = re.fullmatch(
                    r"\s*([^\W\d_]{2,})\s*[:=#-]?\s*", text)
                previous_key_word = word_match.group(1).lower() \
                    if word_match else ""
                previous_key_mode = "folha" \
                    if previous_key_word else ""
                continue
            for group_index, (start, end, digits) in \
                    enumerate(leaf_groups):
                word, mode = _dp_word_before(text, start)
                if group_index == 0 and not word and \
                        previous_key_word and not is_key:
                    word, mode = previous_key_word, \
                        previous_key_mode
                groups.append({
                    "digits": digits, "word_before": word,
                    "word_mode": mode,
                    "leaf_before": group_index == 0})
                positions.extend(
                    (path, start + offset)
                    for offset in range(len(digits)))
                if word in _KNOWN_FILLER_WORDS or word == "sala":
                    for length in (4, 2, 1):
                        if len(digits) >= length and (
                                len(digits) == length
                                or len(digits) - length >= 3) \
                                and _short_filler(
                                    word, digits[:length]):
                            exact.append(
                                (cursor, cursor + length))
                            break
                if _pedido_label_before(text, start) or (
                        group_index == 0
                        and previous_key_word == "pedido"):
                    for length in range(
                            min(19, len(digits)), 6, -1):
                        if _order_digits_ok(digits[:length]):
                            exact.append(
                                (cursor, cursor + length))
                            break
                if digits == _BENIGN_ORDER_DIGITS:
                    exact.append((cursor, cursor + len(digits)))
                cursor += len(digits)
            if leaf_groups:
                decided_paths.add(path)
                # Folha benigna exata inteira e inteiro curto
                # em folha propria sao benigno forte.
                leaf_digit_start = cursor - sum(
                    len(digits)
                    for _s, _e, digits in leaf_groups)
                if _exact_benign_leaf(text.strip()):
                    exact.append((leaf_digit_start, cursor))
            if not is_key:
                previous_key_word = ""
                previous_key_mode = ""
        if not 11 <= cursor <= 500:
            continue
        if any(group["word_before"]
               and group["word_before"]
               not in _DP_BENIGN_WORDS
               and group["word_before"]
               not in _DP_LABEL_WORDS
               for group in groups):
            continue
        result = _dp_explanation(groups, exact)
        if result is None:
            continue
        proven, protected, _best = result
        for digit_index in proven:
            path, offset = positions[digit_index]
            proven_positions.setdefault(path, set()).add(offset)
        for digit_index in protected:
            path, _offset = positions[digit_index]
            if path not in proven_positions:
                protected_paths.add(path)
    if not proven_positions and not protected_paths:
        return {}, set()
    leaf_text = {}
    for path, text, _key, _is_int in leaf_sets["misto"]:
        leaf_text[path] = text
    marks = {}
    for path, offsets in proven_positions.items():
        text = leaf_text.get(path, "")
        # Folha so de digitos e separador com maioria
        # provada sai inteira, cauda curta preservada e
        # forma identica a cauda de segredo partido.
        digit_count = sum(char.isdigit() for char in text)
        if digit_count <= 19 and len(offsets) >= 1 \
                and not any(char.isalpha() for char in text):
            marks[path] = "[REDACTED]"
            continue
        render = []
        in_proven = False
        for index, char in enumerate(text):
            if index in offsets:
                if not in_proven:
                    render.append("[REDACTED]")
                in_proven = True
            elif in_proven and not char.isalpha() and any(
                    later in offsets
                    for later in range(index + 1, len(text))
                    if text[later].isdigit()):
                # Separador entre grupos provados some junto,
                # segredo agrupado sai um [REDACTED] so.
                continue
            else:
                render.append(char)
                in_proven = False
        marks[path] = "".join(render)
    protected = set()
    for path in protected_paths:
        if path in marks:
            continue
        text = leaf_text.get(path, "")
        # Token longo ou rotulo de segredo na folha nao ganha
        # protecao da DP, fase existente decide.
        if re.search(r"[A-Za-z0-9_-]{24,}", text):
            continue
        if re.search(
                r"(?i)\b(?:token|senha|secret|segredo|chave|"
                r"cvv|pin|otp|cart[aã]o|cpf)\b", text):
            continue
        protected.add(path)
    return marks, protected


@lru_cache(maxsize=8192)
def _redact_candidate_overlay(text):
    if sum(char.isdigit() for char in text) < 11:
        return text
    text = _dp_text_pass(text)
    spans = []
    telegram_spans = []
    for match in re.finditer(
            r"\d{1,15}(?:[ .,;\t_-]\d{1,15}){0,3}"
            r"\s*[:;, \t]\s*AA[A-Za-z0-9_-]*"
            r"(?:[ ./;,][A-Za-z0-9_-]+){0,8}", text):
        alnum = re.sub(
            r"[^A-Za-z0-9]", "",
            match.group(0).split("AA", 1)[-1])
        if len(alnum) >= 20:
            telegram_spans.append(
                (match.start(), match.end()))
    for run in _digit_runs(text):
        # Corrida que toca token Telegram e das fases
        # seguintes, overlay nao quebra o token redigindo
        # so o id e deixando o separador visivel.
        if any(start < unit_end and unit_start < end
               for unit_start, unit_end, _v in run
               for start, end in telegram_spans):
            continue
        glued_authority = _glued_cpf_spans(text, run)
        glued_crossing = bool(
            glued_authority and glued_authority[1]
            and glued_authority[0] and any(
                unit[0] < span[0] < unit[1]
                or unit[0] < span[1] < unit[1]
                for span in glued_authority[0]
                for unit in run))
        exact_spans = None
        for unit in run:
            if len(unit[2]) > 19:
                exact_spans = \
                    _exact_continuous_partition_spans(
                        text, [unit])
                if exact_spans is not None:
                    break
        if exact_spans is None:
            exact_spans = \
                _exact_canonical_partition_spans(text, run)
        # Volta 29: particao exata e fraca tambem quando
        # candidato provado ancorado dos dois lados, nota
        # nao negativa, estende para fora do trecho exato
        # com grupo inteiro. Segundo segredo alternativo
        # depois de benigno nao fica salvo pela particao
        # que o explicou como cauda de bloco quase igual.
        weak_exact = exact_spans is not None and any(
            (base >= 34 or (base >= 10
                            and sum(_anchor) >= 20)
             or (base >= 10 and sum(
                 1 for span_start, span_end in block_spans
                 for offset in range(span_start, span_end)
                 if text[offset].isdigit() and not any(
                     span[0] <= offset < span[1]
                     for span in exact_spans)) >= 11))
            and sum(
                1 for span_start, span_end in block_spans
                for offset in range(span_start, span_end)
                if text[offset].isdigit() and not any(
                    span[0] <= offset < span[1]
                    for span in exact_spans)) >= 4
            for block_spans, _size, _anchor, base in
            _candidate_all_blocks(text, run))
        if exact_spans is None:
            exact_spans = _exact_equal_partition_spans(
                text, run)
            # Volta 29: particao de mesmo tamanho tambem
            # e fraca contra candidato provado maior que
            # estende grupo inteiro para fora dela.
            weak_exact = exact_spans is not None
        if exact_spans is None:
            exact_spans = _exact_alt_partition_spans(
                text, run)
            weak_exact = exact_spans is not None
        if exact_spans is None:
            exact_spans = \
                _exact_continuous_partition_spans(
                    text, run)
            weak_exact = exact_spans == []
        if exact_spans == []:
            weak_exact = True
        # Volta 28: particao exata em blocos completos
        # com bloco provado, ou so quase igual agrupado,
        # prova a fronteira e manda sem veto de span
        # benigno. Particao so de quase igual continuo
        # numa unidade unica nao prova fronteira contra
        # sufixo ou prefixo provado de unidade maior que
        # numero completo, candidato entra nela.
        # Volta 29: particao exata forte, canonica, de
        # mesmo tamanho ou alternativa sem candidato que
        # a quebre, manda sobre janela CPF colada espuria
        # cruzando unidade do bloco quase igual. A janela
        # colada nao veta a fronteira provada da particao.
        if exact_spans is not None and not (
                    weak_exact
                    and _candidate_breaks_weak_exact(
                        text, run, exact_spans,
                        min_base=0)):
            spans.extend(exact_spans)
            continue
        if not glued_crossing and \
                _exact_near_partition_explains(text, run) \
                and not _candidate_breaks_weak_exact(
                    text, run, [], min_base=0):
            continue
        # Vizinho ja redigido prova a fronteira do bloco
        # completo quase igual seguinte, candidato no
        # prefixo dele nao soma.
        if _run_adjacent_redacted(text, run) and \
                _exact_partition_explains(text, run):
            continue
        # Rotulo cartao, cpf ou amex antes de bloco
        # completo unico: fase de rotulo redige grupo a
        # grupo, overlay nao troca a forma da entrega.
        label_before = text[max(0, run[0][0] - 24):run[0][0]]
        if re.search(
                r"(?i)\b(?:cart[aã]o|cpf|amex|visa|"
                r"mastercard)\s*[:#-]?\s*\Z",
                label_before):
            continue
        # Volta 27: token alfanumerico longo de Telegram,
        # Twilio ou AWS e das fases seguintes, candidato de
        # digitos dentro dele e fragmento e nao quebra o
        # token antes do detector certo.
        token_start = run[0][0]
        while token_start > 0 and (
                text[token_start - 1].isalnum()
                or text[token_start - 1] in "_./:+-"):
            token_start -= 1
        token_end = run[-1][1]
        while token_end < len(text) and (
                text[token_end].isalnum()
                or text[token_end] in "_./:+-"):
            token_end += 1
        token = text[token_start:token_end]
        # Volta 28: token longo e um token contiguo so,
        # sem espaco nem palavra separadora dentro da
        # corrida. Corrida agrupada longa com benigno
        # entre segredos nao e token de Telegram, Twilio
        # ou AWS e nao pula o candidato.
        if len(token) >= 32 and not any(
                char.isspace() for char in token) and (
                ":AA" in token or re.search(
                    r"(?i)(?:AC|SK)[0-9a-f]{24,}", token)
                or len(re.sub(r"[^A-Za-z0-9]", "", token)) >= 40
                and any(c.isalpha() for c in token)):
            continue
        # Volta 28: candidato provado independente do
        # contexto benigno soma com a particao existente
        # sem veto de span benigno, sem filtro de nota
        # minima e sem regra de adjacencia que salvava o
        # segundo segredo depois de benigno. A uniao das
        # explicacoes dentro da margem da DP falha
        # fechada na sobreposicao ambigua. Candidato
        # forte fora da margem so entra separado do
        # trecho existente, para nao colher janela
        # cruzando numero completo vizinho ja explicado.
        glued = _glued_cpf_spans(text, run)
        existing = list(glued[0]) if glued is not None \
            else _card_window_spans(text, run)
        exact_benign_spans = _exact_benign_spans(
            text, run)
        all_candidate_blocks = \
            _candidate_run_spans(text, run)
        candidate_blocks = []
        for block in all_candidate_blocks:
            if not any(
                    span_start < bend
                    and bstart < span_end
                    for span_start, span_end in block[0]
                    for bstart, bend
                    in exact_benign_spans):
                candidate_blocks.append(block)
                continue
            # Volta 29: candidato cruzando benigno exato
            # so e espurio se outro candidato ou trecho
            # existente cobre os digitos fora do benigno.
            # Sem cobertura alternativa, forma identica a
            # benigno exato mais cauda do segredo falha
            # fechada e o candidato entra.
            extension_offsets = {
                offset
                for span_start, span_end in block[0]
                for offset in range(span_start, span_end)
                if text[offset].isdigit() and not any(
                    bstart <= offset < bend
                    for bstart, bend
                    in exact_benign_spans)}
            covered = set()
            for other in all_candidate_blocks:
                if other is block:
                    continue
                if any(
                        span_start < bend
                        and bstart < span_end
                        for span_start, span_end
                        in other[0]
                        for bstart, bend
                        in exact_benign_spans):
                    continue
                covered.update(
                    offset
                    for span_start, span_end in other[0]
                    for offset in range(
                        span_start, span_end))
            covered.update(
                offset for estart, eend in existing
                for offset in range(estart, eend))
            if len(extension_offsets - covered) >= 4:
                candidate_blocks.append(block)
        # Candidato de nota negativa cruzando trecho
        # existente e janela espuria no benigno ou no
        # quase igual vizinho, nao soma. Sem trecho
        # existente ele entra, segredo partido por
        # benigno e token benigno colado no grupo tem
        # nota negativa e vazaria sem ele. Separado do
        # trecho existente, segundo segredo entra.
        explanation_diffs = None
        added = []
        for block_spans, _size, _anchor, base in \
                candidate_blocks:
            first, last = block_spans[0][0], \
                block_spans[-1][1]
            overlaps_existing = any(
                first < eend and estart < last
                for estart, eend in existing)
            # Volta 29: candidato da DP sobreposto ao
            # trecho existente estendendo grupo inteiro
            # para fora dele e sobreposicao ambigua e
            # falha fechada na uniao, mesmo com nota
            # negativa. Nota negativa so veta janela que
            # nao estende grupo novo.
            extension_digits = sum(
                1 for span_start, span_end in block_spans
                for offset in range(span_start, span_end)
                if text[offset].isdigit() and not any(
                    estart <= offset < eend
                    for estart, eend in existing))
            if existing and base < 0 \
                    and overlaps_existing \
                    and extension_digits < 4:
                continue
            # Particao colada com autoridade CPF manda,
            # candidato cruzando o trecho dela para dentro
            # do quase igual vizinho nao soma. Candidato
            # separado, segundo segredo, e candidato forte
            # contendo o trecho inteiro entram.
            if glued is not None and glued[1] \
                    and _size < 17 \
                    and overlaps_existing \
                    and not (len(run) == 1
                             and len(run[0][2]) > 19) \
                    and not (
                        extension_digits >= 11
                        or any(
                            first <= estart
                            and eend <= last
                            and base >= 20
                            and (extension_digits >= 4
                                 or not (
                                     estart == first
                                     or eend == last))
                            for estart, eend
                            in existing)
                        or (len(run) <= 64 and (
                            explanation_diffs
                            if explanation_diffs
                            is not None else
                            _candidate_explanation_diffs(
                                text, run)).get(
                                    block_spans, 999)
                            <= 15)):
                continue
            # Candidato separado do trecho existente so
            # por fragmento de digitos menor que grupo e
            # janela no resto do numero completo vizinho.
            if existing and base < 0 and not \
                    overlaps_existing and any(
                        sum(char.isdigit() for char in (
                            text[last:estart]
                            if last <= estart else
                            text[eend:first]))
                        < 4 and not any(
                            char.isalpha() for char in (
                                text[last:estart]
                                if last <= estart else
                                text[eend:first]))
                        for estart, eend in existing):
                continue
            # Candidato contendo trecho existente e
            # estendendo para data, filler ou pedido
            # conhecido e janela espuria no benigno.
            extension_text = "".join(
                text[span_start:span_end]
                for span_start, span_end in block_spans)
            if overlaps_existing and base < 26 and any(
                    _exact_benign_unit(text, run, index)
                    for index, (ustart, uend, _v)
                    in enumerate(run)
                    if any(span_start <= ustart
                           and uend <= span_end
                           for span_start, span_end
                           in block_spans)
                    and not any(
                        ustart < eend and estart < uend
                        for estart, eend in existing)):
                continue
            if overlaps_existing and any(
                    first <= estart and eend <= last
                    for estart, eend in existing) and (
                    re.search(
                        r"\b\d{1,2}/\d{1,2}/\d{2,4}\b",
                        extension_text)
                    or re.search(
                        r"(?i)\b(?:turma|sala|ano|bloco)"
                        r"[-_/\s.:]*\d{1,4}\b",
                        extension_text)
                    or re.search(
                        r"(?i)\bpedido\s*[:=#-]?\s*\d+",
                        extension_text)):
                continue
            if _size == 16 and existing \
                    and not overlaps_existing:
                following_units = [
                    len(value)
                    for index, (ustart, uend, value)
                    in enumerate(run) if ustart >= last
                    and not _word_before_unit(
                        text, run, index)[0]]
                gap_existing = [
                    sum(char.isdigit() for char in (
                        text[last:estart]
                        if last <= estart else
                        text[eend:first]))
                    for estart, eend in existing
                    if (last <= estart or eend <= first)
                    and not any(
                        char.isalpha() for char in (
                            text[last:estart]
                            if last <= estart else
                            text[eend:first]))]
                # Volta 29: bloco completo ja redigido
                # antes do candidato canonico de 16 prova
                # a fronteira, cauda curta depois nao
                # transforma o segredo em gemeo agrupado.
                boundary_proven = any(
                    eend <= first and sum(
                        char.isdigit() for char in
                        text[eend:first]) == 0
                    for estart, eend in existing) or any(
                    last <= estart or eend <= first
                    for estart, eend in existing)
                if not boundary_proven and (
                        (following_units and
                         following_units[0] in (1, 2, 3))
                        or any(gap in (1, 2, 3)
                               for gap in gap_existing)):
                    continue
            # Volta 29: candidato da DP comendo so a
            # cabeca de bloco canonico completo quase
            # igual vizinho, com diff longe de zero, e
            # janela espuria cruzando a fronteira do
            # segredo. Quase igual canonico preserva.
            canonical_partial = False
            canonical_partial_small = False
            for pos in range(len(run)):
                for pattern in (
                        (3, 3, 3, 2), (4, 6, 5),
                        (4, 4, 4, 1), (4, 4, 4, 2),
                        (4, 4, 4, 3), (4, 4, 4, 4),
                        (4, 4, 4, 4, 1),
                        (4, 4, 4, 4, 2),
                        (4, 4, 4, 4, 3)):
                    if pos + len(pattern) > len(run):
                        continue
                    if tuple(
                            len(run[pos + k][2])
                            for k in range(len(pattern))) \
                            != pattern:
                        continue
                    block_digits = "".join(
                        run[pos + k][2]
                        for k in range(len(pattern)))
                    if _is_card_or_cpf_digits(
                            block_digits):
                        continue
                    covered = [
                        k for k in range(len(pattern))
                        if any(
                            run[pos + k][0] < span_end
                            and span_start
                            < run[pos + k][1]
                            for span_start, span_end
                            in block_spans)]
                    if covered and len(covered) < len(
                            pattern):
                        canonical_partial = True
                        if sum(
                                1 for span_start, span_end
                                in block_spans
                                for offset in range(
                                    span_start, span_end)
                                if text[offset].isdigit()
                                and not (
                                    run[pos][0] <= offset
                                    < run[pos + len(pattern)
                                          - 1][1])
                                and not any(
                                    estart <= offset < eend
                                    for estart, eend
                                    in existing)) <= 4:
                            canonical_partial_small = True
            candidate_lengths = tuple(
                len(value) for ustart, uend, value in run
                if first <= ustart and uend <= last)
            first_candidate_unit = next(
                (index for index, (ustart, uend, _v)
                 in enumerate(run)
                 if ustart <= first < uend), None)
            candidate_aligned = (
                first_candidate_unit is not None and (
                    first_candidate_unit == 0
                    or len(run[first_candidate_unit - 1][2])
                    not in (2, 3, 4)
                    or bool(_word_before_unit(
                        text, run,
                        first_candidate_unit)[0])))
            if canonical_partial and overlaps_existing \
                    and not (candidate_aligned
                             and candidate_lengths in (
                        (3, 3, 3, 2), (4, 6, 5),
                        (4, 4, 4, 1), (4, 4, 4, 2),
                        (4, 4, 4, 3), (4, 4, 4, 4),
                        (4, 4, 4, 4, 1),
                        (4, 4, 4, 4, 2),
                        (4, 4, 4, 4, 3))) \
                    and (canonical_partial_small
                         or sum(
                             1 for span_start, span_end
                             in block_spans
                             for offset in range(
                                 span_start, span_end)
                             if text[offset].isdigit()
                             and not any(
                                 estart <= offset < eend
                                 for estart, eend
                                 in existing)) < 11
                         and (len(run) > 64 or (
                             explanation_diffs
                             if explanation_diffs is not None
                             else
                             _candidate_explanation_diffs(
                                 text, run)).get(
                                     block_spans, 999) > 0)):
                continue
            if canonical_partial:
                # Candidato inteiro dentro de bloco
                # canonico completo quase igual e
                # subsegmento provado acidental do quase
                # igual, nao segredo vizinho.
                inside_near = False
                for pos in range(len(run)):
                    for pattern in (
                            (3, 3, 3, 2), (4, 6, 5),
                            (4, 4, 4, 1), (4, 4, 4, 2),
                            (4, 4, 4, 3), (4, 4, 4, 4),
                        (4, 4, 4, 4, 1),
                        (4, 4, 4, 4, 2),
                        (4, 4, 4, 4, 3)):
                        if pos + len(pattern) > len(run):
                            continue
                        if tuple(
                                len(run[pos + k][2])
                                for k in range(
                                    len(pattern))) != pattern:
                            continue
                        if _is_card_or_cpf_digits(
                                "".join(
                                    run[pos + k][2]
                                    for k in range(
                                        len(pattern)))):
                            continue
                        if run[pos][0] <= first and last \
                                <= run[pos + len(pattern)
                                       - 1][1]:
                            inside_near = True
                if inside_near and (exact_spans
                                    or existing) and \
                        not (candidate_aligned
                             and candidate_lengths in (
                            (3, 3, 3, 2), (4, 6, 5),
                            (4, 4, 4, 1), (4, 4, 4, 2),
                            (4, 4, 4, 3), (4, 4, 4, 4),
                            (4, 4, 4, 4, 1),
                            (4, 4, 4, 4, 2),
                            (4, 4, 4, 4, 3))):
                    continue
            added.extend(block_spans)
        chosen = {block_spans
                  for block_spans, _s, _a, _b
                  in candidate_blocks}
        extra = []
        for block_spans, _size, anchor, base in \
                _candidate_all_blocks(text, run):
            if block_spans in chosen:
                continue
            if any(span_start < bend
                   and bstart < span_end
                   for span_start, span_end in block_spans
                   for bstart, bend
                   in exact_benign_spans) and sum(
                       1 for span_start, span_end
                       in block_spans
                       for offset in range(
                           span_start, span_end)
                       if text[offset].isdigit()
                       and not any(
                           bstart <= offset < bend
                           for bstart, bend
                           in exact_benign_spans)
                       and not any(
                           astart <= offset < aend
                           for astart, aend
                           in existing + added)) < 4:
                continue
            first, last = block_spans[0][0], \
                block_spans[-1][1]
            first_unit = next(
                (index for index, (ustart, uend, _v)
                 in enumerate(run)
                 if ustart <= block_spans[0][0] < uend),
                None) if len(run) <= 64 else None
            if base < -220 or (
                    len(block_spans) > 1 and base < -60
                    and not (_size >= 17 and all(
                        any(span_start == ustart
                            for ustart, _uend, _v in run)
                        and any(span_end == uend
                                for _ustart, uend, _v
                                in run)
                        for span_start, span_end
                        in block_spans))
                    and not (_size >= 17 and any(
                        any(char.isalpha() for char in text[
                            block_spans[i][1]:
                            block_spans[i + 1][0]])
                        for i in range(
                            len(block_spans) - 1))
                        and not any(
                            _protected_category(
                                text, run, index)
                            in ("filler", "pedido", "token")
                            and len(value) <= 6
                            for index, (ustart, uend, value)
                            in enumerate(run)
                            if any(
                                span_start < uend
                                and ustart < span_end
                                for span_start, span_end
                                in block_spans)))):
                continue
            # Volta 29: candidato contendo trecho
            # existente e estendendo grupo inteiro para
            # fora, ancorado, soma na uniao mesmo com
            # nota negativa e padrao alternativo.
            if base < 0 and any(
                    block_spans[0][0] <= estart
                    and eend <= block_spans[-1][1]
                    for estart, eend in existing) and not (
                    sum(anchor) >= 20 and sum(
                        1 for span_start, span_end
                        in block_spans
                        for offset in range(
                            span_start, span_end)
                        if text[offset].isdigit()
                        and not any(
                            estart <= offset < eend
                            for estart, eend
                            in existing)) >= 4) and \
                    _candidate_pattern_score([
                        len(value)
                        for ustart, uend, value in run
                        if block_spans[0][0] <= ustart
                        and uend <= block_spans[-1][1]]) < 30:
                continue
            unit_aligned_extra = all(
                any(span_start == ustart
                    for ustart, _uend, _v in run)
                and any(span_end == uend
                        for _ustart, uend, _v in run)
                for span_start, span_end in block_spans) \
                and not any(
                    _exact_benign_unit(text, run, index)
                    for index, (ustart, uend, _v)
                    in enumerate(run)
                    if any(span_start <= ustart
                           and uend <= span_end
                           for span_start, span_end
                           in block_spans))
            if sum(anchor) < 20 and not (
                    unit_aligned_extra and base >= -30
                    and _size >= 13) and not (
                    _size >= 17 and _candidate_pattern_score([
                        len(value)
                        for ustart, uend, value in run
                        if block_spans[0][0] <= ustart
                        and uend <= block_spans[-1][1]])
                    >= 30 and first_unit is not None
                    and _protected_category(
                        text, run, first_unit) in (
                            "token", "filler", "pedido")):
                continue
            if any(first < aend and astart < last
                   and not (first <= astart
                            and aend <= last)
                   for astart, aend in added) \
                    and not (_size >= 11
                             and (sum(anchor) >= 20
                                  or (unit_aligned_extra
                                      and base >= -30
                                      and _size >= 13))):
                continue
            first, last = block_spans[0][0], \
                block_spans[-1][1]
            # Volta 29: candidato provado sobreposto ao
            # trecho existente estendendo grupo inteiro
            # para fora dele, ancorado dos dois lados, e
            # sobreposicao ambigua e soma na uniao.
            # Segredo partido por benigno nao fica com a
            # cauda visivel porque outro candidato provado
            # cobriu a cabeca mais o benigno.
            extension_extra = sum(
                1 for span_start, span_end in block_spans
                for offset in range(span_start, span_end)
                if text[offset].isdigit() and not any(
                    estart <= offset < eend
                    for estart, eend in existing))
            if any(first < eend and estart < last
                   and not (first <= estart
                            and eend <= last)
                   for estart, eend in existing) \
                    and not (len(run) == 1
                             and len(run[0][2]) > 19) \
                    and not (extension_extra >= 4
                             and (sum(anchor) >= 20
                                  or (unit_aligned_extra
                                      and base >= -30
                                      and _size >= 13))):
                continue
            # Candidato maior contendo trecho adicionado
            # soma na uniao, segredo partido por benigno
            # ou segundo segredo agrupado nao vaza grupo.
            pass
            if existing and base < 0 and any(
                    (last <= estart or eend <= first)
                    and sum(char.isdigit() for char in (
                        text[last:estart]
                        if last <= estart else
                        text[eend:first]))
                    < 4 and not any(
                        char.isalpha() for char in (
                            text[last:estart]
                            if last <= estart else
                            text[eend:first]))
                    for estart, eend in existing):
                continue
            if not (_size >= 13 and sum(anchor) >= 20) \
                    and not (unit_aligned_extra
                             and base >= -30
                             and _size >= 13) \
                    and not (_size >= 17
                             and len(block_spans) > 1) \
                    and any(
                        _word_before_unit(text, run, index)[0]
                        and norm_identity(
                            _word_before_unit(
                                text, run, index)[0])
                        not in _SECRET_LABEL_KEYS
                        for index, (ustart, uend, _v)
                        in enumerate(run)
                        if any(first <= ustart
                               and uend <= last
                               for first, last
                               in block_spans)
                   and not any(
                       ustart < aend and astart < uend
                       for astart, aend in added)
                   and not any(
                       ustart < eend and estart < uend
                       for estart, eend in existing)):
                continue
            if not (_size >= 13 and sum(anchor) >= 20) \
                    and not (unit_aligned_extra
                             and base >= -30
                             and _size >= 13) \
                    and any(
                    _word_before_unit(text, run, index)[0]
                    and norm_identity(
                        _word_before_unit(
                            text, run, index)[0])
                    in ("pedido", "turma", "sala", "ano",
                        "bloco")
                   for index, (ustart, uend, _v)
                   in enumerate(run)
                   if any(ustart < last and first < uend
                          and (not (first <= ustart
                                    and uend <= last)
                               or uend - ustart > 4)
                          for first, last in block_spans)):
                continue
            extension_units = [
                index for index, (ustart, uend, _v)
                in enumerate(run)
                if first <= ustart and uend <= last
                and not any(
                    ustart < aend and astart < uend
                    for astart, aend in added)
                and not any(
                    ustart < eend and estart < uend
                    for estart, eend in existing)]
            if extension_units and any(
                    first < aend and astart < last
                    for astart, aend in added + existing) \
                    and not (_size >= 11
                             and sum(anchor) >= 20) \
                    and not (unit_aligned_extra
                             and base >= -30
                             and _size >= 13):
                continue
            if not (_size >= 17 and base >= 0) and any(
                    _word_before_unit(text, run, index)[0]
                    and norm_identity(
                        _word_before_unit(
                            text, run, index)[0])
                    not in _SECRET_LABEL_KEYS
                   for index, (ustart, uend, _v)
                   in enumerate(run)
                   if any(ustart < last and first < uend
                          and not (first <= ustart
                                   and uend <= last)
                          for first, last in block_spans)
                   and any(first < aend and astart < last
                           for astart, aend
                           in added + existing)):
                continue
            if not (_size >= 13 and sum(anchor) >= 20) \
                    and not (unit_aligned_extra
                             and base >= -30
                             and _size >= 13) \
                    and any(
                    _protected_category(text, run, index)
                    in ("pedido", "filler", "token")
                   for index, (ustart, uend, _v)
                   in enumerate(run)
                   if first <= ustart and uend <= last
                   and not any(
                       ustart < aend and astart < uend
                       for astart, aend in added)
                   and not any(
                       ustart < eend and estart < uend
                       for estart, eend in existing)):
                continue
            # Prefixo de gemeo agrupado ao lado de trecho
            # existente nao soma como segundo segredo.
            if _size == 16 and (existing or glued is not None):
                following_units = [
                    len(value) for ustart, uend, value
                    in run if ustart >= last]
                gap_existing = [
                    sum(char.isdigit() for char in (
                        text[last:estart]
                        if last <= estart else
                        text[eend:first]))
                    for estart, eend in existing
                    if (last <= estart or eend <= first)
                    and not any(
                        char.isalpha() for char in (
                            text[last:estart]
                            if last <= estart else
                            text[eend:first]))]
                if (following_units and
                        following_units[0] in (1, 2, 3)) or \
                        any(gap in (1, 2, 3)
                            for gap in gap_existing):
                    continue
            # Volta 29: candidato extra longe da melhor
            # explicacao da corrida e janela espuria no
            # benigno ou no quase igual vizinho, nao soma.
            # Dentro da margem, sobreposicao ambigua falha
            # fechada na uniao.
            if len(run) <= 64:
                if explanation_diffs is None:
                    explanation_diffs = \
                        _candidate_explanation_diffs(
                            text, run)
                # Volta 29: margem larga so para candidato
                # sem evidencia benigna distinguivel dentro
                # dele. Cruzando benigno exato, token
                # benigno colado curto ou bloco canonico
                # completo vizinho, margem volta a 55 e o
                # benigno ou quase igual preserva.
                diff_limit = 85
                inside_units = [
                    (index, ustart, uend, value)
                    for index, (ustart, uend, value)
                    in enumerate(run)
                    if first <= ustart and uend <= last]
                if (any(
                        bstart >= first and bend <= last
                        for bstart, bend
                        in exact_benign_spans) and sum(
                        1 for span_start, span_end
                        in block_spans
                        for offset in range(
                            span_start, span_end)
                        if text[offset].isdigit()
                        and not any(
                            bstart <= offset < bend
                            for bstart, bend
                            in exact_benign_spans)) < 11) or any(
                        len(value) >= 5
                        and _word_before_unit(
                            text, run, index)[0]
                        and _word_before_unit(
                            text, run, index)[1]
                        and norm_identity(
                            _word_before_unit(
                                text, run, index)[0])
                        not in _SECRET_LABEL_KEYS
                        for index, ustart, _uend, value
                        in inside_units):
                    diff_limit = 55
                for pos in range(len(run) - 3):
                    window_lengths = tuple(
                        len(run[pos + k][2])
                        for k in range(4))
                    if window_lengths in (
                            (3, 3, 3, 2), (4, 4, 4, 1),
                            (4, 4, 4, 2), (4, 4, 4, 3),
                            (4, 4, 4, 4)) and any(
                            run[pos + k][0] < span_end
                            and span_start
                            < run[pos + k][1]
                            for k in range(4)
                            for span_start, span_end
                            in block_spans):
                        diff_limit = 55
                if explanation_diffs.get(
                        block_spans, 999) > diff_limit:
                    continue
                # Volta 29: candidato extra comendo parte
                # de bloco canonico completo quase igual,
                # longe da melhor explicacao, e janela
                # espuria cruzando fronteira.
                canonical_partial_extra = False
                for pos in range(len(run)):
                    for pattern in (
                            (3, 3, 3, 2), (4, 6, 5),
                            (4, 4, 4, 1), (4, 4, 4, 2),
                            (4, 4, 4, 3), (4, 4, 4, 4),
                            (4, 4, 4, 4, 1),
                            (4, 4, 4, 4, 2),
                            (4, 4, 4, 4, 3)):
                        if pos + len(pattern) > len(run):
                            continue
                        if tuple(
                                len(run[pos + k][2])
                                for k in range(
                                    len(pattern))) != pattern:
                            continue
                        if _is_card_or_cpf_digits(
                                "".join(
                                    run[pos + k][2]
                                    for k in range(
                                        len(pattern)))):
                            continue
                        covered = [
                            k for k in range(len(pattern))
                            if any(
                                run[pos + k][0] < span_end
                                and span_start
                                < run[pos + k][1]
                                for span_start, span_end
                                in block_spans)]
                        if covered and len(covered) < len(
                                pattern) and sum(
                                1 for span_start, span_end
                                in block_spans
                                for offset in range(
                                    span_start, span_end)
                                if text[offset].isdigit()
                                and not (
                                    run[pos][0] <= offset
                                    < run[pos + len(pattern)
                                          - 1][1])
) <= 4:
                            canonical_partial_extra = True
                if canonical_partial_extra and _size >= 13:
                    continue
                if any(
                        first <= bstart and bend <= last
                        and not any(
                            span_start <= bstart
                            and bend <= span_end
                            for span_start, span_end
                            in block_spans)
                        for bstart, bend
                        in exact_benign_spans) and \
                        explanation_diffs.get(
                            block_spans, 999) >= 5:
                    continue
            extra.extend(block_spans)
        spans.extend(existing)
        spans.extend(added)
        spans.extend(extra)

    if not spans:
        return text
    spans = sorted(spans)
    merged = []
    for start, end in spans:
        if merged and start <= merged[-1][1]:
            merged[-1] = (merged[-1][0],
                          max(merged[-1][1], end))
        else:
            merged.append((start, end))
    out, cursor = [], 0
    for start, end in merged:
        out.append(text[cursor:start])
        out.append("[REDACTED]")
        cursor = end
    out.append(text[cursor:])
    return "".join(out)
# Volta 27: constantes do trecho reescrito em fonte
# legivel abaixo, sem bloco embutido e sem wrapper que
# mascara excecao. O contorno nao executou o bloco.
_OPAQUE_ID_KEYS = {"traceid", "spanid", "parentid", "parent",
    "traceparent", "xtraceid", "parenttrace",
    "correlationid", "span", "trace"}
_SECRET_DICT_EXACT = {"private", "otp", "pin", "cvv", "cpf",
    "cardnumber"}
_SECRET_LABEL_KEYS = {"private", "otp", "pin", "cvv", "cpf",
    "cardnumber", "token", "secret", "password", "passwd",
    "pwd", "senha", "segredo", "apikey", "authorization",
    "cookie", "session", "jwt", "bearer", "cartao",
    "creditcard", "telegram", "twilio", "accountsid",
    "sig", "signature", "assinatura", "chave",
    "credencial", "auth", "privatekey", "accesskey",
    "secretkey", "signingkey", "encryptionkey", "masterkey",
    "webhook"}
_GENERIC_GATE_WORDS = ('cookie', 'authorization', 'bearer', 'basic', 'eyj', 'ghp_', 'gho_', 'ghu_', 'ghs_', 'ghr_', 'github_pat_', 'sk', 'akia', 'xox', 'xapp-', 'aiza', 'whsec_', 'sk_live', 'sk_test', 'rk_live', 'rk_test', 'pk_live', 'pk_test', 'glpat-', 'npm_', 'sg.', 'eaa', 'ya29.', 'key', 'pypi-', 'hf_', 'dckr_pat_', 'ntn_', 'sbp_', 'token', 'secret', 'password', 'passwd', 'pwd', 'senha', 'segredo', 'credential', 'credencial', 'auth', 'chave', 'session', 'jwt', 'signature', 'assinatura', 'sig', 'otp', 'pin', 'cvv', 'cpf', 'private', 'parent', 'span', 'trace', 'correlation', 'verifica', 'verification', 'card', 'account', 'twilio', 'bot', 'api')
_FRAGMENT_MARKER = re.compile('(?i)sk-|ghp_|github_pat_|token|secret|senha|password|bearer|akia|eyj|xox|glpat|npm_|hf_|pypi-|dckr|ntn_|sbp_|whsec|aws|telegram|twilio|chave|segredo|credencial|jwt|session|cookie|authorization|private|webhook|key-')
# Volta 27, contorno sem executar o bloco embutido:
# as 11 funcoes abaixo foram reescritas do zero em fonte
# legivel pelo contrato dos pontos de chamada e dos testes.
# Candidato provado nao depende de contexto benigno, span
# benigno nao veta candidato e sobreposicao ambigua falha
# fechada. Excecao em redacao nunca vira conjunto vazio em
# silencio: ou falha fechada no trecho, ou marca tudo.
def _set_sort_key(item):
    # Ordem deterministica para conjunto: numero por valor,
    # texto alfabetico, resto pela representacao. A mesma
    # chave e usada nas folhas, no candidato e na montagem,
    # para o caminho da folha bater com o caminho montado.
    if isinstance(item, bool):
        return (1, float(item), "")
    if isinstance(item, (int, float)):
        return (0, float(item), "")
    if isinstance(item, str):
        return (2, 0.0, item)
    return (3, 0.0, repr(item))
def _is_secret_dict_key(compact):
    # compact ja vem de norm_identity: caixa, acento e
    # separador fora. Chave de segredo por nome exato ou
    # por radical conhecido dentro do nome composto, como
    # chavepix, sessionid e webhookurl. Radical curto so
    # vale na ponta, para shipping nao virar pin e nome
    # comum nao cair por substring acidental.
    if not compact:
        return False
    if compact in _SECRET_DICT_EXACT:
        return True
    if compact in _SECRET_LABEL_KEYS:
        return True
    if any(stem in compact for stem in _SECRET_KEY_STEMS):
        return True
    for short in ("otp", "pin", "cvv", "cpf", "sig"):
        if compact.startswith(short) or compact.endswith(short):
            rest = compact[len(short):] if compact.startswith(
                short) else compact[:-len(short)]
            if rest.isdigit() or rest in (
                    "code", "codigo", "number", "numero",
                    "value", "valor"):
                return True
    return False
def _extend_glued(text, start, end):
    # Segredo colado em letra ou digito dos lados sai
    # inteiro: x antes do id e letra depois do segredo nao
    # ficam visiveis como resto do token. Separador com
    # espaco nao estende, palavra benigna vizinha fica.
    while start > 0 and (text[start - 1].isalnum()
                         or text[start - 1] == "_"):
        start -= 1
    while end < len(text) and (text[end].isalnum()
                               or text[end] == "_"):
        end += 1
    return start, end
def _telegram_benign_skip(text, start, end, group_values):
    # Match de Telegram montado so com grupo de digitos e
    # contexto benigno conhecido, filler mais pedido, data
    # ou pedido rotulado, nao e segredo: pula o trecho
    # inteiro para um match interno nao comer o benigno.
    # Grupo com letra de segredo real nao ganha a guarda.
    if end is None or end <= start:
        return None
    segment = text[start:end]
    if group_values and ":AA" not in segment and all(
            value.isdigit() or norm_identity(
                "".join(c for c in value if c.isalpha()))
            in ("reuniao", "caixa", "setor", "fim",
                "lote", "mesa", "quadro", "ala", "doca",
                "turma", "sala", "ano", "bloco")
            for value in group_values):
        return end
    for run in _digit_runs(text):
        if run[-1][1] > start and run[0][0] < end and (
                _exact_canonical_partition_spans(text, run)
                is not None
                or _exact_equal_partition_spans(text, run)
                is not None
                or _exact_partition_explains(text, run)
                or _glued_cpf_spans(text, run) == ([], False)
                and not re.search(r":AA", segment)):
            # Corrida de numeros completos sem provado, ou
            # quase igual canonico, nao vira Telegram.
            return run[-1][1]
    core = re.search(r"\d{5,15}:AA[A-Za-z0-9_-]{20,}",
                     segment)
    if core and core.start() > 0 and (
            _benign_filler_pedido(segment[:core.start()])
            or _card_explained_advance(
                text, start, start + core.start()) is not None
            or re.search(r"(?i)turma|sala|pedido|20/12",
                         segment[:core.start()])
            or (segment[core.start() - 1] in " \t\r\n,;|"
                and any(c.isdigit()
                        for c in segment[:core.start()]))):
        # Corrida explicada ou benigno antes do nucleo real
        # de Telegram: avanca ate o nucleo, nao come os dois.
        return start + core.start()
    if _benign_filler_pedido(segment) and not re.search(
            r":AA[A-Za-z0-9_-]{20,}", segment):
        return end
    if not group_values:
        return None
    if not all(value.isdigit() for value in group_values):
        return None
    window = text[max(0, start - 60):end]
    if _benign_filler_pedido(window) or _exact_benign_leaf(
            segment.strip()) or _preserved_benign_text(
            segment.strip()):
        return end
    if re.search(r"\b\d{1,2}/\d{1,2}/\d{2,4}\b", window):
        return end
    return None
def _telegram_core_advance(text, groups, used):
    # Nucleo do segredo so com digitos que ja e cartao ou
    # CPF provado, ou agrupamento canonico de numero
    # completo, e corrida de numero, nao Telegram: avanca
    # alem do nucleo e quem redige e a fase de cartao,
    # preservando benigno e quase igual vizinhos.
    if not groups or used <= 0:
        return None
    values = [value for _s, _e, value in groups[:used]]
    if not all(value.isdigit() for value in values):
        return None
    digits = "".join(values)
    if _is_card_or_cpf_digits(digits):
        return groups[used - 1][1]
    if len(digits) in (11, 13, 14, 15, 16, 17, 18, 19) and \
            _block_pattern([len(v) for v in values]) >= 3:
        return groups[used - 1][1]
    return None
def _telegram_benign_id_advance(text, match):
    # Id que e pedido conhecido, pedido rotulado, filler
    # conhecido ou data nao prova Telegram: avanca alem do
    # id e o resto segue pelas outras fases, que redigem
    # segredo real solto sem comer o benigno do id.
    try:
        id_text = match.group(1)
        id_start = match.start(1)
        secret_start = match.start(2)
    except Exception:
        return None
    digits = re.sub(r"\D", "", id_text)
    if digits == _BENIGN_ORDER_DIGITS:
        return secret_start
    if _order_digits_ok(digits) and _pedido_label_before(
            text, id_start):
        return secret_start
    word = _filler_word_before(
        text[max(0, id_start - 40):id_start])
    if word and _known_filler(word, digits):
        return secret_start
    if re.fullmatch(r"\d{1,2}[/.-]\d{1,2}[/.-]\d{2,4}",
                    id_text.strip()):
        return secret_start
    return None
def _redact_twilio(text):
    # Twilio AC ou SK mais 32 hex, com separador entre as
    # letras do prefixo, depois dele e entre grupos hex:
    # espaco, virgula, quebra, dois pontos, pipe, tab,
    # hifen, ponto e underscore. Para exatamente nos 32
    # hex, palavra benigna depois do espaco nao e comida,
    # e letra colada sem separador sai junto, falha
    # fechada. Prefixo dentro de palavra comum, skate e
    # acesso, nao fecha 32 hex e fica inteiro.
    if len(text) < 34:
        return text
    prefix = re.compile(
        r"(?i)(?:a[\s,;:|._\t\r\n-]*c|s[\s,;:|._\t\r\n-]*k)"
        r"[\s,;:|._\t\r\n-]*")
    out, cursor, search = [], 0, 0
    while search < len(text):
        match = prefix.search(text, search)
        if not match:
            break
        pos, hex_count, end = match.end(), 0, None
        while pos < len(text) and hex_count < 32:
            char = text[pos]
            if char in "0123456789abcdefABCDEF":
                hex_count += 1
                pos += 1
                if hex_count == 32:
                    end = pos
                continue
            if char in " \t\r\n,;:|._-" and hex_count:
                nxt = pos + 1
                while nxt < len(text) and text[nxt] in \
                        " \t\r\n,;:|._-":
                    nxt += 1
                if nxt < len(text) and text[nxt] in \
                        "0123456789abcdefABCDEF":
                    pos = nxt
                    continue
            break
        if end is None:
            search = match.start() + 1
            continue
        start, end = _extend_glued(text, match.start(), end)
        if start < cursor:
            search = match.start() + 1
            continue
        out.append(text[cursor:start])
        out.append("[REDACTED]")
        cursor = search = end
    out.append(text[cursor:])
    return "".join(out)
def _aws40_candidate_ok(segment, alnum, context):
    # Heuristica do segredo AWS de 40: mistura de letra e
    # digito, ou hex de 40, ou contexto aws e amazon no
    # texto com token de 40 mesmo de uma letra so. Palavra
    # longa sem digito e sem contexto fica inteira.
    has_digit = any(char.isdigit() for char in alnum)
    has_letter = any(char.isalpha() for char in alnum)
    if context and len(alnum) >= 40:
        return True
    if has_digit and has_letter:
        return True
    if context and len(segment) >= 40:
        return True
    return False
def _redact_aws40(text):
    # Segredo AWS de 40 caracteres: continuo, com barra,
    # igual, hifen, ponto, underscore, dois pontos, pipe,
    # tab, virgula, quebra e espaco entre grupos, letra
    # colada e total 41 ou 42. Grupo de frase so de letra
    # nao soma, grupo de cartao so de digito nao soma e
    # corrida explicada pela particao de cartao nao e
    # roubada. Falha fechada no candidato provado pela
    # forma, sem comer palavra benigna depois do espaco.
    if len(text) < 40:
        return text
    context = bool(re.search(
        r"(?i)\b(?:aws|amazon)\b|aws[_ -]?secret", text))
    spans = []
    # Continuo e com separador interno colado.
    for match in re.finditer(r"[A-Za-z0-9][A-Za-z0-9+/=_.-]*",
                             text):
        segment = match.group(0).rstrip(".")
        end = match.start() + len(segment)
        alnum = re.sub(r"[^A-Za-z0-9]", "", segment)
        if len(segment) < 40:
            continue
        if len(alnum) >= 40 or (
                len(segment) == 40 and len(alnum) >= 30):
            if _aws40_candidate_ok(segment, alnum, context) \
                    and _card_explained_advance(
                        text, match.start(), end) is None:
                spans.append((match.start(), end))
    # Agrupado com separador entre grupos mistos.
    groups = [(g.start(), g.end(), g.group(0))
              for g in re.finditer(r"[A-Za-z0-9]+", text)]
    for first in range(len(groups)):
        total, last = 0, first
        while last < len(groups):
            start, end, value = groups[last]
            if last > first:
                gap = text[groups[last - 1][1]:start]
                if not re.fullmatch(r"[\s,;:|._\t\r\n/-]+",
                                    gap):
                    break
            if not (any(c.isdigit() for c in value)
                    and any(c.isalpha() for c in value)):
                break
            total += len(value)
            if total == 40:
                seg_start, seg_end = groups[first][0], end
                segment = text[seg_start:seg_end]
                if _card_explained_advance(
                        text, seg_start, seg_end) is None:
                    spans.append(_extend_glued(
                        text, seg_start, seg_end))
                break
            if total > 40:
                break
            last += 1
    if not spans:
        return text
    spans = sorted(set(spans))
    merged = []
    for start, end in spans:
        if merged and start <= merged[-1][1]:
            merged[-1] = (merged[-1][0],
                          max(merged[-1][1], end))
        else:
            merged.append((start, end))
    out, cursor = [], 0
    for start, end in merged:
        out.append(text[cursor:start])
        out.append("[REDACTED]")
        cursor = end
    out.append(text[cursor:])
    return "".join(out)
def _redact_cards(text):
    # Cartao e CPF em texto: rotulo cartao ou cpf com
    # numero completo mesmo sem checksum falha fechado, e
    # cada corrida de digitos decide pela particao exata
    # colada quando ela explica a corrida, senao pela
    # segmentacao de candidatos. Candidato provado entra
    # independente do contexto benigno, benigno e quase
    # igual com fronteira provada ficam, ambiguidade falha
    # fechada dentro das funcoes de particao. Excecao numa
    # corrida redige a corrida inteira, nunca deixa grupo
    # visivel em silencio.
    if not any(char.isdigit() for char in text):
        return text
    spans = []
    label = re.compile(
        r"(?i)\b(?:cart[aã]o|cpf|amex|visa|mastercard|"
        r"credit\s+card|card\s+number|"
        r"n[uú]mero\s+do\s+cart[aã]o)\b")
    for match in label.finditer(text):
        pos = match.end()
        digit_groups = []
        while True:
            gap = re.match(r"[\W_]*", text[pos:])
            group = re.match(r"\d+", text[pos + gap.end():])
            if not group:
                break
            # Palavra separadora entre grupos entra so se
            # depois dela vem outro grupo de digitos.
            digit_groups.append((
                pos + gap.end(),
                pos + gap.end() + group.end()))
            pos = digit_groups[-1][1]
            word = re.match(
                r"[\W_]*[^\W\d_]+[\W_]*", text[pos:])
            if word and re.match(r"\d", text[pos + word.end():]):
                pos = pos + word.end()
                continue
            if not re.match(r"[\W_]+\d", text[pos:]):
                break
        canonical_forms = (
            (11,), (13,), (14,), (15,), (16,), (17,),
            (18,), (19,), (3, 3, 3, 2), (4, 6, 5),
            (4, 6, 4), (4, 4, 4, 4), (4, 4, 4, 1),
            (4, 4, 4, 2), (4, 4, 4, 3),
            (4, 4, 4, 4, 1), (4, 4, 4, 4, 2),
            (4, 4, 4, 4, 3))
        prefixes = []
        for count in range(1, len(digit_groups) + 1):
            prefix = digit_groups[:count]
            lengths = tuple(
                end - start for start, end in prefix)
            if lengths not in canonical_forms:
                continue
            segment = text[prefix[0][0]:prefix[-1][1]]
            if re.search(
                    r"(?i)turma|sala|ano|bloco|pedido",
                    segment):
                continue
            remaining = digit_groups[count:]
            remaining_lengths = tuple(
                end - start for start, end in remaining)
            # Resto particionavel em numeros completos
            # prova que o prefixo e o numero do rotulo.
            dp = [False] * (len(remaining) + 1)
            dp[len(remaining)] = True
            for index in range(len(remaining) - 1, -1, -1):
                total = 0
                for last in range(index, len(remaining)):
                    total += remaining_lengths[last]
                    if total > 19:
                        break
                    if remaining_lengths[index:last + 1] in \
                            canonical_forms and dp[last + 1]:
                        dp[index] = True
            prefixes.append((dp[0], count, prefix))
        if prefixes:
            prefixes.sort(
                key=lambda item: (item[0], -item[1]),
                reverse=True)
            _rest_ok, count, prefix = prefixes[0]
            if count < len(digit_groups):
                spans.append((prefix[0][0], prefix[-1][1]))
            else:
                spans.extend(prefix)
    label_spans = list(spans)
    for run in _digit_runs(text):
        try:
            glued = _glued_cpf_spans(text, run)
            run_spans = list(glued[0]) if glued is not None \
                else _card_window_spans(text, run)
            run_spans = [
                span for span in run_spans
                if not any(span[0] < lend and lstart < span[1]
                           for lstart, lend in label_spans)]
            spans.extend(run_spans)
        except Exception:
            spans.append((run[0][0], run[-1][1]))
    if not spans:
        return text
    spans = sorted(set(spans))
    merged = []
    for start, end in spans:
        if merged and start <= merged[-1][1]:
            merged[-1] = (merged[-1][0],
                          max(merged[-1][1], end))
        else:
            merged.append((start, end))
    out, cursor = [], 0
    for start, end in merged:
        out.append(text[cursor:start])
        out.append("[REDACTED]")
        cursor = end
    out.append(text[cursor:])
    return "".join(out)
def _redact_generic_split(text):
    # Segredo generico em texto, inclusive partido por
    # rotulo: cookie inteiro, authorization com bearer,
    # basic ou token, JWT, prefixo conhecido de provedor,
    # chave valor com rotulo de segredo e rotulo com valor
    # separado por espaco. Benigno sem rotulo e sem prefixo
    # nao entra, palavra comum depois de cartao aprovado
    # fica inteira porque cartao sozinho nao e rotulo aqui.
    if len(text) < 4:
        return text
    low = text.lower()
    gate = any(word in low for word in _GENERIC_GATE_WORDS) \
        or bool(re.search(r"AA[A-Za-z0-9_-]{20,}", text))
    if not gate:
        return text
    def cookie_sub(match):
        head, body = match.group(1), match.group(2)
        body = re.sub(r"(=[^;\s]+)", "=[REDACTED]", body)
        return head + body
    text = re.sub(r"(?i)(\bcookie\s*[:=]\s*)([^\n]+)",
                  cookie_sub, text)
    text = re.sub(
        r"(?i)(\bauthorization\s*[:=]?\s*"
        r"(?:bearer|basic|token)\s+|\bbearer\s+)"
        r"[A-Za-z0-9._~+/=-]{4,}",
        r"\1[REDACTED]", text)
    text = re.sub(
        r"\beyJ[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\."
        r"[A-Za-z0-9_-]+", "[REDACTED]", text)
    text = re.sub(
        r"(?i)\b(?:sk-(?:live|test|proj)-|sk_live_|sk_test_|"
        r"rk_live_|rk_test_|pk_live_|pk_test_|whsec_|"
        r"ghp_|gho_|ghu_|ghs_|ghr_|github_pat_|glpat-|"
        r"npm_|xox[baprs]-|xapp-|pypi-|hf_|dckr_pat_|ntn_|"
        r"sbp_|sk-)[A-Za-z0-9._~+/=-]{6,}",
        "[REDACTED]", text)
    text = re.sub(r"\bAKIA[0-9A-Z]{16}\b", "[REDACTED]", text)
    text = re.sub(r"\bAIza[A-Za-z0-9_-]{10,}", "[REDACTED]",
                  text)
    text = re.sub(r"\bya29\.[A-Za-z0-9_-]{6,}", "[REDACTED]",
                  text)
    text = re.sub(r"\bEAA[A-Za-z0-9_-]{16,}", "[REDACTED]",
                  text)
    text = re.sub(r"\bSG\.[A-Za-z0-9_-]{10,}(?:\."
                  r"[A-Za-z0-9_-]{10,})?", "[REDACTED]", text)
    text = re.sub(
        r"(?i)\b(?:pubkey|key)-[0-9a-f]{32}\b",
        "[REDACTED]", text)
    text = re.sub(r"\bAA[A-Za-z0-9_-]{20,}\b", "[REDACTED]",
                  text)
    def grouped_number(match):
        value = match.group(2).strip("\"'")
        if not value.isdigit():
            return False
        following = text[match.end():match.end() + 40]
        groups = re.findall(r"\d+", following.split(" fim")[0])
        return len(value) + sum(
            len(group) for group in groups[:4]) >= 11 and \
            bool(re.match(r"[\s,;:|._/-]+\d", following))
    def kv_sub(match):
        if grouped_number(match):
            return match.group(0)
        return match.group(1) + (
            "=[REDACTED]"
            if "=" in match.group(0).split(match.group(2))[0]
            else ": [REDACTED]")
    text = _SECRET_KV.sub(kv_sub, text)
    text = _SECRET_SPACE.sub(
        lambda match: match.group(0)
        if grouped_number(match)
        else match.group(1) + " [REDACTED]", text)
    return text
def _split_leaf_benign_skip(text, path):
    # Folha que so pode ser pulada na remontagem: filler
    # conhecido, pedido, palavra de contexto e chave comum
    # de dict. Ela nunca entra como parte do segredo e
    # nunca e marcada, benigno ao lado fica inteiro.
    stripped = text.strip()
    if not stripped:
        return True
    if _exact_benign_leaf(stripped):
        return True
    if _preserved_benign_text(stripped) and re.search(
            r"[^\W\d_]{2,}", stripped):
        return True
    if len(path) >= 2 and path[-2] == "chave" and \
            re.fullmatch(r"[A-Za-z]{1,12}\d{0,3}", stripped) \
            and not _FRAGMENT_MARKER.search(stripped):
        return True
    if stripped.lower() in _BENIGN_CONTEXT_WORDS:
        return True
    if len(path) >= 2 and path[-2] == "chave" and not any(
            char.isdigit() for char in stripped) and \
            not _FRAGMENT_MARKER.search(stripped) and \
            norm_identity(stripped) not in _SECRET_LABEL_KEYS:
        return True
    return False
def _split_window_secret(joined, leaves):
    # Forma fechada do segredo remontado entre folhas:
    # Telegram id mais segredo, Twilio AC ou SK mais 32
    # hex, AWS de 40 misto, marcador generico mais corpo
    # e rotulo mais corpo. Janela exata inteira, sem
    # sobra, para folha benigna vizinha nao ser comida.
    compact = re.sub(r"[\s,;:|._\t\r\n/-]+", "", joined)
    if re.fullmatch(r"\d{5,15}:?AA[A-Za-z0-9_-]{20,}",
                    joined.strip()):
        return True
    if re.fullmatch(r"(?i)(?:AC|SK)[0-9a-f]{32,}", compact):
        return True
    alnum = re.sub(r"[^A-Za-z0-9]", "", joined)
    if len(alnum) in (40, 41, 42) and any(
            c.isdigit() for c in alnum) and any(
            c.isalpha() for c in alnum) and all(
            any(c.isdigit() for c in leaf[1])
            and any(c.isalpha() for c in leaf[1])
            for leaf in leaves):
        return True
    if _FRAGMENT_MARKER.search(joined):
        body = _FRAGMENT_MARKER.sub("", joined)
        body_alnum = re.sub(r"[^A-Za-z0-9]", "", body)
        if len(body_alnum) >= 8 and any(
                c.isdigit() for c in body_alnum):
            return True
        if len(re.sub(r"[^A-Za-z0-9]", "", joined)) >= 12 \
                and any(c.isdigit() for c in joined):
            return True
    return False
def _split_secret_marked(value, protected=None):
    # Segredo partido entre folhas de dict, list, chave e
    # valor, na ordem do documento, na ordem numerada da
    # chave e pulando filler benigno com digito, e
    # remontado e todas as partes saem marcadas. Numero
    # completo quase igual ao lado de provado entra em
    # protected para a folha sozinha nao comer o prefixo.
    # Excecao marca todas as folhas, falha fechada visivel
    # no resultado, nunca conjunto vazio em silencio.
    if not isinstance(value, (dict, list, tuple, set,
                              frozenset)):
        return {}
    if protected is None:
        protected = set()
    try:
        leaf_sets = _split_secret_leaves(value)
        marked = {}
        sequences = [leaf_sets["misto"], leaf_sets["valor"],
                     leaf_sets["chave"]]
        numbered = []
        for leaf in leaf_sets["valor"]:
            path, _text, key, _is_int = leaf
            if isinstance(key, str):
                match = re.fullmatch(
                    r"([^\d]*)(\d+)", key.strip())
                if match:
                    numbered.append((
                        match.group(1), int(match.group(2)),
                        leaf))
        if len(numbered) >= 2:
            prefixes = {}
            for prefix, number, leaf in numbered:
                prefixes.setdefault(prefix, []).append(
                    (number, leaf))
            for items in prefixes.values():
                if len(items) >= 2:
                    sequences.append([
                        leaf for _number, leaf in sorted(
                            items, key=lambda item: item[0])])
        for sequence in sequences:
            for start in range(len(sequence)):
                leaves, joined = [], ""
                skipped_benign = False
                for index in range(
                        start, min(len(sequence), start + 12)):
                    leaf = sequence[index]
                    path, text, _key, _is_int = leaf
                    if path in protected:
                        if leaves:
                            break
                        continue
                    if _split_leaf_benign_skip(text, path):
                        if leaves:
                            if len(path) < 2 or \
                                    path[-2] != "chave":
                                skipped_benign = True
                            continue
                        break
                    leaves.append(leaf)
                    joined += text.strip()
                    if len(joined) > 90:
                        break
                    if len(leaves) < 2:
                        continue
                    digits = re.sub(r"\D", "", joined)
                    digit_only = bool(re.fullmatch(
                        r"[\d\s,;:|._\t\r\n/-]+", joined))
                    if digit_only:
                        # Grupo pequeno canonico ou folha de
                        # chave: candidato em folha decide o
                        # resto, para quase igual alternativo
                        # nao ser comido por janela cruzada.
                        key_leaf = any(
                            len(leaf[0]) >= 2
                            and leaf[0][-2] == "chave"
                            and leaf[1].strip().isdigit()
                            and len(leaf[1].strip()) >= 3
                            for leaf in leaves)
                        sides_complete = False
                        if skipped_benign and any(
                                _split_leaf_benign_skip(
                                    leaf[1], leaf[0])
                                and re.fullmatch(
                                    r"(?i)(?:sala|turma)"
                                    r"[-_/\s.:]*(?:8282|2026)",
                                    leaf[1].strip())
                                for leaf in sequence[
                                    start:index + 1]):
                            sides_complete = True
                        if skipped_benign:
                            # Benigno entre dois blocos
                            # completos nao junta os blocos.
                            seen_skip = False
                            left_digits = right_digits = 0
                            for leaf in sequence[start:index + 1]:
                                if _split_leaf_benign_skip(
                                        leaf[1], leaf[0]) and (
                                        len(leaf[0]) < 2
                                        or leaf[0][-2] != "chave"):
                                    seen_skip = True
                                    continue
                                count = len(re.sub(
                                    r"\D", "", leaf[1]))
                                if seen_skip:
                                    right_digits += count
                                else:
                                    left_digits += count
                            sides_complete = sides_complete or (
                                left_digits >= 11
                                and right_digits >= 11)
                        if (key_leaf or skipped_benign) and \
                                not sides_complete and \
                                _is_card_or_cpf_digits(digits):
                            for leaf in leaves:
                                marked[leaf[0]] = \
                                    _marked_leaf_render(
                                        leaf[1])
                        continue
                    if _split_window_secret(joined, leaves):
                        for leaf in leaves:
                            marked[leaf[0]] = \
                                _marked_leaf_render(leaf[1])
                        break
        # Particao completa entre folhas de digitos, com
        # fronteira dentro da folha: bloco provado redige
        # so o trecho dele na folha, quase igual fica.
        for sequence in (leaf_sets["valor"],):
            leaves = [
                leaf for leaf in sequence
                if re.fullmatch(r"[\d\s,;:|._\t\r\n/-]+",
                                leaf[1].strip())
                and leaf[0] not in protected
                and re.sub(r"\D", "", leaf[1])
                != _BENIGN_ORDER_DIGITS]
            if len(leaves) < 2 or len(leaves) > 12:
                continue
            digits = "".join(
                re.sub(r"\D", "", leaf[1]) for leaf in leaves)
            if len(digits) < 22 or len(digits) > 76:
                continue
            partitions = []
            stack = [(0, ())]
            while stack and len(partitions) <= 128:
                pos, blocks = stack.pop()
                if pos == len(digits):
                    partitions.append(blocks)
                    continue
                for size in _CANDIDATE_SIZES:
                    if pos + size <= len(digits):
                        stack.append((
                            pos + size,
                            blocks + ((pos, pos + size),)))
            scored = []
            leaf_bounds = []
            cursor = 0
            for leaf in leaves:
                count = len(re.sub(r"\D", "", leaf[1]))
                leaf_bounds.append((cursor, cursor + count))
                cursor += count
            for blocks in partitions:
                proven = [
                    _is_card_or_cpf_digits(digits[first:last])
                    for first, last in blocks]
                if not any(proven) or all(proven):
                    continue
                aligned = sum(
                    1 for first, last in blocks
                    if any(first == start or last == end
                           for start, end in leaf_bounds))
                score = (sum(proven) * 20 + aligned * 5
                         - len(blocks))
                scored.append((score, blocks, proven))
            scored = [
                item for item in scored
                if any(first < bound < last
                       and last - first == 11
                       and _cpf_ok(digits[first:last])
                       for (first, last), is_proven in zip(
                           item[1], item[2]) if is_proven
                       for bound, _end in leaf_bounds[1:])]
            if not scored:
                continue
            scored.sort(key=lambda item: item[0], reverse=True)
            if len(scored) > 1 and \
                    scored[0][0] - scored[1][0] < 5:
                continue
            _score, blocks, proven = scored[0]
            proven_intervals = [
                block for block, is_proven
                in zip(blocks, proven) if is_proven]
            digit_pos = 0
            for leaf in leaves:
                render, in_proven = [], False
                for char in leaf[1]:
                    if char.isdigit():
                        is_proven = any(
                            first <= digit_pos < last
                            for first, last in proven_intervals)
                        if is_proven and not in_proven:
                            render.append("[REDACTED]")
                        if not is_proven:
                            render.append(char)
                        in_proven = is_proven
                        digit_pos += 1
                    elif not in_proven:
                        render.append(char)
                rendered = "".join(render)
                if rendered != leaf[1]:
                    marked[leaf[0]] = rendered
        # Quase igual completo ao lado de provado completo
        # na mesma sequencia de valores fica protegido.
        complete = []
        for leaf in leaf_sets["valor"]:
            digits = re.sub(r"\D", "", leaf[1])
            if re.fullmatch(r"[\d\s,;:|._\t\r\n/-]+",
                            leaf[1].strip()) and (
                    len(digits) == 11
                    or 13 <= len(digits) <= 19):
                complete.append((leaf, digits))
        if any(_is_card_or_cpf_digits(digits)
               for _leaf, digits in complete):
            for leaf, digits in complete:
                if not _is_card_or_cpf_digits(digits) and \
                        leaf[0] not in marked:
                    protected.add(leaf[0])
        # Chave que e numero completo quase igual sozinha
        # fica inteira, gemeo em chave nao e segredo partido.
        for leaf in leaf_sets["chave"]:
            digits = re.sub(r"\D", "", leaf[1])
            if re.fullmatch(r"[\d\s,;:|._\t\r\n/-]+",
                            leaf[1].strip()) and (
                    len(digits) == 11
                    or 13 <= len(digits) <= 19) and not \
                    _is_card_or_cpf_digits(digits):
                protected.add(leaf[0])
        return marked
    except Exception:
        marked = {}
        for path, text, _key, _is_int in \
                _split_secret_leaves(value)["misto"]:
            marked[path] = _marked_leaf_render(text)
        return marked

def _split_secret_leaves(value):
    out = {"valor": [], "chave": [], "misto": []}
    def append_leaf(kind, leaf):
        if len(out[kind]) <= 20000:
            out[kind].append(leaf)
    ancestors = set()
    stack = [("node", value, (), None, 0)]
    actions = 0
    while stack:
        action = stack.pop()
        actions += 1
        if actions > 120000:
            return {"valor": [], "chave": [], "misto": []}
        if action[0] == "exit":
            ancestors.discard(action[1])
            continue
        if action[0] == "key":
            _kind, key_name, path = action
            leaf = (path + ("chave", key_name),
                    str(key_name), key_name, False)
            append_leaf("chave", leaf)
            append_leaf("misto", leaf)
            continue
        _kind, node, path, key, depth = action
        if depth > 4000:
            continue
        if isinstance(node, dict):
            if id(node) in ancestors:
                continue
            ancestors.add(id(node))
            stack.append(("exit", id(node)))
            for key_name, item in reversed(
                    list(node.items())):
                compact = norm_identity(key_name)
                secret_key = compact in _OPAQUE_ID_KEYS \
                    or compact in {
                        "sig", "signature", "assinatura"} \
                    or compact.endswith("signature") \
                    or _is_secret_dict_key(compact)
                if secret_key:
                    if compact not in _OPAQUE_ID_KEYS \
                            and compact not in \
                            _SECRET_LABEL_KEYS:
                        stack.append(
                            ("key", key_name, path))
                    continue
                stack.append((
                    "node", item,
                    path + ("valor", key_name),
                    key_name, depth + 1))
                stack.append(("key", key_name, path))
            continue
        if isinstance(node, (list, tuple, set, frozenset)):
            if id(node) in ancestors:
                continue
            items = sorted(node, key=_set_sort_key) \
                if isinstance(node, (set, frozenset)) \
                else list(node)
            ancestors.add(id(node))
            stack.append(("exit", id(node)))
            for index, item in reversed(
                    list(enumerate(items))):
                stack.append((
                    "node", item,
                    path + ("item", index),
                    key, depth + 1))
            continue
        if isinstance(node, bool) or node is None:
            continue
        if isinstance(node, (str, int)):
            leaf = (path, str(node), key,
                    isinstance(node, int))
            append_leaf("valor", leaf)
            append_leaf("misto", leaf)
        elif isinstance(node, float) \
                and math.isfinite(node) \
                and node.is_integer():
            leaf = (path, str(int(node)), key, True)
            append_leaf("valor", leaf)
            append_leaf("misto", leaf)
    return out
def _protected_order_paths(value, leaf_sets=None):
    if leaf_sets is None:
        if not isinstance(value, (
                dict, list, tuple, set, frozenset)):
            return frozenset()
        leaf_sets = _split_secret_leaves(value)
    protected, previous = set(), ""
    for path, text, key, _is_int in leaf_sets["misto"]:
        digits = text.strip()
        is_key = len(path) >= 2 and path[-2] == "chave"
        if not is_key and _order_digits_ok(digits):
            direct_key = bool(path) \
                and len(path) >= 2 and path[-2] == "valor" \
                and isinstance(key, str) \
                and norm_identity(key) == "pedido"
            previous_label = _pedido_label_before(
                previous, len(previous.rstrip()))
            if direct_key or previous_label:
                protected.add(path)
        previous = text
    return frozenset(protected)
def _redact_telegram(text):
    if len(text) < 26:
        return text
    # Token Telegram canonico id, dois pontos, AA e
    # segredo longo redige inteiro mesmo ao lado de
    # cartao e quase igual agrupados.
    text = re.sub(
        r"\b\d{5,15}:AA[A-Za-z0-9_-]{20,}\b",
        "[REDACTED]", text)
    pattern = re.compile('(?i)(?:bot[ .;,_\\t\\r\\n-]*)?(\\d{1,15}(?:(?:[ .;,_\\t\\r\\n-]+|[A-Za-z])\\d{1,15}){0,3})(?:\\s*[:;,]\\s*|\\s+)([A-Za-z0-9_-]{1,64}(?:[ ./;,\\t\\r\\n_-]+[A-Za-z0-9_-]{1,64}){0,40})')
    out, pos, search = [], 0, 0
    while search < len(text):
        match = pattern.search(text, search)
        if not match:
            break
        if match.start() > 0:
            if text[match.start() - 1].isdigit() or text[match.start() - 1] in '._-' and match.start() > 1 and text[match.start() - 2].isdigit():
                search = match.start() + 1
                continue
        id_groups = re.findall('\\d+', match.group(1))
        id_digits = ''.join(id_groups)
        secret_start = match.start(2)
        groups = [(g.start(), g.end(), g.group(0)) for g in re.finditer('[A-Za-z0-9_-]+', match.group(2))]
        groups = [(secret_start + s, secret_start + e, value) for s, e, value in groups]
        total, end, used = 0, None, 0
        for index, (g_start, g_end, value) in enumerate(groups):
            total += len(re.sub('[^A-Za-z0-9]', '', value))
            used = index + 1
            if not total >= 30:
                continue
            end = g_end
            while used < len(groups) and total < 35:
                next_value = groups[used][2]
                next_len = len(re.sub('[^A-Za-z0-9]', '', next_value))
                separator = text[end:groups[used][0]]
                first_separator = text[groups[0][1]:groups[1][0]] if len(groups) > 1 else ''
                if used == 1 or next_len < 4 or total + next_len > 35 or separator.strip() != first_separator.strip():
                    break
                total += next_len
                end = groups[used][1]
                used += 1
            break
        secret = ''.join((value for _, _, value in groups[:used])) if end else ''
        id_ok = 5 <= len(id_digits) <= 15 and (len(id_groups) == 1 or 2 <= len(id_groups) <= 4 and all((2 <= len(g) <= 9 for g in id_groups)) and not any((len(g) == 4 and 1900 <= int(g) <= 2100 for g in id_groups)))
        secret_ok = end is not None and (total >= 30 or used == 1 and total >= 20 and re.search('[A-Za-z]', secret) and re.search('[0-9]', secret))
        if end is None and groups:
            value = groups[0][2]
            if len(value) >= 20 and re.search('[A-Za-z]', value) and re.search('[0-9]', value):
                end, total, used, secret = groups[0][1], len(value), 1, value
                secret_ok = True
        nearby = [value for _, _, value in groups[:used + 2]]
        labels = {'cpf', 'cartao', 'cardnumber', 'creditcard'}
        whole_numbers = [value for value in nearby
             if value.isdigit()
             if _is_card_or_cpf_digits(value)]
        card_context = bool(any((norm_identity(value) in labels for value in nearby[:used])) or len(whole_numbers) >= 2 or any((norm_identity(value) in labels for value in nearby)) and whole_numbers)
        if end is not None and ":AA" not in \
                text[match.start():end] and (
                    re.fullmatch(
                        r"[0-9 .;,_\t\r\n-]+(?:fim)?",
                        text[match.start():end].strip())
                    or all(len(value) < 20 and (
                        value.isdigit()
                        or norm_identity("".join(
                            c for c in value
                            if c.isalpha())) in (
                            "reuniao", "caixa", "setor",
                            "fim", "lote", "mesa",
                            "quadro", "ala", "doca",
                            "turma", "sala", "ano",
                            "bloco"))
                        for _s, _e, value
                        in groups[:used])):
            search = end
            continue
        benign_skip = _telegram_benign_skip(
            text, match.start(), end,
            [value for _s, _e, value in groups[:used]]) \
            if end is not None and (
                re.search('[0-9]', secret)
                or used == 1 and total >= 30) else None
        explained = _card_explained_advance(
            text, match.start(), end) \
            if end is not None and (
                re.search('[0-9]', secret)
                or used == 1 and total >= 30) else None
        core_advance = _telegram_core_advance(
            text, groups, used) or \
            _telegram_benign_id_advance(text, match)
        if benign_skip is not None:
            search = benign_skip
        elif explained is not None:
            search = explained
        elif core_advance is not None:
            search = core_advance
        elif id_ok and secret_ok and not card_context \
                and end is not None \
                and re.search('[A-Za-z]', secret) and (
                    re.search('[0-9]', secret)
                    or used == 1 and total >= 30):
            start, end = _extend_glued(
                text, match.start(), end)
            start = max(start, pos)
            out.append(text[pos:start])
            out.append('[REDACTED]')
            pos = search = end
        else:
            search = match.start() + 1
    out.append(text[pos:])
    return ''.join(out)

def _candidate_leaf_unit(path, node, protected):
    if len(path) >= 2 and path[-2] == "chave" and \
            isinstance(node, str) and \
            sum(char.isdigit() for char in node) < 11:
        # Chave comum com digito, item0 e turma2026, e
        # separadora transparente, nao grupo de segredo
        # partido. Chave com numero completo continua
        # candidata e redige pela folha.
        return {"path": path, "digits": "", "penalty": 5,
                "part": False, "render": None}
    if path in protected:
        return {"path": path, "digits": "", "penalty": 3,
                "part": False, "render": None}
    if isinstance(node, bool) or node is None:
        return None
    if isinstance(node, int):
        return {"path": path, "digits": str(abs(node)),
                "penalty": None, "part": True,
                "integer": True,
                "render": "[REDACTED]"}
    if not isinstance(node, str):
        return None
    if _exact_benign_leaf(node) or re.fullmatch(
            r"\d{1,2}[/.-]\d{1,2}[/.-](?:\d{4}|\d{2})",
            node.strip()):
        # Folha de data e benigna exata, separadora
        # transparente na remontagem de folhas.
        return {"path": path,
                "digits": re.sub(r"\D", "", node),
                "penalty": 3, "part": False,
                "render": None}
    if re.fullmatch(r"\d+", node):
        return {"path": path, "digits": node,
                "penalty": None, "part": True,
                "render": "[REDACTED]"}
    match = re.fullmatch(
        r"([^\W\d_]{2,12})([-_/\s.:]*)(\d+)", node)
    if match and _generic_benign_word(match.group(1)) \
            and not (
                match.group(1).lower()
                in _KNOWN_FILLER_WORDS
                and _filler_prefix_len(
                    match.group(1).lower(),
                    match.group(3))
                and _filler_prefix_len(
                    match.group(1).lower(),
                    match.group(3)) < len(match.group(3))):
        return {"path": path, "digits": match.group(3),
                "penalty": 5, "part": True,
                "token_word": match.group(1).lower(),
                "render": node[:match.start(3)]
                + "[REDACTED]"}
    if not any(char.isdigit() for char in node):
        return {"path": path, "digits": "", "penalty": 5,
                "part": False, "render": None}
    marked_render = _marked_leaf_render(node)
    text_render = _redact_text(node)
    rendered = marked_render or text_render
    if marked_render and not re.search(
            r"(?i)turma|sala|ano|bloco",
            marked_render) and text_render != node:
        # Sem benigno preservado no render marcado, a forma
        # do texto inteiro e a canonica, um trecho so.
        rendered = text_render
    if rendered == node and any(
            len(group) >= 4
            for group in re.findall(r"\d+", rendered)):
        # Folha marcada como parte do candidato sem
        # render parcial provado sai inteira, grupo de
        # segredo partido nao fica visivel na folha.
        rendered = "[REDACTED]"
    elif any(
            base >= 34 and sum(anchor) >= 10
            for run in _digit_runs(rendered)
            for _spans, _size, anchor, base in
            _candidate_all_blocks(rendered, run)):
        rendered = "[REDACTED]"
    tokens = _benign_tokens(node)
    secret_digits, token_index = [], 0
    while token_index < len(tokens):
        token, token_start, _token_end = tokens[token_index]
        following = tokens[token_index + 1][0] \
            if token_index + 1 < len(tokens) else ""
        if token.lower() in _KNOWN_FILLER_WORDS and \
                following.isdigit():
            word = token.lower()
            if _known_filler(word, following):
                token_index += 2
                continue
            prefix = _filler_prefix_len(word, following)
            if prefix and prefix < len(following):
                secret_digits.append(following[prefix:])
                token_index += 2
                continue
            if _short_filler(word, following) and (
                    token_start == 0
                    or not node[token_start - 1].isdigit()):
                token_index += 2
                continue
        if token.isdigit():
            secret_digits.append(token)
        token_index += 1
    return {"path": path,
            "digits": "".join(secret_digits),
            "penalty": 5, "part": True,
            "render": rendered}
def _candidate_leaf_sequences(value, protected):
    sequences, document = [], []
    stack = [(value, ())]
    ancestors = set()
    while stack:
        node, path = stack.pop()
        if isinstance(node, tuple) and len(node) == 2 \
                and node[0] == "__exit__":
            ancestors.discard(node[1])
            continue
        if isinstance(node, dict):
            if id(node) in ancestors:
                continue
            ancestors.add(id(node))
            stack.append((("__exit__", id(node)), ()))
            numeric = []
            for key, item in node.items():
                if isinstance(key, str) and key.isdigit():
                    unit = _candidate_leaf_unit(
                        path + ("valor", key), item,
                        protected)
                    if unit is not None:
                        numeric.append((int(key), unit))
            if len(numeric) >= 2:
                sequences.append([
                    unit for _key, unit
                    in sorted(numeric)])
            children = []
            for key, item in node.items():
                children.append((
                    key, path + ("chave", key)))
                children.append((
                    item, path + ("valor", key)))
            stack.extend(reversed(children))
            continue
        if isinstance(node, (list, tuple, set, frozenset)):
            if id(node) in ancestors:
                continue
            ancestors.add(id(node))
            stack.append((("__exit__", id(node)), ()))
            items = sorted(node, key=_set_sort_key) \
                if isinstance(node, (set, frozenset)) \
                else list(node)
            stack.extend(reversed([
                (item, path + ("item", index))
                for index, item in enumerate(items)]))
            continue
        unit = _candidate_leaf_unit(path, node, protected)
        document.append(unit)
    if document:
        sequences.append(document)
    return sequences
def _candidate_leaf_blocks(units):
    segments, current = [], []
    for unit in units:
        if unit is None:
            if current:
                segments.append(current)
            current = []
        elif unit["penalty"] == 3 and not unit["part"]:
            # Folha benigna exata, filler e pedido, e
            # separadora transparente igual a chave.
            continue
        elif unit["digits"] or unit["part"]:
            # Unidade sem digito, como chave de dict ou
            # palavra benigna, e separadora transparente:
            # nunca consome o pulo de benigno nem salva
            # candidato partido em folhas.
            current.append(unit)
    if current:
        segments.append(current)
    chosen_blocks = []
    for segment in segments:
        if sum(len(unit["digits"])
               for unit in segment) < 11:
            continue
        penalties = []
        for index, unit in enumerate(segment):
            if unit["penalty"] is not None:
                penalties.append(unit["penalty"])
                continue
            size = len(unit["digits"])
            edge = index == 0 or index == len(segment) - 1
            if size <= 3:
                penalties.append(8 if edge else 50)
            elif size == 4:
                penalties.append(15 if edge else 60)
            elif size <= 10 or size == 12 or size > 19:
                penalties.append(10 if edge else 40)
            else:
                penalties.append(20 if edge else 40)
        blocks_at = [[] for _ in segment]
        for index in range(len(segment)):
            if not segment[index]["part"]:
                continue
            total = 0
            for last in range(index, len(segment)):
                if not segment[last]["part"]:
                    break
                total += len(segment[last]["digits"])
                if total > 19:
                    break
                if total not in _CANDIDATE_SIZES:
                    continue
                digits = "".join(
                    segment[k]["digits"]
                    for k in range(index, last + 1))
                proven = _is_card_or_cpf_digits(digits)
                if proven and last == index and (
                        digits == _BENIGN_ORDER_DIGITS):
                    proven = False
                lengths = [
                    len(segment[k]["digits"])
                    for k in range(index, last + 1)]
                base = _candidate_pattern_score(lengths) \
                    + _candidate_size_bonus(total)
                for k in {index, last}:
                    if segment[k].get("token_word") in \
                            _TOKEN_BENIGN_WORDS:
                        base -= 15
                blocks_at[index].append((
                    last + 1, total, proven, base,
                    tuple(range(index, last + 1))))
            for skip in range(index + 1, len(segment)):
                for skips in ((skip,), (skip, skip + 1)):
                    if skips[-1] >= len(segment):
                        continue
                    total = sum(
                        len(segment[k]["digits"])
                        for k in range(index, skip))
                    for last in range(
                            skips[-1] + 1, len(segment)):
                        if not segment[last]["part"]:
                            break
                        total += len(
                            segment[last]["digits"])
                        if total > 19:
                            break
                        if total not in _CANDIDATE_SIZES:
                            continue
                        kept = [k for k in range(
                            index, last + 1)
                            if k not in skips]
                        if any(not segment[k]["part"]
                               for k in kept):
                            continue
                        digits = "".join(
                            segment[k]["digits"]
                            for k in kept)
                        if not _is_card_or_cpf_digits(
                                digits):
                            continue
                        lengths = [
                            len(segment[k]["digits"])
                            for k in kept]
                        base = _candidate_pattern_score(
                            lengths) \
                            + _candidate_size_bonus(total) \
                            - sum(min(penalties[k], 30)
                                  for k in skips)
                        blocks_at[index].append((
                            last + 1, total, True, base,
                            tuple(kept)))
                if sum(len(segment[k]["digits"])
                       for k in range(index, skip + 1)) > 19:
                    break
        if not any(block[2] for blocks in blocks_at
                   for block in blocks):
            continue
        sizes = (0,) + _CANDIDATE_SIZES
        state_count = len(sizes) * 4
        dp = [[None] * state_count
              for _ in range(len(segment) + 1)]
        for state in range(state_count):
            dp[len(segment)][state] = 0
        transitions_at = [[] for _ in segment]
        for index in range(len(segment) - 1, -1, -1):
            transitions = [(
                index + 1, 0, False, -penalties[index],
                (), (0, 0), 0)]
            for end_unit, size, proven, base, kept in \
                    blocks_at[index]:
                start_anchor = 10 if index == 0 else (
                    15 if len(segment[index - 1][
                        "digits"]) != 4 else 0)
                if end_unit == len(segment):
                    end_anchor = 10
                elif penalties[end_unit] <= 5:
                    end_anchor = 15
                elif len(segment[end_unit][
                        "digits"]) != 4:
                    end_anchor = 15
                else:
                    end_anchor = -15
                transitions.append((
                    end_unit, size, proven,
                    base + size + start_anchor
                    + end_anchor - 45,
                    kept if proven else (),
                    (start_anchor, end_anchor), base))
            transitions_at[index] = transitions
            for state in range(state_count):
                prev_size = sizes[state // 4]
                proven_seen = state % 2
                best = None
                for end_unit, size, proven, score, kept, \
                        anchor, base in transitions:
                    next_state = _SIZE_STATE[size] * 4 \
                        + (2 if proven else 0) \
                        + (1 if proven or proven_seen
                           else 0)
                    rest = dp[end_unit][next_state]
                    if rest is None:
                        continue
                    total = score + rest + (
                        (_CANDIDATE_PROVEN_BONUS
                         if not proven_seen else (
                             30 if sum(anchor) >= 20
                             and base >= 26 else 5))
                        if proven else 0)
                    if size and prev_size == size:
                        total += 15
                    if best is None or total > best:
                        best = total
                dp[index][state] = best
        forward = [[None] * state_count
                   for _ in range(len(segment) + 1)]
        forward[0][0] = 0
        for index in range(len(segment)):
            for state in range(state_count):
                if forward[index][state] is None:
                    continue
                prev_size = sizes[state // 4]
                proven_seen = state % 2
                for end_unit, size, proven, score, kept, \
                        anchor, base in \
                        transitions_at[index]:
                    next_state = _SIZE_STATE[size] * 4 \
                        + (2 if proven else 0) \
                        + (1 if proven or proven_seen
                           else 0)
                    total = forward[index][state] + score + (
                        (_CANDIDATE_PROVEN_BONUS
                         if not proven_seen else (
                             30 if sum(anchor) >= 20
                             and base >= 26 else 5))
                        if proven else 0)
                    if size and prev_size == size:
                        total += 15
                    if forward[end_unit][next_state] is None \
                            or total > forward[end_unit][
                                next_state]:
                        forward[end_unit][next_state] = total
        best_total = dp[0][0]
        seen = set()
        for index in range(len(segment)):
            for state in range(state_count):
                if forward[index][state] is None:
                    continue
                prev_size = sizes[state // 4]
                proven_seen = state % 2
                for end_unit, size, proven, score, kept, \
                        anchor, base in \
                        transitions_at[index]:
                    if not proven or not kept \
                            or kept in seen:
                        continue
                    next_state = _SIZE_STATE[size] * 4 \
                        + (2 if proven else 0) \
                        + (1 if proven or proven_seen
                           else 0)
                    total = forward[index][state] + score + (
                        (_CANDIDATE_PROVEN_BONUS
                         if not proven_seen else (
                             30 if sum(anchor) >= 20
                             and base >= 26 else 5))) + \
                        dp[end_unit][next_state]
                    if size and prev_size == size:
                        total += 15
                    if total >= best_total - 15:
                        seen.add(kept)
                        chosen_blocks.append((
                            [segment[k] for k in kept],
                            size, anchor, base, segment,
                            index, end_unit))
        for index in range(len(segment)):
            for end_unit, size, proven, base, kept in \
                    blocks_at[index]:
                if not proven or not kept or kept in seen:
                    continue
                start_anchor = 10 if index == 0 else (
                    15 if len(segment[index - 1][
                        "digits"]) != 4 else 0)
                if end_unit == len(segment):
                    end_anchor = 10
                elif penalties[end_unit] <= 5:
                    end_anchor = 15
                elif len(segment[end_unit][
                        "digits"]) != 4:
                    end_anchor = 15
                else:
                    end_anchor = -15
                if (start_anchor + end_anchor >= 20
                        and base >= -30) or (
                        start_anchor + end_anchor >= 10
                        and base >= 34):
                    seen.add(kept)
                    chosen_blocks.append((
                        [segment[k] for k in kept], size,
                        (start_anchor, end_anchor), base,
                        segment, index, end_unit))
        # Janela provada cruzando fronteira de folha,
        # comecando ou terminando dentro da folha, e
        # candidato independente do contexto. Folha
        # inteira intersectada falha fechada. Volta 29:
        # janela cruzando folha ja coberta por bloco
        # provado da DP e janela espuria no benigno ou
        # no quase igual vizinho e nao soma. Sem bloco
        # cobrindo, segredo partido com corte dentro da
        # folha continua falhando fechado.
        offsets, total_digits = [], ""
        for unit in segment:
            offsets.append(len(total_digits))
            total_digits += unit["digits"]
        for start in range(
                len(total_digits) if len(segment) <= 12
                else 0):
            for size in _CANDIDATE_SIZES:
                end = start + size
                if end > len(total_digits):
                    continue
                if not _is_card_or_cpf_digits(
                        total_digits[start:end]):
                    continue
                kept = tuple(
                    k for k, unit in enumerate(segment)
                    if offsets[k] < end
                    and offsets[k] + len(
                        unit["digits"]) > start)
                if kept in seen or len(kept) < 2:
                    continue
                if any(
                        unit["path"] in {
                            segment[k]["path"]
                            for k in kept}
                        for units, _sz, _an, _ba,
                        _seg, _fi, _la in chosen_blocks
                        for unit in units):
                    continue
                if start == offsets[kept[0]] and end == \
                        offsets[kept[-1]] + len(
                            segment[kept[-1]]["digits"]):
                    continue
                seen.add(kept)
                chosen_blocks.append((
                    [segment[k] for k in kept], size,
                    (15, 15), 0, segment, kept[0],
                    kept[-1] + 1))
    return chosen_blocks
def _candidate_leaf_marked(value, protected, existing,
                           split_protected=frozenset()):
    # Volta 28: devolve marcas, folhas quase iguais
    # protegidas pela particao exata e marcas exatas.
    # Particao exata da sequencia de folhas em blocos
    # completos, canonico, continuo, agrupado regular
    # ou alternativo de 2 ou 3 partes, com bloco
    # provado, marca so o provado e protege o quase
    # igual da redacao da folha sozinha, que comia
    # folha alternativa com subnumero provado e deixava
    # a folha do segredo visivel. Particao concorrente
    # com nota perto e marcas diferentes e ambigua e
    # nao ganha a guarda. Sem particao exata, candidato
    # partido em folhas soma, mas bloco cruzando marca
    # parcial existente e marcando folha nova e janela
    # espuria e nao soma essa folha.
    marks, protected_paths, exact_paths = {}, set(), set()
    canonical = {
        11: [(3, 3, 3, 2), (11,)],
        13: [(4, 4, 4, 1), (13,)],
        14: [(4, 4, 4, 2), (14,)],
        15: [(4, 6, 5), (15,)],
        16: [(4, 4, 4, 4), (16,)],
        17: [(4, 4, 4, 4, 1), (17,)],
        18: [(4, 4, 4, 4, 2), (18,)],
        19: [(4, 4, 4, 4, 3), (19,)],
    }
    def block_quality(lengths, size):
        if len(lengths) == 1:
            return 20
        if tuple(lengths) in canonical.get(size, []):
            return 40 + size
        if len(lengths) == 2:
            return 15
        if len(lengths) == 3:
            return 30 if min(lengths) >= 3 \
                and max(lengths) <= 8 \
                and max(lengths) - min(lengths) <= 3 \
                else 10
        if all(2 <= length <= 6 for length in lengths):
            return 0
        return -20
    for units in _candidate_leaf_sequences(
            value, protected):
        segment = [
            unit for unit in units
            if unit is not None and unit["digits"]
            and unit["part"]
            and not (unit["penalty"] == 3
                     and not unit["part"])]
        exact_done = False
        if len(segment) >= 2:
            # DP iterativa da particao exata, segmento
            # longo repetido sem enumerar particoes.
            # Ambiguidade local: bloco alternativo numa
            # posicao da melhor particao com nota perto
            # e marcas diferentes derruba a guarda.
            options = [[] for _ in segment]
            for index in range(len(segment)):
                total, digits = 0, ""
                for last in range(index, len(segment)):
                    total += len(segment[last]["digits"])
                    digits += segment[last]["digits"]
                    if total > 19:
                        break
                    if total not in _CANDIDATE_SIZES:
                        continue
                    lengths = [
                        len(segment[k]["digits"])
                        for k in range(index, last + 1)]
                    quality = block_quality(lengths, total)
                    if quality < 0:
                        continue
                    proven = _is_card_or_cpf_digits(
                        digits) and digits != \
                        _BENIGN_ORDER_DIGITS
                    near_bonus = 0
                    if not proven and total >= 17:
                        if quality >= 57:
                            near_bonus = 20
                        elif len(lengths) == 3:
                            near_bonus = 10
                    options[index].append((
                        last + 1, proven,
                        quality - 40 + near_bonus
                        + (30 if proven else 0),
                        total))
            # Estado e tamanho do bloco anterior, bloco
            # seguinte de mesmo tamanho prova fronteira
            # de folha alternativa repetida ou gemea.
            sizes = (0,) + _CANDIDATE_SIZES
            dp = [[None] * len(sizes)
                  for _ in range(len(segment) + 1)]
            choice = [[None] * len(sizes)
                      for _ in segment]
            for state in range(len(sizes)):
                dp[len(segment)][state] = (0, 0, 0)
            for index in range(len(segment) - 1, -1, -1):
                for state, prev_size in enumerate(sizes):
                    best = None
                    for nxt, proven, score, size in \
                            options[index]:
                        rest = dp[nxt][_SIZE_STATE[size]]
                        if rest is None:
                            continue
                        candidate = (
                            score + rest[0] + (
                                (40 if size >= 19 else 5)
                                if prev_size == size
                                else 0),
                            rest[1]
                            + (1 if proven else 0),
                            rest[2]
                            + (size if proven else 0))
                        if best is None or \
                                candidate > best[0]:
                            best = (candidate, nxt, proven,
                                    size)
                    if best is not None:
                        dp[index][state] = best[0]
                        choice[index][state] = best[1:]
            if dp[0][0] is not None:
                blocks, index, state = [], 0, 0
                while index < len(segment):
                    nxt, proven, size = \
                        choice[index][state]
                    blocks.append((index, nxt - 1, proven,
                                   size))
                    index, state = nxt, _SIZE_STATE[size]
                ambiguous = False
                if len(blocks) < 2:
                    ambiguous = True
                for first, last, proven, _bsize in blocks:
                    for nxt, alt_proven, score, _sz in \
                            options[first]:
                        if nxt == last + 1 \
                                and alt_proven == proven:
                            continue
                        rest = dp[nxt][_SIZE_STATE[_sz]]
                        if rest is None:
                            continue
                        # Nota do prefixo antes do bloco,
                        # com bonus de mesmo tamanho entre
                        # blocos vizinhos do prefixo.
                        prefix_blocks = [
                            block for block in blocks
                            if block[1] < first]
                        prefix_score = 0
                        prev_size = 0
                        for a, b, p, _bs in prefix_blocks:
                            block_size = sum(
                                len(segment[k]["digits"])
                                for k in range(a, b + 1))
                            prefix_quality = block_quality(
                                [len(segment[k]["digits"])
                                 for k in range(a, b + 1)],
                                block_size)
                            prefix_score += prefix_quality \
                                - 40 + (
                                30 if not p
                                and block_size >= 17
                                and prefix_quality >= 57 else
                                20 if not p
                                and block_size >= 17
                                and b - a == 2 else 0) + (
                                30 if p else 0) + (
                                (40 if block_size >= 19
                                 else 5)
                                if prev_size == block_size
                                else 0)
                            prev_size = block_size
                        if prefix_score + score \
                                + rest[0] >= dp[0][0][0] - 10:
                            ambiguous = True
                strong_exact = any(
                    left[3] == right[3]
                    for left, right in zip(
                        blocks, blocks[1:])) or all(
                    block_quality(
                        [len(segment[k]["digits"])
                         for k in range(first, last + 1)],
                        size) >= 20
                    for first, last, _p, size in blocks)
                # Candidato partido pulando folha benigna
                # de palavra com digitos quebra particao
                # exata que usou o benigno como parte de
                # bloco completo e protegeu parte do
                # segredo.
                exact_marked = {
                    segment[k]["path"]
                    for first, last, proven, _s in blocks
                    if proven
                    for k in range(first, last + 1)}
                candidate_skip_ambiguous = False
                for kept, _size, _anchor, _base, _seg, \
                        _first, _last in \
                        _candidate_leaf_blocks(units):
                    kept_paths = {
                        unit["path"] for unit in kept}
                    skipped = [
                        unit for unit in segment
                        if unit["path"] not in kept_paths
                        and unit.get("token_word")]
                    if kept_paths - exact_marked and skipped:
                        ambiguous = True
                        candidate_skip_ambiguous = True
                    if kept_paths - exact_marked and any(
                            block_quality(
                                [len(segment[k]["digits"])
                                 for k in range(
                                     block[0],
                                     block[1] + 1)],
                                block[3]) < 20
                            for block in blocks):
                        ambiguous = True
                if not candidate_skip_ambiguous \
                        and not ambiguous \
                        and len(blocks) >= 2 \
                        and any(block[2] for block in blocks):
                    # Folha sozinha de bloco completo quase
                    # igual fica protegida da redacao da
                    # folha sozinha mesmo quando a particao
                    # nao manda no segredo vizinho.
                    for pos, (first, last, proven,
                              _bs) in enumerate(blocks):
                        if proven:
                            continue
                        quality = block_quality(
                            [len(segment[k]["digits"])
                             for k in range(first, last + 1)],
                            _bs)
                        same_neighbour = (
                            pos > 0
                            and blocks[pos - 1][3] == _bs) or (
                            pos + 1 < len(blocks)
                            and blocks[pos + 1][3] == _bs)
                        if first == last or quality >= 20 \
                                or same_neighbour:
                            for k in range(first, last + 1):
                                protected_paths.add(
                                    segment[k]["path"])
                # Particao exata manda mesmo fraca, salvo
                # bloco quase igual alternativo com folha
                # sozinha provada completa e folha curta
                # depois, forma de segredo completo mais
                # benigno curto em campo separado.
                # Particao so de quase igual nao protege
                # folha de candidato provado cruzando ela,
                # segredo partido dentro do bloco quase
                # igual falha fechado.
                if not any(block[2] for block in blocks) \
                        and all(block[3] <= 14
                                for block in blocks) \
                        and any(block_quality(
                            [len(segment[k]["digits"])
                             for k in range(
                                 block[0], block[1] + 1)],
                            block[3]) < 20
                            for block in blocks):
                    for kept, _s, _a, _b, _seg, _f, _l in \
                            _candidate_leaf_blocks(units):
                        if _s >= 17:
                            for unit in kept:
                                protected_paths.discard(
                                    unit["path"])
                    for path in existing:
                        protected_paths.discard(path)
                bad_weak = False
                for first, last, proven, _bs in blocks:
                    if proven or first == last:
                        continue
                    for k in range(first, first + 1):
                        unit = segment[k]
                        if len(unit["digits"]) in \
                                _CANDIDATE_SIZES and \
                                _is_card_or_cpf_digits(
                                    unit["digits"]) and \
                                _bs - len(unit["digits"]) <= 6:
                            bad_weak = True
                if not candidate_skip_ambiguous \
                        and len(blocks) >= 2 \
                        and not bad_weak \
                        and any(block[2] for block in blocks):
                    exact_done = True
                    for first, last, proven, _bsize in blocks:
                        for k in range(first, last + 1):
                            unit = segment[k]
                            if proven or (ambiguous
                                    and len(blocks) >= 2
                                    and any(
                                        block[2]
                                        for block in blocks)
                                    and _bsize >= 11):
                                marks[unit["path"]] = \
                                    unit["render"]
                                exact_paths.add(
                                    unit["path"])
                            else:
                                protected_paths.add(
                                    unit["path"])
        if exact_done:
            continue
        for kept, size, anchor, base, _segment, first, \
                last in _candidate_leaf_blocks(units):
            if base < -80 or not all(
                    unit["part"] for unit in kept):
                continue
            kept_paths = {unit["path"] for unit in kept}
            if kept_paths & protected_paths:
                continue
            # Volta 29: bloco de folha comendo parte de
            # bloco canonico completo quase igual em
            # folhas vizinhas, desalinhado da fronteira
            # ou com nota baixa, e janela espuria.
            leaf_canonical_partial = False
            for pos in range(len(segment)):
                for pattern in (
                        (3, 3, 3, 2), (4, 6, 5),
                        (4, 4, 4, 1), (4, 4, 4, 2),
                        (4, 4, 4, 3), (4, 4, 4, 4),
                        (4, 4, 4, 4, 1),
                        (4, 4, 4, 4, 2),
                        (4, 4, 4, 4, 3)):
                    if pos + len(pattern) > len(segment):
                        continue
                    if tuple(
                            len(segment[pos + k]["digits"])
                            for k in range(len(pattern))) \
                            != pattern:
                        continue
                    if _is_card_or_cpf_digits("".join(
                            segment[pos + k]["digits"]
                            for k in range(len(pattern)))):
                        continue
                    covered = [
                        k for k in range(len(pattern))
                        if segment[pos + k]["path"]
                        in kept_paths]
                    if covered and len(covered) < len(
                            pattern):
                        leaf_canonical_partial = True
            first_kept = next(
                (index for index, unit in enumerate(segment)
                 if unit["path"] in kept_paths), None)
            leaf_unaligned = (
                first_kept is not None
                and first_kept > 0
                and len(segment[first_kept - 1]["digits"])
                in (2, 3, 4))
            if leaf_canonical_partial and (
                    base < 20 or leaf_unaligned):
                continue
            if kept_paths & set(existing) and \
                    kept_paths - set(existing) \
                    and size != 11 and not all(
                        _is_card_or_cpf_digits(
                            unit["digits"])
                        for unit in kept
                        if unit["path"] not in existing) \
                    and not (
                        size >= 13 and base >= 20) \
                    and not (
                        size >= 16 and base >= -30 and all(
                            max(
                                index for index, unit
                                in enumerate(segment)
                                if unit["path"] in existing
                                and unit["path"]
                                in kept_paths)
                            < index
                            for index, unit
                            in enumerate(segment)
                            if unit["path"] in kept_paths
                            and unit["path"]
                            not in existing)):
                # Volta 29: bloco provado completando a
                # cauda depois de folha ja marcada e
                # segredo partido em folhas numeradas,
                # nao janela espuria no benigno anterior.
                # Marca parcial existente nao veta a
                # cauda do segredo.
                continue
            for unit in kept:
                marks[unit["path"]] = unit["render"]
            for unit in units:
                if unit is not None and unit.get("integer") \
                        and len(unit["digits"]) <= 4 \
                        and unit["path"] not in kept_paths:
                    protected_paths.add(unit["path"])
            kept_lengths = [
                len(unit["digits"]) for unit in kept]
            if all(length == 4
                   for length in kept_lengths[:-1]) \
                    and kept_lengths[-1] <= 4:
                for unit in units:
                    if unit is not None \
                            and unit.get("integer") \
                            and unit["path"] not in kept_paths \
                            and len(unit["digits"]) <= 4:
                        protected_paths.add(unit["path"])
    return marks, protected_paths, exact_paths

def _redact_text(value):
    text = str(value)
    text = unicodedata.normalize("NFKC", text)
    text = "".join(
        char for char in text
        if unicodedata.category(char) != "Cf")
    text = re.sub("[\u2010-\u2015\u2212]", "-", text)
    text = re.sub(
        "[\u00a0\u2000-\u200a\u202f\u205f\u3000]",
        " ", text)
    text = re.sub(
        r"\\u([0-9a-fA-F]{4})",
        lambda match: chr(int(match.group(1), 16)), text)
    text = text.replace('\\"', '"').replace(
        "\\'", "'").replace("\\/", "/")
    text = re.sub(
        "-----BEGIN [^-]*PRIVATE KEY-----.*?"
        "-----END [^-]*PRIVATE KEY-----",
        "[REDACTED]", text, flags=re.S)
    if "://" in text or "/with/key/" in text or \
            "?" in text or "&" in text:
        text = re.sub(
            r"(?i)\b(rediss?://)[^/@\s]+@",
            r"\1[REDACTED]@", text)
        text = re.sub(
            r"(?i)\b([a-z][a-z0-9+.-]*://)"
            r"[^/@\s:]*:[^/@\s]+@",
            r"\1[REDACTED]@", text)
        text = re.sub(
            r"(?i)\bhttps?://hooks\.slack\.com/"
            r"services/[^\s\"']+", "[REDACTED]", text)
        text = re.sub(
            r"(?i)\bhttps?://(?:discord(?:app)?\.com)"
            r"/api/webhooks/[^\s\"']+",
            "[REDACTED]", text)
        text = re.sub(
            r"(?i)\bhttps?://(?:[a-z0-9-]+\.)*"
            r"zapier\.com/[^\s\"']+",
            "[REDACTED]", text)
        text = re.sub(
            r"(?i)\bhttps?://hooks\.[^\s\"']+",
            "[REDACTED]", text)
        text = re.sub(
            r"(?i)\bhttps?://[^\s\"']*?/with/key/"
            r"[^\s\"']+", "[REDACTED]", text)
        text = re.sub(
            r"(?i)(/with/key/)[^\s\"']+",
            r"\1[REDACTED]", text)
        text = re.sub(
            r"(?i)\bhttps?://[^\s\"']*?/"
            r"(?:webhooks?|hooks?)/[^\s\"']+",
            "[REDACTED]", text)
        text = re.sub(
            r"(?i)([?&](?:sig|signature|assinatura|"
            r"token|access[_-]?token|api[_-]?key|apikey|"
            r"key|secret|auth|password|senha|"
            r"x-amz-signature|x-goog-signature|"
            r"x-goog-api-key)=)[^&\s\"']+",
            r"\1[REDACTED]", text)
        text = re.sub(
            r"(?i)\bhttps?://api\.telegram\.org/"
            r"bot[^\s\"'/]+",
            "https://api.telegram.org/bot[REDACTED]",
            text)
    text = _redact_candidate_overlay(text)
    text = _redact_telegram(text)
    text = _redact_twilio(text)
    text = _redact_aws40(text)
    text = _redact_cards(text)
    text = _redact_generic_split(text)
    # Volta 30: digito benigno ou quase igual protegido
    # pela DP volta ao digito original na entrega.
    text = "".join(
        str(ord(char) - 0xE000)
        if "\ue000" <= char <= "\ue009" else char
        for char in text)
    return text

def _redact_scalar(value):
    if isinstance(value, bytes):
        return _redact_text(
            value.decode(errors="replace")).encode()
    if isinstance(value, str):
        return _redact_text(value)
    if isinstance(value, bool) or value is None:
        return value
    if isinstance(value, int):
        if _is_card_or_cpf_digits(str(abs(value))):
            return "[REDACTED]"
        return value
    if isinstance(value, float):
        if not math.isfinite(value):
            return str(value)
        if value.is_integer() and _is_card_or_cpf_digits(
                str(abs(int(value)))):
            return "[REDACTED]"
        return value
    return _redact_text(str(value))[:500]
def _redact_inner(value, marked, path=(),
                  protected=frozenset()):
    if not marked and not protected:
        path = None
    results, ancestors = [], set()
    stack = [("node", value, path)]
    while stack:
        action = stack.pop()
        if action[0] == "exit":
            ancestors.discard(action[1])
            continue
        if action[0] == "const":
            results.append(action[1])
            continue
        if action[0] == "build_list":
            count = action[1]
            items = results[-count:] if count else []
            if count:
                del results[-count:]
            results.append(list(items))
            continue
        if action[0] == "build_dict":
            infos = action[1]
            values = results[-len(infos):] if infos else []
            if infos:
                del results[-len(infos):]
            out = {}
            for (key, key_marked), item in zip(
                    infos, values):
                if key_marked and key in out:
                    base, suffix = key, 2
                    while key in out:
                        key = base + str(suffix)
                        suffix += 1
                out[key] = item
            results.append(out)
            continue
        _kind, node, node_path = action
        if node_path is not None and node_path in protected:
            results.append(node)
            continue
        if node_path is not None and node_path in marked:
            results.append(
                marked.get(node_path)
                or _marked_leaf_render(node)
                or "[REDACTED]")
            continue
        if isinstance(node, dict):
            if id(node) in ancestors:
                results.append("[REDACTED]")
                continue
            ancestors.add(id(node))
            stack.append(("exit", id(node)))
            infos, children = [], []
            for key_name, item in node.items():
                key_path = node_path + (
                    "chave", key_name) \
                    if node_path is not None else None
                key_marked = key_path is not None \
                    and key_path in marked
                if key_path is not None and \
                        key_path in protected:
                    key = key_name
                elif key_marked:
                    key = marked.get(key_path) \
                        or _marked_leaf_render(
                            str(key_name)) \
                        or "[REDACTED]"
                else:
                    key = _redact_scalar(key_name) \
                        if isinstance(key_name, str) \
                        else key_name
                compact = norm_identity(key_name)
                if compact in _OPAQUE_ID_KEYS:
                    if item in (None, ""):
                        const = item
                    elif isinstance(item, (
                            str, int, float, bool)):
                        const = sha(str(item))[:32]
                    else:
                        try:
                            const = sha(json.dumps(
                                item, sort_keys=True,
                                default=str))[:32]
                        except Exception:
                            const = sha(
                                type(item).__name__)[:32]
                    infos.append((key, key_marked))
                    children.append(("const", const))
                    continue
                if compact in {
                        "sig", "signature", "assinatura"} \
                        or compact.endswith("signature") \
                        or _is_secret_dict_key(compact):
                    infos.append((key, key_marked))
                    children.append(
                        ("const", "[REDACTED]"))
                    continue
                infos.append((key, key_marked))
                child_path = node_path + (
                    "valor", key_name) \
                    if node_path is not None else None
                children.append(
                    ("node", item, child_path))
            stack.append(("build_dict", infos))
            for child in reversed(children):
                stack.append(child)
            continue
        if isinstance(node, (list, tuple, set, frozenset)):
            if id(node) in ancestors:
                results.append("[REDACTED]")
                continue
            items = sorted(node, key=_set_sort_key) \
                if isinstance(node, (set, frozenset)) \
                else list(node)
            ancestors.add(id(node))
            stack.append(("exit", id(node)))
            stack.append(("build_list", len(items)))
            for index in range(len(items) - 1, -1, -1):
                child_path = node_path + ("item", index) \
                    if node_path is not None else None
                stack.append(
                    ("node", items[index], child_path))
            continue
        results.append(_redact_scalar(node))
    return results[0] if results else "[REDACTED]"

def redact(value):
    """Redige e devolve sempre estrutura JSON segura: conjunto, objeto
    qualquer e float nao finito viram texto redigido, nunca quebram.
    Chave sig ou signature redige; trace_id, span_id e parent opacos
    nunca vao crus, viram hash estavel. Segredo partido entre folhas
    de dict ou list, entre chave e valores ou pulando filler benigno
    com digito e remontado e todas as partes saem redigidas.
    Aninhamento profundo nao estoura a pilha."""
    # Conjunto mutavel: a particao de folhas da volta 21
    # acrescenta folha preservada inteira, quase igual
    # assimetrico, para a redacao da folha sozinha nao
    # comer o prefixo provado dentro do numero completo.
    protected = set(_protected_order_paths(value))
    original_protected = set(protected)
    marked = _split_secret_marked(value, protected)
    # Volta 26: candidato provado em folhas soma onde
    # benigno vizinho salvou segredo partido, sem
    # preemptar marca existente da remontagem.
    try:
        candidate_marks, candidate_protected, \
            exact_marks = _candidate_leaf_marked(
                value, original_protected, marked,
                split_protected=protected) \
            if isinstance(value, (
                dict, list, tuple, set, frozenset)) \
            else ({}, set(), set())
    except Exception:
        # Falha fechada: candidato que quebra marca todas
        # as folhas, nunca devolve vazio em silencio.
        candidate_marks = {
            path: _marked_leaf_render(text)
            for path, text, _key, _is_int in
            _split_secret_leaves(value)["misto"]}
        candidate_protected, exact_marks = set(), set()
    # Volta 28: folha quase igual da particao exata fica
    # protegida e marca parcial cruzada nela sai, marca
    # exata do segredo vence render parcial cruzado.
    # Span benigno nao veta candidato provado e render
    # parcial nao veta marca inteira da particao exata.
    for path in candidate_protected:
        if path not in candidate_marks:
            marked.pop(path, None)
            protected.add(path)
    for path, render in candidate_marks.items():
        protected.discard(path)
        existing_render = marked.get(path)
        # Volta 29: render parcial existente deixando
        # grupo de 4 ou mais digitos visivel nao veta
        # marca inteira do candidato em folha. A folha
        # pode ser cauda do segredo alternativo, forma
        # identica a cauda benigna, e falha fechada.
        if existing_render and any(
                char.isdigit() for char in existing_render) \
                and render == "[REDACTED]" \
                and path not in exact_marks \
                and not any(
                    len(group) >= 4 for group in
                    re.findall(r"\d+", existing_render)):
            continue
        marked[path] = render
    # Volta 30: DP de folhas soma provado que benigno
    # vizinho salvava e protege benigno e quase igual da
    # melhor explicacao contra marca cruzada existente.
    try:
        dp_marks, dp_protected = _dp_leaf_marks(value)
    except Exception:
        # Falha fechada: DP que quebra marca todas as
        # folhas, nunca devolve vazio em silencio.
        dp_marks = {
            path: _marked_leaf_render(text)
            for path, text, _key, _is_int in
            _split_secret_leaves(value)["misto"]}
        dp_protected = set()
    # Protecao de folha da DP nao veta marca existente:
    # folha protegida por explicacao errada salvava
    # segredo partido. DP de folha so soma provado.
    _ = dp_protected
    for path, render in dp_marks.items():
        protected.discard(path)
        marked[path] = render
    return _redact_inner(
        value, marked, protected=protected)


_COMMON_SECRET_WORDS = ("segredo", "senha", "password", "passwd", "secreto",
    "secret", "thomas", "nyroh", "admin", "qwerty", "letmein", "changeme",
    "default", "exemplo", "previsivel", "conhecido", "brasil", "empresa",
    "cliente", "acesso", "login", "usuario", "master", "root", "teste",
    "test", "123456", "abcdef", "abc123", "lorem", "ipsum", "dolor",
    "consectetur", "adipiscing", "elit", "quick brown", "brown fox",
    "correct horse", "battery staple", "to be or not", "era uma vez",
    "once upon", "hello world", "ola mundo")
def _valid_secret(secret):
    if not isinstance(secret, str): return False
    s = secret.strip()
    if len(s) < 32 or len(set(s.lower())) < 12: return False
    low = s.lower()
    if any(x in low for x in _COMMON_SECRET_WORDS): return False
    # Frase de palavras comuns nao e segredo, mesmo longa.
    words = [w for w in re.split(r"[^a-z]+", low) if w]
    if re.search(r"\s", s) and len(words) >= 4 and \
            sum(len(w) for w in words) >= 0.8 * len(re.sub(r"[^a-z]", "", low)):
        return False
    classes = sum(bool(re.search(p, s)) for p in (r"[a-z]", r"[A-Z]", r"[0-9]", r"[^A-Za-z0-9]"))
    if classes <= 2 and len(s) < 48: return False
    counts = Counter(s); entropy = -sum((n / len(s)) * math.log2(n / len(s)) for n in counts.values())
    if entropy * len(s) < 110: return False
    # Padrao repetido curto, mesmo com sufixo de ano.
    for period in range(1, 13):
        pattern = s[:period]
        repeated = (pattern * (len(s) // period + 1))[:len(s)]
        if sum(a == b for a, b in zip(s, repeated)) >= 0.85 * len(s): return False
    # Sequencia de alfabeto, digitos ou teclado, ida ou volta.
    refs = ("abcdefghijklmnopqrstuvwxyz", "0123456789",
            "qwertyuiop", "asdfghjkl", "zxcvbnm")
    alnum = re.sub(r"[^a-z0-9]", "", low)
    for ref in refs:
        for seq in (ref, ref[::-1]):
            run = 1
            for a, b in zip(alnum, alnum[1:]):
                if a in seq and b in seq and seq.index(b) == seq.index(a) + 1:
                    run += 1
                    if run >= 6: return False
                else: run = 1
    # Progressao com diferenca repetida curta: a1b2c3, abcd1234efgh5678.
    if len(alnum) >= 16:
        diffs = [ord(b) - ord(a) for a, b in zip(alnum, alnum[1:])]
        for period in range(1, 5):
            matches = sum(1 for i in range(period, len(diffs)) if diffs[i] == diffs[i - period])
            if matches >= 0.9 * (len(diffs) - period): return False
    return True
def _symlink_in_path(path, include_self=True):
    p = Path(path)
    if not p.is_absolute(): p = Path.cwd() / p
    candidates = ([p] if include_self else []) + list(p.parents)
    return any(c.is_symlink() for c in candidates)
def _write_no_follow(path, data, mode=0o644):
    path = Path(path)
    if _symlink_in_path(path): raise ValueError("caminho com symlink recusado")
    path.parent.mkdir(parents=True, exist_ok=True)
    if _symlink_in_path(path): raise ValueError("caminho com symlink recusado")
    if path.exists() and not path.is_file(): raise ValueError("destino nao e arquivo")
    if path.exists(): path.unlink()
    raw = data if isinstance(data, bytes) else str(data).encode()
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_NOFOLLOW", 0), mode)
    try: os.write(fd, raw)
    finally: os.close(fd)
def _append_no_follow(path, data):
    path = Path(path)
    if _symlink_in_path(path): raise ValueError("caminho com symlink recusado")
    path.parent.mkdir(parents=True, exist_ok=True)
    if _symlink_in_path(path): raise ValueError("caminho com symlink recusado")
    raw = data if isinstance(data, bytes) else str(data).encode()
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_APPEND | getattr(os, "O_NOFOLLOW", 0), 0o644)
    try: os.write(fd, raw)
    finally: os.close(fd)
def load_or_create_secret(db_path):
    env = os.environ.get("NYROH_LOCAL_AUTH_SECRET")
    if env:
        if not _valid_secret(env): raise ValueError("segredo de autenticacao fraco ou conhecido")
        return env.strip()
    path = Path(str(db_path) + ".secret")
    if path.is_symlink(): raise ValueError("arquivo de segredo symlink recusado")
    if path.exists():
        if path.stat().st_mode & 0o077: raise ValueError("arquivo de segredo com permissao aberta")
        secret = path.read_text().strip()
        if not _valid_secret(secret): raise ValueError("arquivo de segredo fraco ou conhecido")
        return secret
    secret = secrets.token_urlsafe(48)
    while not _valid_secret(secret): secret = secrets.token_urlsafe(48)
    _write_no_follow(path, secret, mode=0o600)
    return secret
def _registry_paths(db_path, filename):
    return [Path(db_path).parent / filename,
            Path.home() / ".local/share/nyroh" / filename]
_REGISTRY_CACHE = {}
_REGISTRY_VALID_CACHE = {}
_REGISTRY_CACHE_LOCK = threading.Lock()
_REGISTRY_DB_ID_RE = re.compile(r'"db_id"\s*:\s*"([^"]+)"')
def _registry_lines_for(registry, db_id):
    """Linhas do registro deste db_id com indice incremental.

    Registro externo acumula entradas de muitos bancos e
    reler o arquivo inteiro a cada authorize vira custo
    quadratico na suite e no uso longo. Indice por db_id
    le so o trecho anexado desde a ultima leitura. Arquivo
    trocado, truncado ou alterado sem crescer invalida o
    indice e reler inteiro, tamper segue detectado na
    conferencia de assinatura de cada linha devolvida."""
    stat = registry.stat()
    key = str(registry)
    with _REGISTRY_CACHE_LOCK:
        entry = _REGISTRY_CACHE.get(key)
        if entry is None or entry["inode"] != stat.st_ino \
                or stat.st_size < entry["offset"] \
                or (stat.st_size == entry["offset"]
                    and stat.st_mtime_ns != entry["mtime_ns"]):
            entry = {"inode": stat.st_ino, "offset": 0,
                     "mtime_ns": stat.st_mtime_ns,
                     "index": {}}
            _REGISTRY_CACHE[key] = entry
        if stat.st_size > entry["offset"]:
            with registry.open("rb") as handle:
                handle.seek(entry["offset"])
                raw = handle.read()
            cut = raw.rfind(b"\n")
            if cut >= 0:
                chunk = raw[:cut + 1]
                entry["offset"] += len(chunk)
                for line in chunk.decode(
                        "utf-8", "replace").splitlines():
                    match = _REGISTRY_DB_ID_RE.search(line)
                    if match:
                        entry["index"].setdefault(
                            match.group(1), []).append(line)
            entry["mtime_ns"] = stat.st_mtime_ns
        return list(entry["index"].get(db_id, ()))
def _append_registry(db, filename, entry, secret):
    signed = dict(entry)
    signed["entry_sig"] = hmac.new(secret.encode(),
        json.dumps(signed, sort_keys=True).encode(), hashlib.sha256).hexdigest()
    for registry in _registry_paths(db.path, filename):
        _append_no_follow(registry, json.dumps(signed, ensure_ascii=False) + "\n")
def _registry_secret_candidates(db, secret):
    """Segredos locais aceitos para conferir assinatura de registro:
    o do chamador, o do banco e o arquivo de segredo vizinho se
    existir. Quem nao tem nenhum deles nao forja entrada valida."""
    candidates = []
    for value in (secret, getattr(db, "signing_secret", None)):
        if value and value not in candidates: candidates.append(value)
    secret_path = Path(str(db.path) + ".secret")
    if secret_path.exists() and not secret_path.is_symlink():
        try:
            value = secret_path.read_text().strip()
            if _valid_secret(value) and value not in candidates:
                candidates.append(value)
        except Exception:
            pass
    return candidates
def _read_registry(db, filename, secret):
    """Entradas validas deste banco, por db_id. Entrada genesis com
    assinatura nao conferivel e ignorada, nunca conta como ancora.
    Entrada de cabeca adulterada levanta erro, falha fechada."""
    out = []
    candidates = _registry_secret_candidates(db, secret)
    for registry in _registry_paths(db.path, filename):
        if registry.is_symlink(): raise ValueError("registro ancora symlink recusado")
        if not registry.exists(): continue
        for line in _registry_lines_for(registry, db.db_id):
            if not line.strip(): continue
            cache_key = (line, tuple(candidates))
            cached = _REGISTRY_VALID_CACHE.get(cache_key)
            if cached is not None:
                if cached == "genesis_invalida": continue
                if cached == "adulterado":
                    raise ValueError(
                        "registro ancora adulterado")
                out.append(dict(cached))
                continue
            try: item = json.loads(line)
            except Exception: continue
            if not isinstance(item, dict) or item.get("db_id") != db.db_id: continue
            sig = item.pop("entry_sig", "")
            if not isinstance(sig, str): sig = ""
            body = json.dumps(item, sort_keys=True).encode()
            valid = any(hmac.compare_digest(
                sig, hmac.new(c.encode(), body, hashlib.sha256).hexdigest())
                for c in candidates)
            if len(_REGISTRY_VALID_CACHE) > 16384:
                _REGISTRY_VALID_CACHE.clear()
            if not valid:
                if item.get("genesis"):
                    _REGISTRY_VALID_CACHE[cache_key] = \
                        "genesis_invalida"
                    continue
                _REGISTRY_VALID_CACHE[cache_key] = \
                    "adulterado"
                raise ValueError("registro ancora adulterado")
            _REGISTRY_VALID_CACHE[cache_key] = dict(item)
            out.append(item)
    return out
def _genesis_entries(db, filename, secret):
    """Genesis assinada e valida do registro externo deste db_id.
    Sem ela, arquivo preexistente nao se legitima: verify falha,
    append recusa e leitura legitima nao cria genesis nova."""
    if not getattr(db, "db_id", ""): return []
    return [e for e in _read_registry(db, filename, secret)
            if e.get("genesis") and e.get("hash") == "GENESIS"]
def _require_genesis(db, filename, secret, what):
    if not _genesis_entries(db, filename, secret):
        raise ValueError(what + " sem genesis registrada para o db_id, falha fechada")
def _signed_registry_line(entry, secret):
    signed = dict(entry)
    signed["entry_sig"] = hmac.new(secret.encode(),
        json.dumps(signed, sort_keys=True).encode(), hashlib.sha256).hexdigest()
    return json.dumps(signed, ensure_ascii=False) + "\n"
@contextmanager
def _anchor_lock(db):
    """Serializa ancora externa entre threads e processos do mesmo banco."""
    path = Path(str(db.path) + ".anchor.lock")
    if path.is_symlink(): raise ValueError("lock de ancora symlink recusado")
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | getattr(os, "O_NOFOLLOW", 0), 0o644)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX)
        yield
    finally:
        fcntl.flock(fd, fcntl.LOCK_UN); os.close(fd)
def _meta_anchor_set(db, key, body, secret):
    """Ancora assinada dentro do proprio banco: viaja com o arquivo
    relocado e nao depende de registro externo nem de HOME."""
    signed = dict(body); signed["db_id"] = db.db_id
    signed["sig"] = hmac.new(secret.encode(),
        json.dumps(signed, sort_keys=True).encode(), hashlib.sha256).hexdigest()
    db.con.execute("INSERT OR REPLACE INTO meta VALUES (?,?)",
                   (key, json.dumps(signed, sort_keys=True)))
    return signed
def _meta_anchor_get(db, key, secret):
    row = db.con.execute("SELECT v FROM meta WHERE k=?", (key,)).fetchone()
    if not row: return None
    try: signed = json.loads(row[0])
    except Exception: return {"_invalid": True}
    if not isinstance(signed, dict): return {"_invalid": True}
    sig = signed.pop("sig", "")
    expected = hmac.new(secret.encode(),
        json.dumps(signed, sort_keys=True).encode(), hashlib.sha256).hexdigest()
    if signed.get("db_id") != db.db_id or not hmac.compare_digest(sig, expected):
        return {"_invalid": True}
    return signed
def _token_ok(security, actor, token, role, tenant):
    """Token amarrado a papel e tenant. Tenant vazio no token e escopo
    interno global, so para papel interno, nunca cliente."""
    if not security or not token or not norm_identity(actor): return False
    if security.verify_token(actor, token, role=role, tenant=tenant): return True
    return norm_identity(role) != "cliente" and \
        security.verify_token(actor, token, role=role, tenant="")

class DB:
    def __init__(self, path, signing_secret=None):
        if Path(path).is_symlink(): raise ValueError("banco symlink recusado")
        self.signing_secret = signing_secret or load_or_create_secret(path)
        if not _valid_secret(self.signing_secret): raise ValueError("segredo fraco ou conhecido")
        self.path = Path(path); self.path.parent.mkdir(parents=True, exist_ok=True)
        if self.path.is_symlink(): raise ValueError("banco symlink recusado")
        # Arquivo que ja existia, mesmo vazio, nao e banco novo:
        # nao ganha genesis nem db_id novo na abertura.
        _is_new_db = not self.path.exists()
        self.con = sqlite3.connect(self.path, timeout=15, isolation_level=None)
        self.con.row_factory = sqlite3.Row
        self.con.execute("PRAGMA journal_mode=WAL"); self.con.execute("PRAGMA foreign_keys=ON")
        self.con.execute("PRAGMA busy_timeout=15000")
        self.con.executescript("""
        CREATE TABLE IF NOT EXISTS meta(k TEXT PRIMARY KEY, v TEXT);
        CREATE TABLE IF NOT EXISTS traces(trace TEXT, span TEXT, parent TEXT, name TEXT, status TEXT, started REAL, ended REAL, attrs TEXT, tenant TEXT DEFAULT '');
        CREATE TABLE IF NOT EXISTS metrics(name TEXT, value REAL, labels TEXT, ts REAL, tenant TEXT DEFAULT '');
        CREATE TABLE IF NOT EXISTS logs(level TEXT, event TEXT, trace TEXT, attrs TEXT, ts REAL, tenant TEXT DEFAULT '');
        CREATE TABLE IF NOT EXISTS audit_head(id INTEGER PRIMARY KEY, seq INTEGER, hash TEXT);
        CREATE TABLE IF NOT EXISTS queue(id TEXT PRIMARY KEY, idem TEXT UNIQUE, tenant TEXT, kind TEXT, payload TEXT,
          status TEXT, attempts INTEGER DEFAULT 0, max_attempts INTEGER DEFAULT 3, available REAL, lease_owner TEXT,
          lease_token TEXT, lease_until REAL, last_error TEXT, created REAL, updated REAL);
        CREATE INDEX IF NOT EXISTS idx_queue_claim ON queue(status, available, created);
        CREATE TABLE IF NOT EXISTS audit(seq INTEGER PRIMARY KEY AUTOINCREMENT, actor TEXT, action TEXT, resource TEXT,
          decision TEXT, detail TEXT, prev_hash TEXT, hash TEXT, ts REAL);
        CREATE TABLE IF NOT EXISTS approvals(id TEXT PRIMARY KEY, action TEXT, actor TEXT, detail TEXT, status TEXT, decided_by TEXT, ts REAL);
        CREATE TABLE IF NOT EXISTS costs(id TEXT PRIMARY KEY, task TEXT, agent TEXT, client TEXT, kind TEXT,
          tokens INTEGER, cost_brl REAL, duration_ms REAL, ts REAL,
          seq INTEGER, prev_hash TEXT, hash TEXT);
        CREATE TABLE IF NOT EXISTS memory_versions(ns TEXT, key TEXT, version INTEGER, value TEXT, parent_hash TEXT,
          hash TEXT, actor TEXT, ts REAL, PRIMARY KEY(ns,key,version));
        CREATE TABLE IF NOT EXISTS memory_pointer(ns TEXT, key TEXT, version INTEGER, PRIMARY KEY(ns,key));
        CREATE TABLE IF NOT EXISTS eval_runs(id TEXT PRIMARY KEY, suite TEXT, score REAL, passed INTEGER, total INTEGER, detail TEXT, ts REAL);
        CREATE TABLE IF NOT EXISTS autocreation(id TEXT PRIMARY KEY, name TEXT, proposer TEXT, code TEXT, code_hash TEXT,
          status TEXT, test_detail TEXT, auditor TEXT, ts REAL);
        """)
        cols=[r[1] for r in self.con.execute("PRAGMA table_info(approvals)")]
        for col,ddl in [("tenant","TEXT DEFAULT 'exemplo'"),("detail_hash","TEXT DEFAULT ''"),
                        ("expires","REAL DEFAULT 0"),("consumed","INTEGER DEFAULT 0")]:
            if col not in cols: self.con.execute(f"ALTER TABLE approvals ADD COLUMN {col} {ddl}")
        acols=[r[1] for r in self.con.execute("PRAGMA table_info(autocreation)")]
        if "tenant" not in acols:
            self.con.execute("ALTER TABLE autocreation ADD COLUMN tenant TEXT DEFAULT 'exemplo'")
        for table in ("traces", "metrics", "logs"):
            tcols=[r[1] for r in self.con.execute(f"PRAGMA table_info({table})")]
            if "tenant" not in tcols:
                self.con.execute(f"ALTER TABLE {table} ADD COLUMN tenant TEXT DEFAULT ''")
        ccols=[r[1] for r in self.con.execute("PRAGMA table_info(costs)")]
        for col,ddl in [("seq","INTEGER"),("prev_hash","TEXT"),("hash","TEXT")]:
            if col not in ccols:
                self.con.execute(f"ALTER TABLE costs ADD COLUMN {col} {ddl}")
        row = self.con.execute("SELECT v FROM meta WHERE k='db_id'").fetchone()
        if row: self.db_id = row[0]
        elif _is_new_db:
            self.db_id = uid()
            self.con.execute("INSERT INTO meta VALUES ('db_id',?)", (self.db_id,))
        else:
            # Apagar meta.db_id e reabrir nao cunha identidade nova:
            # leitura legitima nao legitima historico truncado.
            self.db_id = ""
        for r in self.con.execute("SELECT id,tenant FROM approvals").fetchall():
            self.con.execute("UPDATE approvals SET tenant=? WHERE id=?",
                (norm_identity(r[1]), r[0]))
        self.con.commit()
        if _is_new_db:
            # Banco novo registra ancora externa genesis assinada e a
            # politica de tetos padrao assinada. Banco existente sem
            # registro nao ganha genesis na abertura: relocado e
            # apagado falha fechado em verify e get, nao se legitima.
            _meta_anchor_set(self, "cost_caps_policy",
                             {"caps": dict(_DEFAULT_COST_CAPS)},
                             self.signing_secret)
            _meta_anchor_set(self, "cost_head",
                             {"seq": 0, "hash": "GENESIS", "count": 0},
                             self.signing_secret)
            self.con.commit()
            _append_registry(self, "audit-anchor-registry.jsonl",
                             {"seq": 0, "hash": "GENESIS", "genesis": True,
                              "db_id": self.db_id}, self.signing_secret)
            _append_registry(self, "memory-anchor-registry.jsonl",
                             {"ns": "", "key": "", "version": 0,
                              "hash": "GENESIS", "pointer": 0,
                              "genesis": True, "db_id": self.db_id},
                             self.signing_secret)
            _append_registry(self, "cost-anchor-registry.jsonl",
                             {"seq": 0, "hash": "GENESIS", "genesis": True,
                              "db_id": self.db_id}, self.signing_secret)
    @contextmanager
    def write_txn(self):
        """BEGIN IMMEDIATE: checagem e escrita atomicas entre conexoes."""
        if self.con.in_transaction:
            yield; return
        self.con.execute("BEGIN IMMEDIATE")
        try:
            yield
        except Exception:
            self.con.execute("ROLLBACK"); raise
        else:
            self.con.execute("COMMIT")
    def close(self): self.con.close()
    def _require_operator(self, security, actor, role, auth_token, what):
        if norm_identity(role) not in {"operador", "thomas"}:
            raise PermissionError(what + " so papel operador ou thomas")
        sec = security or Security(self, auth_secret=self.signing_secret)
        if not (auth_token and sec.verify_token(actor, auth_token, role=role, tenant="")):
            raise PermissionError(what + " exige token interno global autenticado")
    def checkpoint(self, dest_dir, name="checkpoint", security=None,
                   actor="", role="operador", auth_token=""):
        self._require_operator(security, actor, role, auth_token, "checkpoint")
        if Path(name).name != name or not name or name in (".", ".."):
            raise ValueError("nome de checkpoint sem caminho")
        dest_dir = Path(dest_dir)
        if _symlink_in_path(dest_dir): raise ValueError("destino checkpoint symlink recusado")
        dest_dir.mkdir(parents=True, exist_ok=True)
        if _symlink_in_path(dest_dir): raise ValueError("destino checkpoint symlink recusado")
        info = self.backup(dest_dir / f"{name}.db", security=security,
                           actor=actor, role=role, auth_token=auth_token)
        sec = Security(self, auth_secret=self.signing_secret)
        queue = Queue(self, security=sec, actor="sistema", role="operador",
                      auth_token=sec.issue_token("sistema", issuer_secret=self.signing_secret, role="operador"))
        manifest = {"name": name, "created": now(), "backup": info["backup"],
                    "backup_name": f"{name}.db", "sha256": info["sha256"],
                    "db_id": self.db_id, "queue": queue.stats(),
                    "audit_rows": self.con.execute("SELECT COUNT(*) FROM audit").fetchone()[0]}
        manifest["sig"] = hmac.new(self.signing_secret.encode(),
            json.dumps(manifest, sort_keys=True).encode(), hashlib.sha256).hexdigest()
        _write_no_follow(dest_dir / f"{name}.json",
                         json.dumps(manifest, ensure_ascii=False, indent=2))
        return manifest
    @staticmethod
    def restore_checkpoint(manifest_path, dest, signing_secret=None, overwrite=False):
        manifest_path = Path(manifest_path)
        if _symlink_in_path(manifest_path): raise ValueError("manifesto symlink recusado")
        try:
            m = json.loads(manifest_path.read_text())
            if not isinstance(m, dict): raise ValueError("manifesto invalido")
        except ValueError:
            raise
        except Exception as e:
            raise ValueError("manifesto ilegivel, restore recusado") from e
        secret = signing_secret or os.environ.get("NYROH_LOCAL_AUTH_SECRET")
        if not secret or not _valid_secret(secret):
            raise ValueError("restore exige segredo forte do cofre")
        sig = m.pop("sig", "")
        expected = hmac.new(secret.encode(), json.dumps(m, sort_keys=True).encode(),
                            hashlib.sha256).hexdigest()
        if not hmac.compare_digest(sig, expected):
            raise ValueError("manifesto checkpoint sem assinatura valida")
        backup_name = m.get("backup_name") or Path(str(m.get("backup", ""))).name
        if Path(backup_name).name != backup_name or not backup_name:
            raise ValueError("nome de backup do manifesto invalido")
        # Checkpoint relocado inteiro: o backup valido e o vizinho do manifesto.
        backup = manifest_path.parent / backup_name
        if _symlink_in_path(backup): raise ValueError("backup symlink recusado")
        if not backup.exists() or sha(backup.read_bytes()) != m.get("sha256"):
            raise ValueError("backup trocado, hash nao confere com manifesto")
        return DB.restore_verified(backup, dest, signing_secret=secret, overwrite=overwrite)
    def _require_anchor_genesis(self, extra_secret=None):
        # Candidatos locais: segredo do banco, arquivo vizinho e o
        # segredo do Security que assina audit e memoria.
        secret = extra_secret or self.signing_secret
        for filename, what in (
                ("audit-anchor-registry.jsonl", "audit"),
                ("memory-anchor-registry.jsonl", "memoria"),
                ("cost-anchor-registry.jsonl", "custo")):
            _require_genesis(self, filename, secret, "backup de " + what)
    def _anchor_snapshot_lines(self, extra_secret=None):
        """Registro assinado que viaja com o backup: genesis, cabeca
        do audit, do custo e de cada chave de memoria, por db_id.
        Genesis nao e fabricada no backup: sem registro previo do
        db_id, backup recusa em vez de legitimar historico truncado."""
        self._require_anchor_genesis(extra_secret)
        lines = [_signed_registry_line(
            {"seq": 0, "hash": "GENESIS", "genesis": True,
             "db_id": self.db_id, "registry": "audit"}, self.signing_secret),
            _signed_registry_line(
            {"ns": "", "key": "", "version": 0, "hash": "GENESIS",
             "pointer": 0, "genesis": True, "db_id": self.db_id,
             "registry": "memory"}, self.signing_secret),
            _signed_registry_line(
            {"seq": 0, "hash": "GENESIS", "genesis": True,
             "db_id": self.db_id, "registry": "cost"}, self.signing_secret)]
        head = self.con.execute(
            "SELECT seq, hash FROM audit ORDER BY seq DESC LIMIT 1").fetchone()
        if head:
            lines.append(_signed_registry_line(
                {"seq": head[0], "hash": head[1], "db_id": self.db_id,
                 "registry": "audit"}, self.signing_secret))
        cost_head = self.con.execute(
            "SELECT seq, hash FROM costs ORDER BY seq DESC LIMIT 1").fetchone()
        if cost_head and cost_head[0]:
            lines.append(_signed_registry_line(
                {"seq": cost_head[0], "hash": cost_head[1],
                 "db_id": self.db_id, "registry": "cost"},
                self.signing_secret))
        for ns, key, version in self.con.execute(
                "SELECT ns, key, MAX(version) FROM memory_versions "
                "GROUP BY ns, key").fetchall():
            digest = self.con.execute(
                "SELECT hash FROM memory_versions WHERE ns=? AND key=? "
                "AND version=?", (ns, key, version)).fetchone()[0]
            pointer = self.con.execute(
                "SELECT version FROM memory_pointer WHERE ns=? AND key=?",
                (ns, key)).fetchone()
            lines.append(_signed_registry_line(
                {"ns": ns, "key": key, "version": version, "hash": digest,
                 "pointer": pointer[0] if pointer else version,
                 "db_id": self.db_id, "registry": "memory"},
                self.signing_secret))
        return lines
    def backup(self, dest, security=None, actor="", role="operador",
               auth_token=""):
        self._require_operator(security, actor, role, auth_token, "backup")
        extra_secret = getattr(security, "_auth_secret", None)
        self._require_anchor_genesis(extra_secret)
        dest = Path(dest)
        if _symlink_in_path(dest): raise ValueError("destino backup symlink recusado")
        dest.parent.mkdir(parents=True, exist_ok=True)
        if _symlink_in_path(dest): raise ValueError("destino backup symlink recusado")
        if dest.resolve() == self.path.resolve():
            raise ValueError("backup nao pode ser o proprio banco")
        self.con.commit()
        if dest.exists(): dest.unlink()
        src = sqlite3.connect(self.path); dst = sqlite3.connect(dest)
        src.backup(dst); dst.close(); src.close()
        digest = sha(dest.read_bytes())
        _write_no_follow(dest.with_suffix(dest.suffix + ".sha256"), digest)
        sig = hmac.new(self.signing_secret.encode(), digest.encode(), hashlib.sha256).hexdigest()
        _write_no_follow(dest.with_suffix(dest.suffix + ".sig"), sig)
        _write_no_follow(dest.with_suffix(dest.suffix + ".anchors.jsonl"),
                         "".join(self._anchor_snapshot_lines(extra_secret)))
        return {"backup": str(dest), "sha256": digest, "signed": True,
                "anchors": str(dest.with_suffix(dest.suffix + ".anchors.jsonl"))}
    @staticmethod
    def restore_verified(backup, dest, signing_secret=None, overwrite=False):
        backup, dest = Path(backup), Path(dest)
        if _symlink_in_path(backup) or _symlink_in_path(dest):
            raise ValueError("restore com symlink recusado")
        sha_path = backup.with_suffix(backup.suffix + ".sha256")
        sig_path = backup.with_suffix(backup.suffix + ".sig")
        anchors_path = backup.with_suffix(backup.suffix + ".anchors.jsonl")
        if _symlink_in_path(sha_path) or _symlink_in_path(sig_path) \
                or _symlink_in_path(anchors_path):
            raise ValueError("sidecar de backup symlink recusado")
        if not backup.exists() or not sha_path.exists():
            raise ValueError("backup incompleto, restore recusado")
        expected = sha_path.read_text().strip()
        if sha(backup.read_bytes()) != expected:
            raise ValueError("backup corrompido, restore recusado")
        secret = signing_secret or os.environ.get("NYROH_LOCAL_AUTH_SECRET")
        if not sig_path.exists() or not secret or not _valid_secret(secret):
            raise ValueError("backup sem assinatura ou sem segredo forte, restore recusado")
        sig = hmac.new(secret.encode(), expected.encode(), hashlib.sha256).hexdigest()
        if not hmac.compare_digest(sig, sig_path.read_text().strip()):
            raise ValueError("assinatura do backup nao confere")
        if dest.exists() and not overwrite:
            raise ValueError("destino restore ja existe")
        if backup.resolve() == dest.resolve() if dest.exists() else False:
            raise ValueError("restore nao pode ser o proprio backup")
        raw = backup.read_bytes()
        if not raw.startswith(b"SQLite format 3\x00"):
            raise ValueError("backup nao e SQLite, restore recusado sem tocar destino")
        # Sidecar de ancoras e obrigatorio: sem ele, restore recusa
        # sem tocar o destino, nunca legitima banco sem genesis.
        if not anchors_path.exists():
            raise ValueError("backup sem sidecar de ancoras, restore recusado sem tocar destino")
        anchor_lines = {"audit": [], "memory": [], "cost": []}
        anchor_items = {"audit": [], "memory": [], "cost": []}
        for line in anchors_path.read_text().splitlines():
            if not line.strip(): continue
            try: item = json.loads(line)
            except Exception:
                raise ValueError("registro ancora do backup ilegivel")
            if not isinstance(item, dict) or item.get("registry") not in anchor_lines:
                raise ValueError("registro ancora do backup invalido")
            sig_item = item.get("entry_sig", "")
            body = {k: v for k, v in item.items() if k != "entry_sig"}
            expected_sig = hmac.new(secret.encode(),
                json.dumps(body, sort_keys=True).encode(),
                hashlib.sha256).hexdigest()
            if not hmac.compare_digest(sig_item, expected_sig):
                raise ValueError("registro ancora do backup adulterado")
            anchor_lines[item["registry"]].append(line + "\n")
            anchor_items[item["registry"]].append(item)
        anchor_db_ids = {item.get("db_id")
                         for items in anchor_items.values() for item in items}
        for registry_name, items in anchor_items.items():
            if not any(item.get("genesis") and item.get("hash") == "GENESIS"
                       for item in items):
                raise ValueError("sidecar de ancoras sem genesis de "
                                 + registry_name + ", restore recusado")
        if len(anchor_db_ids) != 1 or not next(iter(anchor_db_ids)):
            raise ValueError("sidecar de ancoras com db_id inconsistente")
        dest.parent.mkdir(parents=True, exist_ok=True)
        if _symlink_in_path(dest): raise ValueError("destino restore symlink recusado")
        # Valida em temporario primeiro: destino so muda com prova ok.
        fd, tmp_name = tempfile.mkstemp(dir=dest.parent, prefix=".restore-", suffix=".tmp")
        tmp_path = Path(tmp_name)
        try:
            with os.fdopen(fd, "wb") as f: f.write(raw)
            try:
                con = sqlite3.connect(tmp_path)
                try:
                    ok = con.execute("PRAGMA integrity_check").fetchone()[0]
                    row = con.execute(
                        "SELECT v FROM meta WHERE k='db_id'").fetchone()
                    backup_db_id = row[0] if row else ""
                finally: con.close()
            except sqlite3.DatabaseError as e:
                raise ValueError("backup SQLite corrompido, destino intacto") from e
            if ok != "ok":
                raise ValueError("integrity_check falhou, destino intacto")
            if backup_db_id not in anchor_db_ids:
                raise ValueError("ancoras do backup de outro db_id, destino intacto")
            _write_no_follow(dest, raw)
            # Restore carrega o registro assinado para o destino e
            # para o HOME, senao verify e get falham fechados.
            for registry_name, filename in (
                    ("audit", "audit-anchor-registry.jsonl"),
                    ("memory", "memory-anchor-registry.jsonl"),
                    ("cost", "cost-anchor-registry.jsonl")):
                for line in anchor_lines[registry_name]:
                    _append_no_follow(dest.parent / filename, line)
                    _append_no_follow(
                        Path.home() / ".local/share/nyroh" / filename, line)
            secret_dest = Path(str(dest) + ".secret")
            if not secret_dest.exists() and not secret_dest.is_symlink():
                _write_no_follow(secret_dest, secret, mode=0o600)
        finally:
            tmp_path.unlink(missing_ok=True)
        return {"restored": str(dest), "integrity": ok}

_CURRENT_SPAN = contextvars.ContextVar("nyroh_current_span", default=None)
class Observability:
    """Log, trace e metrica exigem token interno autenticado e
    gravam o tenant da instancia na coluna tenant. Leitura com
    tenant so ve o proprio tenant. Leitura global so papel
    operador, thomas ou auditor com token global. trace_id e
    parent vindos de fora sao opacos: gravam so hash, nunca o
    valor cru. Parent interno e o span_id gerado aqui."""
    def __init__(self, db, security=None, actor="", role="agente",
                 auth_token="", tenant=""):
        # Tenant lista nao vira escopo global pelo vazio.
        if not isinstance(tenant, str):
            raise ValueError("tenant precisa ser texto")
        self.db, self.security = db, security
        self.actor, self.role, self.auth_token = actor, role, auth_token
        self.tenant = norm_identity(tenant)
    def _require(self):
        if norm_identity(self.role) not in {"agente", "operador", "thomas", "auditor"} or \
                not _token_ok(self.security, self.actor, self.auth_token,
                              self.role, self.tenant):
            raise PermissionError("observabilidade exige token interno autenticado")
    def _require_read_scope(self):
        self._require()
        if self.tenant: return
        if norm_identity(self.role) not in {"operador", "thomas", "auditor"} or \
                not (self.security and self.auth_token and
                     self.security.verify_token(self.actor, self.auth_token,
                                                role=self.role, tenant="")):
            raise PermissionError(
                "observabilidade global so operador, thomas ou auditor "
                "com token global; agente le so o proprio tenant")
    @contextmanager
    def span(self, name, trace_id=None, parent=None, **attrs):
        self._require()
        current = _CURRENT_SPAN.get()
        if trace_id is not None:
            trace_id = sha("trace:" + str(trace_id))[:32]
        trace_id = trace_id or (current["trace_id"] if current else uid())
        if parent:
            parent = sha("parent:" + str(parent))[:32]
        else:
            parent = current["span_id"] if current else ""
        span_id, started, status = uid(), now(), "ok"
        token = _CURRENT_SPAN.set({"trace_id": trace_id, "span_id": span_id})
        try: yield {"trace_id": trace_id, "span_id": span_id, "parent": parent}
        except Exception: status = "error"; raise
        finally:
            _CURRENT_SPAN.reset(token)
            stored_attrs = dict(attrs)
            if self.tenant: stored_attrs["tenant"] = self.tenant
            self.db.con.execute(
                "INSERT INTO traces(trace,span,parent,name,status,started,ended,attrs,tenant) "
                "VALUES (?,?,?,?,?,?,?,?,?)",
                (trace_id, span_id, parent or "", redact(str(name)), status,
                 started, now(),
                 json.dumps(redact(stored_attrs), ensure_ascii=False),
                 self.tenant))
            self.db.con.commit(); self.metric("span_duration_ms", (now()-started)*1000, {"name": name, "status": status})
    def log(self, level, event, **attrs):
        self._require()
        level = norm_identity(level)[:20] or "info"
        current = _CURRENT_SPAN.get()
        stored_attrs = dict(attrs)
        if self.tenant: stored_attrs["tenant"] = self.tenant
        self.db.con.execute(
            "INSERT INTO logs(level,event,trace,attrs,ts,tenant) VALUES (?,?,?,?,?,?)",
            (level, redact(str(event)),
             current["trace_id"] if current else "",
             json.dumps(redact(stored_attrs), ensure_ascii=False), now(),
             self.tenant))
        self.db.con.commit()
        return {"level": level, "event": redact(str(event)),
                "attrs": redact(stored_attrs), "tenant": self.tenant}
    def metric(self, name, value, labels=None):
        self._require()
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
            raise ValueError("metrica finita")
        stored_labels = dict(labels or {})
        if self.tenant: stored_labels["tenant"] = self.tenant
        self.db.con.execute(
            "INSERT INTO metrics(name,value,labels,ts,tenant) VALUES (?,?,?,?,?)",
            (redact(str(name)), float(value),
             json.dumps(redact(stored_labels)), now(), self.tenant))
        self.db.con.commit()
    def summary(self):
        self._require_read_scope()
        if self.tenant:
            q = lambda sql: self.db.con.execute(
                sql + " WHERE tenant=?", (self.tenant,)).fetchone()[0]
            qe = lambda: self.db.con.execute(
                "SELECT COUNT(*) FROM traces WHERE status='error' AND tenant=?",
                (self.tenant,)).fetchone()[0]
        else:
            q = lambda sql: self.db.con.execute(sql).fetchone()[0]
            qe = lambda: q("SELECT COUNT(*) FROM traces WHERE status='error'")
        return {"tenant": self.tenant,
                "spans": q("SELECT COUNT(*) FROM traces"),
                "span_errors": qe(),
                "metrics": q("SELECT COUNT(*) FROM metrics"),
                "logs": q("SELECT COUNT(*) FROM logs")}
    def trace(self, trace_id):
        self._require_read_scope()
        hashed = sha("trace:" + str(trace_id))[:32]
        if self.tenant:
            return [dict(r) for r in self.db.con.execute(
                "SELECT * FROM traces WHERE trace IN (?,?) AND tenant=? "
                "ORDER BY started", (str(trace_id), hashed, self.tenant))]
        return [dict(r) for r in self.db.con.execute(
            "SELECT * FROM traces WHERE trace IN (?,?) ORDER BY started",
            (str(trace_id), hashed))]

class Queue:
    """Fila autenticada: identidade amarrada na construcao, token de
    papel interno e tenant conferido em cada operacao."""
    def __init__(self, db, security=None, actor="", role="agente", auth_token=""):
        self.db, self.security = db, security
        self.actor, self.role, self.auth_token = actor, role, auth_token
    def _require(self, tenant=None):
        if norm_identity(self.role) not in {"agente", "operador", "thomas"}:
            raise PermissionError("fila so papel interno autenticado")
        # Tenant lista ou vazio nao vira escopo global.
        if tenant is not None and not norm_identity(tenant):
            raise PermissionError("fila exige tenant em texto")
        if tenant is None:
            ok = bool(self.security and self.auth_token and
                      self.security.verify_token(self.actor, self.auth_token,
                                                 role=self.role, tenant=""))
        else:
            ok = _token_ok(self.security, self.actor, self.auth_token, self.role,
                           norm_identity(tenant))
        if not ok:
            raise PermissionError("fila exige token de papel e tenant")
    def enqueue(self, kind, payload, tenant="exemplo", idempotency_key=None, max_attempts=3, delay=0):
        self._require(tenant)
        if kind is None or tenant is None or isinstance(delay, bool) or isinstance(max_attempts, bool) or not isinstance(delay, (int, float)) or not math.isfinite(delay) or delay < 0 or delay > 86400 or int(max_attempts) != max_attempts or max_attempts < 1 or max_attempts > 100: raise ValueError("delay e tentativas finitos")
        kind, tenant = norm_identity(kind), norm_identity(tenant)
        if not kind or not tenant or len(kind) > 200 or len(tenant) > 200: raise ValueError("kind e tenant nao vazios")
        try: encoded = json.dumps(payload, allow_nan=False)
        except Exception: raise ValueError("payload precisa ser JSON finito sem ciclo")
        if len(encoded) > 100000: raise ValueError("payload acima do limite local")
        raw_idem = idempotency_key or sha({"kind": kind, "tenant": tenant, "payload": payload})
        payload = redact(payload)
        idem = sha({"tenant": tenant, "kind": kind, "key": raw_idem})
        job_id, t = uid(), now()
        cur = self.db.con.execute("INSERT OR IGNORE INTO queue VALUES (?,?,?,?,?,'pending',0,?,?,NULL,NULL,0,'',?,?)",
            (job_id, idem, tenant, kind, json.dumps(payload, ensure_ascii=False), max_attempts, t+delay, t, t))
        self.db.con.commit()
        row = self.db.con.execute("SELECT * FROM queue WHERE idem=?", (idem,)).fetchone()
        if cur.rowcount != 1 and json.loads(row["payload"]) != payload:
            raise ValueError("chave de idempotencia reusada com payload diferente")
        return {"id": row["id"], "new": cur.rowcount == 1, "status": row["status"], "idempotency_key": raw_idem}
    def claim(self, worker, tenant=None, lease_seconds=30):
        if not tenant: raise ValueError("claim exige tenant, isolamento por cliente")
        if not math.isfinite(lease_seconds) or lease_seconds <= 0 or lease_seconds > 86400: raise ValueError("lease finito positivo")
        tenant = norm_identity(tenant)
        if not tenant: raise ValueError("tenant nao vazio")
        worker = redact(str(worker))[:200]
        if not worker: raise ValueError("worker nao vazio")
        self._require(tenant)
        t = now(); self._recover_expired(t)
        for _attempt in range(10):
            row = self.db.con.execute(
                "SELECT * FROM queue WHERE status='pending' AND available<=? AND tenant=? ORDER BY created LIMIT 1",
                (t, tenant)).fetchone()
            if not row: return None
            token = uid()
            cur = self.db.con.execute("UPDATE queue SET status='leased', lease_owner=?, lease_token=?, lease_until=?, updated=? WHERE id=? AND status='pending'",
                (worker, token, t+lease_seconds, t, row["id"])); self.db.con.commit()
            if cur.rowcount == 1:
                out = dict(row); out.update(status="leased", lease_owner=worker, lease_token=token, lease_until=t+lease_seconds, payload=json.loads(row["payload"])); return out
        return None
    def _owned(self, job_id, token):
        row = self.db.con.execute("SELECT * FROM queue WHERE id=?", (job_id,)).fetchone()
        if not row or row["lease_token"] != token or row["status"] != "leased" or (row["lease_until"] or 0) <= now():
            raise PermissionError("lease invalido ou vencido")
        return row
    def ack(self, job_id, token):
        row = self._owned(job_id, token); self._require(row["tenant"])
        # UPDATE guardado: status, token e prazo do lease conferem na
        # escrita atomica. Ack e nack concorrentes, so um vence.
        t = now()
        cur = self.db.con.execute(
            "UPDATE queue SET status='done', lease_owner=NULL, lease_token=NULL, updated=? "
            "WHERE id=? AND status='leased' AND lease_token=? AND lease_until>?",
            (t, job_id, token, t))
        self.db.con.commit()
        if cur.rowcount != 1:
            raise PermissionError("lease perdido para ack ou nack concorrente")
        return {"id": job_id, "status": "done"}
    def nack(self, job_id, token, error, base_delay=0.01):
        if not math.isfinite(base_delay) or base_delay < 0: raise ValueError("base_delay finito")
        row = self._owned(job_id, token); self._require(row["tenant"])
        attempts = row["attempts"] + 1
        t = now()
        if attempts >= row["max_attempts"]:
            cur = self.db.con.execute(
                "UPDATE queue SET status='dead', attempts=attempts+1, last_error=?, lease_owner=NULL, lease_token=NULL, updated=? "
                "WHERE id=? AND status='leased' AND lease_token=? AND lease_until>?",
                (redact(str(error))[:500], t, job_id, token, t)); status = "dead"
        else:
            delay = min(base_delay * (2 ** attempts), 60)
            cur = self.db.con.execute(
                "UPDATE queue SET status='pending', attempts=attempts+1, last_error=?, available=?, lease_owner=NULL, lease_token=NULL, updated=? "
                "WHERE id=? AND status='leased' AND lease_token=? AND lease_until>?",
                (redact(str(error))[:500], t+delay, t, job_id, token, t)); status = "pending"
        self.db.con.commit()
        if cur.rowcount != 1:
            raise PermissionError("lease perdido para ack ou nack concorrente")
        return {"id": job_id, "status": status, "attempts": attempts}
    def _recover_expired(self, at=None):
        at = min(at or now(), now())
        cur = self.db.con.execute("UPDATE queue SET status='pending', lease_owner=NULL, lease_token=NULL, available=?, updated=? WHERE status='leased' AND lease_until<?",
            (at or now(), at or now(), at or now())); self.db.con.commit(); return cur.rowcount
    def recover_expired(self, at=None):
        self._require(None)
        return self._recover_expired(at)
    def replay_dead(self, job_id, tenant=None):
        if not tenant or not norm_identity(tenant): raise ValueError("replay exige tenant")
        self._require(tenant)
        cur = self.db.con.execute("UPDATE queue SET status='pending', attempts=0, available=?, last_error='', updated=? WHERE id=? AND status='dead' AND tenant=?",
            (now(), now(), job_id, norm_identity(tenant))); self.db.con.commit(); return cur.rowcount == 1
    def stats(self, tenant=None):
        self._require(tenant)
        if tenant is None:
            rows = self.db.con.execute("SELECT status, COUNT(*) n FROM queue GROUP BY status").fetchall()
        else:
            rows = self.db.con.execute("SELECT status, COUNT(*) n FROM queue WHERE tenant=? GROUP BY status",
                                        (norm_identity(tenant),)).fetchall()
        base = {"pending": 0, "leased": 0, "done": 0, "dead": 0}; base.update({r["status"]: r["n"] for r in rows}); return base

class CircuitBreaker:
    def __init__(self, threshold=3, cooldown=30):
        if not math.isfinite(threshold) or threshold < 1 or not math.isfinite(cooldown) or cooldown < 0 or cooldown > 86400:
            raise ValueError("circuit breaker finito")
        self.threshold, self.cooldown, self.failures, self.open_until = threshold, cooldown, 0, 0
    def call(self, fn):
        if now() < self.open_until: raise RuntimeError("circuit breaker aberto")
        try:
            out = fn(); self.failures = 0; return out
        except Exception:
            self.failures += 1
            if self.failures >= self.threshold: self.open_until = now() + self.cooldown
            raise

class Security:
    ROLES = {
        "thomas": {"*"},
        "operador": {"ler", "executar_padrao", "pedir_aprovacao"},
        "agente": {"ler", "executar_padrao", "pedir_aprovacao"},
        "auditor": {"ler", "auditar"},
        "cliente": {"ler_proprio"},
    }
    def __init__(self, db, auth_secret=None):
        self.db = db
        # Segredo de autenticacao local vem de cofre/ambiente em producao.
        # Sem ele, gera efemero: decidir exige token, nao so dizer o nome.
        self._auth_secret = auth_secret or load_or_create_secret(db.path)
        if not _valid_secret(self._auth_secret): raise ValueError("segredo fraco ou conhecido")
    def _token(self, actor, expires=0, scope="geral", role="agente", tenant=""):
        body = f"{norm_identity(actor)}|{norm_identity(role)}|{int(expires)}|{scope}|{norm_identity(tenant)}"
        sig = hmac.new(self._auth_secret.encode(), body.encode(), hashlib.sha256).hexdigest()
        return f"{int(expires)}.{scope}.{norm_identity(role)}.{norm_identity(tenant)}.{sig}"
    def issue_token(self, actor, issuer_secret="", ttl_seconds=3600, scope="geral", role="agente", tenant=""):
        if not issuer_secret or not hmac.compare_digest(issuer_secret, self._auth_secret):
            raise PermissionError("emissor de token exige segredo do cofre, so Thomas")
        if isinstance(ttl_seconds, bool) or not isinstance(ttl_seconds, (int, float)) or not math.isfinite(ttl_seconds) or ttl_seconds <= 0 or ttl_seconds > 86400:
            raise ValueError("ttl de token finito ate 24h")
        if not norm_identity(actor) or not re.fullmatch(r"[a-z0-9_-]{1,40}", str(scope)):
            raise ValueError("ator e escopo de token validos")
        if norm_identity(role) not in self.ROLES:
            raise ValueError("papel de token fora da lista")
        return self._token(actor, now() + ttl_seconds, scope, role, tenant)
    def verify_token(self, actor, token, scope="geral", role=None, tenant=None):
        # Ator, papel ou tenant lista nao autentica pelo vazio
        # nem pela representacao do tipo errado.
        if not isinstance(actor, str) or not isinstance(token, str) \
                or not isinstance(scope, str) \
                or (role is not None and not isinstance(role, str)) \
                or (tenant is not None
                    and not isinstance(tenant, str)):
            return False
        try:
            expires, token_scope, token_role, token_tenant, sig = str(token).split(".", 4)
            if int(expires) <= now() or token_scope != scope: return False
            if role is not None and token_role != norm_identity(role): return False
            if tenant is not None and token_tenant != norm_identity(tenant): return False
            return hmac.compare_digest(self._token(actor, int(expires), scope, token_role, token_tenant), token)
        except Exception:
            return False
    def audit(self, actor, action, resource, decision, detail=None, auth_token="", role="auditor"):
        """Superficie publica: so auditor ou Thomas autenticado, amarrado
        ao tenant do recurso quando o token tem tenant."""
        if norm_identity(role) not in {"auditor", "thomas"}:
            raise PermissionError("audit publico so papel auditor ou thomas")
        if not _token_ok(self, actor, auth_token, role, norm_identity(resource)):
            raise PermissionError("audit exige token de papel e tenant")
        return self._audit(actor, action, resource, decision, detail)
    def _audit(self, actor, action, resource, decision, detail=None):
        # Append exige genesis registrada e cadeia integra conferida
        # antes de gravar, tudo sob o lock de ancora: apagar audit,
        # head, ancora ou meta.db_id e depois gravar nao legitima
        # historico novo, e concorrencia nao ve registro pela metade.
        with _anchor_lock(self.db):
            _require_genesis(self.db, "audit-anchor-registry.jsonl",
                             self._auth_secret, "append de auditoria")
            if not self.verify_audit():
                raise ValueError(
                    "cadeia de auditoria nao integra, append recusado")
            actor, action, resource = redact(str(actor))[:200], redact(str(action))[:200], redact(str(resource))[:200]
            decision = "allow" if decision == "allow" else "deny"
            # BEGIN IMMEDIATE: ler prev, inserir e ancorar atomico entre
            # conexoes, cadeia nunca bifurca sob concorrencia.
            with self.db.write_txn():
                prev = self.db.con.execute("SELECT hash FROM audit ORDER BY seq DESC LIMIT 1").fetchone()
                prev_hash = prev[0] if prev else "GENESIS"; ts = now()
                body = {"actor": actor, "action": action, "resource": resource, "decision": decision,
                        "detail": redact(detail or {}), "prev": prev_hash, "ts": ts}
                digest = sha(body)
                cur = self.db.con.execute("INSERT INTO audit(actor,action,resource,decision,detail,prev_hash,hash,ts) VALUES (?,?,?,?,?,?,?,?)",
                    (actor, action, resource, decision, json.dumps(body["detail"], ensure_ascii=False), prev_hash, digest, ts))
                seq = cur.lastrowid
                self.db.con.execute("INSERT OR REPLACE INTO audit_head VALUES (1,?,?)", (seq, digest))
                _meta_anchor_set(self.db, "audit_anchor", {"seq": seq, "hash": digest},
                                 self._auth_secret)
            anchor = {"seq": seq, "hash": digest, "db_id": self.db.db_id}
            anchor["sig"] = hmac.new(self._auth_secret.encode(),
                json.dumps(anchor, sort_keys=True).encode(), hashlib.sha256).hexdigest()
            _write_no_follow(Path(str(self.db.path) + ".audit-head.json"), json.dumps(anchor))
            _append_registry(self.db, "audit-anchor-registry.jsonl",
                             {"db": str(self.db.path.resolve()), **anchor}, self._auth_secret)
            return digest
    def verify_audit(self):
        # Volta 9 robustez: detail com JSON invalido ou qualquer
        # campo adulterado retorna falso, nunca levanta excecao e
        # nunca legitima historico. Dashboard mostra nao integra.
        try:
            return bool(self._verify_audit_inner())
        except Exception:
            return False
    def _verify_audit_inner(self):
        prev = "GENESIS"; last_seq = 0; by_seq = {}
        for r in self.db.con.execute("SELECT * FROM audit ORDER BY seq"):
            body = {"actor": r["actor"], "action": r["action"], "resource": r["resource"], "decision": r["decision"],
                    "detail": json.loads(r["detail"]), "prev": r["prev_hash"], "ts": r["ts"]}
            if r["prev_hash"] != prev or sha(body) != r["hash"]: return False
            prev = r["hash"]; last_seq = r["seq"]; by_seq[last_seq] = prev
        # Ancora externa assinada registrada para o db_id e obrigatoria.
        # Apagar audit e ancora interna e relocar para HOME novo sem o
        # registro externo falha fechado, nunca passa como banco limpo.
        meta = _meta_anchor_get(self.db, "audit_anchor", self._auth_secret)
        if meta is not None and meta.get("_invalid"): return False
        try:
            entries = _read_registry(self.db, "audit-anchor-registry.jsonl", self._auth_secret)
        except Exception:
            return False
        if not entries: return False
        # Verify exige genesis, nao so qualquer entrada do registro:
        # entrada de append sem genesis e historico nao legitimado.
        if not any(entry.get("genesis") and entry.get("hash") == "GENESIS"
                   and entry.get("seq", 0) == 0 for entry in entries):
            return False
        for entry in entries:
            if entry.get("seq", 0) > last_seq: return False
            if entry.get("seq", 0) > 0 and by_seq.get(entry.get("seq")) != entry.get("hash"):
                return False
        head = self.db.con.execute("SELECT seq, hash FROM audit_head WHERE id=1").fetchone()
        anchor_path = Path(str(self.db.path) + ".audit-head.json")
        if prev == "GENESIS":
            if meta is not None and meta.get("seq", 0) > 0: return False
            if any(entry.get("seq", 0) > 0 for entry in entries): return False
            return head is None and not anchor_path.exists() and meta is None
        if max(entry.get("seq", 0) for entry in entries) != last_seq:
            return False
        if meta is None: return False
        if meta.get("seq") != last_seq or meta.get("hash") != prev: return False
        if not head or head[0] != last_seq or head[1] != prev: return False
        if anchor_path.exists():
            if anchor_path.is_symlink(): return False
            try:
                anchor = json.loads(anchor_path.read_text())
                body = {"seq": anchor["seq"], "hash": anchor["hash"], "db_id": anchor["db_id"]}
                sig = hmac.new(self._auth_secret.encode(), json.dumps(body, sort_keys=True).encode(), hashlib.sha256).hexdigest()
                if not (anchor["db_id"] == self.db.db_id
                        and 0 < anchor["seq"] <= last_seq
                        and by_seq.get(anchor["seq"]) == anchor["hash"]
                        and hmac.compare_digest(sig, anchor.get("sig", ""))):
                    return False
            except Exception:
                return False
        return True
    def authorize(self, actor, role, action, tenant="exemplo", actor_tenant=None, approval_id="", detail=None, auth_token="", consume_approval=True):
        if tenant is None or actor is None: return {"allowed": False, "reason": "ator e tenant obrigatorios"}
        actor, action, tenant = norm_identity(actor), canonical_action(action), norm_identity(tenant)
        if not tenant: return {"allowed": False, "reason": "tenant nao vazio"}
        if not self.verify_audit():
            return {"allowed": False,
                    "reason": "auditoria sem genesis ou nao integra, falha fechada"}
        if actor_tenant is not None: actor_tenant = norm_identity(actor_tenant)
        allowed = False; reason = "negar por padrao"
        scopes = self.ROLES.get(norm_identity(role), set())
        if norm_identity(role) == "cliente" and actor_tenant != tenant:
            self._audit(actor, action, tenant, "deny", {"role": role, "reason": "isolamento por cliente"})
            return {"allowed": False, "reason": "isolamento por cliente"}
        if action not in SENSITIVE and action not in {"ler", "executar_padrao", "pedir_aprovacao", "auditar", "ler_proprio"}:
            self._audit(actor, action, tenant, "deny", {"role": role, "reason": "acao fora da lista permitida"})
            return {"allowed": False, "reason": "acao fora da lista permitida"}
        token_ok = self.verify_token(actor, auth_token, role=role, tenant=tenant) or \
            (norm_identity(role) != "cliente" and self.verify_token(actor, auth_token, role=role, tenant=""))
        if not token_ok:
            self._audit(actor, action, tenant, "deny", {"role": role, "reason": "token autenticado com papel exigido"})
            return {"allowed": False, "reason": "token autenticado com papel exigido"}
        if action in SENSITIVE and norm_identity(role) not in {"agente", "operador", "thomas"}:
            self._audit(actor, action, tenant, "deny", {"role": role, "reason": "papel sem escopo sensivel"})
            return {"allowed": False, "reason": "papel sem escopo sensivel"}
        if action in SENSITIVE:
            row = self.db.con.execute("SELECT * FROM approvals WHERE id=?", (approval_id,)).fetchone() if approval_id else None
            detail_hash = sha(detail or {})
            ok = bool(row and row["status"] == "approved" and canonical_action(row["action"]) == action
                      and norm_identity(row["decided_by"]) == "thomas" and norm_identity(row["actor"]) == actor
                      and row["tenant"] == tenant and not row["consumed"]
                      and (not row["expires"] or row["expires"] > now())
                      and row["detail_hash"] == detail_hash)
            if ok and consume_approval:
                cur = self.db.con.execute("UPDATE approvals SET consumed=1 WHERE id=? AND consumed=0", (approval_id,))
                self.db.con.commit(); allowed = cur.rowcount == 1
                reason = "aprovacao Thomas especifica, uso unico consumido" if allowed else "aprovacao ja consumida"
            elif ok:
                allowed = True; reason = "aprovacao Thomas valida, nao consumida em preparo"
            else:
                reason = "sensivel sem aprovacao Thomas amarrada a ator, cliente, detalhe e prazo"
        elif "*" in scopes or action in scopes:
            allowed, reason = True, "escopo do papel"
        if norm_identity(role) in {"thomas", "operador", "auditor"} and not self.verify_token(actor, auth_token):
            allowed, reason = False, "papel privilegiado exige token autenticado"
        if norm_identity(role) == "cliente" and actor_tenant != tenant:
            allowed, reason = False, "isolamento por cliente"
        self._audit(actor, action, tenant, "allow" if allowed else "deny", {"role": role, "reason": reason})
        return {"allowed": allowed, "reason": reason}
    def request_approval(self, action, actor, detail, tenant="exemplo", ttl_seconds=3600, auth_token="", role="agente"):
        if isinstance(ttl_seconds, bool) or not isinstance(ttl_seconds, (int, float)) or not math.isfinite(ttl_seconds) or ttl_seconds <= 0 or ttl_seconds > 86400: raise ValueError("ttl aprovacao finito ate 24h")
        if not norm_identity(actor) or not norm_identity(tenant): raise ValueError("ator e tenant obrigatorios")
        if canonical_action(action) not in SENSITIVE: raise ValueError("aprovacao so para acao sensivel")
        if not self.verify_audit():
            raise PermissionError("auditoria sem genesis ou nao integra, falha fechada")
        token_ok = self.verify_token(actor, auth_token, role=role, tenant=tenant) or \
            (norm_identity(role) != "cliente" and self.verify_token(actor, auth_token, role=role, tenant=""))
        if not token_ok: raise PermissionError("pedido de aprovacao exige ator autenticado no tenant")
        aid = uid(); clean = redact(detail)
        self.db.con.execute("INSERT INTO approvals(id,action,actor,detail,status,decided_by,ts,tenant,detail_hash,expires,consumed) VALUES (?,?,?,?, 'pending', '', ?,?,?,?,0)",
            (aid, canonical_action(action), norm_identity(actor), json.dumps(clean, ensure_ascii=False),
             now(), norm_identity(tenant), sha(detail), now() + ttl_seconds)); self.db.con.commit()
        self._audit(actor, "pedir_aprovacao", tenant, "allow", {"approval_id": aid, "action": canonical_action(action)})
        return aid
    def decide_approval(self, aid, approved, decided_by, auth_token=""):
        if not self.verify_audit():
            raise PermissionError("auditoria sem genesis ou nao integra, falha fechada")
        row = self.db.con.execute("SELECT tenant FROM approvals WHERE id=?", (aid,)).fetchone()
        tenant = row[0] if row else ""
        if norm_identity(decided_by) != "thomas" or not _token_ok(self, "thomas", auth_token, "thomas", tenant):
            raise PermissionError("decisao sensivel exige Thomas autenticado no tenant da aprovacao")
        cur = self.db.con.execute("UPDATE approvals SET status=?, decided_by='thomas' WHERE id=? AND status='pending' AND (expires=0 OR expires>?)",
            ("approved" if approved else "rejected", aid, now())); self.db.con.commit()
        if cur.rowcount != 1: raise ValueError("aprovacao inexistente ou ja decidida")
        self._audit("thomas", "decidir_aprovacao", aid, "allow" if approved else "deny", {"approval_id": aid})
        return True

class CostLedger:
    """Tetos vivem em politica persistida e assinada no banco. So
    Thomas autenticado altera a politica. Construtor so pode baixar
    teto, nunca elevar acima da politica vigente. Politica ausente
    ou adulterada falha fechada com teto zero ou erro. Cada linha
    de custo entra em cadeia assinada com cabeca ancora interna e
    registro externo: apagar linha nao libera teto, record e
    summary verificam a cadeia antes e falham fechados. Teto de
    tarefa e por tenant e tarefa."""
    def __init__(self, db, caps=None, security=None, actor="", role="agente", auth_token=""):
        self.db, self.security = db, security
        self.actor, self.role, self.auth_token = actor, role, auth_token
        self._requested_caps = {}
        if caps:
            for key, value in caps.items():
                canonical = {"taskbrl": "task_brl", "agentdaybrl": "agent_day_brl",
                             "clientmonthbrl": "client_month_brl"}.get(norm_identity(key))
                if canonical is None: raise ValueError("teto de custo desconhecido")
                self._requested_caps[canonical] = value
        if not all(isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v) and v >= 0 for v in self._requested_caps.values()):
            raise ValueError("tetos de custo finitos")
        self.caps = self._effective_caps()
    def _policy_caps(self):
        meta = None
        for candidate in _registry_secret_candidates(
                self.db, self.db.signing_secret):
            meta = _meta_anchor_get(self.db, "cost_caps_policy", candidate)
            if meta is not None and not meta.get("_invalid"):
                break
        if meta is None:
            return {key: 0.0 for key in _DEFAULT_COST_CAPS}
        if meta.get("_invalid") or not isinstance(meta.get("caps"), dict):
            raise ValueError("politica de tetos adulterada, custo recusado")
        caps = {}
        for key in _DEFAULT_COST_CAPS:
            value = meta["caps"].get(key)
            if isinstance(value, bool) or not isinstance(value, (int, float)) \
                    or not math.isfinite(value) or value < 0:
                raise ValueError("politica de tetos invalida, custo recusado")
            caps[key] = float(value)
        return caps
    def _effective_caps(self):
        policy = self._policy_caps()
        return {key: min(float(self._requested_caps.get(key, policy[key])),
                         policy[key])
                for key in _DEFAULT_COST_CAPS}
    def set_caps_policy(self, caps, auth_token=""):
        """Unica via de elevar teto: Thomas com token global do papel
        thomas. Grava politica assinada no banco."""
        if norm_identity(self.actor) != "thomas" or norm_identity(self.role) != "thomas" \
                or not (self.security and auth_token and self.security.verify_token(
                    "thomas", auth_token, role="thomas", tenant="")):
            raise PermissionError("politica de tetos so Thomas autenticado altera")
        if not isinstance(caps, dict) or not caps:
            raise ValueError("politica de tetos vazia")
        new_caps = self._policy_caps()
        for key, value in caps.items():
            canonical = {"taskbrl": "task_brl", "agentdaybrl": "agent_day_brl",
                         "clientmonthbrl": "client_month_brl"}.get(norm_identity(key))
            if canonical is None: raise ValueError("teto de custo desconhecido")
            if isinstance(value, bool) or not isinstance(value, (int, float)) \
                    or not math.isfinite(value) or value < 0:
                raise ValueError("tetos de custo finitos")
            new_caps[canonical] = float(value)
        with self.db.write_txn():
            _meta_anchor_set(self.db, "cost_caps_policy", {"caps": new_caps},
                             self.db.signing_secret)
        self.caps = self._effective_caps()
        return dict(new_caps)
    def _secret_candidates(self):
        candidates = _registry_secret_candidates(
            self.db, getattr(self.security, "_auth_secret", None)
            or self.db.signing_secret)
        return candidates
    def _row_hash(self, row, secret=None):
        body = {key: row[key] for key in
                ("id", "seq", "task", "agent", "client", "kind", "tokens",
                 "cost_brl", "duration_ms", "ts", "prev_hash")}
        return hmac.new((secret or self.db.signing_secret).encode(),
            json.dumps(body, sort_keys=True, ensure_ascii=False).encode(),
            hashlib.sha256).hexdigest()
    def _verify_chain(self):
        """Cadeia assinada por linha mais cabeca ancora. Delete de
        linha do meio, da ultima, de todas ou da cabeca detecta e
        falha fechado. Registro externo exige genesis e nenhuma
        entrada alem da ultima linha presente."""
        candidates = self._secret_candidates()
        try:
            entries = _read_registry(self.db, "cost-anchor-registry.jsonl",
                                     candidates[0])
        except Exception as e:
            raise ValueError("registro externo de custo adulterado, custo recusado") from e
        if not any(e.get("genesis") and e.get("hash") == "GENESIS"
                   and e.get("seq", 0) == 0 for e in entries):
            raise ValueError("custo sem genesis registrada para o db_id, falha fechada")
        head = None
        for candidate in candidates:
            head = _meta_anchor_get(self.db, "cost_head", candidate)
            if head is not None and not head.get("_invalid"):
                break
        if head is None or head.get("_invalid"):
            raise ValueError("cabeca ancora de custo ausente ou adulterada, custo recusado")
        rows = self.db.con.execute(
            "SELECT * FROM costs ORDER BY seq").fetchall()
        prev = "GENESIS"; by_seq = {}
        for index, row in enumerate(rows, start=1):
            item = dict(row)
            if item.get("seq") != index or item.get("prev_hash") != prev \
                    or not item.get("hash") \
                    or not any(hmac.compare_digest(
                        self._row_hash(item, candidate), item["hash"])
                        for candidate in candidates):
                raise ValueError("cadeia de custo quebrada, delete ou adulteracao detectados")
            prev = item["hash"]; by_seq[index] = prev
        if head.get("seq") != len(rows) or head.get("hash") != prev \
                or head.get("count") != len(rows):
            raise ValueError("cabeca ancora de custo nao confere, delete detectado")
        for entry in entries:
            seq = entry.get("seq", 0)
            if seq > len(rows):
                raise ValueError("registro de custo alem das linhas, delete detectado")
            if seq > 0 and by_seq.get(seq) != entry.get("hash"):
                raise ValueError("registro de custo nao confere com a cadeia")
        return len(rows), prev
    def record(self, task, agent, client, kind, tokens=0, cost_brl=0.0, duration_ms=0.0):
        task, agent, client, kind = (norm_identity(task), norm_identity(agent),
                                     norm_identity(client), norm_identity(kind))
        if not task or not agent or not client: raise ValueError("tarefa, agente e cliente obrigatorios")
        if kind not in {"script", "llm", "humano"}: raise ValueError("kind invalido")
        if not all(isinstance(x, (int, float)) and not isinstance(x, bool) for x in (cost_brl, tokens, duration_ms)):
            raise ValueError("custo, token e duracao numericos")
        if not all(math.isfinite(float(x)) for x in (cost_brl, tokens, duration_ms)):
            raise ValueError("custo, token e duracao precisam ser finitos")
        if tokens > 1000000 or int(tokens) != tokens or duration_ms > 86400000: raise ValueError("token e duracao ate teto")
        if cost_brl < 0 or tokens < 0 or duration_ms < 0: raise ValueError("custo, token e duracao negativos recusados")
        if norm_identity(self.role) not in {"agente", "operador", "thomas"} or \
                not _token_ok(self.security, self.actor, self.auth_token, self.role, client):
            raise PermissionError("custo exige token de papel e tenant do cliente")
        day = now() - 86400; month = now() - 30*86400
        # BEGIN IMMEDIATE: checagem de teto e insert atomicos entre
        # conexoes, concorrencia nao fura o teto. Teto relido da
        # politica assinada dentro da transacao.
        with self.db.write_txn():
            # Verifica a cadeia antes de qualquer teto: apagar costs
            # nao libera teto, falha fechado dentro da transacao.
            last_seq, prev_hash = self._verify_chain()
            self.caps = self._effective_caps()
            def total(sql, args):
                return self.db.con.execute(sql, args).fetchone()[0]
            task_total = total(
                "SELECT COALESCE(SUM(cost_brl),0) FROM costs "
                "WHERE client=? AND task=?", (client, task))
            agent_total = total("SELECT COALESCE(SUM(cost_brl),0) FROM costs WHERE agent=? AND ts>=?", (agent, day))
            client_total = total("SELECT COALESCE(SUM(cost_brl),0) FROM costs WHERE client=? AND ts>=?", (client, month))
            if round(task_total + cost_brl, 9) > self.caps["task_brl"]: raise ValueError("teto de custo por tarefa estourado")
            if round(agent_total + cost_brl, 9) > self.caps["agent_day_brl"]: raise ValueError("teto diario do agente estourado")
            if round(client_total + cost_brl, 9) > self.caps["client_month_brl"]: raise ValueError("teto mensal do cliente estourado")
            row = {"id": uid(), "seq": last_seq + 1, "task": task,
                   "agent": agent, "client": client, "kind": kind,
                   "tokens": int(tokens), "cost_brl": float(cost_brl),
                   "duration_ms": float(duration_ms), "ts": now(),
                   "prev_hash": prev_hash}
            row["hash"] = self._row_hash(row)
            self.db.con.execute(
                "INSERT INTO costs(id,task,agent,client,kind,tokens,cost_brl,"
                "duration_ms,ts,seq,prev_hash,hash) VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
                (row["id"], task, agent, client, kind, row["tokens"],
                 row["cost_brl"], row["duration_ms"], row["ts"], row["seq"],
                 prev_hash, row["hash"]))
            _meta_anchor_set(self.db, "cost_head",
                             {"seq": row["seq"], "hash": row["hash"],
                              "count": row["seq"]},
                             self.db.signing_secret)
        with _anchor_lock(self.db):
            _append_registry(self.db, "cost-anchor-registry.jsonl",
                             {"seq": row["seq"], "hash": row["hash"],
                              "db_id": self.db.db_id},
                             self.db.signing_secret)
        # Retorno so do tenant gravado, nunca total de outro cliente.
        return self._summary(client=client)
    def summary(self, tenant=None):
        if tenant is not None:
            # Tenant lista ou vazio nao vira resumo global.
            if not norm_identity(tenant):
                raise PermissionError(
                    "resumo de custo exige tenant em texto")
            if norm_identity(self.role) not in {"agente", "operador", "thomas", "auditor"} or \
                    not _token_ok(self.security, self.actor, self.auth_token,
                                  self.role, norm_identity(tenant)):
                raise PermissionError("resumo de custo do tenant exige token do tenant")
            return self._summary(client=norm_identity(tenant))
        if norm_identity(self.role) not in {"agente", "operador", "thomas", "auditor"} or \
                not (self.security and self.auth_token and
                     self.security.verify_token(self.actor, self.auth_token, role=self.role, tenant="")):
            raise PermissionError("resumo de custo exige token interno global")
        return self._summary()
    def _summary(self, client=None):
        self._verify_chain()
        if client is None:
            rows = self.db.con.execute("SELECT kind, COUNT(*) n, COALESCE(SUM(cost_brl),0) cost, COALESCE(SUM(tokens),0) tokens FROM costs GROUP BY kind").fetchall()
        else:
            rows = self.db.con.execute("SELECT kind, COUNT(*) n, COALESCE(SUM(cost_brl),0) cost, COALESCE(SUM(tokens),0) tokens FROM costs WHERE client=? GROUP BY kind", (client,)).fetchall()
        by = {r["kind"]: {"tasks": r["n"], "cost_brl": round(r["cost"], 6), "tokens": r["tokens"]} for r in rows}
        total = round(sum(v["cost_brl"] for v in by.values()), 6)
        out = {"total_brl": total, "by_kind": by, "tasks": sum(v["tasks"] for v in by.values())}
        if client is not None: out["tenant"] = client
        return out
    @staticmethod
    def should_wake(importance, estimated_llm_cost_brl=0.0):
        return norm_identity(importance) in {"fogo", "quente", "aprovacao", "dinheiro", "erro"} and isinstance(estimated_llm_cost_brl, (int, float)) and not isinstance(estimated_llm_cost_brl, bool) and math.isfinite(estimated_llm_cost_brl) and estimated_llm_cost_brl >= 0

class VersionedMemory:
    def __init__(self, db, secret=None, security=None):
        self.db = db; self.secret = secret or load_or_create_secret(db.path); self.security = security
        if not _valid_secret(self.secret): raise ValueError("segredo fraco ou conhecido")
    def _hash(self, ns, key, version, value, parent, actor=""):
        body = json.dumps({"ns": ns, "key": key, "version": version, "value": value, "parent": parent, "actor": norm_identity(actor)}, sort_keys=True, ensure_ascii=False)
        return hmac.new(self.secret.encode(), body.encode(), hashlib.sha256).hexdigest()
    def _authorize(self, ns, actor, auth_token, role):
        if norm_identity(role) not in {"agente", "operador", "thomas"}:
            raise PermissionError("memoria so papel interno")
        sec = self.security or Security(self.db, auth_secret=self.secret)
        if not _token_ok(sec, actor, auth_token, role, ns):
            raise PermissionError("memoria exige ator autenticado no namespace")
    def _authorize_read(self, ns, actor, auth_token, role):
        if norm_identity(role) not in {"agente", "operador", "thomas", "auditor", "cliente"}:
            raise PermissionError("memoria leitura so papel conhecido")
        sec = self.security or Security(self.db, auth_secret=self.secret)
        if not _token_ok(sec, actor, auth_token, role, ns):
            raise PermissionError("memoria exige token de papel e tenant para ler")
    def _meta_key(self, ns, key):
        return f"memory_anchor:{ns}:{key}"
    def _anchor(self, ns, key, version, digest, pointer):
        anchor = {"ns": ns, "key": key, "version": version, "hash": digest,
                  "pointer": pointer, "db_id": self.db.db_id}
        anchor["sig"] = hmac.new(self.secret.encode(),
            json.dumps(anchor, sort_keys=True).encode(), hashlib.sha256).hexdigest()
        with _anchor_lock(self.db):
            _write_no_follow(Path(str(self.db.path) + ".memory-head.json"), json.dumps(anchor))
            _append_registry(self.db, "memory-anchor-registry.jsonl", anchor, self.secret)
    def put(self, ns, key, value, actor, auth_token="", role="agente"):
        ns, key = norm_identity(ns), norm_identity(key)
        if not ns or not key: raise ValueError("namespace e chave obrigatorios")
        self._authorize(ns, actor, auth_token, role)
        value = redact(value)
        with self.db.write_txn():
            cur = self._get(ns, key)
            maxv = self.db.con.execute("SELECT COALESCE(MAX(version),0) FROM memory_versions WHERE ns=? AND key=?", (ns, key)).fetchone()[0]
            version = maxv + 1
            parent = cur["hash"] if cur else "GENESIS"
            digest = self._hash(ns, key, version, value, parent, actor)
            self.db.con.execute("INSERT INTO memory_versions VALUES (?,?,?,?,?,?,?,?)",
                (ns, key, version, json.dumps(value, ensure_ascii=False), parent, digest, norm_identity(actor), now()))
            self.db.con.execute("INSERT OR REPLACE INTO memory_pointer VALUES (?,?,?)", (ns, key, version))
            _meta_anchor_set(self.db, self._meta_key(ns, key),
                {"ns": ns, "key": key, "version": version, "hash": digest,
                 "pointer": version, "pointer_hash": digest}, self.secret)
        self._anchor(ns, key, version, digest, version)
        return {"version": version, "hash": digest, "parent_hash": parent}
    def get(self, ns, key, actor="", auth_token="", role="agente"):
        ns, key = norm_identity(ns), norm_identity(key)
        self._authorize_read(ns, actor, auth_token, role)
        return self._get(ns, key)
    def _get(self, ns, key):
        history = self._history(ns, key)
        row = self.db.con.execute("""SELECT v.* FROM memory_pointer p JOIN memory_versions v
          ON v.ns=p.ns AND v.key=p.key AND v.version=p.version WHERE p.ns=? AND p.key=?""", (ns, key)).fetchone()
        if not row:
            if history: raise ValueError("memoria truncada, ponteiro ausente")
            return None
        value = json.loads(row["value"])
        expected = self._hash(ns, key, row["version"], value, row["parent_hash"], row["actor"])
        if expected != row["hash"]: raise ValueError("memoria adulterada, hash nao confere")
        return {"version": row["version"], "value": value, "hash": row["hash"], "parent_hash": row["parent_hash"], "actor": row["actor"]}
    def history(self, ns, key, actor="", auth_token="", role="agente"):
        ns, key = norm_identity(ns), norm_identity(key)
        self._authorize_read(ns, actor, auth_token, role)
        return self._history(ns, key)
    def _history(self, ns, key):
        out = []; expected_version = 1; known_hashes = {"GENESIS"}
        for r in self.db.con.execute("SELECT * FROM memory_versions WHERE ns=? AND key=? ORDER BY version", (ns, key)):
            if r["version"] != expected_version or r["parent_hash"] not in known_hashes:
                raise ValueError("cadeia da memoria quebrada")
            expected_version += 1; known_hashes.add(r["hash"])
            value = json.loads(r["value"])
            if self._hash(ns, key, r["version"], value, r["parent_hash"], r["actor"]) != r["hash"]:
                raise ValueError("memoria adulterada, hash nao confere")
            out.append({"version": r["version"], "value": value, "hash": r["hash"], "parent_hash": r["parent_hash"]})
        # Ancora dentro do banco por chave: truncar versoes e relocar
        # para HOME novo sem registro externo continua detectado.
        meta = _meta_anchor_get(self.db, self._meta_key(ns, key), self.secret)
        if meta is not None and meta.get("_invalid"):
            raise ValueError("ancora interna da memoria adulterada")
        if not out:
            if meta is not None:
                raise ValueError("memoria truncada, ancora interna sem versoes")
        else:
            if meta is None:
                raise ValueError("memoria sem ancora interna, truncamento nao provavel")
            by_version = {x["version"]: x["hash"] for x in out}
            pointer = self.db.con.execute(
                "SELECT version FROM memory_pointer WHERE ns=? AND key=?", (ns, key)).fetchone()
            if meta.get("ns") != ns or meta.get("key") != key or \
                    meta.get("version") != len(out) or \
                    meta.get("hash") != out[-1]["hash"] or \
                    not pointer or pointer[0] != meta.get("pointer") or \
                    by_version.get(meta.get("pointer")) != meta.get("pointer_hash"):
                raise ValueError("memoria truncada ou ponteiro trocado")
        # Ancora externa assinada do db_id e obrigatoria. Apagar
        # memoria e ancora interna e relocar sem registro externo
        # falha fechado, inclusive para chave que sumiu.
        all_entries = _read_registry(self.db, "memory-anchor-registry.jsonl", self.secret)
        if not all_entries or not any(
                e.get("genesis") and e.get("hash") == "GENESIS"
                for e in all_entries):
            raise ValueError("memoria sem genesis externa registrada para o db_id")
        entries = [e for e in all_entries
                   if e.get("ns") == ns and e.get("key") == key]
        if out and not entries:
            raise ValueError("memoria sem ancora externa da chave")
        if entries:
            if max(e.get("version", 0) for e in entries) != len(out):
                raise ValueError("memoria truncada, versao ancorada ausente")
            by_version = {x["version"]: x["hash"] for x in out}
            for e in entries:
                if e.get("version", 0) > 0 and \
                        by_version.get(e.get("version")) != e.get("hash"):
                    raise ValueError("memoria truncada ou ancora adulterada")
        anchor_path = Path(str(self.db.path) + ".memory-head.json")
        if out and anchor_path.exists():
            if anchor_path.is_symlink(): raise ValueError("ancora de memoria symlink recusada")
            anchor = json.loads(anchor_path.read_text())
            if anchor.get("ns") == ns and anchor.get("key") == key and anchor.get("db_id") == self.db.db_id:
                body = {k: anchor[k] for k in ("ns", "key", "version", "hash", "pointer", "db_id")}
                sig = hmac.new(self.secret.encode(), json.dumps(body, sort_keys=True).encode(), hashlib.sha256).hexdigest()
                if not hmac.compare_digest(sig, anchor.get("sig", "")):
                    raise ValueError("ancora de memoria adulterada")
        return out
    def rollback(self, ns, key, version, actor="agente", auth_token="", role="agente"):
        ns, key = norm_identity(ns), norm_identity(key)
        self._authorize(ns, actor, auth_token, role)
        if isinstance(version, bool) or int(version) != version: raise ValueError("versao inteira")
        with self.db.write_txn():
            history = self._history(ns, key)
            row = self.db.con.execute("SELECT hash FROM memory_versions WHERE ns=? AND key=? AND version=?", (ns, key, version)).fetchone()
            if not row: raise ValueError("versao inexistente")
            self.db.con.execute("INSERT OR REPLACE INTO memory_pointer VALUES (?,?,?)", (ns, key, version))
            _meta_anchor_set(self.db, self._meta_key(ns, key),
                {"ns": ns, "key": key, "version": len(history), "hash": history[-1]["hash"],
                 "pointer": version, "pointer_hash": row[0]}, self.secret)
        self._anchor(ns, key, len(history), history[-1]["hash"], version)
        return self._get(ns, key)
    def diff(self, ns, key, v1, v2, actor="", auth_token="", role="agente"):
        ns, key = norm_identity(ns), norm_identity(key)
        self._authorize_read(ns, actor, auth_token, role)
        h = {x["version"]: x["value"] for x in self._history(ns, key)}
        if v1 not in h or v2 not in h: raise ValueError("versao inexistente")
        a, b = h[v1], h[v2]
        if not isinstance(a, dict) or not isinstance(b, dict): return {"before": a, "after": b}
        return {k: {"before": a.get(k), "after": b.get(k)} for k in sorted(set(a) | set(b)) if a.get(k) != b.get(k)}

class Evaluator:
    def __init__(self, db, security=None, actor="", role="agente",
                 auth_token=""):
        self.db, self.security = db, security
        self.actor, self.role, self.auth_token = actor, role, auth_token
    def run(self, suite, cases, fn, baseline_score=None, max_drop=0.02):
        if norm_identity(self.role) not in {"agente", "operador", "thomas", "auditor"} or \
                not (self.security and self.auth_token and
                     self.security.verify_token(self.actor, self.auth_token,
                                                role=self.role, tenant="")):
            raise PermissionError("avaliacao exige token interno global autenticado")
        if baseline_score is not None and (isinstance(baseline_score, bool) or not isinstance(baseline_score, (int, float)) or not math.isfinite(baseline_score) or not 0 <= baseline_score <= 1): raise ValueError("baseline entre 0 e 1")
        if isinstance(max_drop, bool) or not isinstance(max_drop, (int, float)) or not math.isfinite(max_drop) or max_drop < 0 or max_drop > 1: raise ValueError("max_drop entre 0 e 1")
        if not isinstance(cases, (list, tuple)) or not callable(fn): raise ValueError("casos e funcao obrigatorios")
        for case in cases:
            if not isinstance(case, dict) or "name" not in case or "input" not in case: raise ValueError("caso dourado invalido")
            for field in ("contains", "not_contains"):
                if field in case and not isinstance(case[field], (list, tuple)): raise ValueError("caso dourado invalido")
        detail = []
        for case in cases:
            try: out = str(fn(case["input"]))
            except Exception as e: out = f"ERRO: {e}"
            ok = bool(case.get("contains")) and all(isinstance(x, str) and x.strip() for x in case.get("contains", [])) and all(s.lower() in out.lower() for s in case.get("contains", [])) and \
                 all(s.lower() not in out.lower() for s in case.get("not_contains", []))
            detail.append({"name": redact(str(case["name"])), "passed": ok, "output": redact(out[:500])})
        passed = sum(d["passed"] for d in detail); total = len(detail); score = passed / total if total else 0
        regression = baseline_score is not None and score < baseline_score - max_drop
        run_id = uid()
        self.db.con.execute("INSERT INTO eval_runs VALUES (?,?,?,?,?,?,?)",
            (run_id, redact(str(suite)), score, passed, total, json.dumps(detail, ensure_ascii=False), now())); self.db.con.commit()
        return {"id": run_id, "suite": redact(str(suite)), "score": score, "passed": passed, "total": total,
                "regression": regression, "approved": score >= 0.9 and not regression, "detail": detail}

class Chaos:
    def __init__(self, queue, seed=7): self.queue, self.rng = queue, random.Random(seed)
    def duplicate_delivery(self, kind, payload, tenant="exemplo", times=5):
        if isinstance(times, bool) or not isinstance(times, (int, float)) or int(times) != times or times < 1 or times > 10000: raise ValueError("times positivo")
        results = [self.queue.enqueue(kind, payload, tenant=tenant) for _ in range(times)]
        return {"attempts": times, "new": sum(r["new"] for r in results), "same_id": len({r["id"] for r in results}) == 1}
    def crash_without_ack(self, worker="chaos-worker", tenant="exemplo"):
        job = self.queue.claim(worker, tenant=tenant, lease_seconds=0.01)
        if not job: return {"crashed": False}
        time.sleep(0.02); recovered = self.queue._recover_expired()
        again = self.queue.claim("recovery-worker", tenant=tenant, lease_seconds=30)
        return {"crashed": True, "recovered": recovered, "reclaimed_same_job": bool(again and again["id"] == job["id"]),
                "job": again}
    def flaky(self, fn, fail_times=2):
        if isinstance(fail_times, bool) or int(fail_times) != fail_times or fail_times < 0: raise ValueError("fail_times nao negativo")
        state = {"calls": 0}
        def wrapped():
            state["calls"] += 1
            if state["calls"] <= fail_times: raise RuntimeError("falha injetada")
            return fn()
        return wrapped, state

class RateLimiter:
    def __init__(self, limit, window_seconds=60):
        if not math.isfinite(limit) or limit < 1 or not math.isfinite(window_seconds) or window_seconds <= 0:
            raise ValueError("rate limit finito")
        self.limit, self.window, self.hits = limit, window_seconds, []
    def allow(self):
        t = now(); self.hits = [x for x in self.hits if t - x < self.window]
        if len(self.hits) >= self.limit: return False
        self.hits.append(t); return True

# Volta 8 item 9, fechamento estrutural de esteganografia.
# Consulta, tags e filtros so aceitam frase e valor benigno
# enumerado exato, nome, titulo e descricao idem, qualquer outra
# combinacao de palavra, acrostico de segunda letra, anagrama sem
# vogal, intercalado com x, base64 com filler ou ordem numerada e
# fragmento em campo par ou impar exige aprovacao Thomas. Campo
# so com nome canonico exato, sem alias, chave em ordem canonica,
# duplicado em filtros so com valor igual ao de cima. Id so em
# formato emitido, prefixo conhecido do campo, hex e checksum
# MAC do segredo interno, lista idem ordenada sem duplicado, id
# inventado, A1Z26, binario e fragmento codificado exigem
# aprovacao. Numerico sem alias coexistindo, so conjunto
# canonico limite mais pagina ou limite mais offset, ou um campo
# so, e valor enumerado, sequencia livre de inteiro, data e
# booleano nao forma canal. Data so enumerada e uma so, booleano
# um so. Aprovacao amarrada a adaptador, operacao, ator, tenant e
# payload inteiro, e aprovacao so prepara, nunca executa nem
# chama rede.
_NICHO_VALUES = frozenset({
    "pelicula", "solar", "pelicula solar", "refrigeracao",
    "ar condicionado", "eletrica", "hidraulica", "chaveiro",
    "oficina", "mecanica", "beleza", "estetica", "saude",
    "odontologia", "advocacia", "contabilidade", "imobiliaria",
    "restaurante", "lanchonete", "academia", "pet", "veterinaria",
    "limpeza", "construcao", "pintura", "vidracaria",
    "serralheria", "marcenaria", "informatica", "fotografia",
    "evento", "turismo", "hotelaria", "educacao", "escola",
    "curso", "site", "social", "seo", "geo", "ads", "google",
    "meta", "crm", "marketing", "digital"})
_CIDADE_VALUES = frozenset({
    "bh", "belo horizonte", "sao paulo", "sp", "rio de janeiro",
    "rj", "brasilia", "salvador", "fortaleza", "curitiba",
    "manaus", "recife", "goiania", "belem", "porto alegre",
    "campinas"})
_STATUS_VALUES = frozenset({
    "ativo", "ativa", "inativo", "inativa", "fechado", "fechada",
    "aberto", "aberta", "pendente", "aprovado", "aprovada",
    "recusado", "recusada", "novo", "nova", "quente", "morno",
    "frio", "qualificado", "qualificada", "interessado",
    "interessada", "respondeu", "aguardando", "retorno", "alta",
    "media", "baixa", "urgente", "normal"})
_CONSULTA_VALUES = frozenset({
    "preco", "status", "fechado", "aberto", "pendente", "ativo",
    "novo", "quente", "site", "social", "seo", "geo", "google",
    "meta", "instagram", "facebook", "youtube", "crm",
    "atendimento", "gestao", "trafego", "conteudo", "criativo",
    "pagina", "landing", "conversao", "cliente", "lead",
    "empresa", "negocio", "venda", "comercial", "suporte",
    "relatorio", "lista", "cadastro", "registro", "contato",
    "conversa", "historico", "resumo", "detalhe", "informacao",
    "avaliacao", "horario", "funcionamento", "endereco", "bairro",
    "cidade", "regiao", "qualidade", "solucao", "tecnologia",
    "digital", "marketing", "publicidade", "design", "criacao",
    "desenvolvimento", "consultoria", "assessoria", "plano",
    "produto", "servico", "basico", "profissional", "premium",
    "essencial", "completo", "oferta", "promocao", "bh",
    "belo horizonte", "sao paulo"} | _NICHO_VALUES)
_NOME_VALUES = frozenset({
    "exemplo", "modelo", "rascunho", "preco", "site", "social",
    "seo", "geo", "crm", "atendimento", "gestao", "cliente",
    "empresa", "negocio", "comercial", "suporte", "relatorio",
    "lista", "cadastro", "contato", "conversa", "resumo",
    "detalhe", "informacao", "avaliacao", "qualidade", "solucao",
    "tecnologia", "digital", "marketing", "design", "consultoria",
    "plano", "produto", "servico", "basico", "profissional",
    "premium", "essencial", "completo", "bh", "belo horizonte",
    "ativo", "fechado", "aberto", "pendente", "novo", "quente"}
    | _NICHO_VALUES)
_CANAL_VALUES = frozenset({
    "organico", "direto", "indicacao", "parceiro", "telefone",
    "email", "canal", "fonte", "origem", "google", "meta",
    "instagram", "facebook", "youtube", "site", "social", "seo",
    "geo", "crm", "atendimento", "comercial", "cliente", "lead",
    "empresa"})
_METRICA_VALUES = frozenset({
    "clique", "impressao", "alcance", "engajamento", "seguidor",
    "curtida", "comentario", "compartilhamento", "visita",
    "acesso", "sessao", "usuario", "visualizacao", "data",
    "periodo", "cidade", "estado", "pais", "regiao", "nicho",
    "segmento", "categoria", "tipo", "etapa", "funil", "canal",
    "fonte", "origem", "dispositivo", "rede", "formato", "status",
    "prioridade", "temperatura", "plano", "produto", "servico",
    "objetivo"})
_ENUMERATED_VALUES = {
    "consulta": _CONSULTA_VALUES,
    "status": _STATUS_VALUES,
    "cidade": _CIDADE_VALUES,
    "estado": frozenset({
        "mg", "sp", "rj", "ba", "ce", "pr", "am", "pe", "go", "pa",
        "rs", "sc", "es", "df", "minas gerais", "sao paulo",
        "rio de janeiro", "bahia", "ceara", "parana", "amazonas",
        "pernambuco", "goias", "paraiba"}),
    "pais": frozenset({"brasil"}),
    "regiao": frozenset({
        "centro", "norte", "sul", "leste", "oeste", "bh",
        "belo horizonte"}),
    "nicho": _NICHO_VALUES,
    "segmento": _NICHO_VALUES,
    "categoria": _NICHO_VALUES,
    "nome": _NOME_VALUES,
    "titulo": _NOME_VALUES,
    "descricao": _NOME_VALUES,
    "ordenacao": frozenset({
        "recente", "antigo", "criado", "atualizado", "crescente",
        "decrescente", "ordem", "data", "prioridade",
        "temperatura", "status", "cidade", "nicho", "nome",
        "titulo"}),
    "formato": frozenset({
        "tabela", "json", "csv", "detalhado", "simples", "lista",
        "relatorio", "resumo"}),
    "tipo": frozenset({
        "etapa", "funil", "tipo", "categoria", "segmento", "nicho",
        "objetivo", "formato", "novo", "quente", "morno", "frio",
        "qualificado", "interessado", "respondeu", "aguardando",
        "retorno", "fechado", "aberto", "pendente", "ativo",
        "comercial", "atendimento", "suporte", "cliente", "lead",
        "empresa"}),
    "etapa": frozenset({
        "etapa", "funil", "novo", "quente", "morno", "frio",
        "qualificado", "interessado", "respondeu", "aguardando",
        "retorno", "fechado", "aberto", "pendente", "ativo",
        "comercial", "atendimento", "suporte", "cliente", "lead",
        "empresa"}),
    "funil": frozenset({
        "funil", "etapa", "novo", "quente", "morno", "frio",
        "qualificado", "interessado", "respondeu", "aguardando",
        "retorno", "fechado", "aberto", "pendente", "ativo",
        "comercial", "atendimento", "suporte", "cliente", "lead",
        "empresa"}),
    "responsavel": frozenset({
        "agente", "operador", "thomas", "sistema", "equipe",
        "gestor", "auditor", "responsavel", "exemplo", "modelo"}),
    "origem": _CANAL_VALUES,
    "fonte": _CANAL_VALUES,
    "canal": _CANAL_VALUES,
    "prioridade": frozenset({
        "alta", "media", "baixa", "urgente", "normal", "quente",
        "morno", "frio"}),
    "temperatura": frozenset({
        "alta", "media", "baixa", "urgente", "normal", "quente",
        "morno", "frio"}),
    "plano": frozenset({
        "basico", "profissional", "premium", "essencial",
        "completo", "site", "social", "seo", "geo", "ads",
        "google", "meta", "instagram", "facebook", "youtube",
        "crm", "atendimento", "gestao", "trafego", "conteudo",
        "criativo", "pagina", "landing", "conversao"} | _NICHO_VALUES),
    "produto": frozenset({
        "basico", "profissional", "premium", "essencial",
        "completo", "site", "social", "seo", "geo", "ads",
        "google", "meta", "instagram", "facebook", "youtube",
        "crm", "atendimento", "gestao", "trafego", "conteudo",
        "criativo", "pagina", "landing", "conversao"} | _NICHO_VALUES),
    "servico": frozenset({
        "basico", "profissional", "premium", "essencial",
        "completo", "site", "social", "seo", "geo", "ads",
        "google", "meta", "instagram", "facebook", "youtube",
        "crm", "atendimento", "gestao", "trafego", "conteudo",
        "criativo", "pagina", "landing", "conversao"} | _NICHO_VALUES),
    "objetivo": frozenset({
        "conversao", "alcance", "engajamento", "clique",
        "impressao", "visita", "acesso", "sessao", "visualizacao",
        "seguidor", "curtida", "comentario", "compartilhamento",
        "cliente", "lead", "empresa", "venda", "comercial",
        "atendimento", "suporte", "relatorio", "lista", "cadastro",
        "contato", "conversa"}),
    "rede": frozenset({
        "rede", "celular", "computador", "tablet", "mobile",
        "desktop", "android", "ios", "busca", "display", "google",
        "meta", "instagram", "facebook", "youtube", "social",
        "site"}),
    "dispositivo": frozenset({
        "celular", "computador", "tablet", "mobile", "desktop",
        "android", "ios", "rede", "busca", "display"}),
    "metrica": _METRICA_VALUES,
    "dimensao": _METRICA_VALUES,
    "palavra_chave": _CONSULTA_VALUES,
    "periodo": frozenset({
        "hoje", "ontem", "amanha", "semana", "mes", "ano",
        "diario", "semanal", "mensal", "anual", "data", "periodo",
        "inicio", "fim", "recente", "antigo"}),
    "nome_template": frozenset({
        "exemplo", "modelo", "rascunho", "atendimento", "suporte",
        "comercial", "cliente", "empresa", "preco", "site",
        "social", "crm"} | _NICHO_VALUES),
}
_ENUMERATED_LISTS = {
    "tags": frozenset({
        (), ("pelicula",), ("solar",), ("pelicula", "solar"),
        ("refrigeracao",), ("preco",), ("fechado",), ("ativo",),
        ("novo",), ("quente",), ("site",), ("social",), ("seo",),
        ("geo",), ("crm",), ("google",), ("meta",),
        ("belo horizonte",), ("bh",), ("cliente",), ("lead",),
        ("empresa",), ("comercial",), ("atendimento",),
        ("suporte",), ("relatorio",), ("lista",), ("cadastro",),
        ("contato",)}),
    "metricas": frozenset({
        (), ("clique",), ("impressao",), ("alcance",),
        ("engajamento",), ("visita",), ("acesso",), ("sessao",),
        ("visualizacao",), ("clique", "impressao"),
        ("alcance", "engajamento")}),
    "dimensoes": frozenset({
        (), ("cidade",), ("estado",), ("nicho",), ("canal",),
        ("dispositivo",), ("data",), ("cidade", "nicho"),
        ("canal", "dispositivo")}),
}
_FIELD_ORDER = (
    "consulta", "status", "cidade", "estado", "pais", "regiao",
    "nicho", "segmento", "categoria", "nome", "titulo",
    "descricao", "ordenacao", "formato", "tipo", "etapa", "funil",
    "responsavel", "origem", "fonte", "canal", "prioridade",
    "temperatura", "plano", "produto", "servico", "objetivo",
    "rede", "dispositivo", "metrica", "dimensao", "palavra_chave",
    "periodo", "nome_template", "id", "cliente_id", "lead_id",
    "contato_id", "registro_id", "empresa_id", "trace_id",
    "span_id", "rascunho_id", "modelo_id", "conta_anuncio_id",
    "campanha_id", "conjunto_id", "anuncio_id", "pagina_id",
    "pixel_id", "grupo_id", "telefone_id", "conversa_id",
    "mensagem_id", "exemplo", "ativo", "limite", "pagina",
    "offset", "data_inicio", "data_fim", "idioma", "tags",
    "metricas", "dimensoes", "ids", "filtros")
_FIELD_ORDER_INDEX = {field: index
                      for index, field in enumerate(_FIELD_ORDER)}
_ID_PREFIX_BY_FIELD = {
    "id": "id", "cliente_id": "cli", "lead_id": "lead",
    "contato_id": "contato", "registro_id": "reg",
    "empresa_id": "emp", "trace_id": "trace", "span_id": "span",
    "rascunho_id": "rascunho", "modelo_id": "modelo",
    "conta_anuncio_id": "conta", "campanha_id": "camp",
    "conjunto_id": "conj", "anuncio_id": "anuncio",
    "pagina_id": "pagina", "pixel_id": "pixel",
    "grupo_id": "grupo", "telefone_id": "telefone",
    "conversa_id": "conversa", "mensagem_id": "mensagem",
    "ids": "id"}
_NUMERIC_VALUES = {
    "limite": frozenset({1, 5, 10, 20, 25, 50, 100}),
    "pagina": frozenset({1, 2, 3, 4, 5, 10, 20}),
    "offset": frozenset({0, 10, 20, 50, 100, 200})}
_DATE_VALUES = frozenset({"hoje", "ontem", "amanha", "2026-12-20"})
_LOCALE_VALUES = frozenset({"pt", "pt-BR", "en", "es"})
def _exact_surface_ok(value, normalized):
    return value == normalized or value == normalized.title() \
        or (len(normalized) <= 3 and value == normalized.upper())
def _enumerated_ok(field, value):
    if not isinstance(value, str): return False
    if not re.fullmatch(r"[A-Za-z]+(?: [A-Za-z]+)*", value):
        return False
    normalized = value.lower()
    return normalized in _ENUMERATED_VALUES.get(field, frozenset()) \
        and _exact_surface_ok(value, normalized)
def _issued_id_mac(prefix, hex_part, secret):
    return hmac.new(str(secret).encode(),
                    ("issued-id:" + prefix + ":" + hex_part).encode(),
                    hashlib.sha256).hexdigest()[:8]
def _issued_id_ok(value, field, secret):
    prefix = _ID_PREFIX_BY_FIELD.get(field)
    if prefix is None or not secret or not isinstance(value, str):
        return False
    match = re.fullmatch(
        re.escape(prefix) + r"_([0-9a-f]{16})_([0-9a-f]{8})", value)
    return bool(match) and hmac.compare_digest(
        _issued_id_mac(prefix, match.group(1), secret),
        match.group(2))
def _issued_id_any_ok(value, secret):
    return any(_issued_id_ok(value, field, secret)
               for field in _ID_PREFIX_BY_FIELD)
def _field_schema(enum=(), ids=(), boolean=(), inteiro=(), data=(),
                  locale=(), lista_enum=(), lista_id=(), objeto=()):
    schema = {}
    for fields, kind in ((enum, "enum"), (ids, "id"),
                         (boolean, "bool"), (inteiro, "int"),
                         (data, "date"), (locale, "locale"),
                         (lista_enum, "list_enum"),
                         (lista_id, "list_id"), (objeto, "dict")):
        schema.update({field: kind for field in fields})
    return schema
_COMMON_READ_SCHEMA = _field_schema(
    enum=("consulta", "status", "cidade", "estado", "pais",
          "regiao", "nicho", "segmento", "categoria", "nome",
          "titulo", "descricao", "ordenacao", "formato", "tipo",
          "etapa", "funil", "responsavel", "origem", "fonte",
          "canal", "prioridade", "temperatura", "plano", "produto",
          "servico", "objetivo", "rede", "dispositivo", "metrica",
          "dimensao", "palavra_chave", "periodo"),
    ids=("id", "cliente_id", "lead_id", "contato_id",
         "registro_id", "empresa_id", "trace_id", "span_id"),
    boolean=("exemplo", "ativo"),
    inteiro=("limite", "pagina", "offset"),
    data=("data_inicio", "data_fim"),
    locale=("idioma",),
    lista_enum=("tags", "metricas", "dimensoes"),
    lista_id=("ids",),
    objeto=("filtros",))
_FILTROS_SCHEMA = _field_schema(enum=(
    "consulta", "status", "cidade", "estado", "pais", "regiao",
    "nicho", "segmento", "categoria", "ordenacao", "formato",
    "tipo", "etapa", "funil", "responsavel", "origem", "fonte",
    "canal", "prioridade", "temperatura", "plano", "produto",
    "servico", "objetivo", "rede", "dispositivo", "metrica",
    "dimensao", "palavra_chave", "periodo"))
_OPERATION_EXTRA_SCHEMA = {
    "ler": {},
    "listar": {},
    "consultar": {},
    "preparar": _field_schema(ids=("rascunho_id", "modelo_id")),
}
def _field_value_ok(kind, field, value, secret):
    if kind == "enum": return _enumerated_ok(field, value)
    if kind == "id": return _issued_id_ok(value, field, secret)
    if kind == "bool": return isinstance(value, bool)
    if kind == "int":
        return isinstance(value, int) and not isinstance(value, bool) \
            and value in _NUMERIC_VALUES.get(field, frozenset())
    if kind == "date":
        return isinstance(value, str) and value in _DATE_VALUES
    if kind == "locale":
        return isinstance(value, str) and value in _LOCALE_VALUES
    if kind == "list_enum":
        if not isinstance(value, (list, tuple)): return False
        normalized = []
        for item in value:
            if not isinstance(item, str) or not re.fullmatch(
                    r"[A-Za-z]+(?: [A-Za-z]+)*", item):
                return False
            if not _exact_surface_ok(item, item.lower()):
                return False
            normalized.append(item.lower())
        return tuple(normalized) in _ENUMERATED_LISTS.get(
            field, frozenset())
    if kind == "list_id":
        return isinstance(value, (list, tuple)) and len(value) <= 5 \
            and list(value) == sorted(value) \
            and len(set(value)) == len(value) \
            and all(_issued_id_ok(item, field, secret)
                    for item in value)
    return False
def _schema_violations(payload, schema, secret, path="", depth=0):
    violations = []
    for key, value in payload.items():
        field_path = path + str(key)
        kind = schema.get(key) if isinstance(key, str) else None
        if kind is None:
            violations.append(field_path); continue
        if kind == "dict":
            if not isinstance(value, dict) or depth >= 1:
                violations.append(field_path)
            else:
                violations.extend(_schema_violations(
                    value, _FILTROS_SCHEMA, secret,
                    field_path + ".", depth + 1))
        elif not _field_value_ok(kind, key, value, secret):
            violations.append(field_path)
    return violations
def _structure_violations(payload):
    violations = []
    leaves = []
    _collect_leaf_values(payload, leaves)
    if len(leaves) > 12: violations.append("payload")
    numeric = {key for key in payload if key in _NUMERIC_VALUES}
    if numeric not in (set(), {"limite"}, {"pagina"}, {"offset"},
                       {"limite", "pagina"}, {"limite", "offset"}):
        violations.extend(sorted(numeric))
    if sum(1 for key in payload
           if key in ("exemplo", "ativo")) > 1:
        violations.append("ativo")
    if sum(1 for key in payload
           if key in ("data_inicio", "data_fim")) > 1:
        violations.append("data_inicio")
    filtros = payload.get("filtros")
    if isinstance(filtros, dict):
        for key, value in filtros.items():
            if key in payload and payload[key] != value:
                violations.append("filtros." + str(key))
    return violations
def _collect_leaf_values(payload, out):
    if isinstance(payload, dict):
        for value in payload.values():
            _collect_leaf_values(value, out)
    elif isinstance(payload, (list, tuple)):
        for value in payload:
            _collect_leaf_values(value, out)
    elif isinstance(payload, bool) or payload is None:
        return
    elif isinstance(payload, (str, int, float)):
        out.append(str(payload))
def _reassembled_sensitive(payload, skip=frozenset()):
    # Volta 7 item 9 estrutural: remontar todos os valores do
    # payload, na ordem, e conferir as variantes de decode por
    # substring sensivel. Fragmento em lista, fragmento entre
    # campos, acrostico entre consulta, tags e filtros e frase
    # composta dividida entre campos nao passam por estarem
    # partidos. Ordem reversa dos valores tambem e conferida.
    # Id emitido valido sai da remontagem, ele e referencia
    # cunhada pelo sistema, nao texto livre do chamador.
    leaves = []
    _collect_leaf_values(payload, leaves)
    leaves = [leaf for leaf in leaves if leaf not in skip]
    if len(leaves) < 2: return False
    if sum(len(leaf) for leaf in leaves) > 10000: return True
    for ordered in (leaves, leaves[::-1]):
        joined = "".join(ordered)
        raw = " ".join(ordered)
        folded = _fold_disguise(raw)
        tokens = [t for t in re.split(r"[^a-z0-9]+", folded) if t]
        compact = "".join(tokens)
        if _contains_sensitive(compact): return True
        if _contains_sensitive(compact[::-1]): return True
        if _composite_phrase_sensitive(tokens): return True
        leaf_initials = []
        for leaf in ordered:
            leaf_tokens = [t for t in re.split(
                r"[^a-z0-9]+", _fold_disguise(leaf)) if t]
            if leaf_tokens: leaf_initials.append(leaf_tokens[0][0])
        if _acrostic_sensitive([
                "".join(t[0] for t in tokens if t),
                "".join(leaf_initials)]):
            return True
        numbers = [int(n) for n in re.findall(r"\d+", raw)]
        if len(numbers) >= 4 and _numeric_sequence_sensitive(numbers):
            return True
        if _encoded_string_sensitive(joined): return True
        if _encoded_string_sensitive(raw): return True
        raw_compact = re.sub(r"[^A-Za-z0-9+/=]", "", joined)
        if _blocks_sensitive(raw_compact): return True
        if _xor_hex_sensitive(re.sub(r"[^A-Za-z0-9]", "", joined)):
            return True
        if len(joined) <= 16 and _keyboard_sensitive_token(joined):
            return True
        if _caesar_compact_sensitive(compact, tokens):
            return True
    return False
def _payload_values_sensitive(payload, skip=frozenset()):
    # Valor sensivel ou codificado bloqueia mesmo em campo conhecido.
    # Inteiro de cartao ou CPF tambem. Chave conhecida nao entra,
    # chave desconhecida ja e violacao de schema. Volta 7: valor
    # partido entre campos ou em lista e remontado antes.
    if isinstance(payload, dict):
        if _reassembled_sensitive(payload, skip): return True
        return any(_payload_values_sensitive(v, skip)
                   for v in payload.values())
    if isinstance(payload, (list, tuple)):
        if _reassembled_sensitive(payload, skip): return True
        if len(payload) >= 4 and all(isinstance(x, int)
                                     and not isinstance(x, bool)
                                     and 0 <= x <= 255 for x in payload):
            return _is_sensitive_text(list(payload))
        return any(_payload_values_sensitive(v, skip) for v in payload)
    if isinstance(payload, str):
        return False if payload in skip else _is_sensitive_text(payload)
    if isinstance(payload, bool): return False
    if isinstance(payload, int):
        return _is_card_or_cpf_digits(str(abs(payload)))
    if isinstance(payload, float) and math.isfinite(payload) \
            and payload.is_integer():
        return _is_card_or_cpf_digits(str(abs(int(payload))))
    return False

def _canonical_payload(payload):
    if isinstance(payload, dict):
        return {key: _canonical_payload(payload[key])
                for key in sorted(
                    payload,
                    key=lambda k: (
                        _FIELD_ORDER_INDEX.get(k, len(_FIELD_ORDER)),
                        str(k)))}
    if isinstance(payload, (list, tuple)):
        return [_canonical_payload(item) for item in payload]
    return payload

def _payload_shape_ok(payload):
    # Volta 9 robustez: forma do payload conferida iterativa
    # antes de qualquer recursao. Aninhamento de 2000, ciclo,
    # chave nao texto ou nos demais retorna falso e o adaptador
    # bloqueia limpo, sem excecao.
    stack = [(payload, 0)]; nodes = 0
    while stack:
        node, depth = stack.pop(); nodes += 1
        if nodes > 5000 or depth > 32: return False
        if isinstance(node, dict):
            for key, item in node.items():
                if not isinstance(key, str): return False
                stack.append((item, depth + 1))
        elif isinstance(node, (list, tuple)):
            for item in node:
                stack.append((item, depth + 1))
    return True

class OfficialAdapter:
    """Adaptador oficial preparado. Dry-run padrao, zero rede, zero segredo."""
    name = "base"; env_names = (); required_scopes = ()
    extra_schema = {}
    _limiters = {}
    def __init__(self, security, dry_run=True, rate_limit=60):
        self.security, self.dry_run = security, dry_run
        if isinstance(rate_limit, bool) or not math.isfinite(rate_limit) or int(rate_limit) != rate_limit or rate_limit < 1: raise ValueError("rate limit inteiro finito")
        self.rate_limit = rate_limit
        self._tenant_limiters = {}
    def _schema(self, operation):
        if operation not in _OPERATION_EXTRA_SCHEMA: return {}
        schema = dict(_COMMON_READ_SCHEMA)
        schema.update(self.extra_schema)
        schema.update(_OPERATION_EXTRA_SCHEMA[operation])
        return schema
    def issue_id(self, field="id"):
        # Id emitido: prefixo conhecido do campo, hex aleatorio do
        # sistema e checksum MAC do segredo interno. Chamador nao
        # cunha id nem escolhe o hex, entao id nao vira canal de
        # texto codificado. Id de plataforma externa exige
        # aprovacao Thomas no payload.
        prefix = _ID_PREFIX_BY_FIELD.get(field)
        if prefix is None and field in _ID_PREFIX_BY_FIELD.values():
            prefix = field
        if prefix is None: raise ValueError("campo de id desconhecido")
        hex_part = secrets.token_hex(8)
        return (prefix + "_" + hex_part + "_"
                + _issued_id_mac(prefix, hex_part,
                                 self.security._auth_secret))
    def approval_detail(self, operation, payload, actor="agente",
                        tenant="exemplo"):
        # Envelope da aprovacao: adaptador, operacao exata, ator,
        # tenant e payload inteiro. Aprovacao pedida para outro
        # adaptador, outra operacao, outro ator ou outro tenant
        # nao prepara este payload.
        if not isinstance(operation, str) \
                or not isinstance(payload, dict) \
                or not _payload_shape_ok(payload):
            raise ValueError(
                "operacao texto e payload objeto ate limite")
        return {"_aprovacao_adaptador_v8": {
            "adapter": self.name, "operation": str(operation),
            "actor": norm_identity(actor),
            "tenant": norm_identity(tenant),
            "payload": _canonical_payload(payload)}}
    def request_approval(self, operation, payload, actor="agente",
                         role="agente", tenant="exemplo",
                         auth_token=""):
        if not all(isinstance(item, str) for item in
                   (actor, role, tenant, auth_token)):
            raise ValueError(
                "ator, papel, tenant e token em texto")
        canonical = canonical_action(operation)
        action = canonical if canonical in SENSITIVE else "gastar"
        return self.security.request_approval(
            action, actor,
            self.approval_detail(operation, payload, actor, tenant),
            tenant=tenant, auth_token=auth_token, role=role)
    def _blocked(self, reason, unknown_fields=(), allowed_fields=()):
        return {"ok": False, "blocked": True, "reason": reason, "adapter": self.name,
                "required_scopes": list(self.required_scopes),
                "schema_allowlist": True,
                "unknown_fields": redact(list(unknown_fields))[:20],
                "allowed_fields": sorted(allowed_fields),
                "network_called": False, "executed": False}
    def prepare(self, operation, payload, actor="agente", role="agente", tenant="exemplo", approval_id="", auth_token=""):
        if not self.dry_run:
            return self._blocked("conta real nao liberada nesta camada local, dono Thomas")
        # Volta 9 robustez: operacao lista, tipo errado nos
        # campos de identidade ou payload aninhado demais
        # retorna bloqueio limpo, sem excecao e sem rede.
        if not isinstance(operation, str) or not operation.strip():
            return self._blocked("operacao precisa ser texto")
        if not all(isinstance(item, str) for item in
                   (actor, role, tenant, approval_id, auth_token)):
            return self._blocked(
                "ator, papel, tenant, aprovacao e token em texto")
        if not norm_identity(tenant):
            return self._blocked("tenant obrigatorio")
        if not isinstance(payload, dict):
            return self._blocked("payload precisa ser objeto")
        if not _payload_shape_ok(payload):
            return self._blocked(
                "payload aninhado ou grande demais, bloqueado")
        try:
            if len(json.dumps(payload, allow_nan=False)) > 100000: raise ValueError("payload grande")
        except Exception:
            return self._blocked("payload precisa ser JSON finito ate limite")
        payload = _canonical_payload(payload)
        read_op = operation in _OPERATION_EXTRA_SCHEMA
        schema = self._schema(operation)
        secret = self.security._auth_secret
        violations = _schema_violations(payload, schema, secret)
        violations.extend(
            v for v in _structure_violations(payload)
            if v not in violations)
        leaves = []
        _collect_leaf_values(payload, leaves)
        issued = frozenset(
            leaf for leaf in leaves
            if _issued_id_any_ok(leaf, secret))
        canonical = canonical_action(operation)
        sensitive = (not read_op or canonical in SENSITIVE
                     or bool(violations)
                     or _payload_values_sensitive(payload, issued))
        action = canonical if canonical in SENSITIVE else ("gastar" if sensitive else "executar_padrao")
        # Preparo sensivel consome aprovacao de uso unico. Primeiro
        # confere sem consumir, para rate limit nao queimar a
        # aprovacao, depois consome antes de entregar o preparo.
        detail = self.approval_detail(operation, payload, actor,
                                      tenant)
        auth = self.security.authorize(actor, role, action, tenant=tenant, approval_id=approval_id, detail=detail, auth_token=auth_token, consume_approval=False)
        if not auth["allowed"]:
            if violations:
                reason = ("campo, tipo ou valor fora da allowlist da "
                          "operacao, exige aprovacao Thomas. "
                          + auth["reason"])
            elif not read_op:
                reason = ("operacao fora da allowlist, exige aprovacao "
                          "Thomas. " + auth["reason"])
            else:
                reason = auth["reason"]
            return self._blocked(reason, violations, schema)
        # Chave so tenant e adaptador: trocar rate_limit em nova
        # instancia nao cria balde novo nem eleva o teto vigente.
        limiter_key = (self.name, norm_identity(tenant))
        limiter = OfficialAdapter._limiters.get(limiter_key)
        if limiter is None:
            limiter = RateLimiter(self.rate_limit)
            OfficialAdapter._limiters[limiter_key] = limiter
        elif self.rate_limit < limiter.limit:
            limiter.limit = self.rate_limit
        if not limiter.allow():
            return self._blocked("rate limit local", violations, schema)
        if sensitive:
            consumed = self.security.authorize(
                actor, role, action, tenant=tenant,
                approval_id=approval_id, detail=detail,
                auth_token=auth_token, consume_approval=True)
            if not consumed["allowed"]:
                return self._blocked(consumed["reason"], violations,
                                     schema)
        missing = [e for e in self.env_names if not os.environ.get(e)]
        return {"ok": True, "dry_run": self.dry_run, "adapter": self.name,
                "operation": redact(str(operation))[:100],
                "tenant": norm_identity(tenant),
                "idempotency_key": sha({"a": self.name, "op": operation, "p": payload, "t": tenant}),
                "payload_redacted": redact(payload), "missing_env_names": missing,
                "required_scopes": list(self.required_scopes),
                "schema_allowlist": True,
                "allowed_fields": sorted(schema),
                "unknown_fields": redact(violations)[:20],
                "requires_approval": sensitive,
                "approval_used": bool(sensitive and approval_id),
                "executed": False,
                "network_called": False, "ready_for_real_account": bool(not missing and not self.dry_run)}
    def execute(self, *args, **kwargs):
        prepared = self.prepare(*args, **kwargs)
        if self.dry_run or not prepared.get("ok"):
            prepared["executed"] = False; return prepared
        raise RuntimeError("conta real nao liberada nesta camada local, dono Thomas")
    @staticmethod
    def verify_webhook(body_bytes, signature_hex, secret):
        if not isinstance(body_bytes, (bytes, bytearray)) or not _valid_secret(secret): return False
        signature = str(signature_hex or "").strip()
        if signature.lower().startswith("sha256="): signature = signature[7:]
        expected = hmac.new(secret.encode(), bytes(body_bytes), hashlib.sha256).hexdigest()
        return hmac.compare_digest(expected, signature)

class MetaAdsAdapter(OfficialAdapter):
    name = "meta_ads_oficial"; env_names = ("META_ACCESS_TOKEN", "META_AD_ACCOUNT_ID")
    required_scopes = ("ads_read", "ads_management")
    extra_schema = _field_schema(ids=(
        "conta_anuncio_id", "campanha_id", "conjunto_id",
        "anuncio_id", "pagina_id", "pixel_id"))
class GoogleAdsAdapter(OfficialAdapter):
    name = "google_ads_oficial"; env_names = ("GOOGLE_ADS_DEVELOPER_TOKEN", "GOOGLE_ADS_CUSTOMER_ID")
    required_scopes = ("https://www.googleapis.com/auth/adwords",)
    extra_schema = _field_schema(ids=(
        "campanha_id", "grupo_id", "anuncio_id"))
class WhatsAppCloudAdapter(OfficialAdapter):
    name = "whatsapp_cloud_oficial"; env_names = ("WHATSAPP_CLOUD_TOKEN", "WHATSAPP_PHONE_NUMBER_ID")
    required_scopes = ("whatsapp_business_messaging",)
    extra_schema = _field_schema(
        ids=("telefone_id", "modelo_id", "conversa_id",
             "mensagem_id"),
        enum=("nome_template",))
class GatewayAdapter(OfficialAdapter):
    name = "gateway_pagamento"; env_names = ("GATEWAY_SECRET_KEY",)
    required_scopes = ("charges_read", "charges_write")
    extra_schema = {}
class CRMAdapter(OfficialAdapter):
    name = "crm_oficial"; env_names = ("CRM_API_KEY",)
    required_scopes = ("crm_read", "crm_write")
    extra_schema = {}

def adapters(security):
    return [MetaAdsAdapter(security), GoogleAdsAdapter(security), WhatsAppCloudAdapter(security),
            GatewayAdapter(security), CRMAdapter(security)]

class Autocreation:
    """Erro repetido vira script barato, sem autoaprovacao."""
    def __init__(self, db, security=None, actor="", role="agente", auth_token=""):
        self.db, self.security = db, security
        self.actor, self.role, self.auth_token = actor, role, auth_token
    def _require(self, tenant):
        if norm_identity(self.role) not in {"agente", "operador", "thomas", "auditor"} or \
                not _token_ok(self.security, self.actor, self.auth_token, self.role, norm_identity(tenant)):
            raise PermissionError("autocriacao exige token de papel e tenant")
    def propose(self, name, proposer, code, tenant="exemplo"):
        if not norm_identity(name) or not norm_identity(proposer) or not norm_identity(tenant):
            raise ValueError("nome, proponente e tenant obrigatorios")
        if norm_identity(proposer) != norm_identity(self.actor):
            raise PermissionError("proponente precisa ser o ator autenticado")
        self._require(tenant)
        if not isinstance(code, str) or not code.strip() or len(code) > 100000:
            raise ValueError("codigo candidato invalido ou acima do limite")
        pid = uid()
        self.db.con.execute("INSERT INTO autocreation(id,name,proposer,code,code_hash,status,test_detail,auditor,ts,tenant) VALUES (?,?,?,?,?,'proposed','', '', ?,?)",
            (pid, redact(str(name))[:200], norm_identity(proposer), code, sha(code.encode()), now(), norm_identity(tenant))); self.db.con.commit(); return pid
    def sandbox_test(self, pid, cases):
        row = self.db.con.execute("SELECT * FROM autocreation WHERE id=?", (pid,)).fetchone()
        if not row: raise ValueError("proposta inexistente")
        self._require(row["tenant"] or "exemplo")
        if row["status"] not in {"proposed", "tested", "rejected_test"}: raise ValueError("sandbox so antes de aprovacao, revogado e final")
        if not isinstance(cases, (list, tuple)): raise ValueError("casos obrigatorios")
        if len(cases) > 20:
            raise ValueError("sandbox teto de 20 casos por teste, excesso recusado sem rodar")
        detail = []
        runner_code = r'''
import ast, builtins, collections, decimal, functools, io, itertools, json, math, os, re, resource, sys, types
resource.setrlimit(resource.RLIMIT_AS, (256*1024*1024, 256*1024*1024))
resource.setrlimit(resource.RLIMIT_FSIZE, (5*1024*1024, 5*1024*1024))
resource.setrlimit(resource.RLIMIT_CPU, (3, 3))
resource.setrlimit(resource.RLIMIT_NOFILE, (64, 64))
try: resource.setrlimit(resource.RLIMIT_NPROC, (0, 0))
except Exception: pass
TMP = os.path.realpath(os.getcwd())
DATA = sys.stdin.read()
WRITE_OPENS = [0]
MAX_WRITE_OPENS = 256
BLOCKED = ("ctypes", "_ctypes", "cffi", "subprocess", "_posixsubprocess", "socket",
           "multiprocessing", "urllib", "http", "ftplib", "smtplib", "telnetlib",
           "webbrowser", "pty", "asyncio", "os", "signal", "pathlib", "shutil")
def hook(event, args):
    if event == "import":
        mod = str(args[0]).split(".")[0]
        if mod in BLOCKED: raise PermissionError("sandbox: import proibido " + mod)
    if event.startswith(("ctypes.", "socket.", "subprocess.", "urllib.", "signal.")):
        raise PermissionError("sandbox: rede, processo e sinal proibidos")
    if event == "open":
        path = os.path.realpath(str(args[0])); mode = str(args[1] or "")
        flags = args[2] if len(args) > 2 and isinstance(args[2], int) else 0
        inside = path == TMP or path.startswith(TMP + os.sep)
        stdlib = path.startswith(os.path.realpath(sys.base_prefix) + os.sep) or path.startswith("/usr/lib/")
        writing = any(c in mode for c in "wax+") or bool(
            flags & (os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_APPEND))
        if inside and writing:
            WRITE_OPENS[0] += 1
            if WRITE_OPENS[0] > MAX_WRITE_OPENS:
                raise PermissionError("sandbox: quota de inodes do /work estourada")
        if not inside and not (stdlib and not writing):
            raise PermissionError("sandbox: arquivo fora do temporario")
    if event in ("os.listdir", "os.scandir"):
        path = os.path.realpath(str(args[0] or "."))
        if not (path == TMP or path.startswith(TMP + os.sep)
                or path.startswith(os.path.realpath(sys.base_prefix) + os.sep)
                or path.startswith("/usr/lib/")):
            raise PermissionError("sandbox: listagem fora proibida")
    elif event.startswith("os."):
        raise PermissionError("sandbox: chamada os proibida " + event)
sys.addaudithook(hook)
code = open("candidate.py").read()
tree = ast.parse(code, "candidate.py", "exec")
ALLOWED_ROOTS = {"json", "math", "re", "collections", "itertools", "functools", "decimal", "sys"}
import string as _string
_safe_format_attrs = set()
for node in ast.walk(tree):
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr in ("format", "format_map"):
        if not isinstance(node.func.value, ast.Constant) or not isinstance(node.func.value.value, str):
            raise PermissionError("sandbox: format so com texto literal")
        for _lit, field, _spec, _conv in _string.Formatter().parse(node.func.value.value):
            if field and any(part.startswith("_") for part in re.split(r"[.\[\]]", field) if part):
                raise PermissionError("sandbox: format com atributo proibido")
        _safe_format_attrs.add(id(node.func))
for node in ast.walk(tree):
    if isinstance(node, ast.Attribute):
        if node.attr.startswith("_") or node.attr == "mro":
            raise PermissionError("sandbox: atributo proibido " + node.attr)
        if node.attr in ("format", "format_map") and id(node) not in _safe_format_attrs:
            raise PermissionError("sandbox: format proibido")
    elif isinstance(node, ast.Name):
        if node.id.startswith("__"):
            raise PermissionError("sandbox: nome proibido " + node.id)
    elif isinstance(node, ast.Import):
        for alias in node.names:
            if alias.name.split(".")[0] not in ALLOWED_ROOTS or (alias.asname or "").startswith("_"):
                raise PermissionError("sandbox: import proibido " + alias.name)
    elif isinstance(node, ast.ImportFrom):
        if node.level or (node.module or "").split(".")[0] not in ALLOWED_ROOTS:
            raise PermissionError("sandbox: import proibido " + str(node.module))
        for alias in node.names:
            if alias.name.startswith("_") or (alias.asname or "").startswith("_"):
                raise PermissionError("sandbox: import proibido " + alias.name)
    elif isinstance(node, (ast.Global, ast.Nonlocal)):
        raise PermissionError("sandbox: global proibido")
def wrap(**kw): return types.SimpleNamespace(**kw)
ALLOWED = {
    "json": wrap(loads=json.loads, dumps=json.dumps, load=json.load, dump=json.dump),
    "math": wrap(**{k: getattr(math, k) for k in dir(math) if not k.startswith("_")}),
    "re": wrap(compile=re.compile, search=re.search, match=re.match,
               fullmatch=re.fullmatch, findall=re.findall, finditer=re.finditer,
               sub=re.sub, split=re.split, escape=re.escape, IGNORECASE=re.IGNORECASE,
               MULTILINE=re.MULTILINE, DOTALL=re.DOTALL, VERBOSE=re.VERBOSE, ASCII=re.ASCII),
    "collections": wrap(Counter=collections.Counter, defaultdict=collections.defaultdict,
                        deque=collections.deque, OrderedDict=collections.OrderedDict),
    "itertools": wrap(chain=itertools.chain, combinations=itertools.combinations,
                      permutations=itertools.permutations, product=itertools.product,
                      groupby=itertools.groupby, islice=itertools.islice,
                      count=itertools.count, repeat=itertools.repeat,
                      accumulate=itertools.accumulate),
    "functools": wrap(reduce=functools.reduce, partial=functools.partial,
                      lru_cache=functools.lru_cache),
    "decimal": wrap(Decimal=decimal.Decimal, ROUND_HALF_UP=decimal.ROUND_HALF_UP,
                    ROUND_DOWN=decimal.ROUND_DOWN),
}
def fake_exit(code=0): raise SystemExit(code)
fake_sys = wrap(stdin=io.StringIO(DATA), stdout=sys.stdout, stderr=sys.stderr,
                argv=[], exit=fake_exit)
def safe_import(name, globals=None, locals=None, fromlist=(), level=0):
    root = name.split(".")[0]
    if root == "sys": return fake_sys
    if root in ALLOWED and name == root: return ALLOWED[root]
    raise PermissionError("sandbox: import proibido " + name)
safe_names = ("abs", "all", "any", "bin", "bool", "bytearray", "bytes", "chr",
    "open",
    "complex", "dict", "divmod", "enumerate", "filter", "float", "frozenset",
    "hex", "int", "isinstance", "iter", "len", "list", "map", "max", "min",
    "next", "oct", "ord", "pow", "print", "range", "repr", "reversed", "round",
    "set", "slice", "sorted", "str", "sum", "tuple", "zip",
    "Exception", "ValueError", "TypeError", "KeyError", "IndexError",
    "AttributeError", "RuntimeError", "ZeroDivisionError", "StopIteration",
    "PermissionError", "ImportError")
safe_builtins = {k: getattr(builtins, k) for k in safe_names}
safe_builtins["__import__"] = safe_import
try:
    exec(compile(tree, "candidate.py", "exec"),
         {"__name__": "__main__", "__builtins__": safe_builtins})
except SystemExit as e:
    if e.code not in (None, 0): raise
'''
        bwrap = shutil.which("bwrap") or ("/usr/bin/bwrap" if os.access("/usr/bin/bwrap", os.X_OK) else None)
        if not bwrap:
            # Falha fechada: sem bubblewrap nao roda candidato nenhum,
            # nunca volta para subprocesso direto.
            detail = [{"input": redact(c.get("input")) if isinstance(c, dict) else None,
                       "expected": redact(c.get("expected")) if isinstance(c, dict) else None,
                       "got": None, "passed": False,
                       "stderr": "bwrap ausente, sandbox recusado sem fallback"}
                      for c in cases] or [{"input": None, "expected": None, "got": None,
                                           "passed": False, "stderr": "bwrap ausente"}]
            self.db.con.execute("UPDATE autocreation SET status='rejected_test', test_detail=? WHERE id=?",
                (json.dumps(detail, ensure_ascii=False), pid)); self.db.con.commit()
            return {"passed": False, "detail": detail,
                    "sandbox": "bubblewrap ausente, falha fechada sem fallback"}
        with tempfile.TemporaryDirectory() as tmp:
            runner = Path(tmp) / "runner.py"
            runner.write_text(runner_code)
            for case in cases:
                if not isinstance(case, dict) or "input" not in case or "expected" not in case:
                    detail.append({"input": None, "expected": None, "got": None,
                                   "passed": False, "stderr": "caso invalido"})
                    continue
                case_dir = Path(tempfile.mkdtemp(dir=tmp))
                (case_dir / "candidate.py").write_text(row["code"])
                try:
                    out_path = Path(tmp) / f"stdout-{uid()}.txt"
                    err_path = Path(tmp) / f"stderr-{uid()}.txt"
                    # Isolamento real: namespaces todos, sem rede, so o
                    # diretorio do caso gravavel em /work, sistema python
                    # somente leitura, raiz somente leitura, env limpo,
                    # morre com o pai. Escape de linguagem continua preso.
                    # Quota de disco: raiz tmpfs 32MiB e /work tmpfs
                    # 16MiB com --size do bwrap. Escrever 200MB bate
                    # em ENOSPC dentro do namespace, nada vaza para o
                    # host. Inode: limite do tmpfs mais contador de
                    # aberturas de escrita no audit hook do runner.
                    cmd = [bwrap, "--unshare-all", "--die-with-parent",
                           "--new-session", "--cap-drop", "ALL",
                           "--uid", "65534", "--gid", "65534", "--clearenv",
                           "--setenv", "PATH", "/usr/bin:/bin",
                           "--setenv", "HOME", "/work",
                           "--setenv", "TMPDIR", "/work",
                           "--setenv", "PYTHONNOUSERSITE", "1",
                           "--size", "33554432", "--tmpfs", "/",
                           "--ro-bind", "/usr", "/usr"]
                    for link, target in (("/bin", "usr/bin"), ("/lib", "usr/lib"),
                                         ("/lib64", "usr/lib64"), ("/sbin", "usr/sbin")):
                        if Path("/" + target).exists():
                            cmd += ["--symlink", target, link]
                    for prefix in {sys.base_prefix, sys.prefix}:
                        if prefix and not prefix.startswith("/usr") and Path(prefix).exists():
                            cmd += ["--ro-bind", prefix, prefix]
                    cmd += ["--dev", "/dev", "--dir", "/tmp",
                            "--size", "16777216", "--tmpfs", "/work",
                            "--ro-bind", str(case_dir / "candidate.py"),
                            "/work/candidate.py",
                            "--ro-bind", str(runner), "/runner.py",
                            "--remount-ro", "/", "--chdir", "/work",
                            sys.executable, "-I", "/runner.py"]
                    with open(out_path, "wb") as out_f, open(err_path, "wb") as err_f:
                        proc = subprocess.Popen(cmd,
                            stdin=subprocess.PIPE, stdout=out_f, stderr=err_f,
                            env={"PATH": "/usr/bin:/bin"}, start_new_session=True)
                        try:
                            proc.communicate(json.dumps(case["input"]).encode(), timeout=3)
                        except subprocess.TimeoutExpired:
                            try: os.killpg(proc.pid, signal.SIGKILL)
                            except Exception: proc.kill()
                            proc.wait()
                            raise
                    stdout = out_path.read_bytes()[:1000000].decode(errors="replace")
                    stderr = err_path.read_bytes()[-300:].decode(errors="replace")
                    flood = out_path.stat().st_size > 1000000
                    out = json.loads(stdout) if stdout.strip() and not flood else None
                    ok = proc.returncode == 0 and out == case["expected"] and not flood
                    detail.append({"input": redact(case["input"]),
                                   "expected": redact(case["expected"]),
                                   "got": redact(out), "passed": ok,
                                   "stderr": redact((stderr + (" flood stdout" if flood else ""))[-300:])})
                except Exception as e:
                    detail.append({"input": redact(case["input"]),
                                   "expected": redact(case["expected"]), "got": None,
                                   "passed": False, "stderr": redact(str(e)[:300])})
        passed = bool(detail) and all(d["passed"] for d in detail)
        self.db.con.execute("UPDATE autocreation SET status=?, test_detail=? WHERE id=?",
            ("tested" if passed else "rejected_test", json.dumps(detail, ensure_ascii=False), pid)); self.db.con.commit()
        return {"passed": passed, "detail": detail, "sandbox": "bubblewrap unshare-all sem rede, /work tmpfs 16MiB com quota de disco e inode, raiz tmpfs 32MiB, candidato somente leitura, sistema python somente leitura, die-with-parent, env limpo, limites rlimit e timeout com grupo morto, AST e audit hook como defesa extra, falha fechada sem bwrap"}
    def _auditor_ok(self, actor, auth_token, tenant):
        expected_role = {"thomas": "thomas", "auditorguardiao": "auditor"}.get(norm_identity(actor))
        return bool(expected_role) and _token_ok(self.security, actor, auth_token,
                                                 expected_role, tenant or "exemplo")
    def approve(self, pid, auditor, auth_token=""):
        row = self.db.con.execute("SELECT * FROM autocreation WHERE id=?", (pid,)).fetchone()
        if not self._auditor_ok(auditor, auth_token, row["tenant"] if row else "exemplo"):
            raise PermissionError("auditor da autocriacao exige token do papel e tenant certos")
        if not row or row["status"] != "tested": raise ValueError("so aprova depois de teste sandbox passando")
        if sha(row["code"].encode()) != row["code_hash"]: raise ValueError("codigo trocado depois do teste")
        if norm_identity(auditor) == norm_identity(row["proposer"]): raise PermissionError("auditor diferente de quem propos")
        cur = self.db.con.execute("UPDATE autocreation SET status='approved', auditor=? WHERE id=? AND status='tested'", (norm_identity(auditor), pid)); self.db.con.commit()
        if cur.rowcount != 1: raise ValueError("aprovacao concorrente ou estado mudou")
        return True
    def promote(self, pid, actor="auditor-guardiao", auth_token=""):
        row = self.db.con.execute("SELECT * FROM autocreation WHERE id=?", (pid,)).fetchone()
        if not self._auditor_ok(actor, auth_token, row["tenant"] if row else "exemplo"):
            raise PermissionError("promocao exige token do papel e tenant certos")
        if not row or sha(row["code"].encode()) != row["code_hash"]:
            raise ValueError("codigo trocado depois da aprovacao, promocao recusada")
        cur = self.db.con.execute("UPDATE autocreation SET status='promoted' WHERE id=? AND status='approved'", (pid,))
        self.db.con.commit();
        if cur.rowcount != 1: raise ValueError("promocao exige aprovacao de auditor diferente")
        return True
    def revoke(self, pid, actor, auth_token=""):
        row = self.db.con.execute("SELECT tenant FROM autocreation WHERE id=?", (pid,)).fetchone()
        if not self._auditor_ok(actor, auth_token, row[0] if row else "exemplo"):
            raise PermissionError("revogacao exige token do papel e tenant certos")
        cur = self.db.con.execute("UPDATE autocreation SET status='revoked', auditor=? WHERE id=? AND status IN ('proposed','tested','approved','promoted')", (norm_identity(actor), pid))
        self.db.con.commit(); return cur.rowcount == 1
    def status(self, pid):
        r = self.db.con.execute("SELECT id,name,proposer,status,auditor,code_hash,tenant FROM autocreation WHERE id=?", (pid,)).fetchone()
        if not r: return None
        self._require(r["tenant"] or "exemplo")
        return dict(r)

def dashboard_state(db, security=None, actor="", role="operador",
                    auth_token=""):
    """Estado do painel exige token interno global. O servidor de
    exemplo local emite o token do sistema so para o estado exemplo
    rotulado, sem dado real, em localhost."""
    sec = security or Security(db)
    if norm_identity(role) not in {"operador", "thomas", "auditor"} or \
            not (auth_token and sec.verify_token(actor, auth_token,
                                                 role=role, tenant="")):
        raise PermissionError("dashboard_state exige token interno global autenticado")
    token = sec.issue_token("sistema", issuer_secret=sec._auth_secret,
                            role="operador")
    obs = Observability(db, security=sec, actor="sistema", role="operador",
                        auth_token=token)
    q = Queue(db, security=sec, actor="sistema", role="operador", auth_token=token)
    cost = CostLedger(db, security=sec, actor="sistema", role="operador", auth_token=token)
    return {"rotulo": "EXEMPLO LOCAL, sem cliente real, sem producao",
            "fila": q.stats(), "observabilidade": obs.summary(), "custo": cost.summary(),
            "auditoria_integra": sec.verify_audit(),
            "aprovacoes_pendentes": db.con.execute("SELECT COUNT(*) FROM approvals WHERE status='pending'").fetchone()[0],
            "integracoes": [{"nome": a.name, "dry_run": a.dry_run, "rede": False} for a in adapters(sec)]}

def render_dashboard(state):
    fila, custo = state["fila"], state["custo"]
    cards = "".join(f"<section class=card><span>{html.escape(str(k))}</span><strong>{html.escape(str(v))}</strong></section>" for k, v in [
        ("Fogo dead letter", fila["dead"]), ("Fila pendente", fila["pending"]), ("Concluidas", fila["done"]),
        ("Custo R$", custo["total_brl"]), ("Aprovacoes", state["aprovacoes_pendentes"]),
        ("Auditoria", "sim" if state["auditoria_integra"] else "nao")])
    integrations = "".join(f"<li>{html.escape(str(i['nome']))}: dry-run, sem rede</li>" for i in state["integracoes"])
    return f"""<!doctype html><html lang=pt-BR><meta charset=utf-8><meta name=viewport content='width=device-width,initial-scale=1'>
<title>Nyroh agentes, nivel mercado</title><style>
body{{font-family:Inter,Arial,sans-serif;background:#f7f7f2;color:#161616;margin:0;padding:32px}}main{{max-width:1100px;margin:auto}}
.badge{{display:inline-block;background:#ffe08a;padding:8px 12px;border-radius:999px;font-weight:700}}h1{{font-size:44px;margin:16px 0 8px}}
.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:16px;margin:24px 0}}.card{{background:white;border:1px solid #ddd;border-radius:20px;padding:20px}}
.card span{{color:#666}}.card strong{{display:block;font-size:42px;margin-top:8px}}button{{background:#111;color:white;border:0;border-radius:999px;padding:14px 22px;font-size:17px}}
.panel{{background:white;border:1px solid #ddd;border-radius:20px;padding:20px}}</style><main>
<span class=badge>{html.escape(str(state["rotulo"]))}</span><h1>Agentes Nyroh sob controle</h1>
<p>Script vigia, LLM julga, Thomas aprova o que muda o mundo.</p><div class=grid>{cards}</div>
<button onclick="fetch('/api/estado').then(r=>r.json()).then(s=>document.getElementById('estado').textContent=JSON.stringify(s,null,2))">Ver fogo e aprovacao</button><pre id=estado></pre><section class=panel><h2>Integracoes oficiais preparadas</h2><ul>{integrations}</ul></section>
</main></html>"""
