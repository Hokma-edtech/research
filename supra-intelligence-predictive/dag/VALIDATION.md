# Validating average selective risk with fresh labelled episodes

[Main study](README.md) · [Implementation](validation.py) · [All 36 results](validation.json)

This is a follow-up to the exploratory average-risk frontier. It is separate from the original registered comparison. The decision rule asks which of 12 frozen policies can be used with an average error of at most 10% among answered episodes. The policy is selected **separately for each environment**, using new labels representative of that environment. No shift detector is assumed.

## Results at a hard budget of four

Each row uses 65,536 independent validation episodes from the indicated law. Exact values integrate over the simulator after selection.

| Environment | Fitted risk target | Answers | Errors | Observed coverage | Observed risk | Simultaneous upper risk limit | Exact coverage | Exact risk |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Ordinary | 9.5% | 48,197 | 4,612 | 73.54% | 9.57% | 9.976% | 73.32% | 9.40% |
| Changed priors and noise | 3% | 28,306 | 2,296 | 43.19% | 8.11% | 8.608% | 43.25% | 8.17% |
| Hidden 30% output flip | Abstain | 0 | 0 | 0% | Undefined | — | 0% | Undefined |

On the shifted law, the previous policy with nominal 10% risk has exact risk 15.74%. Validation selects a more conservative policy. The candidate targeting 4% is also below 10% in the exact shifted simulator, yet its 10.43% upper confidence limit disqualifies it. This illustrates the finite-sample cost of requiring evidence. The unmeasured independent output flip forces at least 30% conditional error for any policy answering with positive probability, so abstaining is appropriate.

## Conditional guarantee

Fix the same 128 public circuits and scores as the [ordinary test](ordinary.json). Freeze the fitted model and its mixture of two budget-feasible policies for each target in {0.5%, 1%, 2%, 3%, 4%, 5%, 6%, 7%, 8%, 9%, 9.5%, 10%}. All policies are built before generating validation data. Each episode independently samples a circuit uniformly **with replacement**, then a joint sensor pattern and label from its conditional law, and a fresh uniform mixture coin. Candidates share the same episodes and coins. Each compiled policy reproduces the decisions obtainable with its queried evidence. Full potential sensor readings are available to the offline evaluator.

For each fixed candidate and law with positive answer probability, conditional on A answers, the number K of wrong answers is binomial with parameters A and the policy's selective risk. Put b = 0.05/36. For K < A, use the quantile of Beta(K+1, A−K) at probability 1−b as the one-sided Clopper–Pearson upper limit. For no answers or all answers wrong, use one. Inverting the binomial lower tail gives failure probability at most b for each limit. A union bound gives simultaneous coverage of all defined risks with probability at least 95%, regardless of dependence between candidates. The probability is over fresh validation samples conditional on the fixed circuits, policies and laws.

For each environment choose the eligible policy with the highest observed coverage, breaking ties by smaller nominal target. Eligibility requires positive answer count and upper limit at most 10%. If none qualifies, abstain unconditionally. The simultaneous bound therefore controls the selected risks. It gives no confidence guarantee for the selected coverage, for an individual response, for new circuit templates or for a later change of law. In particular, the ordinary bound does not justify deploying its chosen policy in the shifted environment. A post-selection change to this menu would require new validation or an adjusted analysis.

## Data access and reproduction

Run from this directory with the [study dependencies](README.md). The results file records all counts, the two-policy mixture weights, generator seeds, row checksums and exact checks. Run the following commands to regenerate the validation and tests.

    export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
    python -B -W error validation.py
    python -B -W error -m unittest -v test_validation

The following Python code accesses every labelled episode and verifies the generated data. No external dataset or API is required. The circuit index matches the zero-based ordinary CSV index. The sensor pattern index selects a row of BITS. The table data.tables contains the truth functions before any independent output flip.

    import json
    from circuits import BITS
    from validation import setup, episodes, digest

    data, model = setup()
    with open('validation.json') as f:
        report = json.load(f)
    for name, result in report['laws'].items():
        rows = episodes(name, data=data)
        assert digest(rows) == result['sha256']
        circuit_index, pattern_index, true_label, mixture_coin = rows
        sensor_readings = BITS[pattern_index]
        public_scores = data.scores[circuit_index]
