"""
main.py - Interface gráfica e ponto de entrada da aplicação
Normalização de Texto com Pipeline de Pré-Processamento e SLMs
Laboratório de Programação – 1º ano | Etapa 1
"""

import customtkinter as ctk
from tkinter import filedialog, messagebox

from extracao import extrair_texto
from pipeline import ETAPAS_PIPELINE, correr_pipeline
from prompts import preparar_prompts


# ── Aparência global ──────────────────────────────────────────────────────────
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


# ══════════════════════════════════════════════════════════════════════════════
class App(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("TextNorm Pipeline  |  LabProg 2025")
        self.geometry("1300x820")
        self.minsize(1000, 650)

        self._texto_bruto = ""
        self._texto_limpo = ""
        self._dados_prompts = {}

        # Variáveis das checkboxes (uma por etapa da pipeline)
        self._vars_etapas = {nome: ctk.BooleanVar(value=True) for nome in ETAPAS_PIPELINE}
        self._var_chunk = ctk.IntVar(value=800)

        self._construir_interface()

    # ── Construção da interface ───────────────────────────────────────────────

    def _construir_interface(self):
        # Barra lateral
        sidebar = ctk.CTkFrame(self, width=260, corner_radius=0)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)

        ctk.CTkLabel(sidebar, text="TextNorm",
                     font=ctk.CTkFont(size=22, weight="bold")).pack(pady=(24, 2))
        ctk.CTkLabel(sidebar, text="Pipeline de Pré-Processamento",
                     font=ctk.CTkFont(size=11), text_color="gray").pack(pady=(0, 20))

        # Botão de upload
        ctk.CTkButton(sidebar, text="📂  Carregar Ficheiro",
                      command=self._carregar_ficheiro,
                      height=40).pack(padx=16, pady=6, fill="x")

        self._label_ficheiro = ctk.CTkLabel(sidebar, text="Nenhum ficheiro carregado",
                                            font=ctk.CTkFont(size=11), text_color="gray",
                                            wraplength=220)
        self._label_ficheiro.pack(padx=16, pady=(0, 16))

        ctk.CTkFrame(sidebar, height=1, fg_color="gray30").pack(fill="x", padx=16, pady=8)

        # Checkboxes das etapas
        ctk.CTkLabel(sidebar, text="ETAPAS DA PIPELINE",
                     font=ctk.CTkFont(size=11, weight="bold")).pack(pady=(8, 6))

        for nome, var in self._vars_etapas.items():
            ctk.CTkCheckBox(sidebar, text=nome, variable=var,
                            font=ctk.CTkFont(size=12)).pack(anchor="w", padx=20, pady=3)

        ctk.CTkFrame(sidebar, height=1, fg_color="gray30").pack(fill="x", padx=16, pady=12)

        # Slider do tamanho do chunk
        ctk.CTkLabel(sidebar, text="Tamanho do chunk (caracteres):",
                     font=ctk.CTkFont(size=12)).pack(padx=16, anchor="w")
        ctk.CTkSlider(sidebar, from_=200, to=2000,
                      variable=self._var_chunk,
                      command=self._atualizar_label_chunk).pack(padx=16, pady=4, fill="x")
        self._label_chunk = ctk.CTkLabel(sidebar, text="800 caracteres",
                                         font=ctk.CTkFont(size=11), text_color="gray")
        self._label_chunk.pack()

        ctk.CTkFrame(sidebar, height=1, fg_color="gray30").pack(fill="x", padx=16, pady=12)

        # Botões de ação
        ctk.CTkButton(sidebar, text="🧹  Limpar Texto",
                      command=self._correr_limpeza, height=38).pack(padx=16, pady=4, fill="x")
        ctk.CTkButton(sidebar, text="🔧  Preparar Prompts",
                      command=self._correr_prompts, height=38,
                      fg_color="#1f6aa5").pack(padx=16, pady=4, fill="x")
        ctk.CTkButton(sidebar, text="🔄  Reiniciar",
                      command=self._reiniciar, height=38,
                      fg_color="gray30").pack(padx=16, pady=(4, 20), fill="x")

        # Área principal com abas
        main = ctk.CTkFrame(self, corner_radius=0, fg_color="transparent")
        main.pack(side="right", fill="both", expand=True, padx=12, pady=12)

        self._abas = ctk.CTkTabview(main)
        self._abas.pack(fill="both", expand=True)

        for aba in ["1 · Texto Bruto", "2 · Texto Limpo", "3 · Prompts"]:
            self._abas.add(aba)

        # Aba 1 – Texto bruto
        t1 = self._abas.tab("1 · Texto Bruto")
        self._txt_bruto = self._criar_caixa_texto(t1, "Carregue um ficheiro para ver o texto bruto...")

        # Aba 2 – Texto limpo
        t2 = self._abas.tab("2 · Texto Limpo")
        self._info_limpeza = ctk.CTkLabel(t2, text="", font=ctk.CTkFont(size=12), text_color="#4ec9b0")
        self._info_limpeza.pack(anchor="w", padx=8, pady=(6, 2))
        self._txt_limpo = self._criar_caixa_texto(t2, "Execute 'Limpar Texto' para ver o resultado...")

        # Aba 3 – Prompts
        t3 = self._abas.tab("3 · Prompts")
        topo = ctk.CTkFrame(t3, fg_color="transparent")
        topo.pack(fill="x", padx=8, pady=(6, 2))
        self._info_prompts = ctk.CTkLabel(topo, text="", font=ctk.CTkFont(size=12), text_color="#4ec9b0")
        self._info_prompts.pack(side="left")
        self._seletor_chunk = ctk.CTkOptionMenu(topo, values=["—"],
                                                command=self._mostrar_chunk, width=180)
        self._seletor_chunk.pack(side="right")
        self._txt_prompt = self._criar_caixa_texto(t3, "Execute 'Preparar Prompts' para ver os prompts...")

    def _criar_caixa_texto(self, pai, placeholder: str) -> ctk.CTkTextbox:
        caixa = ctk.CTkTextbox(pai, font=ctk.CTkFont(family="Courier New", size=13),
                               wrap="word", corner_radius=8)
        caixa.pack(fill="both", expand=True, padx=8, pady=8)
        caixa.insert("end", placeholder)
        caixa.configure(state="disabled")
        return caixa

    def _escrever_texto(self, caixa: ctk.CTkTextbox, texto: str):
        caixa.configure(state="normal")
        caixa.delete("1.0", "end")
        caixa.insert("end", texto)
        caixa.configure(state="disabled")

    # ── Callbacks dos botões ──────────────────────────────────────────────────

    def _atualizar_label_chunk(self, valor):
        self._label_chunk.configure(text=f"{int(float(valor))} caracteres")

    def _carregar_ficheiro(self):
        caminho = filedialog.askopenfilename(
            title="Selecionar ficheiro",
            filetypes=[("Documentos", "*.pdf *.docx *.txt"), ("Todos", "*.*")]
        )
        if not caminho:
            return
        try:
            self._texto_bruto = extrair_texto(caminho)
            nome = caminho.split("/")[-1].split("\\")[-1]
            self._label_ficheiro.configure(text=f"✔ {nome}", text_color="#4ec9b0")
            self._escrever_texto(self._txt_bruto, self._texto_bruto)
            self._abas.set("1 · Texto Bruto")
            # Limpa resultados anteriores
            self._texto_limpo = ""
            self._dados_prompts = {}
            self._escrever_texto(self._txt_limpo, "Execute 'Limpar Texto' para ver o resultado...")
            self._escrever_texto(self._txt_prompt, "Execute 'Preparar Prompts' para ver os prompts...")
            self._info_limpeza.configure(text="")
            self._info_prompts.configure(text="")
            self._seletor_chunk.configure(values=["—"])
        except Exception as e:
            messagebox.showerror("Erro na extração", str(e))

    def _correr_limpeza(self):
        if not self._texto_bruto:
            messagebox.showwarning("Atenção", "Carregue um ficheiro primeiro.")
            return
        etapas_ativas = {nome: var.get() for nome, var in self._vars_etapas.items()}
        self._texto_limpo = correr_pipeline(self._texto_bruto, etapas_ativas)

        n_ativas = sum(1 for v in etapas_ativas.values() if v)
        diferenca = len(self._texto_bruto) - len(self._texto_limpo)
        self._info_limpeza.configure(
            text=f"✔  {n_ativas} etapas aplicadas  |  {diferenca:+d} caracteres  |  {len(self._texto_limpo)} total"
        )
        self._escrever_texto(self._txt_limpo, self._texto_limpo)
        self._abas.set("2 · Texto Limpo")

    def _correr_prompts(self):
        texto = self._texto_limpo or self._texto_bruto
        if not texto:
            messagebox.showwarning("Atenção", "Carregue um ficheiro primeiro.")
            return
        if not self._texto_limpo:
            if not messagebox.askyesno("Aviso", "O texto ainda não foi limpo.\nContinuar com o texto bruto?"):
                return

        tamanho = int(self._var_chunk.get())
        self._dados_prompts = preparar_prompts(texto, tamanho_chunk=tamanho)

        idioma = self._dados_prompts["idioma"]
        n = len(self._dados_prompts["prompts"])
        self._info_prompts.configure(
            text=f"✔  Idioma: {idioma}  |  {n} chunk(s)  |  ~{tamanho} chars/chunk"
        )
        opcoes = [f"Chunk {i+1}/{n}" for i in range(n)]
        self._seletor_chunk.configure(values=opcoes)
        self._seletor_chunk.set(opcoes[0] if opcoes else "—")
        self._mostrar_chunk(opcoes[0] if opcoes else "—")
        self._abas.set("3 · Prompts")

    def _mostrar_chunk(self, selecao: str):
        if not self._dados_prompts or selecao == "—":
            return
        try:
            idx = int(selecao.split()[1].split("/")[0]) - 1
            prompt = self._dados_prompts["prompts"][idx]
            self._escrever_texto(self._txt_prompt, prompt)
        except (IndexError, ValueError):
            pass

    def _reiniciar(self):
        self._texto_bruto = ""
        self._texto_limpo = ""
        self._dados_prompts = {}
        self._label_ficheiro.configure(text="Nenhum ficheiro carregado", text_color="gray")
        self._info_limpeza.configure(text="")
        self._info_prompts.configure(text="")
        self._seletor_chunk.configure(values=["—"])
        self._escrever_texto(self._txt_bruto, "Carregue um ficheiro para ver o texto bruto...")
        self._escrever_texto(self._txt_limpo, "Execute 'Limpar Texto' para ver o resultado...")
        self._escrever_texto(self._txt_prompt, "Execute 'Preparar Prompts' para ver os prompts...")
        self._abas.set("1 · Texto Bruto")


# ══════════════════════════════════════════════════════════════════════════════
if __name__ == "__main__":
    app = App()
    app.mainloop()
