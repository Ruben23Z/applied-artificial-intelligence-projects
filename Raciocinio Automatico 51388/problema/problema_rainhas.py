import copy
import random

from core.problema import Problema


class ProblemaRainhas(Problema):
    def __init__(self, coluna=8, estado_fixo=None):
        self.coluna = coluna
        self.estado_fixo = estado_fixo
        self.avaliacoes = 0

    def estado_inicial(self):
        if self.estado_fixo is not None:
            return self.estado_fixo

        linhas = []
        for _ in range(self.coluna):
            linhas.append(random.randint(0, self.coluna - 1))
        return tuple(linhas)

    def sucessores(self, estado):
        lista = []
        for coluna in range(0, self.coluna):
            for linha in range(0, self.coluna):
                if linha != estado[coluna]:
                    novo = tuple(linha if c == coluna else estado[c] for c in range(self.coluna))

                    lista.append(novo)

        return lista

    def sucessor_aleatorio(self, estado):
        coluna = random.randint(0, self.coluna - 1)
        linha = random.randint(0, self.coluna - 1)
        while linha == estado[coluna]:
            linha = random.randint(0, self.coluna - 1)

        return tuple(linha if c == coluna else estado[c] for c in range(self.coluna))

    def conflitos(self, estado):
        total = 0
        for i in range(0, self.coluna):
            for j in range(i + 1, self.coluna):
                mesma_linha = estado[i] == estado[j]
                mesma_diagonal = abs(estado[i] - estado[j]) == j - i

                if (mesma_linha or mesma_diagonal):
                    total += 1
        return total

    def avaliar(self, estado):
        self.avaliacoes += 1
        return -self.conflitos(estado)

    def solucao(self, estado):
        return self.conflitos(estado) == 0

    def mostrar(self, estado):
        for linha in range(self.coluna):
            casas = []
            for col in range(self.coluna):
                if estado[col] == linha:
                    casas.append("R")
                else:
                    casas.append(".")
            print(" ".join(casas))
        print("Conflitos:", self.conflitos(estado))
