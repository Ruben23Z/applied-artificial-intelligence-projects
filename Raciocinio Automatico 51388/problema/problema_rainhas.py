"""
Raciocínio automático Parte 4, slides 15 a 19 e 23, e Parte 5, slides 8 a 10

O problema das rainhas pede uma disposição das rainhas num tabuleiro em que
nenhuma ataque outra. Aqui é tratado como um problema que se otimiza: o estado é
uma configuração do tabuleiro e a avaliação conta os conflitos, com sinal
negativo, para que um valor maior corresponda a um estado melhor, como pede a
interface Problema.

A representação segue o slide 17. Guarda-se uma rainha por coluna e o valor em
cada posição é a linha onde essa rainha está. Assim nunca há duas rainhas na
mesma coluna e o espaço baixa para 8^8 = 16 777 216 estados, contra os
178 462 987 637 760 do tabuleiro completo (slide 16). Uma representação que já
expressa as restrições do problema torna a procura mais rápida.

Os sucessores movem uma rainha dentro da sua coluna. É uma transformação local,
como pede o slide 10 da Parte 5. Com 8 colunas e 7 linhas livres em cada uma, o
fator de ramificação é 56 (slide 23).

Na primeira parte do projeto o estado eram os pesos da rede e a avaliação era o
erro quadrático médio. Aqui o estado é discreto, mas a ideia é a mesma: procurar
o ponto mais alto no relevo que a função de avaliação desenha.
"""

import copy
import random

from core.problema import Problema


class ProblemaRainhas(Problema):

    def __init__(self, coluna=8, estado_fixo=None):
        """
        Args:
            coluna: número de colunas do tabuleiro, que é também o número das rainhas.
            estado_fixo: estado inicial fixo, usado para repetir o exemplo dos slides.
                Se for None, cada procura começa num estado aleatório.
        """
        self.coluna = coluna
        self.estado_fixo = estado_fixo
        # Conta as chamadas a avaliar e mede o esforço que cada algoritmo fez (Parte 5, slide 11)
        self.avaliacoes = 0

    def estado_inicial(self):
        """Devolve o estado fixo, se houver, ou uma linha ao acaso para cada coluna.
        O Hill-Climbing com reinício precisa deste acaso. Se começasse sempre no
        mesmo estado, todas as execuções subiam pelo mesmo caminho (Parte 4, slide 28)."""
        if self.estado_fixo is not None:
            return self.estado_fixo

        linhas = []
        for _ in range(self.coluna):
            linhas.append(random.randint(0, self.coluna - 1))
        return tuple(linhas)

    def sucessores(self, estado):
        """Gera todos os estados que se obtêm ao mover uma só rainha para outra linha
        da sua coluna. Para 8 rainhas são 56 sucessores (Parte 4, slide 23)."""
        lista = []
        for coluna in range(0, self.coluna):
            for linha in range(0, self.coluna):
                if linha != estado[coluna]:
                    novo = tuple(linha if c == coluna else estado[c] for c in range(self.coluna))

                    lista.append(novo)

        return lista

    def sucessor_aleatorio(self, estado):
        """Gera um só sucessor ao acaso, usado pelo Hill-Climbing com único sucessor
        (Parte 4, slide 27). Escolhe uma coluna e uma linha nova, diferente da atual,
        para que o estado mude sempre."""
        coluna = random.randint(0, self.coluna - 1)
        linha = random.randint(0, self.coluna - 1)
        while linha == estado[coluna]:
            linha = random.randint(0, self.coluna - 1)

        return tuple(linha if c == coluna else estado[c] for c in range(self.coluna))

    def conflitos(self, estado):
        """Conta os pares de rainhas que se atacam. Como há uma rainha por coluna,
        só falta ver a mesma linha e as diagonais. Duas rainhas estão na mesma
        diagonal quando a distância entre as linhas é igual à distância entre as colunas."""
        total = 0
        for i in range(0, self.coluna):
            for j in range(i + 1, self.coluna):
                mesma_linha = estado[i] == estado[j]
                mesma_diagonal = abs(estado[i] - estado[j]) == j - i

                if (mesma_linha or mesma_diagonal):
                    total += 1
        return total

    def avaliar(self, estado):
        """Devolve o número de conflitos com sinal negativo. No slide 18, o estado
        (7, 3, 3, 1, 3, 7, 1, 5) tem 12 conflitos e vale menos 12. Este sinal deixa
        usar os mesmos algoritmos que maximizam, tal como na Parte 2 o agente
        maximizava o retorno."""
        self.avaliacoes += 1
        return -self.conflitos(estado)

    def solucao(self, estado):
        """Um estado sem conflitos é uma solução. Com isto o reinício e o
        Simulated Annealing param mais cedo quando chegam lá."""
        return self.conflitos(estado) == 0

    def mostrar(self, estado):
        """Escreve o tabuleiro no terminal como nos slides 15 e 18, com R nas rainhas."""
        for linha in range(self.coluna):
            casas = []
            for col in range(self.coluna):
                if estado[col] == linha:
                    casas.append("R")
                else:
                    casas.append(".")
            print(" ".join(casas))
        print("Conflitos:", self.conflitos(estado))
