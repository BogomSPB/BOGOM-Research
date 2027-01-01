"""Полная проверка конкурентов из доказательства нижней границы.
Для каждого конкурента обход произведения с целью и конечным распознавателем
класса свидетельства покрывает одновременно все глубины, включая циклы.
"""
from collections import Counter, deque
from itertools import combinations, product

if not __debug__:
    raise RuntimeError("Enable assertions")

def check(n,h):
    k=n-h
    assert k>=1
    m=k+int(h>=3)
    # 0..m-1 активны, m=z, m+1=p, m+2 и выше — дополнительные одиночки.
    z,p=m,m+1
    label=([0]*m+([0,1] if h==2 else [2,1])+list(range(3,h)))
    assert len(label)==n and len(set(label))==h
    def step(i,s):return p if s==i else z
    assert len({(label[q],*(label[step(i,q)] for i in range(m))) for q in range(n)})==n
    # (режим, удалённое состояние, состояние замены)
    rivals=[('cross',i,j) for i,j in combinations(range(m),2)]
    if h==2:rivals.extend(('diag',i,z) for i in range(m))
    else:rivals.extend(('two',i,j) for i,j in combinations(range(m),2))
    rivals.extend(('positive',i,p) for i in range(m))
    rivals.extend(('extra',i,z) for i in range(m+2,n))
    total=0
    reset_total = 0
    for kind,a,b in rivals:
        def other(i,s):
            assert s!=a
            if kind=='two' and i in (a,b):return z
            if i==a and s==b and kind in ('cross','positive'):return p
            return step(i,s)
        # Категории несовместимы по построению. Класс неактивного ребёнка
        # включает любую вложенную операцию, дающую p либо z у цели.
        def atom(q):
            if q<m:return ('positive',q)
            if q>p:return ('extra',q)
            return ('rest',)
        def group(i,q):
            if q>=m:return ('positive',i)
            if i==q:return ('diag',i)
            return ('cross',min(i,q),max(i,q))
        queue=deque((q,b if q==a else q,atom(q)) for q in range(n))
        seen=set(); diffs=set()
        while queue:
            t=queue.popleft()
            if t in seen:continue
            seen.add(t)
            q,r,c=t
            assert r!=a
            if label[q]!=label[r]:diffs.add(c)
            for i in range(m):queue.append((step(i,q),other(i,r),group(i,q)))
        expected=({('diag',a),('diag',b)} if kind=='two' else
                  {('cross',a,b)} if kind=='cross' else {(kind,a)})
        assert diffs==expected,(n,h,kind,a,b,diffs,expected)
        total+=len(seen)

        if h == 2:
            # Word version. A fresh DFA starts in z. Its alphabet consists
            # of m indicators and n resets. Track the category since the
            # last reset, plus a separate category for the reset-free case.
            starts = {(q, b if q == a else q, atom(q)) for q in range(n)}
            initial = (z, z, None)
            todo = deque([initial])
            word_states, word_diffs = set(), set()
            while todo:
                q, r, c = state = todo.popleft()
                if state in word_states:
                    continue
                word_states.add(state)
                if label[q] != label[r]:
                    word_diffs.add(c)
                # Every reset leads to one of the same n triples.
                todo.extend(starts - word_states)
                for i in range(m):
                    category = None if c is None else group(i, q)
                    todo.append((step(i, q), other(i, r), category))
            assert word_states == seen | {initial}
            assert word_diffs == expected
            reset_total += len(word_states)
    bound=m*(m-1)//2+(m if h==2 else m-1)+m+n-m-2
    upper=n+k*(k+3)//2
    assert upper-bound==(k+2 if h==2 else 2)
    if h == 2:
        q = n-1
        assert n+m == 2*q
        assert 2*bound == q*q+q-2 and 2*(upper-1) == q*q+3*q-2
    return len(rivals),total,bound,upper-1,reset_total
def one_extra():
    # Для построенных двух типов конкурентов каждое слово на x,p,z
    # сводится к паре (основание, чётность), повторы можно убрать.
    words = list(product('xpz',(0,1)))
    def target(c,r):
        return 0 if c=='z' else int(c=='p')^r
    checked = 0
    for size in range(4):
        for tests in combinations(words,size):
            zs = [r for c,r in tests if c=='z']
            if len(zs)<=1:
                bases = dict(x=0,p=1,z=zs[0] if zs else 0)
                step = (1,0)
            else:
                bases = dict(x=0,p=1,z=0)
                for c,r in tests:
                    bases[c] = target(c,r)
                step = (0,1)
            assert all((step[bases[c]] if r else bases[c])==target(c,r) for c,r in tests)
            checked += 1
    print('k=1 reduced core subsets of size at most 3',checked)
    assert checked==42
    # Выходы двух состояний при совпадении и нуля, и единицы
    # однозначны с точностью до перенумерации.
    for x,z in product((0,1),repeat=2):
        for f in product((0,1),repeat=2):
            assert (x,z,f[x],f[z])!=(0,0,1,0)


if __name__=='__main__':
    one_extra()
    total=Counter()
    resets=Counter()
    for n in range(3,19):
        for h in range(2,n):
            count,size,lb,ub,words=check(n,h)
            if h == 2:
                resets.update(targets=1, rivals=count, product_states=words)
            total.update(targets=1,rivals=count,product_states=size)
            if n in [3,5,8,18] and h in (2,3,n-1):print('n,h',n,h,'rivals',count,'example LB',lb,'general UB',ub)
    assert total == Counter(targets=136, rivals=8432, product_states=738260)
    assert resets == Counter(targets=16, rivals=952, product_states=106556)
    print(dict(total))
    print('word DFA reset checks', dict(resets))
    print('OK')
