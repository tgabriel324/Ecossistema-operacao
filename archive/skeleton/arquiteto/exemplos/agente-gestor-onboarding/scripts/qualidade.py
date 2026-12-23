"""Gate de qualidade gerado, criterios herdados da mae.

Clareza, confianca, desejo e utilidade sao obrigatorios. Um
criterio so nao aprova. So generico False expresso passa.
Campo extra como apagar reprova. Entrada invalida reprova.
"""
import math
NOTA_MINIMA = 8
CRITERIOS = ("utilidade", "clareza", "confianca", "desejo")
CRITERIOS_VISUAIS = ("visual_nota", "primeira_impressao")
def aprovado(notas, prova, nota_minima=8):
    try:
        if not isinstance(notas, dict):
            return False
        if not isinstance(prova, str) or not prova.strip():
            return False
        if (not isinstance(nota_minima, (int, float))
                or isinstance(nota_minima, bool)
                or not math.isfinite(nota_minima)
                or nota_minima < 0 or nota_minima > 10):
            return False
        # So generico False booleano expresso passa. Generico 1, sim,
        # true, 0, texto, lista e ausencia reprovam, desconhecido nao
        # e benigno.
        # Campo extra reprova, apagar True fora do schema nao aprova.
        if set(notas) - {"utilidade", "clareza", "confianca", "desejo",
                         "generico", "prova", "visual", "visual_nota",
                         "primeira_impressao"}:
            return False
        if notas.get("generico") is not False:
            return False
        if "visual" in notas and not isinstance(notas.get("visual"), bool):
            return False
        criterios = list(CRITERIOS)
        if notas.get("visual") is True or any(
                c in notas for c in CRITERIOS_VISUAIS):
            criterios += list(CRITERIOS_VISUAIS)
        for criterio in criterios:
            nota = notas.get(criterio)
            if (not isinstance(nota, (int, float))
                    or isinstance(nota, bool)
                    or not math.isfinite(nota)
                    or nota < 0 or nota > 10 or nota < nota_minima):
                return False
        return True
    except Exception:
        return False
