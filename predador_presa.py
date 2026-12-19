import os
import random as r
import time


def init_matrix(l, c):
    """Inicializa uma matriz l x c preenchida com zeros (vazio)."""
    return [[0 for _ in range(c)] for _ in range(l)]


def print_matrix(m, step, void_n, prey_n, predator_n):
    """Limpa o terminal e exibe a grade e os contadores."""
    os.system("cls" if os.name == "nt" else "clear")
    print(f"Passo: {step} | Vazios: {void_n} | Presas (*): {prey_n} | Predadores (Q): {predator_n}")
    print("-" * (len(m) * 2 + 1))
    for linha in m:
        print("|" + " ".join(" " if c == 0 else ("*" if c == 1 else "Q") for c in linha) + "|")
    print("-" * (len(m) * 2 + 1))


def prey_predator(m, py, pr):
    """Distribui aleatoriamente presas (1) e predadores (2) sem sobreposição."""
    prey = set()
    predator = set()
    linhas, colunas = len(m), len(m[0])

    while len(predator) < pr or len(prey) < py:
        pos_pr = (r.randint(0, linhas - 1), r.randint(0, colunas - 1))
        if pos_pr not in predator and pos_pr not in prey and len(predator) < pr:
            m[pos_pr[0]][pos_pr[1]] = 2
            predator.add(pos_pr)

        pos_py = (r.randint(0, linhas - 1), r.randint(0, colunas - 1))
        if pos_py not in predator and pos_py not in prey and len(prey) < py:
            m[pos_py[0]][pos_py[1]] = 1
            prey.add(pos_py)

    return m


def cont_prey_predator(m):
    """Conta a quantidade de células vazias (0), presas (1) e predadores (2)."""
    void_n = prey_n = predator_n = 0
    for linha in m:
        for celula in linha:
            if celula == 0:
                void_n += 1
            elif celula == 1:
                prey_n += 1
            elif celula == 2:
                predator_n += 1
    return void_n, prey_n, predator_n


def neighbor_topology_sphere(lista_alvo, length_lattice, x, y):
    """Vizinhança de Moore (8 vizinhos) com fronteira periódica (esfera/toro)."""
    vizinhos = []
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            if dx == 0 and dy == 0:
                continue
            nx = (x + dx) % length_lattice
            ny = (y + dy) % length_lattice
            if (nx, ny) in lista_alvo:
                vizinhos.append((nx, ny))
    return vizinhos


def interaction_uniform_random(matrix, Alpha, Eta, Betha, Lambda, Gamma, f):
    """Executa um passo de atualização assíncrona em ordem aleatória."""
    length_lattice = len(matrix)
    void = set()
    prey = set()
    predator = set()

    for i in range(length_lattice):
        for j in range(length_lattice):
            if matrix[i][j] == 0:
                void.add((i, j))
            elif matrix[i][j] == 1:
                prey.add((i, j))
            elif matrix[i][j] == 2:
                predator.add((i, j))

    # Cópia profunda da matriz
    new_m = [linha[:] for linha in matrix]

    while prey or predator:
        choice = r.choice([1, 2])

        if choice == 1 and prey:
            x, y = r.choice(list(prey))
            prey.remove((x, y))
            prey_alive_void = f(void, length_lattice, x, y)

            if r.random() < Eta:
                # Presa morre naturalmente
                new_m[x][y] = 0
                void.add((x, y))
            elif prey_alive_void:
                ax, ay = r.choice(prey_alive_void)
                void.remove((ax, ay))
                if r.random() < Alpha:
                    # Movimenta e reproduz (deixa filho em x, y)
                    new_m[x][y] = 1
                    new_m[ax][ay] = 1
                else:
                    # Apenas movimenta
                    new_m[x][y] = 0
                    void.add((x, y))
                    new_m[ax][ay] = 1
            else:
                # Sem espaço livre, sobrevive parada
                new_m[x][y] = 1

        elif choice == 2 and predator:
            x, y = r.choice(list(predator))
            predator.remove((x, y))
            predator_alive_prey = f(prey, length_lattice, x, y)

            if predator_alive_prey:
                if r.random() < Lambda:
                    # Predador morre naturalmente
                    new_m[x][y] = 0
                    void.add((x, y))
                elif r.random() < Gamma:
                    # Preda e reproduz (ocupa x, y e ax, ay)
                    ax, ay = r.choice(predator_alive_prey)
                    prey.remove((ax, ay))
                    new_m[x][y] = 2
                    new_m[ax][ay] = 2
                elif r.random() < Betha:
                    # Preda e apenas se desloca (sem filho)
                    ax, ay = r.choice(predator_alive_prey)
                    prey.remove((ax, ay))
                    new_m[x][y] = 0
                    void.add((x, y))
                    new_m[ax][ay] = 2
                else:
                    # Permanece parado
                    new_m[x][y] = 2
            else:
                if r.random() < Lambda:
                    # Predador morre
                    new_m[x][y] = 0
                    void.add((x, y))
                else:
                    predator_alive_void = f(void, length_lattice, x, y)
                    if predator_alive_void and r.random() <= 0.5:
                        # Move-se para espaço vazio
                        ax, ay = r.choice(predator_alive_void)
                        void.remove((ax, ay))
                        new_m[x][y] = 0
                        void.add((x, y))
                        new_m[ax][ay] = 2
                    else:
                        # Permanece parado
                        new_m[x][y] = 2

    return new_m


def main():
    M = 20          # Tamanho da grade (20x20)
    Steps = 200     # Número máximo de passos
    Predator = 10   # Quantidade inicial de predadores
    Prey = 20       # Quantidade inicial de presas

    # Probabilidades ecológicas
    Alpha = 0.60    # Crescimento/reprodução da presa
    Eta = 0.20      # Morte natural da presa
    Betha = 0.00    # Predação sem geração de filho
    Lambda = 0.10   # Morte natural do predador
    Gamma = 0.50    # Predação com geração de filho

    m = init_matrix(M, M)
    m = prey_predator(m, Prey, Predator)

    void_n, prey_n, predator_n = cont_prey_predator(m)
    print_matrix(m, 0, void_n, prey_n, predator_n)

    if input("Iniciar simulação? [s/n]: ").strip().lower() == "s":
        for step in range(1, Steps + 1):
            m = interaction_uniform_random(
                m, Alpha, Eta, Betha, Lambda, Gamma, neighbor_topology_sphere
            )
            void_n, prey_n, predator_n = cont_prey_predator(m)
            print_matrix(m, step, void_n, prey_n, predator_n)
            time.sleep(0.15)

            if prey_n == 0 and predator_n == 0:
                print("\nAmbas as espécies foram extintas.")
                break


if __name__ == "__main__":
    main()