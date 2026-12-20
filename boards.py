"""Server-owned, immutable turn snapshots allow undo without trusting client boards."""
from collections import OrderedDict, Counter
from copy import deepcopy
from functools import cache
from secrets import token_urlsafe
from engines import engines as E
from labs import result

states=OrderedDict()


@cache
def demonstrations():
    return E[18].ttt_learn.generate_dataset()


def play(i,args,token,move):
    m=E[i]
    stats={}
    log=[]
    if token:
        if token not in states or states[token][:2]!=(i,args):
            raise ValueError("This match expired or settings changed. Start a new game.")
        b,options,log=deepcopy(states[token][2:])
        if move not in options:
            raise ValueError("Choose a highlighted move.")
        log.append(["You",move])
    else:
        if move is not None:
            raise ValueError("Start a game first.")
        b={9:lambda:E[9].board.create_board(),10:lambda:tuple(args[2:]),17:E[17].connect_four.create_board,
           18:lambda:[0]*9,19:E[19].game.create_initial_board,30:E[30].mancala.initial_board}[i]()
    winner=None
    opponent,depth=args[:2]
    ab=opponent=="Alpha-Beta"
    if i==9:
        g=m.board
        if token:
            b=g.make_move(b,*move,"X")
            if not g.check_winner(b):
                t=m.algorithms.choose_ai_move(b,"O","alpha_beta" if ab else "minimax","easy" if opponent=="Random" else "hard",depth)
                b=g.make_move(b,*t["move"],"O")
                log.append(["Computer",t["move"]])
                stats.update(nodes=t["nodes"],pruned=t["pruned"])
        winner={"X":1,"O":-1,"Draw":0}.get(g.check_winner(b))
        options=g.get_legal_moves(b)
    elif i==10:
        g=m.nim
        misere=opponent=="Misère"
        if token:
            b=g.apply_move(b,move)
            if sum(b):
                ai=g.optimal_xor_move(b,misere) if depth=="XOR" else g.minimax_nim(b,0,4,True,misere,True)[1]
                b=g.apply_move(b,ai)
                log.append(["Computer",ai])
                if not sum(b):
                    winner=1 if misere else -1
            else:
                winner=-1 if misere else 1
        options=g.get_moves(b)
        stats.update(tokens=sum(b),xor=g.nim_sum(b))
    elif i==17:
        g=m.connect_four
        if token:
            g.drop_piece(b,move,1)
            if not g.check_win(b,1) and g.valid_cols(b):
                stats["nodes"]=0
                _,ai=g.minimax_c4(b,depth,True,use_ab=ab,eval_mode=args[2],stats=stats)
                g.drop_piece(b,ai,2)
                log.append(["Computer",ai])
        options=g.valid_cols(b)
        winner=1 if g.check_win(b,1) else -1 if g.check_win(b,2) else None if options else 0
    elif i==18:
        g=m.ttt_learn
        if token:
            b[move]=1
            if not g.check_winner(b) and not g.is_full(b):
                ai=None
                if opponent=="KNN":
                    x,y=demonstrations()
                    near=sorted(range(len(x)),key=lambda j:sum((a+c)**2 for a,c in zip(b,x[j])))[:depth]
                    votes=Counter(y[j] for j in near if b[y[j]]==0)
                    if votes:
                        ai,n=votes.most_common(1)[0]
                        stats["votes"]=f"{n}/{depth}"
                    else:
                        stats["fallback"]="Minimax"
                if ai is None:
                    ai=g.minimax_ttt(b,-1)[1]
                b[ai]=-1
                log.append(["Computer",ai])
        options=[j for j,v in enumerate(b) if not v]
        winner=g.check_winner(b) or (None if options else 0)
    elif i==19:
        g=m.game
        if token:
            b=g.apply_move(b,*move,1)
            while g.get_valid_moves(b,-1):
                t=m.ai.choose_move(b,-1,opponent,depth)
                b=g.apply_move(b,*t["move"],-1)
                log.append(["Computer",t["move"]])
                stats["nodes"]=stats.get("nodes",0)+t["nodes"]
                if g.get_valid_moves(b,1):
                    break
                if not g.is_game_over(b):
                    log.append(["You","Pass"])
        options=g.get_valid_moves(b,1)
        if g.is_game_over(b):
            winner=g.get_winner(b)
        stats["black"],stats["white"]=g.count_pieces(b)
    else:
        g=m.mancala
        if token:
            b,extra=g.apply_move(b,move,0)
            computer=not extra
            while computer and not g.is_terminal(b):
                _,ai=g.minimax_kalah(b,depth,1,use_ab=ab)
                b,computer=g.apply_move(b,ai,1)
                log.append(["Computer",ai])
        stats.update(yours=b[6],computer=b[13])
        options=g.valid_moves(b,0)
        if g.is_terminal(b):
            winner=(b[6]>b[13])-(b[6]<b[13])
    options=[] if winner is not None else [list(x) if isinstance(x,tuple) else x for x in options]
    key=token_urlsafe(20)
    states[key]=(i,args,b,options,log)
    if len(states)>1500:
        states.popitem(last=False)
    return result({1:"You won",-1:"Computer won",0:"Draw",None:"Your turn"}[winner],
                  dict(moves=len(log),**stats),"Player|Move (zero-based)",log,board=b,legal=options,token=key)
