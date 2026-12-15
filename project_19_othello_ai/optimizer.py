import random

from ai import HAND_TUNED_WEIGHTS, choose_move, play_game
from game import BLACK, WHITE, apply_move, count_pieces, create_initial_board, get_valid_moves, is_game_over

WEIGHT_KEYS = ["piece", "corner", "mobility", "position", "edge"]

WEIGHT_RANGES = {
    "piece": (-5.0, 15.0),
    "corner": (5.0, 60.0),
    "mobility": (0.0, 35.0),
    "position": (0.0, 10.0),
    "edge": (-2.0, 20.0),
}

def random_weights(rng):

    return {
        k: round(rng.uniform(WEIGHT_RANGES[k][0], WEIGHT_RANGES[k][1]), 2)
        for k in WEIGHT_KEYS
    }

def play_quick_vs_random(weights, rng, as_player=BLACK):

    board = create_initial_board()
    current = BLACK
    turns = 0

    while not is_game_over(board) and turns < 64:
        valid = get_valid_moves(board, current)
        if not valid:
            current = -current
            continue
        if current == as_player:
            move = choose_move(board, current, "alphabeta", depth=1, weights=weights)["move"]
        else:
            move = rng.choice(valid)
        board = apply_move(board, move[0], move[1], current)
        current = -current
        turns += 1

    b, w = count_pieces(board)
    diff = (b - w) if as_player == BLACK else (w - b)
    win_bonus = 1.0 if diff > 0 else (0.0 if diff == 0 else -1.0)
    return win_bonus + diff / 64.0

def evaluate_fitness(weights, seed=0):

    rng = random.Random(seed)
    score = 0.0
    score += play_quick_vs_random(weights, rng, as_player=BLACK)
    score += play_quick_vs_random(weights, rng, as_player=WHITE)

    match = play_game(weights, HAND_TUNED_WEIGHTS, depth=1)
    diff = match["black_score"] - match["white_score"]
    score += (1.5 if diff > 0 else (-1.5 if diff < 0 else 0.0)) + diff / 32.0
    return round(score, 3)

def crossover(parent1, parent2, rng):

    child = {}
    for k in WEIGHT_KEYS:
        if rng.random() < 0.5:
            child[k] = parent1[k]
        else:
            child[k] = round((parent1[k] + parent2[k]) / 2.0, 2)
    return child

def mutate(weights, rng, rate=0.3, scale=0.25):

    mutated = dict(weights)
    for k in WEIGHT_KEYS:
        if rng.random() < rate:
            low, high = WEIGHT_RANGES[k]
            span = (high - low) * scale
            val = mutated[k] + rng.uniform(-span, span)
            mutated[k] = round(max(low, min(high, val)), 2)
    return mutated

def tournament_select(population, fitnesses, rng, k=3):

    indices = rng.sample(range(len(population)), min(k, len(population)))
    best_idx = max(indices, key=lambda i: fitnesses[i])
    return population[best_idx]

def run_genetic_algorithm(pop_size=8, generations=6, seed=42, mutation_rate=0.35):

    rng = random.Random(seed)
    population = [random_weights(rng) for _ in range(pop_size)]

    population[0] = dict(HAND_TUNED_WEIGHTS)

    best_history = []
    avg_history = []
    global_best = None
    global_best_fit = -1e9

    for gen in range(generations):
        fitnesses = [evaluate_fitness(ind, seed=seed + gen * 10 + i) for i, ind in enumerate(population)]
        gen_best_idx = max(range(len(population)), key=lambda i: fitnesses[i])
        gen_best_fit = fitnesses[gen_best_idx]
        gen_avg_fit = sum(fitnesses) / len(fitnesses)

        best_history.append(round(gen_best_fit, 3))
        avg_history.append(round(gen_avg_fit, 3))

        if gen_best_fit > global_best_fit:
            global_best_fit = gen_best_fit
            global_best = dict(population[gen_best_idx])

        sorted_indices = sorted(range(len(population)), key=lambda i: fitnesses[i], reverse=True)
        new_pop = [dict(population[sorted_indices[0]])]
        if pop_size > 1:
            new_pop.append(dict(population[sorted_indices[1]]))

        while len(new_pop) < pop_size:
            p1 = tournament_select(population, fitnesses, rng)
            p2 = tournament_select(population, fitnesses, rng)
            child = mutate(crossover(p1, p2, rng), rng, rate=mutation_rate)
            new_pop.append(child)

        population = new_pop

    return {
        "name": "Genetic Algorithm",
        "best_weights": global_best,
        "best_fitness": round(global_best_fit, 3),
        "best_history": best_history,
        "avg_history": avg_history,
    }

def run_hill_climbing(steps=12, seed=42):

    rng = random.Random(seed)
    current = random_weights(rng)
    current_fit = evaluate_fitness(current, seed=seed)

    history = [round(current_fit, 3)]
    for step in range(steps):
        candidate = mutate(current, rng, rate=0.5, scale=0.2)
        cand_fit = evaluate_fitness(candidate, seed=seed + step * 7)
        if cand_fit >= current_fit:
            current = candidate
            current_fit = cand_fit
        history.append(round(current_fit, 3))

    return {
        "name": "Hill Climbing",
        "best_weights": current,
        "best_fitness": round(current_fit, 3),
        "best_history": history,
    }
