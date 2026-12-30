# Prospective comparison of program discovery under intermittent feedback

Freeze this design in Git before evaluating test seeds. The main endpoint is mean released **answer error** on the switching task. Each stream has 2,048 accepted rounds, independent audit probability 1/4 and the previous common five-bit base query. Use 24 test streams with seeds 510001 through 510024, baseline logistic training seed 81017 and separate substreams for masks and inputs. Pair methods within streams. The primary control is the full sign table with identical restart prior and update rate. Report a two-sided paired 95% Student interval across streams. Other comparisons are descriptive. Keep negative results.

## Changes

Generate six independent standard normal context coordinates. Each sign is a public Boolean predicate. Draw a hidden permutation of these bits and a permutation of the 15 nonzero correction masks for each mechanism. The initial quarter always has zero correction. The remaining three quarters in the main test have, successively, the following three mechanisms.

1. Use the first sign to select either the parity of signs two and three or the parity of signs four and five, yielding one of two masks.
2. Generate a full binary decision tree of depth three, each node selecting a uniformly random unused sign on its branch. Its eight leaves use eight different masks.
3. Return to exactly the first mechanism.

Ablations and stress tests keep the initial quarter. Hold the selector fixed for the rest, hold the eight-leaf rule fixed, use a random table of 64 independent uniform draws from eight masks, use a single product of three signs, or replace the visible context with independent noise while retaining the main changes. Record address, answer and joint errors and computation times.

## Methods and information

The proposed predictor sums over all binary test trees without repeated signs on a branch. Leaves carry one of 16 corrections. Split and stop each have prior probability 1/2 until signs are exhausted, with uniform test and leaf priors. A control forces full depth, equivalent to an independent table entry per sign pattern. A second ablation uses the tree mixture without restarts. Fit by exponential weighting on audited mask mistakes at rate 1.5. Restarts can occur every 16 completed audits. Prior run lengths in these units have mass 1/2 at infinity and 1/(2r(r+1)) at positive integer r.

Also compare a fitted split on the 63 square-free products, a radial basis SVM (C=3, gamma=scale) and unrestricted CART. Refit on each completed batch of 16 audits, using the whole prefix, and also test CART and SVM on at most 128 recent audits. All three use the same six signs. For an additional reference, use the earlier refined representation and tracker with their original continuous inputs and timing. Report a privileged oracle. All learned policies pass through the same release alarms with levels 0.025 each. No future, unaudited or hidden regime labels can influence a prediction.

The report must distinguish marginalizing a known program language from discovering arbitrary mathematical operations or the unique generating graph. The real-data test is separate and exploratory.
