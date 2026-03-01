# Cyclotomic Closure Defects in Higher-Order Divisor Sums

**On the absence of double threats for Φ₅ and Φ₇ with applications to odd perfect numbers**

## Summary

Hansen and Nielsen (INTEGERS 2022, #A71) parameterized all solutions to Φ₃(x) = Φ₃(a₁)···Φ₃(aₙ) with each factor prime, proving no triple threat exists. Their framework yields the bound Ω(N) ≥ (99/37)ω(N) for odd perfect numbers N.

We extend this analysis to Φ₅ and Φ₇ and prove:

- **Theorem (Squeeze Inequality):** For all primes q ≥ 5 and integers b ≥ 2,

  Φ_q(b−1) < Φ_{2q}(b) < Φ_q(b)

  This eliminates the identity-based mechanism for double threats. For q = 5, the lower gap factors as b(b−1)(2b−1).

- **Theorem (Uniqueness of q = 3):** The identity Φ₆(b) ≡ Φ₃(b−1) is the *unique* case among all primes q where Φ_{2q}(b) = Φ_q(b−1). This is why Φ₃ admits double threats and no other Φ_q does via this mechanism.

- **Computational Result:** Zero double threats for Φ₅ (x ≤ 10⁵), zero triple threats for Φ₅ (x ≤ 10⁴), zero double threats for Φ₇ (x ≤ 10⁴).

## Repository Contents

```
paper/
  cyclotomic_closure_defects.tex   LaTeX source
  cyclotomic_closure_defects.pdf   Compiled paper

code/
  busca_pesada.py                  Exhaustive search script (Python 3, no dependencies)

data/
  resultados_busca.txt             Output from computational verification
```

## Running the Verification

```bash
# Standard run (~10 seconds)
python3 code/busca_pesada.py --phi5-limit 100000 --phi7-limit 10000 --phi5-triple-limit 10000

# Quick test (~2 seconds)
python3 code/busca_pesada.py --phi5-limit 10000 --phi7-limit 5000

# Extended run (may take hours)
python3 code/busca_pesada.py --phi5-limit 1000000 --phi7-limit 100000
```

Results are printed to stdout and saved to `resultados_busca.txt`.

## Key Results at a Glance

| Test | Range | Result |
|:-----|:------|:-------|
| Φ₃ double threats | x ≤ 50,000 | 10 found, all type (b², b−1, b) |
| Φ₅ double threats | x ≤ 100,000 | **0 found** |
| Φ₅ triple threats | x ≤ 10,000 | **0 found** |
| Φ₇ double threats | x ≤ 10,000 | **0 found** |
| Squeeze inequality (q=5) | b ≤ 10⁶ | 0 violations |
| Squeeze inequality (q=7) | b ≤ 10⁶ | 0 violations |

## Context

This work extends the following chain of results on Ω/ω bounds for odd perfect numbers:

- Ochem–Rao (2014): Ω ≥ (18/7)ω − 31/7
- Zelinsky (2021): Ω ≥ (302/113)ω − 286/113 (if 3∤N)
- Hansen–Nielsen (2022): Parameterization of Φ₃ n-tuple threats
- Hansen (2025): Ω ≥ (99/37)ω − 187/37
- **This work**: Extension to Φ₅ and Φ₇, proving identity mechanism is unique to Φ₃

## License

MIT

## Author

Raphael Christi — Rio de Janeiro, Brazil
- GitHub: [@raphaelchristi](https://github.com/raphaelchristi)
