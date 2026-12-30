"""An exploratory held-out encoder/decoder experiment on handwritten digits."""
import json
import numpy as np
from sklearn.datasets import load_digits
from sklearn.model_selection import StratifiedKFold, train_test_split
from sklearn.svm import SVC
from sklearn.tree import DecisionTreeClassifier
from marginal import ROOT, replay


def codebook():
    # Choose ten distinct even-parity words using max-min Hamming distance.
    words = (np.arange(64)[:, None] >> np.arange(6)) & 1
    pool = words[words.sum(axis=1) % 2 == 0]
    chosen = [0]
    for _ in range(9):
        distance = (pool[:,None] != pool[chosen]).sum(axis=2)
        merit = distance.min(axis=1)*100 + distance.sum(axis=1)
        chosen.append(int(np.argmax(merit)))
    return pool[chosen]


def run():
    x, y = load_digits(return_X_y=True)
    x = x / 16.
    digits = codebook()
    folds = StratifiedKFold(n_splits=5, shuffle=True, random_state=90721)
    records = []
    for fold, (training, test) in enumerate(folds.split(x, y)):
        a, b = train_test_split(training, test_size=.5, stratify=y[training],
                                random_state=210+fold)
        assert not (set(a)&set(b) or set(a)&set(test) or set(b)&set(test))
        rows = np.r_[b, test]
        codes = np.column_stack([SVC(C=3).fit(x[a], digits[y[a], j]).predict(x[rows])
                                 for j in range(6)])
        split = len(b)
        train, query = codes[:split], codes[split:]
        labels = np.r_[y[b], np.full(len(test), -1)]
        guesses = {}
        for name, mode in [('tree_mix', 0), ('table', 1)]:
            w, _ = replay(codes, labels, batch=0, table=mode)
            # The first ten labels are the valid digits. Round only to break
            # machine-precision ties consistently by the lower digit.
            guesses[name] = w[split:, :10].round(12).argmax(axis=1)
        guesses['nearest_word'] = (digits != query[:, None]).sum(axis=2).argmin(axis=1)
        guesses['cart'] = DecisionTreeClassifier(random_state=7).fit(train, y[b]).predict(query)
        guesses['svm_bits'] = SVC(C=3).fit(train, y[b]).predict(query)
        guesses['svm_pixels_A'] = SVC(C=3).fit(x[a], y[a]).predict(x[test])
        guesses['svm_pixels_full'] = SVC(C=3).fit(x[training], y[training]).predict(x[test])
        records.append(dict(test_size=len(test), encoder_size=len(a), decoder_size=len(b),
                            correct={k:int((v == y[test]).sum()) for k,v in guesses.items()}))
    return dict(codebook=digits.tolist(), folds=records,
                accuracy={k:sum(r['correct'][k] for r in records)/len(y) for k in guesses})


if __name__ == '__main__':
    result = run()
    (ROOT/'digit_probe.json').write_text(json.dumps(result,indent=2)+'\n')
    print(result['accuracy'])
