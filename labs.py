"""Web experiments. Keep the course solvers independent of HTTP and rendering."""
import itertools
import random
from collections import Counter, deque
import pandas as pd
from sklearn.preprocessing import StandardScaler
from sklearn.neighbors import NearestNeighbors
from engines import engines as E, DIR as D


def result(title, stats, columns="", rows=(), **extra):
    return dict(title=title, stats=stats, columns=columns.split("|") if columns else [], rows=list(rows), **extra)


def network(nodes, edges, path, **kwargs):
    return dict(nodes={k:[v["x"],v["y"]] for k,v in nodes.items()},
                edges=[[e["from"], e["to"], e.get("km",e.get("cost"))] for e in edges],
                path=path, frames=path, **kwargs)


def p1(graph, algo, limit):
    m=E[1]
    g=m.graph.load_graph_from_file(D[1]/"graphs"/(graph+".json"))
    t=m.algorithms.run_algorithm(algo,g,g["start"],g["goal"],limit)
    return result(g["start"]+" → "+g["goal"],dict(cost=t["path_cost"],expanded=t["expanded_nodes"],found=t["found"]),
                  "Step|Node|g|h|f|Added",[[s.get(k) for k in ("step","expanded","g","h","f","added")] for s in t["steps"]],
                  **network(g["nodes"],g["edges"],t["path"]))


def p2(algo,depth,seed):
    m=E[2]
    root=m.tree_model.generate_random_tree(depth,2,seed)["root"]
    a=m.algorithms
    t=(a.alphabeta_trace if algo=="Alpha-Beta" else a.minimax_trace)(root)
    nodes=m.tree_model.compute_tree_layout(root)
    edges=[]
    types={}
    def walk(node):
        types[node["id"]]=node["type"]
        for child in node.get("children",[]):
            edges.append([node["id"],child["id"]])
            walk(child)
    walk(root)
    return result("Root value · "+str(t["value"]),dict(leaves=t["evaluated_leaves"],total=2**depth,pruned=len(t["pruned_nodes"])),
                  "Node|Action|Trace",[[s["node"],s["action"],s["message"]] for s in t["steps"]],
                  nodes=nodes,types=types,edges=edges,labels=t["node_values"],path=t["best_path"],frames=[s["node"] for s in t["steps"]])


def p3(premise,query):
    m=E[3].logic_engine
    try:
        a,b=map(m.parse_sentence,[premise,query])
        keys=sorted(set(m.get_variables(a))|set(m.get_variables(b)))
    except Exception as exc:
        raise ValueError("Invalid expression. Try (P -> Q) & P") from exc
    if len(keys)>8:
        raise ValueError("Use up to eight variables.")
    rows=[]
    for v in itertools.product([False,True],repeat=len(keys)):
        model=dict(zip(keys,v))
        x,y=m.eval_expr(a,model),m.eval_expr(b,model)
        rows.append([*v,x,y,x and not y])
    count=sum(row[-1] for row in rows)
    return result("Counterexample found" if count else "Conclusion follows",dict(models=len(rows),exceptions=count,premise_true=sum(r[-3] for r in rows)),
                  "|".join(keys+["Premise","Query","Exception"]),rows)


def p4(landscape,algo,step,seed):
    m=E[4].optimizer
    spec=list(m.FUNCTIONS.values())[["Single peak","Local peaks","Plateau","Twin waves"].index(landscape)]
    args=[spec[k] for k in ("fn","dim","bounds")]
    if algo=="genetic":
        t=m.genetic_algorithm(*args)
    else:
        t=getattr(m,("steepest_ascent" if algo=="steepest" else algo)+"_hc")(*args,step=step)
    fn,dim,(lo,hi)=args
    curve=[[x,fn(x)] for x in [lo+(hi-lo)*i/160 for i in range(161)]] if dim==1 else []
    return result(landscape,dict(peak=t["best_value"],position=t["best_point"],steps=t["steps"]),
                  "Step|Fitness",enumerate(t["history"]),series=t["history"],curve=curve,points=t["path"])


def p5(area,rooms,location,age,k,metric,scaling):
    m=E[5]
    data=m.experiments.prepare_dataset(normalize=scaling=="Min-max")
    x=m.data_loader.transform_single(dict(area=area,rooms=rooms,location_score=location,age=age),scaler=data["scaler"])
    near=m.knn_models.find_k_nearest(data["X_train"],x,k,metric)
    rows=[[d,*data["train_rows"][i].values()] for d,i in near]
    return votes(rows, "Distance|Area|Rooms|Location|Age|Price|Class", estimate=round(sum(r[-2] for r in rows)/len(rows)))


def votes(rows,cols,**stats):
    counts=Counter(r[-1] for r in rows)
    choice,n=counts.most_common(1)[0]
    return result(str(choice),dict(**stats,vote=f"{n/len(rows):.1%}",neighbors=len(rows)),cols,rows,votes=counts)


from motion import cleaning as p6, snake_chunk, start_snake as p31

def puzzle(t,**extra):
    return result("Goal reached" if t["found"] else "No solution found",dict(moves=t["steps"],expanded=t["expanded"]),
                  "State|Next action",t["path"],frames=t["path"],**extra)


def p7(algo,a,b,target):
    return puzzle(getattr(E[7].water_jug,"solve_"+algo.lower().replace("*","star"))((a,b),target),caps=[a,b])


def p8(kind,algo,capacity):
    farmer=kind.startswith("Farmer")
    return puzzle(E[8].river.solve_puzzle("FWGC" if farmer else "MC",algo,boat_cap=capacity),farmer=farmer)


def p11(target,algo,pop,mutation,seed):
    m=E[11].evolver
    if len(target)>30 or any(c not in m.CHARSET for c in target):
        raise ValueError("Use up to 30 English letters, digits, spaces or !.,?")
    t=m.evolve_ga(target,pop,mutation/100,algo) if algo in ("single","multi") else m.hill_climbing_string(target,algo)
    return result(t["best"],dict(generations=t["gens"],matched=sum(a==b for a,b in zip(target,t["best"])),length=len(target)),
                  "Generation|Best|Average",itertools.zip_longest(range(len(t["best_hist"])),t["best_hist"],t.get("avg_hist") or []),
                  series=t["best_hist"],target=target)


def p13(name,relation):
    m=E[13]
    kb=m.facts_kb.FamilyKB()
    kb.load_from_file(D[13]/"data/sample_family.txt")
    t=m.rules.forward_chaining(kb.facts)
    rows=[[f[1],f[0],f[2]," • ".join(m.rules.explain_proof_chain(f,t["proofs"]))] for f in sorted(t["facts"]) if f[:2]==(relation,name.lower())]
    return result(name.title()+" · "+relation,dict(matches=len(rows),inferred=t["inferred_count"],rounds=t["iterations"]),
                  "Person|Relation|Relative|Proof",rows)


def p14(maze,algo,seed):
    m=E[14]
    g=m.maze.generate_random_maze(15,15,seed=seed) if maze=="Random" else m.maze.load_maze_from_file(D[14]/"mazes"/(maze+".txt"))
    t=m.algorithms.run_algorithm(algo,g,*m.maze.find_start_and_goal(g))
    return result("Exit reached" if t["found"] else "No route",dict(cost=t["path_cost"],length=t["path_length"],expanded=t["expanded_nodes"]),
                  "Step|Row|Column",[[i,*p] for i,p in enumerate(t["path"])],grid=g,frames=t["path"],explored=t["explored"])


def p15(algo,shuffle,seed,custom):
    m=E[15].puzzle
    state=tuple(map(int,custom.replace(","," ").split())) if custom else m.random_solvable_state(3,shuffle,seed)
    if sorted(state)!=list(range(9)) or not m.is_solvable(state,3):
        raise ValueError("Enter a solvable permutation of 0–8, separated by spaces. 0 is the blank.")
    t=m.solve_puzzle(state,algo,max_expanded=40000)
    return result("Solved" if t["found"] else "Search limit reached",dict(moves=t["length"],expanded=t["expanded"],frontier=t["max_frontier"]),
                  "Step|Move",enumerate(t["moves"],1),frames=t["path"] or [state])


def p16(start,end,algo,cost):
    m=E[16].planner
    g=m.load_egypt_map()
    t=m.find_route(g,start,end,algo,cost_type=cost)
    return result(start+" → "+end,{("km" if cost=="distance" else "hours"):t["cost"],"expanded":t["expanded"],"cities":len(t["path"])},
                  "Stop|City",enumerate(t["path"],1),**network(g["cities"],g["roads"],t["path"]))


def p20(n,algo,seed):
    m=E[20].n_queens
    frames=[]
    t=m.solve_ga(n,trace=frames) if algo=="genetic" else m.solve_hc(n,algo,trace=frames)
    return result("No attacks" if t["solved"] else "Conflicts remain",dict(queens=n,conflicts=t["conflicts"],steps=t["steps"]),
                  "Iteration|Conflicts",enumerate(t["history"]),frames=frames,queens=t["state"],series=t["history"])


def streets(g,start,end):
    q=deque([[start]])
    seen={start}
    while q:
        path=q.popleft()
        r,c=path[-1]
        if (r,c)==end:
            return path[1:]
        for y,x in ((r+1,c),(r-1,c),(r,c+1),(r,c-1)):
            if 0<=y<len(g) and 0<=x<len(g[0]) and g[y][x]!="#" and (y,x) not in seen:
                seen.add((y,x))
                q.append(path+[(y,x)])
    raise ValueError("Unreachable stop. Change the city seed.")


def p21(n,algo,seed):
    m=E[21].delivery
    if algo.startswith("Exact") and n>8:
        raise ValueError("Exact search supports up to 8 stops.")
    g,pts=m.create_city(num_points=n,seed=seed)
    d,astar,ucs=m.build_distance_matrix(g,pts)
    ids=list(range(1,len(pts)))
    if algo=="Genetic":
        order,cost,_=m.ga_tsp(ids,d)
    elif algo.startswith("Exact"):
        order,cost=m.brute_force_tsp(ids,d)
    else:
        order,cost=m.hill_climbing_tsp(ids,d,restarts=5)
    route=[0,*order,0]
    frames=[pts[0]]
    rows=[]
    for a,b in zip(route,route[1:]):
        frames.extend(streets(g,pts[a],pts[b]))
        rows.append([a,b,d[a][b],len(frames)-1])
    return result("Depot round trip",dict(blocks=cost,astar_nodes=astar,ucs_nodes=ucs),
                  "From|To|Blocks|Total",rows,frames=frames,grid=g,stops=pts)


def p22(method,n,seed):
    m=E[22].wumpus
    w=m.create_wumpus_world(n,seed=seed)
    t=m.run_wumpus_agent(w,method)
    return result("Gold recovered" if t["won"] else "Gold not recovered",dict(steps=t["steps"],won=t["won"]),
                  "Cell|Safe cells|Signals|Gold",[[p,len(s),[k for k,v in h.items() if v],gold] for p,s,h,gold,_ in t["trace"]],
                  grid=["."*n]*n,frames=t["trace"],world=w)


def p23(puzzle):
    m=E[23].puzzles
    rules=m.PUZZLES[puzzle]
    models,ms=m.solve_puzzle_tt(rules)
    keys=sorted(models[0]) if models else []
    return result("Consistent worlds" if models else "Contradiction",dict(models=len(models),rules=len(rules)),
                  "|".join(keys),[[x[k] for k in keys] for x in models],notes=rules)


def p24(active,hypothesis):
    m=E[24].medical
    outcome,fired=m.forward_chaining(active)
    proven,msg=m.backward_chaining(hypothesis,active)
    return result(outcome or "No matching rule",dict(inputs=len(active),hypothesis=proven),
                  "Conditions|Conclusion|Missing",[[a,b,sorted(set(a)-set(active))] for a,b in m.HORN_RULES],notes=[msg,*fired])


def nearest(data,x,k):
    norm=StandardScaler()
    matrix=norm.fit_transform(data)
    distances,indices=NearestNeighbors(n_neighbors=k,algorithm="kd_tree").fit(matrix).kneighbors(norm.transform([x]))
    return zip(distances[0].tolist(),indices[0].tolist())


def p25(*args):
    m=E[25].student_ml
    df=pd.read_csv(m.ensure_dataset()).dropna()
    rows=[[d,*df.iloc[i][m.FEATURES].tolist(),float(df.iloc[i].final_grade),"Pass" if df.iloc[i].passed else "Fail"]
          for d,i in nearest(df[m.FEATURES].values,args[:-1],args[-1])]
    return votes(rows,"Distance|Study|Attendance|Previous|Sleep|Assignments|Grade|Class",grade=sum(r[-2] for r in rows)/len(rows))


def p26(*args):
    m=E[26].loan_advisor
    df=pd.read_csv(m.ensure_loan_dataset()).dropna()
    customer=dict(zip(m.FEATURES,args))
    ok,reasons,unmet=m.evaluate_policy_rules(customer)
    new,changes=m.what_if_hill_climbing(customer)
    rows=[[d,*df.iloc[i][m.FEATURES].tolist(),"Approved" if df.iloc[i].approved else "Declined"]
          for d,i in nearest(df[m.FEATURES].values,args[:-1],args[-1])]
    return dict(votes(rows,"Distance|Income|Debt|Age|Credit|Collateral|KNN class",policy="Approved" if ok else "Declined"),
                simulated=new,notes=[*reasons,*unmet,"Simulation · "+", ".join(changes),"Policy after simulation · "+str(m.evaluate_policy_rules(new)[0])])


def p27(level,algo,h,deadlocks):
    m=E[27].sokoban
    walls,targets,p,b,height,width=m.parse_level(m.LEVELS[level-1])
    g=[["#" if (y,x) in walls else "T" if (y,x) in targets else "." for x in range(width)] for y in range(height)]
    t=m.solve_sokoban(level-1,algo,deadlocks=="On",h)
    frames=[(p,b),*t["path"]]
    return result("Warehouse cleared" if t["found"] else "No solution found",dict(moves=t["len"],expanded=t["exp"],boxes=len(b)),
                  "Step|Player|Crates",[[i,*f] for i,f in enumerate(frames)],grid=g,frames=frames)


def p28(strategy,size,keys,seed):
    m=E[28].labyrinth
    lab=m.create_labyrinth(size,keys,seed=seed)
    frames=[]
    won,nodes=m.simulate_game(lab,strategy,max_turns=size*size*8,trace=frames)
    return result("Escaped" if won else "Caught" if frames[-1][0] in frames[-1][1] else "No escape found",dict(turns=len(frames)-1,nodes=nodes,remaining=len(frames[-1][2])),
                  "Turn|Player|Guards|Keys",[[i,*f] for i,f in enumerate(frames)],grid=lab["grid"],goal=lab["exit"],frames=frames)


def p29(algo,seed):
    m=E[29].timetable
    t=m.solve_ga() if algo=="genetic" else m.solve_hc(algo)
    rows=[[slot,room,c["id"],c["inst"],c["size"],m.ROOMS[room],c["pref"]] for c,(room,slot) in zip(m.COURSES,t["tt"])]
    rows.sort(key=lambda r:m.SLOTS.index(r[0]))
    return result("Campus schedule",dict(cost=t["cost"],hard=t["hard"],soft=t["soft"]),
                  "Slot|Room|Course|Instructor|Size|Capacity|Preferred",rows,series=t["history"],slots=m.SLOTS,rooms=list(m.ROOMS))


def p32(budget,hours,days,algo,seed):
    m=E[32].trip_planner
    acts,conflicts=m.generate_activities(seed=seed)
    sel=(m.solve_ga if algo=="Genetic" else m.solve_hc)(acts,budget,hours,conflicts)["sel"]
    chosen=[]
    price=time=0
    for i,active in enumerate(sel):
        a=acts[i]
        if active and price+a["price"]<=budget and time+a["hours"]<=hours and not any((b["id"],i) in conflicts for b in chosen):
            chosen.append(a)
            price+=a["price"]
            time+=a["hours"]
    plan=m.schedule_by_nearest_travel(chosen,days)
    rows=[[i,a["name"],a["price"],a["hours"],a["rating"]] for i,day in enumerate(plan,1) for a in day]
    return result("Nile itinerary",dict(cost=price,hours=time,stops=len(rows)),"Day|Activity|Price|Hours|Rating",rows,limits=[budget,hours])


def p33(message,k):
    m=E[33].spam_filter
    df=pd.read_csv(m.ensure_sms_dataset()).dropna()
    label,reason=m.rule_kb_predict(message)
    pairs=nearest([m.extract_features(s) for s in df.text],m.extract_features(message),k)
    rows=[[d,df.iloc[i].text,df.iloc[i].label] for d,i in pairs]
    return dict(votes(rows,"Distance|Message|Label",rules=label or "Unknown"),features=m.extract_features(message),words=m.SPAM_WORDS,notes=[reason])
