"""
Raciocínio automático Parte 4, slides 15 a 19 e 23, e Parte 5, slides 8 a 10

O problema das rainhas consiste em dispor as rainhas num tabuleiro sem que
nenhuma ataque outra. Aqui é tratado como um problema que se otimiza, em que o
estado é uma configuração do tabuleiro e a avaliação conta os conflitos

A representação segue com uma rainha por coluna, e o valor em cada
posição é a linha onde essa rainha está. Assim duas rainhas nunca ficam na mesma
coluna e o espaço baixa para 8^8 = 16 777 216 estados, contra os
178 462 987 637 760 do tabuleiro inteiro.

Os estados sucessores movem uma rainha dentro da sua coluna, que é uma transformação
local, com 8 colunas e 7 linhas livres em cada uma, cada estado tem 56 sucessores

A avaliação devolve os conflitos com sinal negativo, para que um valor maior
corresponda a um estado melhor. Na primeira parte do projeto o estado eram os pesos da rede
e o objetivo era baixar o erro quadrático médio. Aqui o estado é discreto,
mas a ideia mantem-se, que é chegar ao ponto mais baixo da descida de grandiente
"""

import random

from core.problema import Problema


class ProblemaRainhas(Problema):

    def __init__(self, n=8, estado_fixo=None):
        """n é o número de rainhas. Se estado_fixo for None, a procura começa num estado aleatório"""
        self.n = n
        self.estado_fixo = estado_fixo
        self.avaliacoes = 0
    def estado_inicial(self):
        if self.estado_fixo is not None:
            return self.estado_fixo

        linhas = []
        for _ in range(self.n):
            linhas.append(random.randint(0, self.n - 1))
        return tuple(linhas)

    def sucessores(self, estado):
        lista = []
        for coluna in range(self.n):
            for linha in range(self.n):
                if linha != estado[coluna]:
                    novo = list(estado)
                    novo[coluna] = linha
                    lista.append(tuple(novo))
        return lista

    def sucessor_aleatorio(self, estado):
        coluna = random.randint(0, self.n - 1)
        linha = random.randint(0, self.n - 1)
        while linha == estado[coluna]:
            linha = random.randint(0, self.n - 1)

        novo = list(estado)
        novo[coluna] = linha
        return tuple(novo)

    def conflitos(self, estado):
        """Conta os pares das rainhas que se atacam, com uma rainha por coluna, linha e diagonais"""
        total = 0
        for i in range(self.n):
            for j in range(i + 1, self.n):
                mesma_linha = estado[i] == estado[j]
                mesma_diagonal = abs(estado[i] - estado[j]) == j - i
                if mesma_linha or mesma_diagonal:
                    total += 1
        return total

    def avaliar(self, estado):
        self.avaliacoes += 1
        return -self.conflitos(estado)

    def solucao(self, estado):
        return self.conflitos(estado) == 0

    def mostrar(self, estado):
        for linha in range(self.n):
            casas = []
            for coluna in range(self.n):
                if estado[coluna] == linha:
                    casas.append("R")
                else:
                    casas.append(".")
            print(" ".join(casas))
        print("Conflitos:", self.conflitos(estado))
