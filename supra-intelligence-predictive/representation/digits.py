"""All digit pairs evaluated on shared out-of-fold images, plus a ten-class vote."""
import json
import hashlib
from pathlib import Path
from itertools import combinations
import numpy as np
from sklearn.datasets import load_digits
from sklearn.model_selection import StratifiedKFold
from sklearn.linear_model import LogisticRegression
from sklearn.svm import SVC
from sklearn.metrics import confusion_matrix
from features import fit,fit_rule

NAMES=('pixel','pixel_half','shuffled','learned','centroid','logistic','svm')


def stump(x,y,test):
    return fit_rule(x,y).predict(test)


def pair_models(x,y,test,rng):
    # The images passed in and the class labels are already shuffled together.
    middle=len(x)//2
    center=x[:middle].mean(axis=0)
    xx=x-center
    zz=test-center
    rule=fit(xx,y,old=False)
    null=fit(xx,y,old=False,permute=rng)
    centers=np.vstack([x[y==k].mean(axis=0) for k in (0,1)])
    distance=np.sum((test[:,None,:]-centers[None,:,:])**2,axis=2)
    pred=[
        stump(x,y,test),
        stump(x[middle:],y[middle:],test),
        null.predict(zz),
        rule.predict(zz),
        distance.argmin(axis=1),
        LogisticRegression(C=1.,max_iter=1000).fit(x,y).predict(test),
        SVC(C=3,gamma='scale').fit(x,y).predict(test),
    ]
    return np.array(pred),rule.selected


def run():
    raw,y=load_digits(return_X_y=True)
    x=raw/16.
    rng=np.random.default_rng(90721)
    folds=StratifiedKFold(n_splits=5,shuffle=True,random_state=90721)
    guesses=np.full((len(NAMES),len(y)),-1)
    correct=np.zeros(len(NAMES),dtype=int)
    pairs=0
    count={}
    per_fold=[]
    for train,test in folds.split(x,y):
        votes=np.zeros((len(NAMES),len(test),10),dtype=int)
        for a,b in combinations(range(10),2):
            ids=rng.permutation(train[np.isin(y[train],[a,b])])
            pred,feature=pair_models(x[ids],(y[ids]==b).astype(int),x[test],rng)
            count[feature]=count.get(feature,0)+1
            votes[:,:,a]+=(pred==0)
            votes[:,:,b]+=(pred==1)
            member=np.isin(y[test],[a,b])
            correct+=(pred[:,member]==(y[test[member]]==b)).sum(axis=1)
            pairs+=int(member.sum())
        guesses[:,test]=votes.argmax(axis=2)
        per_fold.append((guesses[:,test]==y[test]).mean(axis=1))
    assert pairs==9*len(y) and np.all(guesses>=0)
    digest=hashlib.sha256(raw.astype('<i2').tobytes()+y.astype('<i2').tobytes()).hexdigest()
    result=dict(images=len(y),pair_predictions=pairs,seed=90721,data_sha256=digest,
                chosen=count,methods={})
    for i,m in enumerate(NAMES):
        hit=guesses[i]==y
        other=guesses[NAMES.index('learned')]==y
        result['methods'][m]=dict(correct=int(hit.sum()),accuracy=float(hit.mean()),
              pair_accuracy=float(correct[i]/pairs),folds=[float(f[i]) for f in per_fold],
              confusion=confusion_matrix(y,guesses[i]).tolist(),
              only_this_correct=int((hit & ~other).sum()),only_learned_correct=int((~hit & other).sum()))
    return result


if __name__=='__main__':
    result=run()
    Path(__file__).with_name('digits.json').write_text(json.dumps(result,indent=2)+'\n')
    print(result['chosen'])
    for k,r in result['methods'].items():
        print(k,r['correct'],r['accuracy'],r['pair_accuracy'])
