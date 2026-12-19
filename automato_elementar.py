def automato(MAX, N, R):
    """
    Simula um autômato celular elementar (1D) com condições de contorno periódicas.
    """
    geracoes = []
    
    # Geração 0: todas as células inativas (0), exceto a central (1)
    s_atual = [0] * N
    s_atual[N // 2] = 1
    geracoes.append(s_atual)

    for _ in range(1, MAX + 1):
        s_prox = [0] * N
        for i in range(N):
            esquerda = s_atual[(i - 1) % N]
            meio = s_atual[i]
            direita = s_atual[(i + 1) % N]

            index = (4 * esquerda) + (2 * meio) + direita
            s_prox[i] = (R // (2**index)) % 2

        s_atual = s_prox
        geracoes.append(s_atual)

    return geracoes


def main():
    MAX = int(input('Qual o máximo de gerações? (ex: 20): '))
    N = int(input('Qual o número de células? (ex: 41): '))
    R = int(input('Qual a regra de transição (0 a 255)? (ex: 30, 90, 110): '))

    geracoes = automato(MAX, N, R)

    print(f'\n--- Evolução do Autômato (Regra {R}) ---')
    for i, geracao in enumerate(geracoes):
        visual = ''.join('█' if celula == 1 else ' ' for celula in geracao)
        print(f'G{i:02d} |{visual}|')


if __name__ == '__main__':
    main()