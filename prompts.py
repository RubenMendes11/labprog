"""
Ponto 3 - Preparação do Input para Normalização
Inclui: deteção de idioma, chunking e geração de prompts.
"""

import re


# ── Deteção de idioma ─────────────────────────────────────────────────────────

PALAVRAS_PT = ["de", "e", "que", "o", "a", "os", "as", "em", "para", "com",
               "por", "um", "uma", "não", "se", "na", "no", "do", "da"]
PALAVRAS_EN = ["the", "and", "of", "to", "in", "is", "it", "for", "on",
               "with", "that", "this", "are", "was", "be", "as", "at"]
PALAVRAS_ES = ["el", "la", "de", "y", "en", "que", "los", "se", "del",
               "por", "una", "con", "para", "es", "su", "las"]

def detetar_idioma(texto: str) -> str:
    """Deteta o idioma do texto com base em palavras frequentes."""
    amostra = texto[:500].lower()
    palavras = re.findall(r"\b\w+\b", amostra)
    pontuacoes = {
        "Português": sum(1 for p in palavras if p in PALAVRAS_PT),
        "Inglês":    sum(1 for p in palavras if p in PALAVRAS_EN),
        "Espanhol":  sum(1 for p in palavras if p in PALAVRAS_ES),
    }
    melhor = max(pontuacoes, key=pontuacoes.get)
    return melhor if pontuacoes[melhor] > 0 else "Desconhecido"


# ── Chunking ──────────────────────────────────────────────────────────────────

def dividir_em_chunks(texto: str, tamanho: int = 800, sobreposicao: int = 100) -> list:
    """Divide o texto em blocos, respeitando parágrafos."""
    paragrafos = [p.strip() for p in texto.split("\n\n") if p.strip()]
    chunks, atual = [], ""

    for paragrafo in paragrafos:
        if len(atual) + len(paragrafo) + 2 <= tamanho:
            atual = (atual + "\n\n" + paragrafo).strip()
        else:
            if atual:
                chunks.append(atual)
                atual = atual[-sobreposicao:] + "\n\n" + paragrafo
            else:
                # Parágrafo maior que o tamanho: divide por frases
                frases = re.split(r"(?<=[.!?])\s+", paragrafo)
                for frase in frases:
                    if len(atual) + len(frase) + 1 <= tamanho:
                        atual = (atual + " " + frase).strip()
                    else:
                        if atual:
                            chunks.append(atual)
                        atual = frase

    if atual:
        chunks.append(atual)

    return chunks


# ── Templates de prompt ───────────────────────────────────────────────────────

TEMPLATES_PROMPT = {
    "Português": (
        "Normaliza o seguinte texto em português: corrige erros ortográficos, "
        "melhora a estrutura das frases e garante coerência textual. "
        "Mantém o significado original.\n\nTexto:\n{texto}"
    ),
    "Inglês": (
        "Normalize the following English text: fix spelling errors, "
        "improve sentence structure, and ensure textual coherence. "
        "Preserve the original meaning.\n\nText:\n{texto}"
    ),
    "Espanhol": (
        "Normaliza el siguiente texto en español: corrige errores ortográficos, "
        "mejora la estructura de las oraciones y asegura la coherencia textual. "
        "Mantén el significado original.\n\nTexto:\n{texto}"
    ),
    "Desconhecido": (
        "Normalize the following text: fix errors, improve structure "
        "and ensure coherence. Preserve the original meaning.\n\nText:\n{texto}"
    ),
}

def preparar_prompts(texto_limpo: str, tamanho_chunk: int = 800) -> dict:
    """Deteta idioma, divide em chunks e gera os prompts prontos a enviar."""
    idioma = detetar_idioma(texto_limpo)
    chunks = dividir_em_chunks(texto_limpo, tamanho=tamanho_chunk)
    template = TEMPLATES_PROMPT.get(idioma, TEMPLATES_PROMPT["Desconhecido"])
    prompts = [template.format(texto=chunk) for chunk in chunks]
    return {
        "idioma": idioma,
        "chunks": chunks,
        "prompts": prompts,
    }
