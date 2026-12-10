import random

from algoritmos.hill_climbing import HillClimbing
from algoritmos.hill_climbing_estocastico import HillClimbingEstocastico
from algoritmos.hill_climbing_reinicio import HillClimbingReinicio
from algoritmos.hill_climbing_unico_sucessor import HillClimbingUnicoSucessor
from algoritmos.simulated_annealing import SimulatedAnnealing
from problema.problema_rainhas import ProblemaRainhas


def verificar(descricao, obtido, esperado):
    if obtido == esperado:
        print("OK   ", descricao)
        return True
    print("FALHA", descricao, "| esperado:", esperado, "| obtido:", obtido)
    return False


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


def correr(nome, algoritmo, repeticoes=30):
    sucessos = 0
    valores = []
    esforco = []
    solucao_encontrada = None

    for seed in range(repeticoes):
        random.seed(seed)
        problema = ProblemaRainhas(8)
        estado = algoritmo(problema)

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

    correr("Hill-Climbing", HillClimbing().iniciar)
    correr("HC estocastico", HillClimbingEstocastico().iniciar)
    correr("HC unico sucessor", HillClimbingUnicoSucessor().iniciar)
    correr("HC reinicio", lambda p: HillClimbingReinicio().iniciar(p, 50))
    solucao = correr("Simulated Annealing",
                     lambda p: SimulatedAnnealing().iniciar(p, temperatura, 2000))

    if solucao is not None:
        print()
        ProblemaRainhas(8).mostrar(solucao)
