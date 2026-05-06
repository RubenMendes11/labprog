"""
Ponto 1 - Extração de Texto Multi-formato
Suporta PDF, DOCX e TXT
"""

import pdfplumber
import docx


def extrair_texto(caminho: str) -> str:
    """Extrai texto bruto do ficheiro, preservando artefactos e quebras de linha."""
    extensao = caminho.rsplit(".", 1)[-1].lower()

    if extensao == "txt":
        for encoding in ("utf-8", "latin-1", "cp1252"):
            try:
                with open(caminho, "r", encoding=encoding) as f:
                    return f.read()
            except UnicodeDecodeError:
                continue
        # Último recurso: ignora erros de encoding
        with open(caminho, "rb") as f:
            return f.read().decode("utf-8", errors="replace")

    elif extensao == "pdf":
        paginas = []
        with pdfplumber.open(caminho) as pdf:
            for pagina in pdf.pages:
                texto = pagina.extract_text(x_tolerance=2, y_tolerance=2)
                if texto:
                    paginas.append(texto)
        return "\n\n".join(paginas)

    elif extensao == "docx":
        doc = docx.Document(caminho)
        linhas = [paragrafo.text for paragrafo in doc.paragraphs]
        return "\n".join(linhas)

    else:
        raise ValueError(f"Formato não suportado: .{extensao}")
