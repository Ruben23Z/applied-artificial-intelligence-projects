"""
Raciocínio automático Parte 4, slides 18, 21 e 28, e Parte 5, slides 4, 7 e 11

O Hill-Climbing base resolve poucas vezes porque fica preso em máximos locais
O reinício e o Simulated Annealing saem desses máximos, o primeiro porque
recomeça noutra zona do espaço e o segundo porque às vezes aceita estados piores.

Resultados:
Condições: 8 rainhas, 30 execuções por algoritmo com as sementes 0 a 29, 1000
tentativas no único sucessor, 50 reinícios e Simulated Annealing com T(0) = 100,
k = 0.99 e t_max = 2000.
Os 6 testes do slide 18 deram OK.
Soluções | valor médio | avaliações em média:
    Hill-Climbing: 2 em 30 | -1.27 | 243
    HC estocástico: 3 em 30 | -1.37 | 333
    HC único sucessor: 7 em 30 | -1.07 | 1076
    HC com reinício: 30 em 30 | 0.00 | 2109
    Simulated Annealing: 26 em 30 | -0.13 | 1122

Conclusões:
O Hill-Climbing base resolveu 2 em 30 e acabou em média com 1.27 conflitos,
porque fica preso em máximos locais
No Hill-Clibing esticastico a escolha ao acaso entre melhorias não melhorou muito neste problema com 3 acertos em 30,
onde o ganho depende da topologia do espaço.
HC com sucessor único resolveu 7 em 30, mas gastou cerca de 4 vezes mais avaliações,
porque tenta até 1000 sucessores antes de parar.
O HC reinício resolveu as 30 com cerca de 9 vezes o esforço do Hill-Climbing base.
O Simulated Annealing resolveu 26 com cerca de metade do esforço do reinício.
Concluido o HC com reinício aleatorio é o que melhor permite resolver o problema das rainhas,
mas para isso tem um esforço médio maior que as restantes, precisando de mais raciocinio para resolver o problema
"""

import random

from algoritmos.hill_climbing import HillClimbing
from algoritmos.hill_climbing_estocastico import HillClimbingEstocastico
from algoritmos.hill_climbing_reinicio import HillClimbingReinicio
from algoritmos.hill_climbing_unico_sucessor import HillClimbingUnicoSucessor
from algoritmos.simulated_annealing import SimulatedAnnealing
from problema.problema_rainhas import ProblemaRainhas


def testar_exemplo_slides():
    estado_fixo = (7, 3, 3, 1, 3, 7, 1, 5)
    problema = ProblemaRainhas(8, estado_fixo)
    estado = problema.estado_inicial()

    if problema.avaliar(estado) == -12:
        print("OK    avaliar estado inicial")
    else:
        print("FALHA avaliar estado inicial")

    if problema.avaliar((0, 3, 3, 1, 3, 7, 1, 5)) == -9:
        print("OK    avaliar (0,3,3,1,3,7,1,5)")
    else:
        print("FALHA avaliar (0,3,3,1,3,7,1,5)")

    if problema.avaliar((7, 3, 3, 1, 4, 7, 1, 5)) == -8:
        print("OK    avaliar (7,3,3,1,4,7,1,5)")
    else:
        print("FALHA avaliar (7,3,3,1,4,7,1,5)")

    if problema.avaliar((7, 0, 3, 1, 4, 7, 1, 5)) == -5:
        print("OK    avaliar (7,0,3,1,4,7,1,5)")
    else:
        print("FALHA avaliar (7,0,3,1,4,7,1,5)")

    if len(problema.sucessores(estado)) == 56:
        print("OK    numero de sucessores")
    else:
        print("FALHA numero de sucessores")

    if problema.solucao((0, 4, 7, 5, 2, 6, 1, 3)):
        print("OK    solucao (0,4,7,5,2,6,1,3)")
    else:
        print("FALHA solucao (0,4,7,5,2,6,1,3)")


def correr(nome, repeticoes=30):
    sucessos = 0
    valores = []
    esforco = []
    solucao_encontrada = None

    for seed in range(repeticoes):
        random.seed(seed)
        problema = ProblemaRainhas(8)
        if nome == "Hill-Climbing":
            estado = HillClimbing().iniciar(problema)
        elif nome == "HC estocastico":
            estado = HillClimbingEstocastico().iniciar(problema)
        elif nome == "HC unico sucessor":
            estado = HillClimbingUnicoSucessor().iniciar(problema)
        elif nome == "HC reinicio":
            estado = HillClimbingReinicio().iniciar(problema, 50)
        else:
            estado = SimulatedAnnealing().iniciar(problema, temperatura, 2000)

        esforco.append(problema.avaliacoes)
        valores.append(problema.avaliar(estado))

        if problema.solucao(estado):
            sucessos += 1
            solucao_encontrada = estado

    media_valores = sum(valores) / len(valores)
    media_esforco = sum(esforco) / len(esforco)
    print(nome, "|", sucessos, "/", repeticoes,
          "| media:", round(media_valores, 2),
          "| maximo:", max(valores),
          "| esforco medio:", round(media_esforco))
    return solucao_encontrada


def temperatura(t):
    return 100 * 0.99 ** t + 0.001


if __name__ == "__main__":
    testar_exemplo_slides()
    print()

    correr("Hill-Climbing")
    correr("HC estocastico")
    correr("HC unico sucessor")
    correr("HC reinicio")
    solucao = correr("Simulated Annealing")

    print("\n")
    ProblemaRainhas(8).mostrar(solucao)
