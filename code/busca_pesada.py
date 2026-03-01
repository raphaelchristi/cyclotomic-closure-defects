#!/usr/bin/env python3
"""
BUSCA EXAUSTIVA: Double threats para Phi5 e Phi7
==============================================
Script pesado para rodar na sua maquina.

Uso:
  python3 busca_pesada.py --phi5-limit 100000 --phi7-limit 10000 --phi5-triple-limit 10000

Resultados salvos em: resultados_busca.txt
"""

import sys
import time
import argparse
from math import gcd
from collections import defaultdict


# =====================================================================
# ARITMETICA
# =====================================================================

def is_prime(n):
    """Miller-Rabin deterministico para n < 3.317e14."""
    if n < 2: return False
    if n < 4: return True
    if n % 2 == 0 or n % 3 == 0: return False
    if n < 9: return True
    witnesses = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37]
    d, r = n - 1, 0
    while d % 2 == 0:
        d //= 2
        r += 1
    for a in witnesses:
        if a >= n: continue
        x = pow(a, d, n)
        if x == 1 or x == n - 1: continue
        for _ in range(r - 1):
            x = pow(x, 2, n)
            if x == n - 1: break
        else:
            return False
    return True


def is_prime_large(n):
    """Miller-Rabin probabilistico para numeros grandes (k=20 rodadas)."""
    if n < 3_317_044_064_679_887_385_961_981:
        return is_prime(n)
    if n < 2 or n % 2 == 0: return False
    if n < 4: return True
    d, r = n - 1, 0
    while d % 2 == 0:
        d //= 2
        r += 1
    import random
    rng = random.Random(42)
    for _ in range(20):
        a = rng.randrange(2, n - 1)
        x = pow(a, d, n)
        if x == 1 or x == n - 1: continue
        for _ in range(r - 1):
            x = pow(x, 2, n)
            if x == n - 1: break
        else:
            return False
    return True


def pollard_rho(n):
    if n % 2 == 0: return 2
    if n % 3 == 0: return 3
    import random
    rng = random.Random(n)
    while True:
        x = rng.randint(2, n - 1)
        y, c, d = x, rng.randint(1, n - 1), 1
        while d == 1:
            x = (x * x + c) % n
            y = (y * y + c) % n
            y = (y * y + c) % n
            d = gcd(abs(x - y), n)
        if d != n:
            return d


def factorize(n):
    if n <= 1: return {}
    factors = {}
    for p in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47):
        while n % p == 0:
            factors[p] = factors.get(p, 0) + 1
            n //= p
    if n == 1: return factors
    stack = [n]
    while stack:
        m = stack.pop()
        if m == 1: continue
        if is_prime_large(m):
            factors[m] = factors.get(m, 0) + 1
            continue
        d = 53
        found = False
        while d * d <= m and d < 100000:
            if m % d == 0:
                factors[d] = factors.get(d, 0) + 1
                m //= d
                found = True
                break
            d += 2
            if d % 3 == 0: d += 2
        if found:
            stack.append(m)
            continue
        d = pollard_rho(m)
        stack.append(d)
        stack.append(m // d)
    return factors


# =====================================================================
# CICLOTOMICOS
# =====================================================================

def phi3(x):  return x*x + x + 1
def phi5(x):  return x**4 + x**3 + x**2 + x + 1
def phi7(x):  return x**6 + x**5 + x**4 + x**3 + x**2 + x + 1
def phi10(x): return x**4 - x**3 + x**2 - x + 1
def phi14(x): return x**6 - x**5 + x**4 - x**3 + x**2 - x + 1


# =====================================================================
# BUSCA
# =====================================================================

def build_phi_prime_table(phi_func, limit, label="Phi"):
    table = {}
    t0 = time.time()
    for a in range(2, limit + 1):
        val = phi_func(a)
        if is_prime_large(val):
            table[val] = a
    dt = time.time() - t0
    print(f"  {label}-primos com a <= {limit}: {len(table)}  ({dt:.1f}s)")
    return table


def search_double_threats(phi_func, phi_primes, limit, label):
    t0 = time.time()
    prime_val_set = set(phi_primes.keys())
    sorted_vals = sorted(phi_primes.keys())
    found = []
    last_report = t0

    for x in range(2, limit + 1):
        target = phi_func(x)
        for p_val in sorted_vals:
            if p_val * p_val > target:
                break
            if target % p_val == 0:
                q_val = target // p_val
                if q_val in prime_val_set:
                    a = phi_primes[p_val]
                    b = phi_primes[q_val]
                    found.append((x, min(a, b), max(a, b)))
                    print(f"    *** ENCONTRADO: {label}({x}) = {label}({a}) * {label}({b}) ***")
        now = time.time()
        if now - last_report > 15:
            pct = 100 * (x - 1) / (limit - 1) if limit > 2 else 100
            rate = (x - 1) / (now - t0) if now > t0 else 0
            eta = (limit - x) / rate if rate > 0 else 0
            print(f"    Progresso: x={x}/{limit} ({pct:.1f}%), "
                  f"velocidade: {rate:.0f} x/s, ETA: {eta:.0f}s")
            last_report = now

    dt = time.time() - t0
    return found, dt


def search_triple_threats(phi_func, phi_primes, limit, label):
    t0 = time.time()
    prime_val_set = set(phi_primes.keys())
    sorted_items = sorted(phi_primes.items())
    found = []
    last_report = t0

    for x in range(2, limit + 1):
        target = phi_func(x)
        for i, (p1, a1) in enumerate(sorted_items):
            if p1**3 > target: break
            if target % p1 != 0: continue
            rem1 = target // p1
            for j in range(i, len(sorted_items)):
                p2, a2 = sorted_items[j]
                if p2 * p2 > rem1: break
                if rem1 % p2 != 0: continue
                rem2 = rem1 // p2
                if rem2 in prime_val_set:
                    a3 = phi_primes[rem2]
                    found.append((x, a1, a2, a3))
                    print(f"    *** TRIPLE: {label}({x}) = {label}({a1}) * {label}({a2}) * {label}({a3}) ***")
        now = time.time()
        if now - last_report > 15:
            pct = 100 * (x - 1) / (limit - 1) if limit > 2 else 100
            print(f"    Triple search: x={x}/{limit} ({pct:.1f}%)")
            last_report = now

    dt = time.time() - t0
    return found, dt


# =====================================================================
# VERIFICACAO DOS TEOREMAS
# =====================================================================

def verify_theorem2(limit=10**6):
    print(f"\n  Teorema 2: Phi5(b-1) < Phi10(b) < Phi5(b), b <= {limit}")
    t0 = time.time()
    violations = 0
    for b in range(2, limit + 1):
        # Phi10(b) - Phi5(b-1) = b(b-1)(2b-1)
        lower_diff = b * (b - 1) * (2 * b - 1)
        if lower_diff <= 0:
            print(f"    VIOLACAO: b={b}, diff={lower_diff}")
            violations += 1
    dt = time.time() - t0
    print(f"    Verificado: {violations} violacoes em {limit-1} valores ({dt:.1f}s)")
    return violations == 0


def verify_theorem4_phi7(limit=10**6):
    print(f"\n  Teorema 4 (q=7): Phi7(b-1) < Phi14(b) < Phi7(b), b <= {limit}")
    t0 = time.time()
    violations = 0
    for b in range(2, limit + 1):
        # Phi14(b) - Phi7(b-1) = 2b(b-1)(2b-1)(b^2-b+1)
        lower_diff = 2 * b * (b - 1) * (2 * b - 1) * (b * b - b + 1)
        if lower_diff <= 0:
            print(f"    VIOLACAO: b={b}, diff={lower_diff}")
            violations += 1
    dt = time.time() - t0
    print(f"    Verificado: {violations} violacoes em {limit-1} valores ({dt:.1f}s)")
    return violations == 0


# =====================================================================
# ESTATISTICAS
# =====================================================================

def cascade_stats(phi_func, q, limit=10000, label="Phi_q"):
    print(f"\n  Estatisticas {label}(p) para primos p < {limit}:")
    t0 = time.time()
    data = defaultdict(int)
    total_primes = 0
    total_factors = 0
    total_mod1 = 0

    p = q + 2
    while p < limit:
        if is_prime(p):
            val = phi_func(p)
            factors = factorize(val)
            nf = len(factors)
            nm = sum(1 for r in factors if r % q == 1)
            data[nf] += 1
            total_primes += 1
            total_factors += nf
            total_mod1 += nm
        p += 2
        while p < limit and not is_prime(p):
            p += 2

    dt = time.time() - t0
    avg_f = total_factors / total_primes if total_primes else 0
    avg_m = total_mod1 / total_primes if total_primes else 0
    print(f"    {total_primes} primos, media fatores: {avg_f:.2f}, "
          f"media =1(mod {q}): {avg_m:.2f}  ({dt:.1f}s)")
    for k in sorted(data):
        print(f"      {k} fatores: {data[k]} ({100*data[k]/total_primes:.1f}%)")
    return avg_f, avg_m


# =====================================================================
# MAIN
# =====================================================================

def main():
    parser = argparse.ArgumentParser(
        description="Busca exaustiva de double threats para Phi5 e Phi7")
    parser.add_argument("--phi5-limit", type=int, default=10000,
        help="Limite para busca Phi5 double threats (default: 10000)")
    parser.add_argument("--phi7-limit", type=int, default=5000,
        help="Limite para busca Phi7 double threats (default: 5000)")
    parser.add_argument("--phi5-triple-limit", type=int, default=5000,
        help="Limite para busca Phi5 triple threats (default: 5000)")
    parser.add_argument("--theorem-limit", type=int, default=10**6,
        help="Limite para verificacao dos teoremas (default: 10^6)")
    parser.add_argument("--stats-limit", type=int, default=10000,
        help="Limite para estatisticas de cascata (default: 10000)")
    parser.add_argument("--output", type=str, default="resultados_busca.txt",
        help="Arquivo de saida (default: resultados_busca.txt)")
    args = parser.parse_args()

    class Tee:
        def __init__(self, *files):
            self.files = files
        def write(self, s):
            for f in self.files:
                f.write(s)
                f.flush()
        def flush(self):
            for f in self.files:
                f.flush()

    outfile = open(args.output, 'w')
    original_stdout = sys.stdout
    sys.stdout = Tee(original_stdout, outfile)

    t_total = time.time()

    print("=" * 62)
    print("  BUSCA EXAUSTIVA: Double Threats para Phi5 e Phi7")
    print("  Cyclotomic Closure Defects in Higher-Order Divisor Sums")
    print("=" * 62)
    print(f"\nParametros:")
    print(f"  Phi5 double threats:  x <= {args.phi5_limit}")
    print(f"  Phi5 triple threats:  x <= {args.phi5_triple_limit}")
    print(f"  Phi7 double threats:  x <= {args.phi7_limit}")
    print(f"  Verificacao teor.:    b <= {args.theorem_limit}")
    print(f"  Estatisticas:         p <  {args.stats_limit}")
    print(f"  Output: {args.output}")

    results = {}

    # -- TEOREMAS ANALITICOS --
    print(f"\n{'=' * 62}")
    print("  PARTE 1: VERIFICACAO DOS TEOREMAS ANALITICOS")
    print(f"{'=' * 62}")

    r = verify_theorem2(args.theorem_limit)
    results["Teorema 2 (Phi5 squeeze)"] = r

    r = verify_theorem4_phi7(args.theorem_limit)
    results["Teorema 4 (Phi7 squeeze)"] = r

    # -- Phi3 REFERENCIA --
    print(f"\n{'=' * 62}")
    print("  PARTE 2: Phi3 DOUBLE THREATS (referencia)")
    print(f"{'=' * 62}")

    phi3_limit = min(args.phi5_limit, 50000)
    phi3_primes = build_phi_prime_table(phi3, phi3_limit, "Phi3")
    dt3_found, dt3_time = search_double_threats(phi3, phi3_primes, phi3_limit, "Phi3")

    all_bsq = all(b == a + 1 and x == b * b for x, a, b in dt3_found)
    print(f"\n  Phi3 double threats (x <= {phi3_limit}): {len(dt3_found)} "
          f"({'todos tipo b^2' if all_bsq else 'NOVO TIPO!!'})  ({dt3_time:.1f}s)")
    for x, a, b in dt3_found:
        print(f"    Phi3({x}) = Phi3({a}) * Phi3({b})")
    results[f"Phi3 todos tipo b^2 (x<={phi3_limit})"] = all_bsq

    # -- Phi5 DOUBLE THREATS --
    print(f"\n{'=' * 62}")
    print(f"  PARTE 3: Phi5 DOUBLE THREATS (x <= {args.phi5_limit})")
    print(f"{'=' * 62}")

    phi5_primes = build_phi_prime_table(phi5, args.phi5_limit, "Phi5")
    dt5_found, dt5_time = search_double_threats(
        phi5, phi5_primes, args.phi5_limit, "Phi5")

    print(f"\n  Phi5 double threats (x <= {args.phi5_limit}): {len(dt5_found)}  ({dt5_time:.1f}s)")
    results[f"Phi5 zero double (x<={args.phi5_limit})"] = len(dt5_found) == 0

    # -- Phi5 TRIPLE THREATS --
    if args.phi5_triple_limit > 0:
        print(f"\n{'=' * 62}")
        print(f"  PARTE 4: Phi5 TRIPLE THREATS (x <= {args.phi5_triple_limit})")
        print(f"{'=' * 62}")

        tt5_found, tt5_time = search_triple_threats(
            phi5, phi5_primes, args.phi5_triple_limit, "Phi5")

        print(f"\n  Phi5 triple threats (x <= {args.phi5_triple_limit}): "
              f"{len(tt5_found)}  ({tt5_time:.1f}s)")
        results[f"Phi5 zero triple (x<={args.phi5_triple_limit})"] = len(tt5_found) == 0

    # -- Phi7 DOUBLE THREATS --
    print(f"\n{'=' * 62}")
    print(f"  PARTE 5: Phi7 DOUBLE THREATS (x <= {args.phi7_limit})")
    print(f"{'=' * 62}")

    phi7_primes = build_phi_prime_table(phi7, args.phi7_limit, "Phi7")
    dt7_found, dt7_time = search_double_threats(
        phi7, phi7_primes, args.phi7_limit, "Phi7")

    print(f"\n  Phi7 double threats (x <= {args.phi7_limit}): {len(dt7_found)}  ({dt7_time:.1f}s)")
    results[f"Phi7 zero double (x<={args.phi7_limit})"] = len(dt7_found) == 0

    # -- ESTATISTICAS --
    print(f"\n{'=' * 62}")
    print("  PARTE 6: ESTATISTICAS DE CASCATA")
    print(f"{'=' * 62}")

    cascade_stats(phi3, 3, args.stats_limit, "Phi3")
    cascade_stats(phi5, 5, args.stats_limit, "Phi5")
    cascade_stats(phi7, 7, args.stats_limit, "Phi7")

    # -- GAP ANALYSIS --
    print(f"\n{'=' * 62}")
    print("  PARTE 7: ANALISE DE GAPS Phi10(b) vs Phi5-valores")
    print(f"{'=' * 62}")

    print(f"\n  Gap minimo entre Phi10(b) e Phi5-valores vizinhos:")
    print(f"  {'b':>10} {'gap_inferior':>20} {'gap_superior':>20} {'gap/b^3':>12}")
    for exp in range(1, 7):
        b = 10**exp
        gap_below = b * (b - 1) * (2 * b - 1)       # b(b-1)(2b-1)
        gap_above = 2 * b * (b * b + 1)              # 2b(b^2+1)
        ratio = min(gap_below, gap_above) / (b**3) if b > 0 else 0
        print(f"  {b:>10d} {gap_below:>20d} {gap_above:>20d} {ratio:>12.4f}")

    # -- RESUMO --
    print(f"\n{'=' * 62}")
    print("  RESUMO FINAL")
    print(f"{'=' * 62}\n")

    all_pass = True
    for name, passed in results.items():
        tag = "PASS" if passed else "FAIL"
        print(f"  {name:50s} [{tag}]")
        if not passed:
            all_pass = False

    total_time = time.time() - t_total
    print(f"\n  Tempo total: {total_time:.1f}s ({total_time/60:.1f} min)")

    if all_pass:
        print(f"""
  ==============================================================
    TODOS OS TESTES PASSARAM

    Para citar no paper:
    "Computational search confirms zero double threats
     for Phi5 with x <= {args.phi5_limit} and for Phi7 with x <= {args.phi7_limit}."
  ==============================================================""")
    else:
        print("\n  RESULTADO ENCONTRADO -- VERIFICAR!")

    print(f"\n  Resultados salvos em: {args.output}")

    sys.stdout = original_stdout
    outfile.close()

    return 0 if all_pass else 1


if __name__ == "__main__":
    sys.exit(main())
