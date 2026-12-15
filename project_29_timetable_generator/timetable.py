import csv
import os
import random
import time

SLOTS = ["Sun-9", "Sun-11", "Sun-1", "Mon-9", "Mon-11", "Mon-1", "Tue-9", "Tue-11", "Tue-1"]
ROOMS = {"R101": 40, "R102": 60, "Lab1": 35, "HallA": 100}
COURSES = [
    {"id": "CS101", "inst": "Dr.Ali", "size": 55, "pref": "Sun-9"},
    {"id": "CS102", "inst": "Dr.Ali", "size": 35, "pref": "Sun-11"},
    {"id": "AI201", "inst": "Dr.Sara", "size": 80, "pref": "Mon-9"},
    {"id": "AI202", "inst": "Dr.Sara", "size": 45, "pref": "Mon-11"},
    {"id": "DB301", "inst": "Dr.Omar", "size": 30, "pref": "Tue-9"},
    {"id": "DB302", "inst": "Dr.Omar", "size": 50, "pref": "Tue-11"},
    {"id": "ML401", "inst": "Dr.Nour", "size": 90, "pref": "Mon-1"},
    {"id": "SE305", "inst": "Dr.Hana", "size": 40, "pref": "Sun-1"},
]

def random_timetable():
    room_names = list(ROOMS.keys())
    return [(random.choice(room_names), random.choice(SLOTS)) for _ in COURSES]

def evaluate_timetable(tt):
    hard = 0
    soft = 0
    seen_inst_slot = set()
    seen_room_slot = set()
    for idx, (room, slot) in enumerate(tt):
        c = COURSES[idx]
        if ROOMS[room] < c["size"]:
            hard += 1
        if (c["inst"], slot) in seen_inst_slot:
            hard += 1
        seen_inst_slot.add((c["inst"], slot))
        if (room, slot) in seen_room_slot:
            hard += 1
        seen_room_slot.add((room, slot))
        if slot != c["pref"]:
            soft += 1
    return hard * 10 + soft, hard, soft

def solve_hc(variant="random_restart", max_steps=250):
    t0 = time.perf_counter()
    room_names = list(ROOMS.keys())
    curr = random_timetable()
    curr_cost, _, _ = evaluate_timetable(curr)
    hist = [curr_cost]

    for _ in range(max_steps):
        if curr_cost == 0:
            break
        if variant in ("steepest", "random_restart"):
            best, best_c = None, curr_cost
            for i in range(len(COURSES)):
                for r in room_names:
                    for s in SLOTS:
                        cand = curr[:]
                        cand[i] = (r, s)
                        c, _, _ = evaluate_timetable(cand)
                        if c < best_c:
                            best_c, best = c, cand
            if best is not None:
                curr, curr_cost = best, best_c
            elif variant == "random_restart":
                curr = random_timetable()
                curr_cost, _, _ = evaluate_timetable(curr)
            else:
                break
        elif variant == "stochastic":
            better = []
            for _ in range(30):
                cand = curr[:]
                cand[random.randrange(len(COURSES))] = (random.choice(room_names), random.choice(SLOTS))
                c, _, _ = evaluate_timetable(cand)
                if c < curr_cost:
                    better.append((c, cand))
            if not better:
                break
            curr_cost, curr = random.choice(better)
        elif variant == "first_choice":
            moved = False
            for _ in range(40):
                cand = curr[:]
                cand[random.randrange(len(COURSES))] = (random.choice(room_names), random.choice(SLOTS))
                c, _, _ = evaluate_timetable(cand)
                if c < curr_cost:
                    curr, curr_cost = cand, c
                    moved = True
                    break
            if not moved:
                break
        hist.append(curr_cost)

    tot, h, s = evaluate_timetable(curr)
    return {"name": f"HC ({variant})", "tt": curr, "cost": tot, "hard": h, "soft": s, "history": hist, "ms": (time.perf_counter() - t0) * 1000}

def solve_ga(pop_size=40, gens=120, mut_rate=0.15):
    t0 = time.perf_counter()
    room_names = list(ROOMS.keys())
    pop = [random_timetable() for _ in range(pop_size)]
    hist = []
    for _ in range(gens):
        scored = [(evaluate_timetable(ind)[0], ind) for ind in pop]
        scored.sort(key=lambda x: x[0])
        hist.append(scored[0][0])
        if scored[0][0] == 0:
            break
        new_pop = [scored[0][1][:]]
        while len(new_pop) < pop_size:
            p1 = min(random.sample(scored, 3), key=lambda x: x[0])[1]
            p2 = min(random.sample(scored, 3), key=lambda x: x[0])[1]
            cut = random.randint(1, len(COURSES) - 1)
            child = p1[:cut] + p2[cut:]
            if random.random() < mut_rate:
                child[random.randrange(len(COURSES))] = (random.choice(room_names), random.choice(SLOTS))
            new_pop.append(child)
        pop = new_pop

    best = min(pop, key=lambda ind: evaluate_timetable(ind)[0])
    tot, h, s = evaluate_timetable(best)
    return {"name": "Genetic Algorithm", "tt": best, "cost": tot, "hard": h, "soft": s, "history": hist, "ms": (time.perf_counter() - t0) * 1000}

def export_timetable_csv(tt, path=None):
    if path is None:
        path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "timetable.csv")
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["Course", "Instructor", "Enrollment", "Room", "Capacity", "Slot", "Preferred Slot"])
        for i, (room, slot) in enumerate(tt):
            c = COURSES[i]
            w.writerow([c["id"], c["inst"], c["size"], room, ROOMS[room], slot, c["pref"]])
    return path

def save_cost_chart(show_plot=True):
    import matplotlib.pyplot as plt

    runs = [solve_hc("steepest"), solve_hc("stochastic"), solve_hc("first_choice"), solve_hc("random_restart"), solve_ga()]
    fig, ax = plt.subplots(figsize=(8, 4.2))
    for r in runs:
        ax.plot(r["history"], label=f"{r['name']} (cost={r['cost']})")
    ax.set_title("University Timetable: Cost Over Time")
    ax.set_xlabel("Step / Generation")
    ax.set_ylabel("Weighted Cost (10*Hard + Soft)")
    ax.grid(True, linestyle="--", alpha=0.5)
    ax.legend(fontsize=8)
    plt.tight_layout()

    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "timetable_chart.png")
    plt.savefig(out, dpi=140)
    if show_plot:
        plt.show()
    else:
        plt.close(fig)
    return out
