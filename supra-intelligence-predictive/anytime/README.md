# Tracking a hidden bit with a release test

[Theorem and proof](THEORY.md) · [Implementation](track.py) · [Simulation](demo.py) · [Raw results](demo.json)

A predictor sees an occasional noisy reference bit only after prediction. An internal model learns on each audit. The public prediction stays at zero until a sequential comparison permits permanent release. Neither the number of changes nor the time horizon, audit frequency or noise bound is given to the adaptive method. The proof obtains the sharp leading cost of the unknown changes under the stated assumptions.

## Finite performance

Mean cumulative mistakes against the latent bit over 8,192 rounds, integrated over randomized decisions. The bit starts at zero and switches at evenly spaced boundaries. Each row uses 32 fresh simulated streams with independent audits and independent label flips. The tuned detector knows the horizon, switch cap (at least one), audit probability and noise. The two adaptive columns are the same run before and after enforcing the test at level 0.05.

| Changes | Audit rate | Noise | Frozen | Tuned | Internal | Public | Crossings |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 1/8 | 10% | 0 | 2.34 | 3.79 | 0 | 0/32 |
| 1 | 1/8 | 10% | 4,096 | 44.88 | 96.54 | 191.35 | 32/32 |
| 5 | 1/8 | 10% | 4,096 | 182.88 | 232.68 | 326.29 | 32/32 |
| 5 | 1/16 | 20% | 4,096 | 650.22 | 752.45 | 1,042.00 | 32/32 |
| 13 | 1/16 | 5% | 4,096 | 520.66 | 632.15 | 794.17 | 32/32 |

The extra finite cost is substantial. These schedules are illustrative and do not estimate a worst-case asymptotic constant. An absence of crossings in 32 runs cannot establish the test guarantee. That guarantee follows from the proof. It concerns falsely preferring the background under the comparative null, with no promise about its absolute error.

## Reproduction

    OPENBLAS_NUM_THREADS=1 python -B demo.py
    python -B -W error -m unittest -v

Each raw record lists the number of audits, the count of rounds elapsed at the first crossing (null if none), and the four mistake totals. Row j, starting at zero, uses seeds 967200 + 100j through 967231 + 100j. Call forecast before each prediction and observe only when a label is audited. Both forecasts are probabilities of choosing one.
