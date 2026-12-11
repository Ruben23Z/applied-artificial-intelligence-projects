"""
Raciocínio automático Parte 4, slides 21 e 26 a 29, e Parte 5, slides 4, 7 e 11

Resultados:

Cobertura média:
    Hill-Climbing: 98.2 %
    HC estocástico: 98.0 %
    HC único sucessor: 99.7 %
    HC com reinício: 100.0 %
    Simulated Annealing: 100.0 %

Conclusões:
Nesta planta, 3 routers cobrem quase tudo. Por isso o pior e o melhor algoritmo ficam só a 2 pontos um do outro.
Só o reinício e o Simulated Annealing chegaram aos 100 % nas 10 execuções.
Os outros param num máximo local ou num planalto, onde mover um router uma
célula não aumenta a cobertura
Numa planta maior, o Hill-Climbing base fica mais longe dos métodos que saem dos máximos locais
"""

import random

from algoritmos.hill_climbing import HillClimbing
from algoritmos.hill_climbing_estocastico import HillClimbingEstocastico
from algoritmos.hill_climbing_reinicio import HillClimbingReinicio
from algoritmos.hill_climbing_unico_sucessor import HillClimbingUnicoSucessor
from algoritmos.simulated_annealing import SimulatedAnnealing
from problema.wifi.planta import Planta, PLANTA_T2, celulas_na_linha
from problema.wifi.problema_wifi import ProblemaWifi

PEQUENA = [
    "#######",
    "#..#..#",
    "#..#..#",
    "#.....#",
    "#######",
]


def testar_valores_conhecidos():
    planta = Planta(PEQUENA)

    if len(planta.livres) == 13:
        print("OK    celulas livres")
    else:
        print("FALHA celulas livres")

    if celulas_na_linha(0, 0, 4, 2) == [(0, 0), (1, 1), (2, 1), (3, 2), (4, 2)]:
        print("OK    linha")
    else:
        print("FALHA linha")

    p = ProblemaWifi(planta, n_routers=1)

    if p.paredes_entre((1, 1), (5, 1)) == 1:
        print("OK    paredes entre")
    else:
        print("FALHA paredes entre")

    mapa = p.mapa_do_router((1, 1))
    if mapa[(5, 1)] == 64:
        print("OK    sinal em (5,1)")
    else:
        print("FALHA sinal em (5,1)")

    if mapa[(1, 3)] == 92:
        print("OK    sinal em (1,3)")
    else:
        print("FALHA sinal em (1,3)")

    if len(p.sucessores(((1, 1),))) == 2:
        print("OK    sucessores")
    else:
        print("FALHA sucessores")

    p = ProblemaWifi(planta, n_routers=1, limiar=65)
    if round(p.avaliar(((1, 1),)), 2) == 76.92:
        print("OK    cobertura limiar 65")
    else:
        print("FALHA cobertura limiar 65")

    if p.avaliar(((3, 3),)) == 100:
        print("OK    router no corredor")
    else:
        print("FALHA router no corredor")


def comparar(nome):
    planta = Planta(PLANTA_T2)
    total = 0
    for semente in range(10):
        random.seed(semente)
        p = ProblemaWifi(planta)
        if nome == "Hill-Climbing":
            resultado = HillClimbing().iniciar(p)
        elif nome == "HC estocastico":
            resultado = HillClimbingEstocastico().iniciar(p)
        elif nome == "HC unico sucessor":
            resultado = HillClimbingUnicoSucessor(200).iniciar(p)
        elif nome == "HC com reinicio":
            resultado = HillClimbingReinicio().iniciar(p, 20)
        else:
            resultado = SimulatedAnnealing().iniciar(p, arrefecimento, 1500)
        total = total + p.avaliar(resultado)
    print(nome, "| media:", round(total / 10, 1), "%")


def arrefecimento(t):
    return 5 * 0.995 ** t + 0.001


if __name__ == "__main__":
    testar_valores_conhecidos()
    print()

    comparar("Hill-Climbing")
    comparar("HC estocastico")
    comparar("HC unico sucessor")
    comparar("HC com reinicio")
    comparar("Simulated Annealing")
