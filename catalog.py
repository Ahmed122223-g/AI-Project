"""Ordered inputs drive both the browser forms and server-side validation."""
from engines import engines as E

seed = (42, 1, 99999)
k = (5, 1, 21)
search = "A*|UCS|BFS|DFS|Greedy|Bidirectional"
hc = "genetic|random_restart|steepest|stochastic|first_choice"
cities = list(E[16].planner.load_egypt_map()["cities"])
def first(city):
    return "|".join([city]+[c for c in cities if c!=city])

PROJECTS = {}
def add(number, category, title, description, **inputs):
    PROJECTS[number] = dict(id=number, category=category, title=title, description=description, inputs=inputs)

add(1,"Search","Graph tracer","Watch a search frontier cross a weighted network. Compare path costs and expansions.",
    graph="romania|example_egypt_mini|example_heuristic_violation",algorithm="A*|BFS|DFS|UCS|Greedy Best-First|DLS|IDS",depth_limit=(4,1,8))
add(2,"Search","Minimax tree","Trace MAX and MIN decisions. Compare the leaves visited with and without pruning.",
    algorithm="Alpha-Beta|Minimax",depth=(3,2,4),seed=seed)
add(3,"Logic","Truth table","Test a premise against a conclusion. Look for counterexamples in the highlighted rows.",
    premise="=(P -> Q) & P",conclusion="=Q")
add(4,"Optimization","Hill climbing","Follow a candidate across a fitness landscape. Change the step size or try evolution.",
    landscape="Local peaks|Single peak|Plateau|Twin waves",algorithm="steepest|stochastic|first_choice|random_restart|genetic",step=(0.2,0.05,1,0.05),seed=seed)
add(5,"Learning","House prices","Estimate a price from neighboring homes in a teaching dataset. Inspect the nearest comparables.",
    area=(145,35,400),rooms=(3,1,10),location_score=(7,1,10,0.1),age=(12,0,90),neighbors=k,metric="euclidean|manhattan",scaling="Min-max|Raw")
add(6,"Agents","Vacuum robot","Track battery, dirt and charging stops as the agent navigates a room.",
    agent="A* Nearest|BFS Nearest|Random",room_size=(8,5,14),battery=(30,10,80),dirt="Static|Dynamic",seed=seed)
add(7,"Search","Water jugs","Measure a target volume by filling, pouring and emptying two jugs.",
    algorithm="BFS|DFS|UCS|A*|IDS",jug_a=(5,1,12),jug_b=(3,1,12),target=(4,1,12))
add(8,"Search","River crossing","Get everyone to the far bank without leaving an unsafe group behind.",
    puzzle="Farmer, wolf, goat, cabbage|Missionaries and cannibals",algorithm="BFS|DFS|DLS|IDS",boat_capacity=(2,2,5))
add(9,"Games","Tic-tac-toe","Play X. Choose an empty square and watch the search agent play O.",opponent="Alpha-Beta|Minimax|Random",depth=(5,1,6))
add(10,"Games","Nim","Choose how many tokens to remove from one pile. In misère play, the last token loses.",
    rule="Normal|Misère",opponent="XOR|Alpha-Beta",pile_a=(3,1,8),pile_b=(5,1,8),pile_c=(7,1,8))
add(11,"Optimization","String evolution","Evolve a target phrase and track exact character matches across generations.",
    target="=HELLO AI!",algorithm="single|multi|steepest|stochastic|first_choice|random_restart",population=(80,10,120),mutation_percent=(4,0,50),seed=seed)
add(12,"Learning","Iris Acres","Take a flower through the animated field and see how the nearest neighbors vote.")
add(13,"Logic","Family reasoner","Follow the proof behind a family connection across four generations.",
    person="=ibrahim",relation="grandfather|parent|sibling|grandmother|uncle|aunt|married|cousin")
add(14,"Search","Maze finder","Explore a weighted maze. Mud costs three units and water costs five.",
    maze="sample_weights|sample_basic|sample_heuristic|Random",algorithm=search+"|A* (Euclidean)",seed=seed)
add(15,"Search","Sliding tiles","Reassemble eight tiles in order. Watch the blank move or test a custom permutation.",
    algorithm="A* (Manhattan)|A* (Misplaced)|Greedy (Manhattan)|BFS",shuffle=(28,1,75),seed=seed,custom_tiles="=")
add(16,"Search","Egypt routes","Plot an intercity route. Switch between distance and travel time.",
    origin=first("Cairo"),destination=first("Aswan"),algorithm=search,cost="distance|time")
add(17,"Games","Four in a row","Drop a gold disc into a column. Connect four before the red player does.",
    opponent="Alpha-Beta|Minimax",depth=(4,1,5),evaluation="advanced|simple")
add(18,"Games","Learned moves","Play X against a KNN student trained on minimax examples, or challenge its teacher.",
    opponent="KNN|Minimax",neighbors=k)
add(19,"Games","Disc flip","Play black. Place a disc on a marked square to surround white discs and flip them.",
    opponent="alphabeta|minimax",depth=(2,1,4))
add(20,"Optimization","Queens lab","Place one queen per column while minimizing attacking pairs.",size=(8,4,20),algorithm="random_restart|genetic|steepest|stochastic|first_choice",seed=seed)
add(21,"Optimization","Courier routes","Optimize a round trip from the depot. Travel costs follow walkable city blocks.",
    stops=(7,4,12),algorithm="Genetic|Hill climbing|Exact (up to 8 stops)",seed=seed)
add(22,"Agents","Wumpus cave","Inspect safe cells, breeze and stench as a logic agent searches for gold.",
    method="Resolution|Forward Chaining|Truth Table",size=(4,4,6),seed=(1,1,99999))
add(23,"Logic","Knights & knaves","Knights tell the truth and knaves lie. Find every consistent assignment.",
    puzzle="|".join(E[23].puzzles.PUZZLES))
add(24,"Logic","Clinical rules","Explore fictional classroom cases only. This toy rule set cannot diagnose patients.",
    symptoms=E[24].medical.SYMPTOMS,hypothesis="|".join(dict.fromkeys(r[1] for r in E[24].medical.HORN_RULES)))
add(25,"Learning","Student outcomes","Explore a simulated cohort. Compare regression with a pass or fail classifier.",
    study_hours=(6,1,10),attendance=(80,50,100),prev_grade=(70,40,98),sleep_hours=(7,4,10),assignments=(75,30,100),neighbors=k)
add(26,"Learning","Loan simulator","Compare a fictional policy with synthetic training examples. For classroom experiments only.",
    income=(5000,1500,12000,100),debt=(2100,0,6000,100),age=(29,19,65),credit_score=(590,450,820),collateral=(3000,0,15000,100),neighbors=k)
add(27,"Search","Warehouse puzzle","Push each crate onto a marked goal. Compare heuristics and deadlock checks.",
    level=(3,1,len(E[27].sokoban.LEVELS)),algorithm="A*|BFS|DFS",heuristic="matching|simple",deadlocks="On|Off")
add(28,"Agents","Guard escape","Collect keys, dodge pursuing guards and reach the exit before the turn limit.",
    strategy="Alpha-Beta|Baseline A*|Minimax",size=(9,7,13),keys=(2,1,4),seed=seed)
add(29,"Optimization","Campus timetable","Assign courses to rooms and time slots. Each hard conflict adds ten penalty points.",
    algorithm="genetic|random_restart|steepest",seed=seed)
add(30,"Games","Seed harvest","Choose a bottom pit to sow seeds. End in your right store for another turn.",
    opponent="Alpha-Beta|Minimax",depth=(4,1,6))
add(31,"Agents","Snake navigator","Follow the agent as it searches for food and avoids trapping its tail.",
    strategy="Full board|Safe A*|BFS|A*|Greedy",size=(12,7,20),seed=seed)
add(32,"Optimization","Nile itinerary","Plan a tour using simulated prices and activity durations. Check the result against your limits.",
    budget=(1500,300,6000,50),hours=(24,6,60),days=(3,1,6),algorithm="Genetic|Hill climbing",seed=seed)
add(33,"Learning","Inbox filter","Compare keyword rules with KNN on a synthetic message corpus. Use fictional messages.",
    message="=WIN a free prize! Click now to claim your bonus",neighbors=k)

GAMES = {9,10,17,18,19,30}
def validated(i, raw):
    values=[]
    for key,spec in PROJECTS[i]["inputs"].items():
        if isinstance(spec,tuple):
            val=float(raw.get(key,spec[0]))
            if not spec[1]<=val<=spec[2] or (len(spec)==3 and not val.is_integer()):
                raise ValueError("Check "+key)
            val=int(val) if len(spec)==3 else val
        elif isinstance(spec,list):
            val=raw.get(key,["fever","cough","body_aches"])
            if not isinstance(val,list) or any(v not in spec for v in val):
                raise ValueError("Unknown symptoms")
        elif spec.startswith("="):
            val=str(raw.get(key,spec[1:])).strip()
            if len(val)>(500 if i==33 else 60) or (not val and key!="custom_tiles"):
                raise ValueError("Check "+key)
        else:
            choices=spec.split("|")
            val=raw.get(key,choices[0])
            if val not in choices:
                raise ValueError("Unknown "+key)
        values.append(val)
    return values
