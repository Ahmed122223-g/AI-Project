"""Stateful replays for the web labs."""
from collections import OrderedDict, deque
from secrets import token_urlsafe
import random
from engines import engines as E


def cleaning(agent,n,capacity,dirt,seed):
    m=E[6].vacuum
    rng=random.Random(seed)
    grid=m.create_room(n,n,seed=seed)
    home=pos=(0,0)
    dust={(i,j) for i,row in enumerate(grid) for j,v in enumerate(row) if v=="D"}
    def adjacent(p):
        for a,b in m.DIRS:
            i,j=p[0]+a,p[1]+b
            if 0<=i<n and 0<=j<n and grid[i][j]!="#":
                yield i,j
    distance={home:0}
    queue=deque([home])
    while queue:
        p=queue.popleft()
        for q in adjacent(p):
            if q not in distance:
                distance[q]=distance[p]+1
                queue.append(q)
    frames=[]
    battery=capacity
    charges=0
    def record(action):
        frames.append((pos,dust.copy(),battery,action))
    record("Ready")
    search=m.shortest_path_bfs if agent=="BFS Nearest" else m.shortest_path_astar
    while dust and len(frames)<max(500,n*n*30):
        targets={q for q in dust if distance[q]*2+1<=capacity}
        if not targets:
            break
        path=search(grid,pos,targets)[0]
        if agent=="Random":
            path=search(grid,pos,{rng.choice(sorted(targets))})[0]
        if len(path)+distance[path[-1]]>battery:
            path=search(grid,pos,{home})[0]
            action="Returning to dock"
        else:
            action="Sweeping"
        for pos in path[1:]:
            battery-=1
            record(action)
        if pos==home:
            charges+=1
            while battery<capacity:
                battery=min(capacity,battery+max(1,capacity//4))
                record("Charging")
        else:
            dust.remove(pos)
            battery-=1
            record("Dust collected")
            if dirt=="Dynamic" and rng.random()<.28:
                dust.add(rng.choice(sorted(set(distance)-{home,pos})))
    return dict(title="Room clean" if not dust else "More range needed",stats=dict(turns=len(frames)-1,charges=charges,remaining=len(dust)),
                frames=frames,grid=grid,columns=["Turn","Dust","Battery","Action"],
                rows=[[i,len(d),b,a] for i,(_,d,b,a) in enumerate(frames)],
                notes=["Increase battery capacity to reach distant areas and return safely."] if dust else [])


snake_moves = E[31].snake_ai.snake_moves

streams=OrderedDict()


def snake_chunk(key):
    if key not in streams:
        raise ValueError("Session expired. Restart the snake.")
    moves,n,start,pending=streams.pop(key)
    frames=[pending] if pending else []
    for _ in range(64-len(frames)):
        frame=next(moves,None)
        if frame is None:
            break
        frames.append(frame)
        if frame[1] is None:
            break
    # Peek ahead so a loss exactly on a chunk boundary still ends the run.
    following=next(moves,None)
    if following:
        streams[key]=(moves,n,start+len(frames),following)
    snake,food=frames[-1]
    return dict(title="Board filled" if not food else "Navigating" if following else "Trapped",
                stats=dict(score=len(snake)-2,length=len(snake),turns=start+len(frames)-1),
                columns=["Turn","Head","Food","Score"],rows=[[start+i,s[0],f,len(s)-2] for i,(s,f) in enumerate(frames)],
                grid=["."*n]*n,frames=frames,more=key if following else None)


def start_snake(strategy,n,seed):
    key=token_urlsafe(20)
    streams[key]=(snake_moves(strategy,n,seed),n,0,None)
    if len(streams)>128:
        streams.popitem(last=False)
    return snake_chunk(key)
