"""Полная проверка четырёхсостоянных автоматов на 20 деревьях.

Не импортирует исходный расчёт. Учитывает всюду определённые переходы f и g
без симметрии. Неиспользуемые состояния позволяют дополнить автомат до 4.
"""
import json
from pathlib import Path
from itertools import product
from collections import Counter

if not __debug__:
    raise RuntimeError("Enable assertions")

# Бит 4*i+j отвечает строке i, столбцу j+1.
cells = [(i,j) for i in range(5) for j in range(4)]
costs = [2**i + sum(2**h for h in range(2,j+2)) for i,j in cells]
truth = sum((i>j) << k for k,(i,j) in enumerate(cells))
size = 1 << 20
full = size - 1
q = range(4)


def orbit(length, loop):
    # Первый повтор в орбите диагонального g возникает после length разных состояний.
    seq = list(range(length))
    while len(seq)<5:
        seq.append(seq[-1]+1 if seq[-1]<length-1 else loop)
    return seq


def compatible(O, occ):
    # O_j(s) — ответ в контексте j+1 при подстановке состояния s.
    # Для каждого правого аргумента и каждого левого можно независимо выбрать f.
    # Один и тот же f(s,right) обязан одновременно объяснять все появления right.
    for js in occ:
        before = {tuple((O[j]>>t)&1 for j in js) for t in q}
        for s in q:
            if tuple((O[j+1]>>s)&1 for j in js) not in before:
                return False
    return True


def tables():
    answers = set()
    for r in range(1,5):
        for loop in range(r):
            seq = orbit(r,loop)
            occurrences = [[j for j in range(3) if seq[j+2]==b] for b in set(seq[2:])]
            groups = sorted(occurrences,key=len,reverse=True)
            column = [sum(((v>>s)&1)<<(4*i) for i,s in enumerate(seq)) for v in range(16)]
            for O in product(range(16), repeat=4):
                if compatible(O,groups):
                    answers.add(sum(column[v]<<j for j,v in enumerate(O)))
    return answers


def covering(answers):
    # Вначале кодируем наборы совпадений, потом все их подмножества.
    can_fit = bytearray(size)
    for t in answers:
        can_fit[full ^ truth ^ t] = 1
    for bit in range(20):
        d = 1<<bit
        for start in range(0,size,2*d):
            for i in range(start,start+d):
                can_fit[i] |= can_fit[i+d]
    return can_fit


def summary(answers):
    can_fit = covering(answers)
    assert not can_fit[full]
    minimal = []
    for mask,feasible in enumerate(can_fit):
        if feasible:
            continue
        selected = [k for k in range(20) if mask >> k & 1]
        if all(can_fit[mask ^ (1<<k)] for k in selected):
            minimal.append((len(selected),sum(costs[k] for k in selected),
                            [(cells[k][0],cells[k][1]+1) for k in selected],mask))
    print("answer matrices",len(answers),"excluded sets",size-sum(can_fit),
          "minimal",len(minimal),sorted(Counter(x[0] for x in minimal).items()))
    for index in (0,1):
        best = min(r[index] for r in minimal)
        rows = [r for r in minimal if r[index]==best]
        assert len(rows)==1
        print("unique",*rows[0][:3])
        assert rows[0][:2] == [(5,171),(6,143)][index]
    return can_fit


def sample():
    # Поздняя сверка свидетельств из комплекта, не влияющая на полный расчёт.
    data = json.loads((Path(__file__).resolve().with_name('rivals.json')).read_text())
    for r in data:
        assert len(r['f'])==len(r['gdiag'])==len(r['out'])==4
        assert all(len(line)==4 and all(v in q for v in line) for line in r['f'])
        assert all(v in q for v in r['gdiag']) and set(r['out'])<={0,1}
        seq = [0]
        for _ in range(4):
            seq.append(r['gdiag'][seq[-1]])
        obs = r['out']
        code = 0
        for j in range(4):
            if j:
                obs = [obs[r['f'][s][seq[j+1]]] for s in q]
            code |= sum(obs[s] << (4*i+j) for i,s in enumerate(seq))
        yield code


if __name__ == '__main__':
    all_tables = tables()
    print("ALL competitors")
    assert len(all_tables)==120592
    a = summary(all_tables)
    print("SUPPLIED competitors")
    small = set(sample())
    assert len(small)==24 and small<=all_tables
    b = summary(small)
    assert a == b
    assert len(b)-sum(b)==100040
    print("spurious certificates among supplied-list hits",sum(a)-sum(b))
    print("OK")
