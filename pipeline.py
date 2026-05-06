"""
Ponto 2 - Pipeline de Limpeza e Pré-Processamento
Cada função corresponde a uma etapa configurável da pipeline.
"""

import re
import unicodedata
from collections import Counter


# ── Etapas individuais ────────────────────────────────────────────────────────

def remover_artefactos(texto: str) -> str:
    """Remove caracteres de controlo e símbolos inválidos."""
    texto = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", "", texto)
    texto = re.sub(r"[\ufffd\ufffe\uffff]", "", texto)
    texto = re.sub(r"[\ue000-\uf8ff]", "", texto)
    return texto

def normalizar_encoding(texto: str) -> str:
    """Normaliza unicode e converte caracteres especiais comuns."""
    texto = unicodedata.normalize("NFC", texto)
    substituicoes = {
        "\u2018": "'", "\u2019": "'",
        "\u201c": '"', "\u201d": '"',
        "\u2013": "-", "\u2014": "--",
        "\u2026": "...",
        "\u00a0": " ",
        "\u00ad": "",
    }
    for antigo, novo in substituicoes.items():
        texto = texto.replace(antigo, novo)
    return texto

def remover_quebras_erradas(texto: str) -> str:
    """Remove quebras de linha no meio de frases."""
    texto = re.sub(r"(?<![.\?!:;])\n(?=[a-záàãâéêíóôõúüçA-Z])", " ", texto)
    return texto

def reconstruir_paragrafos(texto: str) -> str:
    """Normaliza múltiplas linhas em branco para uma só."""
    texto = re.sub(r"\n{3,}", "\n\n", texto)
    return texto

def normalizar_espacos_pontuacao(texto: str) -> str:
    """Normaliza espaços múltiplos e espaçamento em torno de pontuação."""
    texto = re.sub(r"[ \t]+", " ", texto)
    texto = re.sub(r" +([.,;:!?])", r"\1", texto)
    texto = re.sub(r"([.,;:!?])(?=[^\s\d])", r"\1 ", texto)
    texto = re.sub(r"^\s+", "", texto, flags=re.MULTILINE)
    return texto

def remover_cabecalhos_rodapes(texto: str) -> str:
    """Remove linhas que se repetem 3 ou mais vezes (cabeçalhos/rodapés)."""
    linhas = texto.split("\n")
    contagem = Counter(l.strip() for l in linhas if len(l.strip()) > 3)
    repetidas = {s for s, c in contagem.items() if c >= 3}
    limpas = [l for l in linhas if l.strip() not in repetidas]
    return "\n".join(limpas)


# ── Pipeline configurável ─────────────────────────────────────────────────────

# Ordem e nome das etapas (o nome é usado na interface)
ETAPAS_PIPELINE = {
    "Remover artefactos":                  remover_artefactos,
    "Normalizar encoding":                 normalizar_encoding,
    "Remover quebras de linha erradas":    remover_quebras_erradas,
    "Reconstruir parágrafos":              reconstruir_paragrafos,
    "Normalizar espaços/pontuação":        normalizar_espacos_pontuacao,
    "Detetar/remover cabeçalhos e rodapés": remover_cabecalhos_rodapes,
}

def correr_pipeline(texto: str, etapas_ativas: dict) -> str:
    """Executa as etapas ativas da pipeline pela ordem definida."""
    for nome, funcao in ETAPAS_PIPELINE.items():
        if etapas_ativas.get(nome, True):
            texto = funcao(texto)
    return texto
