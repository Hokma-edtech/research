"""Binary tracking with delayed entry of experts and a comparative gate."""
import math
import numpy as np


def expert(j):
    h = math.exp(2*math.sqrt(j)-1)
    m = 5+math.ceil(math.sqrt(j))
    q = np.arange(1,m)/(2*m)
    block = np.empty((len(q),6))
    block[:,0] = h
    block[:,1] = np.log((1-q)/q)
    block[:,2] = min(.5,1/math.sqrt(h))
    block[:,3] = 1/(2*j*(j+1)*(m+1))
    block[:,4] = h-math.sqrt(h)
    block[:,5] = 0.
    constant = [[np.inf,0.,block[0,2],block[0,3],0.,g] for g in (0.,1.)]
    return np.vstack([block, constant])


class Tracker:
    """Query forecast() before observe(). No audit means no update."""
    def __init__(self,alpha=.05):
        if not 0 < alpha < 1:
            raise ValueError('invalid test level')
        self.alpha = alpha
        self.models = np.array([[np.inf,0.,.5,.5,0.,0.]])
        self.next = 1
        self.audits = 0
        self.wealth = np.empty(0)
        self.bets = np.empty(0)
        self.priors = np.empty(0)
        self.open = False

    def forecast(self):
        rates = self.models[:,2]*self.models[:,3]
        prob = float(rates @ self.models[:,5]/rates.sum())
        return prob, prob if self.open else 0.

    def observe(self,y):
        if y not in (0,1):
            raise ValueError('an audit must reveal one binary observation')
        prob,_ = self.forecast()
        mix_loss = (1-prob) if y else prob
        h,a,eta,w,score,v = self.models.T
        loss = abs(v-y)
        w *= 1+eta*(mix_loss-loss)
        np.maximum(0.,score+a*(2*loss-1),out=score)
        flip = score>=h
        v[flip] = 1-v[flip]
        score[flip] = 0.
        # The most recent crossing can change only the next public decision.
        if not self.open:
            self.wealth *= 1+self.bets*(y-mix_loss)
            value = self.priors @ self.wealth + 1./(len(self.wealth)+1)
            self.open = bool(value >= 1/self.alpha)
        self.audits += 1
        while math.floor(math.sqrt(math.exp(2*math.sqrt(self.next)-1)))<=self.audits:
            self.models = np.vstack([self.models,expert(self.next)])
            self.next += 1
        # Gating term j starts after 2^(j-1) audits, j=1,2,..., prior 1/(j(j+1)).
        if not self.open:
            if self.audits & (self.audits-1):
                return
            j = self.audits.bit_length()
            self.wealth = np.append(self.wealth,1.)
            self.bets = np.append(self.bets,1./(j+1))
            self.priors = np.append(self.priors,1./(j*(j+1)))
