import customtkinter as ctk
from tkinter import messagebox, ttk
from datetime import datetime
import os
import pygame
import threading
import numpy as np
import subprocess
import sys

DIRETORIO_ATUAL = os.path.dirname(os.path.abspath(__file__))
ARQUIVO_PRODUTOS = os.path.join(DIRETORIO_ATUAL, "produtos.txt")
ARQUIVO_VENDAS = os.path.join(DIRETORIO_ATUAL, "vendas.txt")
ARQUIVO_CONFIG = os.path.join(DIRETORIO_ATUAL, "config_pix.txt")

COR_PRIMARIA = "#1e1e2f"
COR_SECUNDARIA = "#2c2c3e"
COR_DESTAQUE = "#00ff88"
FONTE_TITULO = ("Segoe UI", 24, "bold")
FONTE_SUBTITULO = ("Segoe UI", 16, "bold")
FONTE_NORMAL = ("Segoe UI", 12)

def tocar_som_venda():
    try:
        pygame.mixer.init()
        sample_rate = 44100
        duration = 0.15
        frequency = 550
        n_samples = int(duration * sample_rate)
        t = np.linspace(0, duration, n_samples, False)
        wave = np.sin(frequency * t * 2 * np.pi)
        audio = (wave * 32767).astype(np.int16)
        sound = pygame.sndarray.make_sound(audio)
        sound.play()
    except:
        pass

def abrir_pasta_dados():
    try:
        if sys.platform == "win32":
            os.startfile(DIRETORIO_ATUAL)
        elif sys.platform == "darwin":
            subprocess.Popen(["open", DIRETORIO_ATUAL])
        else:
            subprocess.Popen(["xdg-open", DIRETORIO_ATUAL])
    except:
        pass

class DataManager:
    def __init__(self):
        self.criar_arquivos()

    def criar_arquivos(self):
        for arquivo in [ARQUIVO_PRODUTOS, ARQUIVO_VENDAS, ARQUIVO_CONFIG]:
            if not os.path.exists(arquivo):
                try:
                    with open(arquivo, "w", encoding="utf-8") as f:
                        pass
                except:
                    pass

    def salvar_produtos(self, produtos):
        try:
            with open(ARQUIVO_PRODUTOS, "w", encoding="utf-8") as f:
                for p in produtos:
                    f.write(f"{p['nome']};{p['preco']};{p['estoque']}\n")
        except:
            pass

    def carregar_produtos(self):
        produtos = []
        if os.path.exists(ARQUIVO_PRODUTOS):
            try:
                with open(ARQUIVO_PRODUTOS, "r", encoding="utf-8") as f:
                    for linha in f:
                        dados = linha.strip().split(";")
                        if len(dados) == 3:
                            produtos.append({"nome": dados[0], "preco": float(dados[1]), "estoque": int(dados[2])})
            except:
                pass
        return produtos

    def registrar_venda(self, nome, preco, quantidade):
        data = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        try:
            with open(ARQUIVO_VENDAS, "a", encoding="utf-8") as f:
                f.write(f"{data};{nome};{quantidade};{preco*quantidade:.2f}\n")
        except:
            pass

    def calcular_renda_mensal(self):
        mes_atual = datetime.now().strftime("%Y-%m")
        total = 0.0
        if os.path.exists(ARQUIVO_VENDAS):
            try:
                with open(ARQUIVO_VENDAS, "r", encoding="utf-8") as f:
                    for linha in f:
                        dados = linha.strip().split(";")
                        if len(dados) == 4 and dados[0].startswith(mes_atual):
                            total += float(dados[3])
            except:
                pass
        return total

    def salvar_chave_pix(self, chave):
        try:
            with open(ARQUIVO_CONFIG, "w", encoding="utf-8") as f:
                f.write(chave)
        except:
            pass

    def carregar_chave_pix(self):
        if os.path.exists(ARQUIVO_CONFIG):
            try:
                with open(ARQUIVO_CONFIG, "r", encoding="utf-8") as f:
                    return f.read().strip()
            except:
                pass
        return ""

class SistemaApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("SISTEMA PIX EXPRESS - @_vitorkr")
        self.geometry("1100x750")
        self.configure(fg_color=COR_PRIMARIA)

        self.data = DataManager()
        self.produtos = self.data.carregar_produtos()
        self.chave_pix = self.data.carregar_chave_pix()

        self._criar_layout()
        self._atualizar_tudo()

    def _criar_layout(self):
        ctk.CTkLabel(self, text="SISTEMA DE VENDAS PIX EXPRESS", font=FONTE_TITULO, text_color=COR_DESTAQUE).pack(pady=20)

        main_frame = ctk.CTkFrame(self, fg_color="transparent")
        main_frame.pack(fill="both", expand=True, padx=20, pady=10)

        left_col = ctk.CTkFrame(main_frame, fg_color=COR_SECUNDARIA, width=320)
        left_col.pack(side="left", fill="y", padx=10, pady=10)

        ctk.CTkLabel(left_col, text="CADASTRO DE PRODUTO", font=FONTE_SUBTITULO).pack(pady=15)
        self.nome_entry = ctk.CTkEntry(left_col, placeholder_text="Nome do Produto", height=35)
        self.nome_entry.pack(pady=5, padx=20, fill="x")
        self.preco_entry = ctk.CTkEntry(left_col, placeholder_text="Preço (ex: 19.90)", height=35)
        self.preco_entry.pack(pady=5, padx=20, fill="x")
        self.estoque_entry = ctk.CTkEntry(left_col, placeholder_text="Estoque Inicial", height=35)
        self.estoque_entry.pack(pady=5, padx=20, fill="x")
        
        ctk.CTkButton(left_col, text="ADICIONAR PRODUTO", fg_color=COR_DESTAQUE, text_color="black", font=("Segoe UI", 12, "bold"), command=self._add_produto).pack(pady=15, padx=20, fill="x")
        ctk.CTkButton(left_col, text="EXCLUIR SELECIONADO", fg_color="#ff4444", command=self._del_produto).pack(pady=5, padx=20, fill="x")

        ctk.CTkLabel(left_col, text="CONFIGURAÇÃO PIX", font=FONTE_SUBTITULO).pack(pady=(30, 10))
        self.pix_entry = ctk.CTkEntry(left_col, placeholder_text="Sua Chave PIX")
        self.pix_entry.insert(0, self.chave_pix)
        self.pix_entry.pack(pady=5, padx=20, fill="x")
        ctk.CTkButton(left_col, text="SALVAR CHAVE PIX", fg_color="#4444ff", command=self._salvar_pix).pack(pady=5, padx=20, fill="x")

        ctk.CTkButton(left_col, text="ABRIR PASTA DOS ARQUIVOS", fg_color="gray", command=abrir_pasta_dados).pack(pady=20, padx=20, fill="x")

        right_col = ctk.CTkFrame(main_frame, fg_color="transparent")
        right_col.pack(side="right", fill="both", expand=True)

        dash = ctk.CTkFrame(right_col, fg_color=COR_SECUNDARIA, height=120)
        dash.pack(fill="x", padx=10, pady=10)
        self.renda_label = ctk.CTkLabel(dash, text="RENDA MENSAL: R$ 0.00", font=("Segoe UI", 28, "bold"), text_color=COR_DESTAQUE)
        self.renda_label.pack(pady=25)

        table_frame = ctk.CTkFrame(right_col, fg_color=COR_SECUNDARIA)
        table_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        style = ttk.Style()
        style.theme_use("default")
        style.configure("Treeview", background=COR_SECUNDARIA, foreground="white", fieldbackground=COR_SECUNDARIA, borderwidth=0, rowheight=30)
        style.map("Treeview", background=[('selected', COR_DESTAQUE)], foreground=[('selected', 'black')])

        self.tree = ttk.Treeview(table_frame, columns=("Nome", "Preço", "Estoque"), show="headings")
        self.tree.heading("Nome", text="PRODUTO")
        self.tree.heading("Preço", text="PREÇO")
        self.tree.heading("Estoque", text="ESTOQUE")
        self.tree.column("Nome", width=250)
        self.tree.column("Preço", width=100, anchor="center")
        self.tree.column("Estoque", width=100, anchor="center")
        self.tree.pack(fill="both", expand=True, padx=15, pady=15)

        ctk.CTkButton(right_col, text="REGISTRAR VENDA (PAGAMENTO PIX)", height=60, fg_color=COR_DESTAQUE, text_color="black", font=("Segoe UI", 18, "bold"), command=self._vender_pix).pack(pady=10, padx=10, fill="x")

        ctk.CTkLabel(self, text="Desenvolvido por @_vitorkr | Sistema  Express 100% ", text_color="gray", font=("Segoe UI", 10)).pack(pady=10)

    def _add_produto(self):
        try:
            nome = self.nome_entry.get().strip()
            preco = float(self.preco_entry.get().replace(',', '.'))
            estoque = int(self.estoque_entry.get())
            if nome:
                self.produtos.append({"nome": nome, "preco": preco, "estoque": estoque})
                self.data.salvar_produtos(self.produtos)
                self._atualizar_tudo()
                self.nome_entry.delete(0, 'end')
                self.preco_entry.delete(0, 'end')
                self.estoque_entry.delete(0, 'end')
                messagebox.showinfo("Sucesso", f"Produto '{nome}' cadastrado!")
        except:
            messagebox.showerror("Erro", "Verifique os dados!")

    def _del_produto(self):
        sel = self.tree.selection()
        if sel:
            nome = self.tree.item(sel)['values'][0]
            self.produtos = [p for p in self.produtos if p['nome'] != nome]
            self.data.salvar_produtos(self.produtos)
            self._atualizar_tudo()
            messagebox.showinfo("Sucesso", "Produto removido.")

    def _salvar_pix(self):
        self.chave_pix = self.pix_entry.get().strip()
        self.data.salvar_chave_pix(self.chave_pix)
        messagebox.showinfo("PIX", "Chave PIX salva!")

    def _vender_pix(self):
        if not self.chave_pix:
            messagebox.showwarning("Aviso", "Configure sua Chave PIX!")
            return
        sel = self.tree.selection()
        if not sel:
            messagebox.showwarning("Aviso", "Selecione um produto!")
            return
        item = self.tree.item(sel)['values']
        nome = item[0]
        preco = float(item[1].replace('R$ ', ''))
        self._janela_pagamento(nome, preco)

    def _janela_pagamento(self, nome, preco):
        janela = ctk.CTkToplevel(self)
        janela.title("PAGAMENTO PIX")
        janela.geometry("450x500")
        janela.configure(fg_color=COR_SECUNDARIA)
        janela.grab_set()

        ctk.CTkLabel(janela, text="PAGAMENTO VIA PIX", font=FONTE_SUBTITULO, text_color=COR_DESTAQUE).pack(pady=20)
        ctk.CTkLabel(janela, text=f"Produto: {nome}", font=FONTE_NORMAL).pack(pady=5)
        ctk.CTkLabel(janela, text=f"VALOR: R$ {preco:.2f}", font=("Segoe UI", 24, "bold")).pack(pady=10)
        
        ctk.CTkLabel(janela, text="CHAVE PIX PARA PAGAMENTO:", font=("Segoe UI", 10)).pack(pady=(20, 0))
        
        chave_frame = ctk.CTkFrame(janela, fg_color="transparent")
        chave_frame.pack(pady=10, padx=20, fill="x")
        
        chave_label = ctk.CTkEntry(chave_frame, justify="center", font=("Segoe UI", 12))
        chave_label.insert(0, self.chave_pix)
        chave_label.configure(state="readonly")
        chave_label.pack(side="left", expand=True, fill="x", padx=(0, 10))
        
        def copiar():
            self.clipboard_clear()
            self.clipboard_append(self.chave_pix)
            messagebox.showinfo("PIX", "Copiada hehe!")

        ctk.CTkButton(chave_frame, text="COPIAR", width=80, command=copiar).pack(side="right")

        ctk.CTkLabel(janela, text="*use essa chave.", font=("Segoe UI", 9), text_color="gray", wraplength=350).pack(pady=10)

        def confirmar():
            for p in self.produtos:
                if p['nome'] == nome:
                    if p['estoque'] > 0:
                        p['estoque'] -= 1
                        self.data.registrar_venda(nome, preco, 1)
                        self.data.salvar_produtos(self.produtos)
                        self._atualizar_tudo()
                        threading.Thread(target=tocar_som_venda).start()
                        messagebox.showinfo("Sucesso", "Venda confirmada!")
                        janela.destroy()
                        return
                    else:
                        messagebox.showwarning("Erro", "Sem estoque!")
                        return

        ctk.CTkButton(janela, text="CONFIRMAR RECEBIMENTO", height=50, fg_color=COR_DESTAQUE, text_color="black", font=("Segoe UI", 14, "bold"), command=confirmar).pack(pady=30, padx=40, fill="x")
        ctk.CTkLabel(janela, text="*Confirme o valor no seu banco antes de clicar.", font=("Segoe UI", 9), text_color="gray").pack()

    def _atualizar_tudo(self):
        for i in self.tree.get_children():
            self.tree.delete(i)
        for p in self.produtos:
            self.tree.insert("", "end", values=(p['nome'], f"R$ {p['preco']:.2f}", p['estoque']))
        
        renda = self.data.calcular_renda_mensal()
        self.renda_label.configure(text=f"RENDA MENSAL: R$ {renda:.2f}")

if __name__ == "__main__":
    ctk.set_appearance_mode("Dark")
    app = SistemaApp()
    app.mainloop()
