# Prospective design for high-dimensional recovery

Freeze this file in Git before running the evaluation seeds. Use passive, independently sampled binary features and noisy binary labels. No access to interventions, forced examples or true coordinates during learning. Training uses 768 labelled examples per stream. Score disagreement with the ideal label on 2,048 fresh draws. Noise flips 5% of training labels independently. Six mechanisms share 1,024 independent fair bits, a random permutation of roles, noise and split across methods within each of 24 seeds 731001–731024. A proxy stress deliberately breaks the independent-feature condition.

1. Selector. Bit one chooses which of two disjoint pairs to test for equality, on five unknown coordinates.
2. Routing. Two address bits choose one of four data bits.
3. Lookup. Use a random balanced truth table on six hidden bits with every bit relevant.
4. Rare. Require five bits all true.
5. Dense. Majority of 63 bits.
6. Proxies. Apply the selector but replace three irrelevant inputs in training by independent 90%-accurate copies of the noisy label. Replace these inputs by fair noise in testing. This stress models a shortcut that disappears.

The learner first tests empirical correlations with individual signs and pairs, then tests one further coordinate multiplied by subsets of previously selected signs. Stop after closure or eight variables. Use the simultaneous threshold sqrt(2 log(2M/0.05)/n), with M = d(d−1)/2 + d·2^8. If oversubscribed keep the largest absolute statistics, breaking ties by index. Fit empirical cell modes, falling back to the global mode on empty cells. No test-label tuning.

The main contrast is selector error of a 96-tree ExtraTrees ensemble (square-root feature sampling, unrestricted depth) minus learner error. Use the paired Student interval over the 24 seeds with 95% nominal coverage. Secondary controls are CART, radial basis SVM with C=3 and scale gamma, eight largest univariate absolute correlations followed by the identical decoder, the identical screen without the pair stage, the identical screen without closure, and cell modes on oracle coordinates for sparse tasks. Also retain a most-common-label control. Report feature recovery, error, positive recall and CPU time. Treat the remaining intervals as descriptive. The privileged sparse oracle gets no noisy proxies in its coordinate set.

Report a separate scaling diagnostic at d in {64,256,1024,4096} on the selector with 8 seeds 732001–732008 and the same sample sizes. Keep all outcomes. This experiment concerns training in a stationary regime. It is not a rerun of the six-sign online release experiment.
