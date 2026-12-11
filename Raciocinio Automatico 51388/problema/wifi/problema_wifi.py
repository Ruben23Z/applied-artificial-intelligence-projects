"""
Raciocínio automático Parte 4, slides 8 a 12 e 21, e Parte 5, slides 8 a 11

O problema pede a posição dos routers numa planta que deixa mais
células com sinal. O estado é um tuplo com a posição (x, y) de cada router e a
avaliação é a percentagem das células livres com sinal acima do limiar

O sinal que um router dá a uma célula é dado pela conta:
    potencia - perda_distancia * distância - perda_parede * paredes no caminho
e cada célula fica com o sinal do router mais forte para ela.

Os routers podem se moverpelas células para cima, baixo, esquerda ou direita,
consistindo numa transformação local, por exemplo, com 3 routers há no
máximo 12 sucessores.

Ao contrário das rainhas, aqui não se sabe à partida qual é a maior cobertura
possível, porque em muitas plantas os 100% não se atingem.
Aqui o relevo tem máximos locais e também planaltos, pois mover
um router dentro da mesma sala pode não alterar muito a cobertura.

"""

import math
import random
from core.problema import Problema
from problema.wifi.planta import celulas_na_linha


class ProblemaWifi(Problema):

    def __init__(self, planta, n_routers=3, potencia=100, perda_distancia=4, perda_parede=20, limiar=60):
        """Guarda a planta e os parâmetros do sinal
         O limiar é o sinal mínimo para uma célula contar como coberta"""
        self.planta = planta
        self.n_routers = n_routers
        self.potencia = potencia
        self.perda_distancia = perda_distancia
        self.perda_parede = perda_parede
        self.limiar = limiar

        self.estado_fixo = None
        self.cache = {}
        self.avaliacoes = 0
        self.melhor_valor = float("-inf")
        self.historico = []
        self.melhores_estados = []

    def estado_inicial(self):
        if self.estado_fixo is not None:
            return self.estado_fixo
        return tuple(random.sample(self.planta.livres, self.n_routers))

    def sucessores(self, estado):
        lista = []
        direcoes = [(0, -1), (0, 1), (-1, 0), (1, 0)]
        for i in range(self.n_routers):
            (x, y) = estado[i]
            for (dx, dy) in direcoes:
                nova = (x + dx, y + dy)
                if not self.planta.e_parede(x + dx, y + dy) and nova not in estado:
                    novo = list(estado)
                    novo[i] = nova  # só o router i se mexe
                    lista.append(tuple(novo))
        return lista

    def sucessor_aleatorio(self, estado):
        return random.choice(self.sucessores(estado))

    def paredes_entre(self, a, b):
        total = 0
        for (x, y) in celulas_na_linha(a[0], a[1], b[0], b[1]):
            if self.planta.e_parede(x, y):
                total += 1

        return total

    def mapa_do_router(self, router):
        if router in self.cache:
            return self.cache[router]

        mapa = {}
        for celula in self.planta.livres:
            distancia = math.dist(router, celula)
            paredes = self.paredes_entre(router, celula)
            mapa[celula] = self.potencia - self.perda_distancia * distancia - self.perda_parede * paredes
        self.cache[router] = mapa
        return mapa

    def sinal(self, estado, celula):
        melhor = float("-inf")
        for router in estado:
            s = self.mapa_do_router(router)[celula]
            if s > melhor:
                melhor = s
        return melhor

    def avaliar(self, estado):
        """Devolve a percentagem das células livres com sinal igual ou acima do limiar"""
        self.avaliacoes += 1
        cobertas = 0
        for celula in self.planta.livres:
            if self.sinal(estado, celula) >= self.limiar:
                cobertas += 1

        valor = 100 * cobertas / len(self.planta.livres)
        if valor > self.melhor_valor:
            self.melhor_valor = valor
            self.historico.append((self.avaliacoes, valor))
            self.melhores_estados.append(estado)
        return valor

    def solucao(self, estado):
        return False  # Porque nenhum estado conta como solução
