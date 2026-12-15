"""Promotion, rollback, checkpoints, memory and tool use for the V8 research organism. Default is deny.
A discovery is promoted only if: an approved permit exists, the independent evaluator signed a passing verdict over the
exact policy and evidence, no evaluator signed a contrary verdict, and the parent is the current head of the lineage."""
import json, os, subprocess, tempfile
from runner import *
TOOLS = {'python': ['python3', '-I']}                   # allow-list: anything else is refused
class Evaluator:
    """Holds its own key and test tasks. It computes the verdict itself; it never accepts one from a proposer."""
    def __init__(self, name): self.name = name; self.k = Ed25519PrivateKey.generate(); self.pub = self.k.public_key().public_bytes(Encoding.Raw, PublicFormat.Raw).hex()
    def judge(self, policy, parent, cand, inc, n, min_gain=.03):
        r = admit(cand, inc, n, min_gain); b = dict(policy=H(canon(policy)), parent=parent, evidence=H(canon([cand, inc])), admitted=r['admitted'], gain=r['gain'], evaluator=self.pub); return dict(b, sig=self.k.sign(canon(b)).hex())
class Lineage:
    def __init__(self, ledger, evaluators, proposers=()):
        self.L, self.ev, self.prop = ledger, frozenset(evaluators), frozenset(proposers)
        if self.ev & self.prop: raise Refused('a proposer cannot also be an evaluator')
    def _valid(self, v):
        if v['evaluator'] not in self.ev: raise Refused('verdict is not from a registered evaluator')
        try: Ed25519PublicKey.from_public_bytes(bytes.fromhex(v['evaluator'])).verify(bytes.fromhex(v['sig']), canon({k: x for k, x in v.items() if k != 'sig'}))
        except (InvalidSignature, ValueError): raise Refused('verdict signature is invalid')
    def head(self):
        self.L.verify(); h = None
        for e in self.L.entries():
            if e['kind'] in ('GENESIS', 'PROMOTED', 'ROLLED_BACK'): h = e['body']['policy_hash']
        return h
    def stored(self, ph):
        for e in self.L.entries():
            if e['kind'] in ('GENESIS', 'PROMOTED') and e['body']['policy_hash'] == ph:
                if H(canon(e['body']['policy'])) != ph: raise Refused('stored policy does not match its hash')
                return e['body']['policy']
        raise Refused('policy was never promoted')
    def genesis(self, policy):
        if self.head(): raise Refused('lineage already has a first generation')
        self.L.append('GENESIS', dict(policy=policy, policy_hash=H(canon(policy))))
    def promote(self, policy, verdicts, authorised):
        if not authorised: raise Refused('no authorization')
        if not verdicts: raise Refused('no independent verdict')
        ph = H(canon(policy))
        for v in verdicts:
            self._valid(v)
            if v['policy'] != ph: raise Refused('verdict is for a different policy')
            if v['parent'] != self.head(): raise Refused('parent is not the current head of the lineage')
        if len({v['admitted'] for v in verdicts}) > 1: raise Refused('evaluators disagree: kept for a person to decide')
        if not verdicts[0]['admitted']: self.L.append('REJECTED', dict(policy_hash=ph, verdicts=verdicts)); raise Refused('evaluator rejected the discovery')
        self.L.append('PROMOTED', dict(policy=policy, policy_hash=ph, parent=self.head(), verdicts=verdicts)); return ph
    def rollback(self, ph, why):
        p = self.stored(ph); self.L.append('ROLLED_BACK', dict(policy_hash=ph, why=why))
        if self.head() != ph: raise Refused('rollback did not take effect')
        return p
def save_checkpoint(path, state):
    t = path + '.part'; b = canon(state)
    with open(t, 'wb') as f: f.write(H(b).encode() + b'\n' + b); f.flush(); os.fsync(f.fileno())
    os.replace(t, path)
def load_checkpoint(path):
    h, _, b = open(path, 'rb').read().partition(b'\n')
    if H(b).encode() != h: raise Refused('checkpoint is damaged')
    return json.loads(b)
def recall(entries, ledger):
    """Returns only memories whose hash is in the verified ledger."""
    ledger.verify(); known = {e['body']['h'] for e in ledger.entries() if e['kind'] == 'MEMORY'}; bad = [m for m in entries if H(canon(m)) not in known]
    if bad: raise Refused(f'{len(bad)} memories are not in the ledger')
    return entries
def run_tool(tool, args, authorised, timeout=20):
    """Runs an allow-listed tool in its own network namespace: no interface is up, so nothing can be sent."""
    if not authorised: raise Refused('no authorization')
    if tool not in TOOLS: raise Refused(f'{tool} is not on the allow-list')
    try: r = subprocess.run(['unshare', '-n', *TOOLS[tool], *args], capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired: raise Refused('tool exceeded its time limit and was stopped')
    if r.returncode: raise Refused('tool failed: ' + (r.stderr.strip().splitlines() or ['?'])[-1])
    return r.stdout
