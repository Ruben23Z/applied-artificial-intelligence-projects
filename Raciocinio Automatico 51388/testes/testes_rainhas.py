"""
Módulo de teste da Parte 3 com o problema das rainhas

O enunciado pede um módulo de teste em cada entrega. Este faz duas coisas.

Primeiro confirma a avaliação com os valores do slide 18 da Parte 4. Se estes
números batem certo, a contagem das diagonais e o sinal negativo estão bem.

Depois corre os cinco algoritmos 30 vezes cada, sempre com as mesmas sementes,
para que os resultados se possam repetir. Para cada algoritmo mostra quantas
vezes chegou a uma solução, o valor médio, o melhor valor e o esforço médio,
medido pelas chamadas a avaliar. São os resultados que o slide 11 da Parte 5
manda olhar: a qualidade da solução e o tempo que custou.

O Hill-Climbing base resolve poucas vezes porque fica preso em máximos locais
(Parte 4, slide 21). O reinício e o Simulated Annealing saem desses máximos,
um porque recomeça noutra zona do espaço e o outro porque aceita às vezes
estados piores.

Correr a partir da pasta Raciocinio Automatico 51388:
    python -m testes.testes_rainhas
"""

import random

from algoritmos.hill_climbing import HillClimbing
from algoritmos.hill_climbing_estocastico import HillClimbingEstocastico
from algoritmos.hill_climbing_reinicio import HillClimbingReinicio
from algoritmos.hill_climbing_unico_sucessor import HillClimbingUnicoSucessor
from algoritmos.simulated_annealing import SimulatedAnnealing
from problema.problema_rainhas import ProblemaRainhas


def verificar(descricao, obtido, esperado):
    """Compara um valor obtido com o esperado e escreve OK ou FALHA."""
    if obtido == esperado:
        print("OK   ", descricao)
        return True
    print("FALHA", descricao, "| esperado:", esperado, "| obtido:", obtido)
    return False


def testar_exemplo_slides():
    """Confirma a avaliação e os sucessores com os estados do slide 18 da Parte 4
    e uma solução conhecida para 8 rainhas."""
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
    """Corre o algoritmo várias vezes, cada uma com a sua semente, e escreve o resumo.

    Args:
        nome: nome que aparece na linha do resultado.
        algoritmo: função que recebe o problema e devolve o estado final.
        repeticoes: quantas execuções fazer.

    Returns:
        A última solução encontrada, ou None se nenhuma execução chegou a uma.
    """
    sucessos = 0
    valores = []
    esforco = []
    solucao_encontrada = None

    for seed in range(repeticoes):
        random.seed(seed)
        problema = ProblemaRainhas(8)
        estado = algoritmo(problema)

        # O esforço é lido antes da avaliação final, que não faz parte da procura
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
    """Arrefecimento exponencial T(t) = T(0) * k^t com T(0) = 100 e k = 0.99,
    os valores do caixeiro viajante na Parte 5, slide 7. Com a temperatura alta
    o algoritmo explora mais e com ela baixa aproveita o que já encontrou, como o
    epsilon na política epsilon-greedy da Parte 2. Soma 0.001 para que T nunca
    chegue a zero e o cálculo e^(delta_E / T) não divida por zero."""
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
