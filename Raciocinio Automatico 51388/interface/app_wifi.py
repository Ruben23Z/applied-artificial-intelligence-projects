"""
Interface gráfica do problema dos routers Wi-Fi (Parte 3 do projeto)

A janela mostra a planta com o mapa do sinal e deixa mudar os parâmetros,
escolher um dos cinco algoritmos da procura local e compará-los. Toda a lógica
do domínio fica em problema/planta.py e problema/problema_wifi.py. A interface
só desenha e chama, por isso o módulo de teste corre no terminal sem janela.

Clicar numa célula põe ou tira uma parede. Passar o rato por uma célula mostra
o sinal, o router que a serve e as paredes no caminho. O botão Otimizar corre o
algoritmo escolhido a partir do estado que está no ecrã. Animar mostra os
melhores estados pela ordem em que apareceram. Comparar todos corre cada
algoritmo 10 vezes com as mesmas sementes e mostra uma tabela.

O gráfico e a animação usam o histórico que o problema guarda em avaliar, por
isso os algoritmos ficam como estão. Esse histórico é o melhor estado visto até
cada avaliação e não o estado atual do algoritmo. No Simulated Annealing os dois
são diferentes, porque ele aceita às vezes estados piores (Parte 5, slide 4).

O gráfico mostra o mesmo que as curvas do erro no treino da rede da Parte 1 e
as curvas do retorno na Parte 2: como o valor evolui com o esforço gasto.

Correr a partir da pasta Raciocinio Automatico 51388:
    python -m interface.app_wifi
"""

import random
import time
import tkinter as tk
from tkinter import ttk

from algoritmos.hill_climbing import HillClimbing
from algoritmos.hill_climbing_estocastico import HillClimbingEstocastico
from algoritmos.hill_climbing_reinicio import HillClimbingReinicio
from algoritmos.hill_climbing_unico_sucessor import HillClimbingUnicoSucessor
from algoritmos.simulated_annealing import SimulatedAnnealing
from problema.planta import Planta, PLANTAS
from problema.problema_wifi import ProblemaWifi

TAMANHO = 28                # pixels por célula
ALTURA_GRAFICO = 110
COR_PAREDE = "#333333"
COR_ROUTER = "#1a3a6b"
COR_LINHA_GRAFICO = "#2e7d32"

NOMES = ["Hill-Climbing", "HC estocástico", "HC único sucessor",
         "HC com reinício", "Simulated Annealing"]

MAX_REINICIOS = 20
MAX_TENTATIVAS = 200
T_MAX = 1500
REPETICOES_COMPARACAO = 10


def arrefecimento(t):
    """Arrefecimento exponencial T(t) = T(0) * k^t, como na Parte 5, slide 7.
    Aqui T(0) vale 5 porque dois vizinhos diferem entre 0,5 e 5 pontos na cobertura.
    Os valores do caixeiro viajante (T(0) = 100) aceitariam quase todas as pioras.
    Soma 0.001 para que T nunca chegue a zero."""
    return 5 * 0.995 ** t + 0.001


def correr(nome, problema):
    """Corre o algoritmo com este nome sobre o problema e devolve o estado final.
    A interface e a comparação usam esta função, para que os parâmetros sejam os mesmos."""
    if nome == "Hill-Climbing":
        return HillClimbing().iniciar(problema)
    if nome == "HC estocástico":
        return HillClimbingEstocastico().iniciar(problema)
    if nome == "HC único sucessor":
        return HillClimbingUnicoSucessor(MAX_TENTATIVAS).iniciar(problema)
    if nome == "HC com reinício":
        # O reinício precisa de estados iniciais aleatórios (Parte 4, slide 28)
        problema.estado_fixo = None
        return HillClimbingReinicio().iniciar(problema, MAX_REINICIOS)
    return SimulatedAnnealing().iniciar(problema, arrefecimento, T_MAX)


def cor_do_sinal(sinal, limiar):
    """Devolve verde para uma célula coberta e laranja para uma sem sinal.
    A cor fica mais forte à medida que o sinal se afasta do limiar."""
    if sinal >= limiar:
        forca = min(1, (sinal - limiar) / 40)
        vermelho = int(60 - 40 * forca)
        verde = int(170 + 60 * forca)
        azul = int(90 - 40 * forca)
    else:
        falta = min(1, (limiar - sinal) / 60)
        vermelho = int(240 - 60 * falta)
        verde = int(170 - 130 * falta)
        azul = int(60 - 20 * falta)
    return "#%02x%02x%02x" % (vermelho, verde, azul)


class AppWifi:

    def __init__(self, janela):
        self.janela = janela
        self.janela.title("Otimização de routers Wi-Fi")
        self.nome_planta = NOMES_PLANTAS[0]
        self.planta = Planta(PLANTAS[self.nome_planta])
        self.estado = None
        self.ultimo_problema = None
        self.a_animar = False
        self.criar_widgets()
        self.estado_aleatorio()


    def criar_widgets(self):
        largura = self.planta.largura * TAMANHO
        altura = self.planta.altura * TAMANHO

        self.canvas = tk.Canvas(self.janela, width=largura, height=altura, bg="white",
                                highlightthickness=0)
        self.canvas.grid(row=0, column=0, padx=8, pady=8, sticky="n")
        self.canvas.bind("<Button-1>", self.ao_clicar)
        self.canvas.bind("<Motion>", self.ao_mover_rato)

        ttk.Label(self.janela, text="Evolução da melhor cobertura (%) ao longo das avaliações") \
            .grid(row=1, column=0, sticky="w", padx=8)
        self.canvas_grafico = tk.Canvas(self.janela, width=largura, height=ALTURA_GRAFICO,
                                        bg="white", highlightthickness=0)
        self.canvas_grafico.grid(row=2, column=0, padx=8, pady=(0, 8))

        painel = ttk.Frame(self.janela)
        painel.grid(row=0, column=1, rowspan=3, sticky="n", padx=8, pady=8)

        # Planta
        caixa = ttk.LabelFrame(painel, text="Planta")
        caixa.pack(fill="x", pady=3)
        self.var_planta = tk.StringVar(value=self.nome_planta)
        lista = ttk.Combobox(caixa, textvariable=self.var_planta, values=NOMES_PLANTAS,
                             state="readonly", width=24)
        lista.pack(padx=4, pady=3)
        lista.bind("<<ComboboxSelected>>", self.mudar_planta)
        ttk.Label(caixa, text="Clica numa célula para pôr/tirar parede").pack(padx=4, pady=(0, 3))

        # Parâmetros
        caixa = ttk.LabelFrame(painel, text="Parâmetros")
        caixa.pack(fill="x", pady=3)

        self.var_routers = tk.IntVar(value=3)
        ttk.Label(caixa, text="Routers").grid(row=0, column=0, sticky="w", padx=4)
        ttk.Spinbox(caixa, from_=1, to=6, textvariable=self.var_routers, width=5,
                    command=self.estado_aleatorio).grid(row=0, column=1, sticky="w")

        self.var_limiar = tk.IntVar(value=60)
        ttk.Label(caixa, text="Limiar de sinal").grid(row=1, column=0, sticky="w", padx=4)
        ttk.Scale(caixa, from_=30, to=90, variable=self.var_limiar,
                  command=self.ao_mudar_escala).grid(row=1, column=1)
        self.lbl_limiar = ttk.Label(caixa, text="60", width=3)
        self.lbl_limiar.grid(row=1, column=2)

        self.var_parede = tk.IntVar(value=20)
        ttk.Label(caixa, text="Perda por parede").grid(row=2, column=0, sticky="w", padx=4)
        ttk.Scale(caixa, from_=0, to=40, variable=self.var_parede,
                  command=self.ao_mudar_escala).grid(row=2, column=1)
        self.lbl_parede = ttk.Label(caixa, text="20", width=3)
        self.lbl_parede.grid(row=2, column=2)

        # Algoritmo
        caixa = ttk.LabelFrame(painel, text="Algoritmo")
        caixa.pack(fill="x", pady=3)
        self.var_algoritmo = tk.StringVar(value="Simulated Annealing")
        ttk.Combobox(caixa, textvariable=self.var_algoritmo, values=NOMES,
                     state="readonly", width=24).pack(padx=4, pady=3)

        # Botões
        botoes = ttk.Frame(painel)
        botoes.pack(fill="x", pady=3)
        ttk.Button(botoes, text="Estado aleatório", command=self.estado_aleatorio) \
            .grid(row=0, column=0, sticky="ew")
        ttk.Button(botoes, text="Otimizar", command=self.otimizar) \
            .grid(row=0, column=1, sticky="ew")
        ttk.Button(botoes, text="Animar", command=self.animar) \
            .grid(row=1, column=0, sticky="ew")
        ttk.Button(botoes, text="Comparar todos", command=self.comparar) \
            .grid(row=1, column=1, sticky="ew")
        botoes.columnconfigure(0, weight=1)
        botoes.columnconfigure(1, weight=1)

        self.var_mapa = tk.BooleanVar(value=True)
        ttk.Checkbutton(painel, text="Mostrar mapa de calor", variable=self.var_mapa,
                        command=self.desenhar_planta).pack(anchor="w", pady=3)

        # Resultados
        caixa = ttk.LabelFrame(painel, text="Resultados")
        caixa.pack(fill="x", pady=3)
        self.lbl_resultados = ttk.Label(caixa, text="", justify="left")
        self.lbl_resultados.pack(anchor="w", padx=4, pady=3)

        # Informação da célula
        caixa = ttk.LabelFrame(painel, text="Célula")
        caixa.pack(fill="x", pady=3)
        self.lbl_celula = ttk.Label(caixa, text="Passa o rato pela planta", justify="left")
        self.lbl_celula.pack(anchor="w", padx=4, pady=3)


    def criar_problema(self):
        """Cria um problema com os valores atuais dos controlos.
        Cria sempre um novo porque a cache do sinal fica errada quando a planta muda."""
        return ProblemaWifi(self.planta,
                            n_routers=int(self.var_routers.get()),
                            perda_parede=int(self.var_parede.get()),
                            limiar=int(self.var_limiar.get()))

    def mostrar_resultados(self, problema, tempo):
        # Lê o esforço antes da avaliação que só serve para mostrar o valor
        avaliacoes = problema.avaliacoes
        cobertura = problema.avaliar(self.estado)
        texto = "Cobertura: %.1f %%\nRouters: %s" % (cobertura, str(self.estado))
        if tempo is not None:
            texto = texto + "\nAlgoritmo: %s" % self.var_algoritmo.get()
            texto = texto + "\nAvaliações: %d\nTempo: %.2f s" % (avaliacoes, tempo)
        self.lbl_resultados.config(text=texto)


    def estado_aleatorio(self):
        self.parar_animacao()
        problema = self.criar_problema()
        self.estado = problema.estado_inicial()
        self.ultimo_problema = None
        self.mostrar_resultados(problema, None)
        self.desenhar_planta()
        self.canvas_grafico.delete("all")

    def mudar_planta(self, evento=None):
        self.nome_planta = self.var_planta.get()
        self.planta = Planta(PLANTAS[self.nome_planta])
        largura = self.planta.largura * TAMANHO
        self.canvas.config(width=largura, height=self.planta.altura * TAMANHO)
        self.canvas_grafico.config(width=largura)
        self.estado_aleatorio()

    def ao_mudar_escala(self, valor=None):
        self.lbl_limiar.config(text=str(int(self.var_limiar.get())))
        self.lbl_parede.config(text=str(int(self.var_parede.get())))
        if self.estado is not None:
            self.mostrar_resultados(self.criar_problema(), None)
            self.desenhar_planta()

    def otimizar(self):
        self.parar_animacao()
        problema = self.criar_problema()
        problema.estado_fixo = self.estado       # começa do que está no ecrã
        self.janela.config(cursor="watch")
        self.janela.update()
        inicio = time.time()
        self.estado = correr(self.var_algoritmo.get(), problema)
        tempo = time.time() - inicio
        self.janela.config(cursor="")
        self.ultimo_problema = problema
        self.mostrar_resultados(problema, tempo)
        self.desenhar_planta()
        self.desenhar_grafico(problema.historico)

    def animar(self):
        if self.ultimo_problema is None:
            self.lbl_resultados.config(text="Carrega primeiro em Otimizar")
            return
        self.parar_animacao()
        self.a_animar = True
        estados = self.ultimo_problema.melhores_estados
        self.passo_animacao(estados, 0)

    def passo_animacao(self, estados, i):
        if not self.a_animar:
            return
        if i < len(estados):
            self.estado = estados[i]
            self.desenhar_planta()
            self.janela.after(150, self.passo_animacao, estados, i + 1)
        else:
            self.a_animar = False

    def parar_animacao(self):
        self.a_animar = False

    def ao_clicar(self, evento):
        x = evento.x // TAMANHO
        y = evento.y // TAMANHO
        borda = x <= 0 or y <= 0 or x >= self.planta.largura - 1 or y >= self.planta.altura - 1
        if borda:
            return
        if (x, y) in self.estado:            # não pôr parede em cima de um router
            return
        self.parar_animacao()
        self.planta.alternar(x, y)
        self.ultimo_problema = None
        self.mostrar_resultados(self.criar_problema(), None)
        self.desenhar_planta()
        self.canvas_grafico.delete("all")

    def ao_mover_rato(self, evento):
        x = evento.x // TAMANHO
        y = evento.y // TAMANHO
        if x < 0 or y < 0 or x >= self.planta.largura or y >= self.planta.altura:
            return
        if self.planta.e_parede(x, y):
            self.lbl_celula.config(text="(%d, %d)  parede" % (x, y))
            return

        problema = self.criar_problema()
        melhor_sinal = None
        melhor_indice = 0
        for i in range(len(self.estado)):
            sinal = problema.mapa_do_router(self.estado[i])[(x, y)]
            if melhor_sinal is None or sinal > melhor_sinal:
                melhor_sinal = sinal
                melhor_indice = i

        if melhor_sinal >= problema.limiar:
            situacao = "coberta"
        else:
            situacao = "SEM sinal"
        paredes = problema.paredes_entre(self.estado[melhor_indice], (x, y))
        texto = "(%d, %d)  sinal %.1f  %s\nRouter %d, %d parede(s) no caminho" % (
            x, y, melhor_sinal, situacao, melhor_indice + 1, paredes)
        self.lbl_celula.config(text=texto)

    def comparar(self):
        self.parar_animacao()
        nova = tk.Toplevel(self.janela)
        nova.title("Comparar algoritmos (%d execuções)" % REPETICOES_COMPARACAO)
        tabela = ttk.Treeview(nova, columns=("media", "pior", "melhor", "aval", "tempo"),
                              show="tree headings", height=len(NOMES))
        tabela.heading("#0", text="Algoritmo")
        tabela.column("#0", width=170)
        tabela.heading("media", text="Média %")
        tabela.heading("pior", text="Pior %")
        tabela.heading("melhor", text="Melhor %")
        tabela.heading("aval", text="Avaliações")
        tabela.heading("tempo", text="Tempo (s)")
        for coluna in ("media", "pior", "melhor", "aval", "tempo"):
            tabela.column(coluna, width=90, anchor="e")
        tabela.pack(padx=8, pady=8)
        estado_lbl = ttk.Label(nova, text="A correr...")
        estado_lbl.pack(pady=(0, 8))
        nova.update()

        for nome in NOMES:
            valores = []
            avaliacoes = []
            inicio = time.time()
            for semente in range(REPETICOES_COMPARACAO):
                random.seed(semente)
                problema = self.criar_problema()
                resultado = correr(nome, problema)
                avaliacoes.append(problema.avaliacoes)
                valores.append(problema.avaliar(resultado))
            tempo = time.time() - inicio
            media = sum(valores) / len(valores)
            media_avaliacoes = sum(avaliacoes) / len(avaliacoes)
            tabela.insert("", "end", text=nome, values=(
                "%.1f" % media, "%.1f" % min(valores), "%.1f" % max(valores),
                "%d" % media_avaliacoes, "%.1f" % tempo))
            nova.update()                    # mostra a linha logo, sem esperar pelo fim
        estado_lbl.config(text="Concluído")


    def desenhar_planta(self):
        self.canvas.delete("all")
        problema = self.criar_problema()
        for y in range(self.planta.altura):
            for x in range(self.planta.largura):
                if self.planta.e_parede(x, y):
                    cor = COR_PAREDE
                elif self.var_mapa.get() and self.estado is not None:
                    cor = cor_do_sinal(problema.sinal(self.estado, (x, y)), problema.limiar)
                else:
                    cor = "white"
                self.canvas.create_rectangle(x * TAMANHO, y * TAMANHO,
                                             (x + 1) * TAMANHO, (y + 1) * TAMANHO,
                                             fill=cor, outline="#dddddd")
        if self.estado is None:
            return
        numero = 1
        for (x, y) in self.estado:
            self.canvas.create_oval(x * TAMANHO + 4, y * TAMANHO + 4,
                                    (x + 1) * TAMANHO - 4, (y + 1) * TAMANHO - 4,
                                    fill=COR_ROUTER, outline="white", width=2)
            self.canvas.create_text(x * TAMANHO + TAMANHO / 2, y * TAMANHO + TAMANHO / 2,
                                    text=str(numero), fill="white", font=("Arial", 10, "bold"))
            numero = numero + 1

    def desenhar_grafico(self, historico):
        g = self.canvas_grafico
        g.delete("all")
        if len(historico) == 0:
            return
        largura = int(g.cget("width"))
        altura = ALTURA_GRAFICO
        ultima = historico[-1][0]            # nº da última avaliação com melhoria
        g.create_line(30, altura - 15, largura - 5, altura - 15)
        g.create_line(30, 5, 30, altura - 15)
        g.create_text(15, 8, text="100", font=("Arial", 7))
        g.create_text(15, altura - 15, text="0", font=("Arial", 7))
        g.create_text(largura - 25, altura - 5, text="aval. %d" % ultima, font=("Arial", 7))
        pontos = []
        for (n, valor) in historico:
            px = 30 + (largura - 40) * n / max(1, ultima)
            py = altura - 15 - (altura - 25) * valor / 100
            pontos.append(px)
            pontos.append(py)
        if len(pontos) >= 4:
            g.create_line(*pontos, fill=COR_LINHA_GRAFICO, width=2)
        else:
            g.create_oval(pontos[0] - 3, pontos[1] - 3, pontos[0] + 3, pontos[1] + 3,
                          fill=COR_LINHA_GRAFICO)


NOMES_PLANTAS = list(PLANTAS.keys())


if __name__ == "__main__":
    janela = tk.Tk()
    AppWifi(janela)
    janela.mainloop()
