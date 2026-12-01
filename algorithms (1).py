from collections import deque
from heapq import heappush, heappop
from itertools import count

def hanoi(n):
    if not isinstance(n, int) or n < 1:
        raise ValueError('Enter a positive integer')
    pegs = {'A': list(range(n, 0, -1)), 'B': [], 'C': []}
    moves = []
    def solve(k, a, b, c):
        if k == 0:
            return
        solve(k-1, a, c, b)
        disk = pegs[a].pop()
        assert not pegs[c] or pegs[c][-1] > disk
        pegs[c].append(disk)
        moves.append((disk, a, c))
        solve(k-1, b, a, c)
    solve(n, 'A', 'B', 'C')
    return moves

def traverse(node, order):
    if node > 31:
        return []
    left = traverse(node*2, order)
    right = traverse(node*2+1, order)
    if order == 'pre': return [node]+left+right
    if order == 'in': return left+[node]+right
    if order == 'post': return left+right+[node]
    raise ValueError('Unknown order')

def level_order():
    q, result = deque([1]), []
    while q:
        node = q.popleft()
        result.append(node)
        if node*2 <= 31:
            q.extend([node*2, node*2+1])
    return result

FREQ = dict(a=2, b=4, c=8, d=16, e=16)
def huffman(freq):
    heap, serial, merges = [], count(), []
    for symbol, weight in freq.items():
        heappush(heap, (weight, next(serial), symbol))
    while len(heap) > 1:
        w, _, a = heappop(heap)
        v, _, b = heappop(heap)
        merges.append((a, b, w+v))
        heappush(heap, (w+v, next(serial), (a,b)))
    codes = {}
    def walk(node, prefix):
        if isinstance(node, str):
            codes[node] = prefix or '0'
        else:
            walk(node[0], prefix+'0')
            walk(node[1], prefix+'1')
    walk(heap[0][2], '')
    return codes, merges

EDGES1 = [('A','D',4),('B','D',8),('B','C',2),('C','E',5),('C','J',10),('D','F',6),('D','G',3),('D','K',6),('D','H',9),('F','G',1),('F','K',7),('G','K',4),('H','K',6),('H','E',4),('H','I',3),('E','I',9),('E','J',2),('I','J',7),('J','L',1)]
EDGES2 = [('A','B',2),('A','D',15),('A','I',9),('B','C',3),('B','D',5),('B','E',17),('C','E',12),('C','F',18),('D','E',4),('D','G',6),('E','G',11),('E','H',7),('E','F',13),('F','H',14),('G','H',19),('G','I',8),('G','J',1),('H','J',16),('I','J',1)]
def graph(edges):
    g = {}
    for a,b,w in edges:
        g.setdefault(a,{})[b] = w
        g.setdefault(b,{})[a] = w
    return g

def dijkstra(g, start):
    dist = dict.fromkeys(g, float('inf'))
    prev, trace = {}, []
    dist[start] = 0
    heap = [(0,start)]
    while heap:
        d,u = heappop(heap)
        if d != dist[u]: continue
        changes = []
        for v,w in sorted(g[u].items()):
            if d+w < dist[v]:
                dist[v], prev[v] = d+w, u
                heappush(heap,(d+w,v))
                changes.append((v,d+w))
        trace.append((u,d,changes))
    return dist,prev,trace

def path(prev, target):
    result = [target]
    while target in prev:
        target = prev[target]
        result.append(target)
    return result[::-1]

def prim(g, start):
    seen, heap, tree = {start}, [], []
    for v,w in g[start].items(): heappush(heap,(w,start,v))
    while heap:
        w,u,v = heappop(heap)
        if v in seen: continue
        seen.add(v)
        tree.append((u,v,w))
        for x,c in g[v].items():
            if x not in seen: heappush(heap,(c,v,x))
    if len(seen) != len(g): raise ValueError('Disconnected graph')
    return tree

def main():
    n = int(input('Number of disks: '))
    for i,(disk,a,b) in enumerate(hanoi(n),1):
        print(i, 'Disk',disk,a,'->',b)
    for order in ('pre','in','post'):
        print(order, traverse(1,order))
    print('level',level_order())
    codes, merges = huffman(FREQ)
    print('Huffman:',codes, 'bits:',sum(FREQ[s]*len(c) for s,c in codes.items()))
    for edges in (EDGES1,EDGES2):
        g = graph(edges)
        dist,prev,trace = dijkstra(g,'A')
        for v in sorted(g): print(v,dist[v],path(prev,v))
        print('Trace:',trace)
        tree = prim(g,'A')
        print('MST:',tree,'cost:',sum(w for _,_,w in tree))
        print('Matrix:', sorted(g))
        for u in sorted(g): print(u,[g[u].get(v,0) for v in sorted(g)])
if __name__ == '__main__':
    main()
