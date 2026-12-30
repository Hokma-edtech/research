"""A fixed-context neural token predictor and an optional local JSON-lines engine."""
from collections import Counter
import json
import subprocess
import numpy as np

ROUTES = ('SS', 'SP', 'PS')
VOCAB = ROUTES + ('NO', 'YES')


def route_prompt(name, code, zone, year, question, status):
    return dict(stage='route', region=name, code=code, zone=zone, year=year,
                question=question, availability_percent=list(map(int, status)), choices=list(ROUTES))


def answer_prompt(request, route, observations):
    return {**request, 'stage': 'answer', 'route': route, 'minutes': list(observations),
            'choices': ['NO', 'YES']}


def encode(q):
    """Delexicalize region, year and zone. Numeric tokens keep their values."""
    planning = q['stage'] == 'route'
    previous = [float(q.get('route') == t) for t in ROUTES]
    p = [(v-50)/50 for v in q['availability_percent']] if planning else [0.]*4
    numbers = [v/240 for v in q['minutes']] if not planning else [0., 0.]
    return [float(planning), float(q['question'] == 'same'), *previous, *p, *numbers]


class Tiny:
    """One shared 11-64-48-5 network, Adam, legal vocabulary mask."""
    def __init__(self, seed):
        self.rng = np.random.default_rng(seed)
        self.params = []
        for i, j in [(11,64), (64,48), (48,5)]:
            self.params.extend([self.rng.normal(0, (2/(i+j))**.5, (i,j)), np.zeros(j)])

    def forward(self, x):
        w,b,v,c,u,d = self.params
        h = np.tanh(x@w+b)
        z = np.tanh(h@v+c)
        logits = z@u+d
        logits[x[:, 0] == 1, 3:] = -np.inf
        logits[x[:, 0] == 0, :3] = -np.inf
        prob = np.exp(logits-logits.max(1, keepdims=True))
        return h, z, prob/prob.sum(1, keepdims=True)

    def train(self, pairs, steps=3500):
        x = np.asarray([encode(q) for q, _ in pairs])
        y = np.asarray([VOCAB.index(t) for _, t in pairs])
        m = [np.zeros_like(a) for a in self.params]
        v = [np.zeros_like(a) for a in self.params]
        for step in range(1, steps+1):
            i = self.rng.integers(0, len(y), size=128)
            h, z, out = self.forward(x[i])
            out[np.arange(len(i)), y[i]] -= 1
            out /= len(i)
            dz = (out@self.params[4].T)*(1-z*z)
            dh = (dz@self.params[2].T)*(1-h*h)
            grad = [x[i].T@dh, dh.sum(0), h.T@dz, dz.sum(0), z.T@out, out.sum(0)]
            lr = .006 if step < .8*steps else .001
            for n, g in enumerate(grad):
                m[n] = .9*m[n]+.1*g
                v[n] = .999*v[n]+.001*g*g
                self.params[n] -= lr*(m[n]/(1-.9**step))/(np.sqrt(v[n]/(1-.999**step))+1e-8)
        return self

    def next_token(self, q):
        return VOCAB[int(self.forward(np.array([encode(q)]))[2].argmax())]

    def close(self):
        pass


INSTRUCTIONS = (
    "Compare UTC offsets at 12:00 UTC on January 15 and July 15 of the supplied year. "
    "The question 'same' asks whether they are equal and 'different' whether they differ. "
    "For a route select a two-letter token. First letter chooses January's source, "
    "second chooses July's. S costs 1, P costs 2. Remaining budget is 3. "
    "Independent success percentages are given in order Jan S, Jan P, Jul S, Jul P. "
    "Maximize the probability of receiving BOTH readings. "
    "For an answer use the retrieved [January, July] offset minutes. "
    "Return a single token from choices."
)


class External:
    """Opt-in local executable, no shell. Clients must reset context on every request."""
    def __init__(self, path):
        self.process = subprocess.Popen([path], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                        text=True, bufsize=1)
        self.usage = Counter()

    def next_token(self, request):
        packet = dict(instruction=INSTRUCTIONS, **request)
        self.process.stdin.write(json.dumps(packet)+'\n')
        self.process.stdin.flush()
        reply = json.loads(self.process.stdout.readline())
        if reply['token'] not in request['choices']:
            raise ValueError('invalid engine output')
        self.usage['calls'] += 1
        for key in ('input_tokens', 'output_tokens'):
            if key in reply:
                self.usage[key] += int(reply[key])
                self.usage[key+'_reports'] += 1
        return reply['token']

    def close(self):
        self.process.stdin.close()
        self.process.wait(timeout=15)
        self.process.stdout.close()

