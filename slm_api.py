"""
Ponto 4 - Conexão à API do SLM
Envia prompts para https://reality.utad.net/slm e processa as respostas.
"""

import requests
import json
import threading
from typing import Callable


API_URL = "https://reality.utad.net/slm"
MODELO = "llama-3.2-1b-instruct"
TIMEOUT = 60  # segundos


def enviar_prompt(prompt: str) -> str:
    """
    Envia um único prompt à API do SLM e devolve o texto normalizado.
    Lança exceção em caso de erro de rede ou resposta inválida.
    """
    payload = {
        "model": MODELO,
        "messages": [
            {"role": "user", "content": prompt}
        ]
    }

    resposta = requests.post(
        API_URL,
        json=payload,
        timeout=TIMEOUT,
        headers={"Content-Type": "application/json"}
    )
    resposta.raise_for_status()

    dados = resposta.json()

    # Tenta extrair o conteúdo da resposta 
    try:
        return dados["choices"][0]["message"]["content"]
    except (KeyError, IndexError, TypeError):
        # Fallback: devolve JSON bruto para diagnóstico
        return json.dumps(dados, ensure_ascii=False, indent=2)


def enviar_todos_prompts(
    prompts: list,
    callback_progresso: Callable[[int, int, str], None] = None,
    callback_erro: Callable[[int, str], None] = None,
) -> list:
    """
    Envia todos os prompts sequencialmente e devolve lista de respostas.

    Args:
        prompts: lista de strings (prompts prontos a enviar)
        callback_progresso: função chamada após cada prompt com (idx, total, texto_resposta)
        callback_erro: função chamada em caso de erro com (idx, mensagem_erro)

    Returns:
        Lista de strings com as respostas (ou mensagens de erro por chunk)
    """
    respostas = []
    total = len(prompts)

    for i, prompt in enumerate(prompts):
        try:
            texto = enviar_prompt(prompt)
            respostas.append(texto)
            if callback_progresso:
                callback_progresso(i + 1, total, texto)
        except requests.exceptions.ConnectionError:
            msg = f"[ERRO] Sem ligação à API. Verifique a rede ou o endereço {API_URL}."
            respostas.append(msg)
            if callback_erro:
                callback_erro(i + 1, msg)
        except requests.exceptions.Timeout:
            msg = f"[ERRO] Timeout ao aguardar resposta da API (chunk {i+1})."
            respostas.append(msg)
            if callback_erro:
                callback_erro(i + 1, msg)
        except requests.exceptions.HTTPError as e:
            msg = f"[ERRO HTTP] {e}"
            respostas.append(msg)
            if callback_erro:
                callback_erro(i + 1, msg)
        except Exception as e:
            msg = f"[ERRO] {e}"
            respostas.append(msg)
            if callback_erro:
                callback_erro(i + 1, msg)

    return respostas


def enviar_em_thread(
    prompts: list,
    callback_progresso: Callable[[int, int, str], None] = None,
    callback_erro: Callable[[int, str], None] = None,
    callback_fim: Callable[[list], None] = None,
) -> threading.Thread:
    """
    Envia todos os prompts numa thread separada para não bloquear a GUI.

    Returns:
        Thread iniciada (daemon=True)
    """
    def tarefa():
        respostas = enviar_todos_prompts(prompts, callback_progresso, callback_erro)
        if callback_fim:
            callback_fim(respostas)

    t = threading.Thread(target=tarefa, daemon=True)
    t.start()
    return t
