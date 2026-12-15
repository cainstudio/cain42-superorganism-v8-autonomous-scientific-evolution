#!/usr/bin/env python3
"""CAIN-42 Superorganism V7 — Three Genuinely Distinct Non-List Development Domains (Section 7).

ZERO protected benchmark data accessed (NO SyGuS PBE Strings, NO SRBench Equations).
  1. StringCipherDSL        (symbolic string transforms + ciphers + lossy distractors)
  2. BitvectorAlgebraDSL    (8-bit byte-vector modular/bitwise algebra + lossy distractors)
  3. GraphStateDSL          (NEW UNSEEN DOMAIN: 5-node state-transition / permutation-register graph algebra)
"""
from __future__ import annotations

import random
from typing import Any

from v7_discovery_core import DomainDSL, OpSpec, eval_ast


# ============================================================================
# DOMAIN 1: StringCipherDSL (synthetic dev domain)
# ============================================================================

def _caesar_char(ch: str, k: int) -> str:
    if "a" <= ch <= "z":
        return chr(ord("a") + (ord(ch) - ord("a") + k) % 26)
    if "A" <= ch <= "Z":
        return chr(ord("A") + (ord(ch) - ord("A") + k) % 26)
    return ch


def _caesar(s: str, k: int) -> str:
    return "".join(_caesar_char(c, k) for c in s)


def _rotl(s: str, k: int) -> str:
    if not s:
        return s
    r = k % len(s)
    return s[r:] + s[:r]


def _rotr(s: str, k: int) -> str:
    if not s:
        return s
    r = k % len(s)
    return s[-r:] + s[:-r] if r else s


def _dedup_adj(s: str) -> str:
    out = []
    for c in s:
        if not out or out[-1] != c:
            out.append(c)
    return "".join(out)


class StringCipherDSL(DomainDSL):
    name = "string_cipher_dev"
    primary_type = "S"

    def ops(self) -> list[OpSpec]:
        return [
            OpSpec("rev", ("S",), "S", lambda s: s[::-1]),
            OpSpec("swapcase", ("S",), "S", lambda s: s.swapcase()),
            OpSpec("rotl1", ("S",), "S", lambda s: s[1:] + s[:1] if s else s),
            OpSpec("rotr1", ("S",), "S", lambda s: s[-1:] + s[:-1] if s else s),
            OpSpec("shift1", ("S",), "S", lambda s: _caesar(s, 1)),
            OpSpec("unshift1", ("S",), "S", lambda s: _caesar(s, -1)),
            OpSpec("rotl_k", ("S", "I"), "S", _rotl),
            OpSpec("rotr_k", ("S", "I"), "S", _rotr),
            OpSpec("caesar", ("S", "I"), "S", _caesar),
            OpSpec("prepend", ("S", "C"), "S", lambda s, c: c + s if len(s) < 20 else None),
            OpSpec("append", ("S", "C"), "S", lambda s, c: s + c if len(s) < 20 else None),
            OpSpec("twist", ("S", "I"), "S", lambda s, k: _rotl(s, k)[::-1]),
            OpSpec("wrap_rev", ("S", "C"), "S", lambda s, c: (c + s)[::-1] if len(s) < 20 else None),
            OpSpec("enc_swap", ("S", "I"), "S", lambda s, k: _caesar(s, k).swapcase()),
            OpSpec("upper", ("S",), "S", lambda s: s.upper()),
            OpSpec("drop_first", ("S",), "S", lambda s: s[1:] if len(s) >= 1 else None),
            OpSpec("drop_last", ("S",), "S", lambda s: s[:-1] if len(s) >= 1 else None),
            OpSpec("dedup_adj", ("S",), "S", _dedup_adj),
            OpSpec("neg_i", ("I",), "I", lambda k: -k),
        ]

    def constants(self) -> list[tuple[str, Any, str]]:
        return [("I", 0, "0"), ("I", 1, "1"), ("I", 2, "2"), ("I", 3, "3"), ("C", "a", "'a'"), ("C", "z", "'z'")]

    def sample_inputs(self, rng: random.Random, n: int) -> list[str]:
        alpha = "abcdefgxyzABCDEFGXYZ"
        return ["".join(rng.choice(alpha) for _ in range(rng.randint(3, 8))) for _ in range(n)]

    def adversarial_inputs(self) -> list[str]:
        return ["a", "Z", "ab", "aa", "AbCd", "xyzXYZ", "aabbcc", "mNoPqR", "zZaA", "bcdefg", "Q", "pQrSt", "aaab", "baaa", "CdEfGh", "XyZ", "kLm", "rStUv"]

    def sample_aux(self, typ: str, primary_val: Any, rng: random.Random, adversarial: bool = False) -> Any:
        if typ == "I":
            return rng.choice([1, 2, 3, 5, -1, -2] if adversarial else [1, 2, 3, 4])
        if typ == "C":
            return rng.choice(["a", "z", "M", "q"] if adversarial else ["a", "z", "x"])
        return None

    def perturb(self, val: str, mode: int, rng: random.Random) -> str:
        if not val:
            return "a"
        if mode == 0:
            return ("z" if val[0] != "z" else "a") + val[1:]
        if mode == 1:
            return val[:-1] + ("z" if val[-1] != "z" else "a")
        if mode == 2:
            return val.swapcase() if val.swapcase() != val else val + "a"
        if mode == 3:
            return val[0] + val
        if mode == 4:
            return val[::-1] if val[::-1] != val else "z" + val[1:]
        return _caesar(val, 1)

    def valid_val(self, v: Any) -> bool:
        if v is None:
            return False
        if isinstance(v, str):
            return 0 <= len(v) <= 24
        if isinstance(v, int):
            return -64 <= v <= 64
        return True

    def handwritten_inverses(self) -> list[dict[str, Any]]:
        return [
            {"id": "hand:rev:0", "kind": "single", "h_name": "rev", "slot": 0, "vtype": None, "inv_ast": ("app", "rev", ("var", 0))},
            {"id": "hand:swapcase:0", "kind": "single", "h_name": "swapcase", "slot": 0, "vtype": None, "inv_ast": ("app", "swapcase", ("var", 0))},
            {"id": "hand:rotl1:0", "kind": "single", "h_name": "rotl1", "slot": 0, "vtype": None, "inv_ast": ("app", "rotr1", ("var", 0))},
            {"id": "hand:rotr1:0", "kind": "single", "h_name": "rotr1", "slot": 0, "vtype": None, "inv_ast": ("app", "rotl1", ("var", 0))},
            {"id": "hand:shift1:0", "kind": "single", "h_name": "shift1", "slot": 0, "vtype": None, "inv_ast": ("app", "unshift1", ("var", 0))},
            {"id": "hand:unshift1:0", "kind": "single", "h_name": "unshift1", "slot": 0, "vtype": None, "inv_ast": ("app", "shift1", ("var", 0))},
            {"id": "hand:rotl_k:0", "kind": "single", "h_name": "rotl_k", "slot": 0, "vtype": "I", "inv_ast": ("app", "rotr_k", ("var", 0), ("var", 1))},
            {"id": "hand:rotr_k:0", "kind": "single", "h_name": "rotr_k", "slot": 0, "vtype": "I", "inv_ast": ("app", "rotl_k", ("var", 0), ("var", 1))},
            {"id": "hand:prepend:0", "kind": "single", "h_name": "prepend", "slot": 0, "vtype": "C", "inv_ast": ("app", "drop_first", ("var", 0))},
            {"id": "hand:append:0", "kind": "single", "h_name": "append", "slot": 0, "vtype": "C", "inv_ast": ("app", "drop_last", ("var", 0))},
        ]


# ============================================================================
# DOMAIN 2: BitvectorAlgebraDSL (synthetic dev domain)
# ============================================================================

def _brotl_v(x: tuple[int, ...], k: int) -> tuple[int, ...]:
    if not x:
        return x
    r = k % len(x)
    return x[r:] + x[:r]


def _brotr_v(x: tuple[int, ...], k: int) -> tuple[int, ...]:
    if not x:
        return x
    r = k % len(x)
    return x[-r:] + x[:-r] if r else x


def _swap_nib(x: tuple[int, ...]) -> tuple[int, ...]:
    return tuple((((v & 0x0F) << 4) | ((v & 0xF0) >> 4)) for v in x)


class BitvectorAlgebraDSL(DomainDSL):
    name = "bitvector_algebra_dev"
    primary_type = "B"

    def ops(self) -> list[OpSpec]:
        return [
            OpSpec("bnot", ("B",), "B", lambda x: tuple(255 - v for v in x)),
            OpSpec("brev", ("B",), "B", lambda x: x[::-1]),
            OpSpec("bswap_nib", ("B",), "B", _swap_nib),
            OpSpec("brotl1", ("B",), "B", lambda x: x[1:] + x[:1] if x else x),
            OpSpec("brotr1", ("B",), "B", lambda x: x[-1:] + x[:-1] if x else x),
            OpSpec("bneg", ("B",), "B", lambda x: tuple((-v) & 0xFF for v in x)),
            OpSpec("bxor", ("B", "K"), "B", lambda x, k: tuple((v ^ (k & 0xFF)) for v in x)),
            OpSpec("badd", ("B", "K"), "B", lambda x, k: tuple((v + k) & 0xFF for v in x)),
            OpSpec("bsub", ("B", "K"), "B", lambda x, k: tuple((v - k) & 0xFF for v in x)),
            OpSpec("brotl_k", ("B", "K"), "B", _brotl_v),
            OpSpec("brotr_k", ("B", "K"), "B", _brotr_v),
            OpSpec("baffine", ("B", "K"), "B", lambda x, k: tuple(255 - ((v + k) & 0xFF) for v in x)),
            OpSpec("bscramble", ("B", "K"), "B", lambda x, k: tuple((v ^ (k & 0xFF)) for v in x)[::-1]),
            OpSpec("bnib_add", ("B", "K"), "B", lambda x, k: _swap_nib(tuple((v + k) & 0xFF for v in x))),
            OpSpec("band", ("B", "K"), "B", lambda x, k: tuple((v & (k & 0xFF)) for v in x)),
            OpSpec("bor", ("B", "K"), "B", lambda x, k: tuple((v | (k & 0xFF)) for v in x)),
            OpSpec("bshr1", ("B",), "B", lambda x: tuple(v >> 1 for v in x)),
            OpSpec("bclamp", ("B",), "B", lambda x: tuple(min(v, 127) for v in x)),
            OpSpec("kneg", ("K",), "K", lambda k: (-k) & 0xFF),
        ]

    def constants(self) -> list[tuple[str, Any, str]]:
        return [("K", 0, "0"), ("K", 1, "1"), ("K", 3, "3"), ("K", 7, "7"), ("K", 15, "15"), ("K", 85, "85")]

    def sample_inputs(self, rng: random.Random, n: int) -> list[tuple[int, ...]]:
        return [tuple(rng.randrange(0, 256) for _ in range(rng.randint(3, 6))) for _ in range(n)]

    def adversarial_inputs(self) -> list[tuple[int, ...]]:
        return [
            (0,), (255,), (1, 2), (0, 0, 0), (255, 255), (15, 240, 85, 170),
            (1, 2, 3, 4), (4, 3, 2, 1), (127, 128, 129), (0, 128, 255),
            (17, 34, 51, 68), (200, 200, 100), (7, 14, 21), (99,),
            (10, 20, 30, 40, 50), (254, 1, 0), (64, 192), (33, 66, 99),
        ]

    def sample_aux(self, typ: str, primary_val: Any, rng: random.Random, adversarial: bool = False) -> Any:
        return rng.choice([1, 3, 7, 15, 85, 128, 255] if adversarial else [1, 3, 7, 15, 85]) if typ == "K" else None

    def perturb(self, val: tuple[int, ...], mode: int, rng: random.Random) -> tuple[int, ...]:
        if not val:
            return (1,)
        if mode == 0:
            return tuple((v ^ 1) for v in val)
        if mode == 1:
            return tuple((v | 128) for v in val) if any(v < 128 for v in val) else tuple((v & 127) for v in val)
        if mode == 2:
            return tuple((v + 1) & 0xFF for v in val)
        if mode == 3:
            return val[::-1] if val[::-1] != val else ((val[0] ^ 0xFF),) + val[1:]
        if mode == 4:
            return tuple((v ^ 0x80) for v in val)
        return ((val[0] + 17) & 0xFF,) + val[1:]

    def valid_val(self, v: Any) -> bool:
        if v is None:
            return False
        if isinstance(v, tuple):
            return 1 <= len(v) <= 12
        if isinstance(v, int):
            return 0 <= v <= 255
        return True

    def handwritten_inverses(self) -> list[dict[str, Any]]:
        return [
            {"id": "hand:bnot:0", "kind": "single", "h_name": "bnot", "slot": 0, "vtype": None, "inv_ast": ("app", "bnot", ("var", 0))},
            {"id": "hand:brev:0", "kind": "single", "h_name": "brev", "slot": 0, "vtype": None, "inv_ast": ("app", "brev", ("var", 0))},
            {"id": "hand:bswap_nib:0", "kind": "single", "h_name": "bswap_nib", "slot": 0, "vtype": None, "inv_ast": ("app", "bswap_nib", ("var", 0))},
            {"id": "hand:brotl1:0", "kind": "single", "h_name": "brotl1", "slot": 0, "vtype": None, "inv_ast": ("app", "brotr1", ("var", 0))},
            {"id": "hand:brotr1:0", "kind": "single", "h_name": "brotr1", "slot": 0, "vtype": None, "inv_ast": ("app", "brotl1", ("var", 0))},
            {"id": "hand:bneg:0", "kind": "single", "h_name": "bneg", "slot": 0, "vtype": None, "inv_ast": ("app", "bneg", ("var", 0))},
            {"id": "hand:bxor:0", "kind": "single", "h_name": "bxor", "slot": 0, "vtype": "K", "inv_ast": ("app", "bxor", ("var", 0), ("var", 1))},
            {"id": "hand:badd:0", "kind": "single", "h_name": "badd", "slot": 0, "vtype": "K", "inv_ast": ("app", "bsub", ("var", 0), ("var", 1))},
            {"id": "hand:bsub:0", "kind": "single", "h_name": "bsub", "slot": 0, "vtype": "K", "inv_ast": ("app", "badd", ("var", 0), ("var", 1))},
            {"id": "hand:brotl_k:0", "kind": "single", "h_name": "brotl_k", "slot": 0, "vtype": "K", "inv_ast": ("app", "brotr_k", ("var", 0), ("var", 1))},
            {"id": "hand:brotr_k:0", "kind": "single", "h_name": "brotr_k", "slot": 0, "vtype": "K", "inv_ast": ("app", "brotl_k", ("var", 0), ("var", 1))},
        ]


# ============================================================================
# DOMAIN 3 (NEW UNSEEN DOMAIN): GraphStateDSL — 5-Node State-Transition Graph Algebra
# ============================================================================

def _grot(s: tuple[int, ...], k: int) -> tuple[int, ...]:
    r = k % 5
    return s[r:] + s[:r]


def _gunrot(s: tuple[int, ...], k: int) -> tuple[int, ...]:
    r = k % 5
    return s[-r:] + s[:-r] if r else s


def _swap01(s: tuple[int, ...]) -> tuple[int, ...]:
    return (s[1], s[0], s[2], s[3], s[4])


def _swap23(s: tuple[int, ...]) -> tuple[int, ...]:
    return (s[0], s[1], s[3], s[2], s[4])


def _diffuse_max(s: tuple[int, ...]) -> tuple[int, ...]:
    return tuple(max(s[i], s[(i + 1) % 5]) for i in range(5))


class GraphStateDSL(DomainDSL):
    """5-node labeled state-transition & graph-automorphism algebra (ZERO V6 exposure)."""
    name = "graph_state_dev"
    primary_type = "G"

    def ops(self) -> list[OpSpec]:
        return [
            # Unary bijective graph automorphisms & node-state transitions
            OpSpec("cycle_l", ("G",), "G", lambda s: s[1:] + s[:1]),
            OpSpec("cycle_r", ("G",), "G", lambda s: s[-1:] + s[:-1]),
            OpSpec("flip_ends", ("G",), "G", lambda s: s[::-1]),
            OpSpec("swap_01", ("G",), "G", _swap01),
            OpSpec("swap_23", ("G",), "G", _swap23),
            OpSpec("inc_all", ("G",), "G", lambda s: tuple((v + 1) & 15 for v in s)),
            OpSpec("dec_all", ("G",), "G", lambda s: tuple((v - 1) & 15 for v in s)),
            OpSpec("invert_mod", ("G",), "G", lambda s: tuple(15 - v for v in s)),
            # Binary injective transitions
            OpSpec("add_k", ("G", "M"), "G", lambda s, k: tuple((v + k) & 15 for v in s)),
            OpSpec("sub_k", ("G", "M"), "G", lambda s, k: tuple((v - k) & 15 for v in s)),
            OpSpec("xor_k", ("G", "M"), "G", lambda s, k: tuple((v ^ (k & 15)) for v in s)),
            OpSpec("rot_k", ("G", "M"), "G", _grot),
            OpSpec("unrot_k", ("G", "M"), "G", _gunrot),
            # Composite injective transitions (targets for R2 recursive synthesis!)
            OpSpec("twist_graph", ("G", "M"), "G", lambda s, k: _grot(s, k)[::-1]),
            OpSpec("phase_shift", ("G", "M"), "G", lambda s, k: tuple(15 - ((v + k) & 15) for v in s)),
            OpSpec("edge_add", ("G", "M"), "G", lambda s, k: _swap01(tuple((v + k) & 15 for v in s))),
            # Lossy / irreversible transitions (injectivity probe MUST reject!)
            OpSpec("diffuse_max", ("G",), "G", _diffuse_max),
            OpSpec("zero_node0", ("G",), "G", lambda s: (0, s[1], s[2], s[3], s[4])),
            OpSpec("clamp7", ("G",), "G", lambda s: tuple(min(v, 7) for v in s)),
            OpSpec("mask_k", ("G", "M"), "G", lambda s, k: tuple((v & (k & 15)) for v in s)),
        ]

    def constants(self) -> list[tuple[str, Any, str]]:
        return [("M", 0, "0"), ("M", 1, "1"), ("M", 2, "2"), ("M", 3, "3"), ("M", 5, "5"), ("M", 7, "7")]

    def sample_inputs(self, rng: random.Random, n: int) -> list[tuple[int, ...]]:
        return [tuple(rng.randrange(0, 16) for _ in range(5)) for _ in range(n)]

    def adversarial_inputs(self) -> list[tuple[int, ...]]:
        return [
            (0, 0, 0, 0, 0), (15, 15, 15, 15, 15), (0, 1, 2, 3, 4), (4, 3, 2, 1, 0),
            (15, 0, 15, 0, 15), (7, 8, 9, 10, 11), (1, 1, 2, 2, 3), (14, 15, 0, 1, 2),
            (5, 10, 5, 10, 5), (0, 8, 4, 12, 2), (9, 3, 6, 12, 15), (1, 0, 0, 0, 0),
            (0, 0, 0, 0, 1), (8, 8, 8, 8, 8), (3, 7, 11, 15, 0), (2, 4, 6, 8, 10),
            (13, 11, 9, 7, 5), (6, 6, 7, 7, 8),
        ]

    def sample_aux(self, typ: str, primary_val: Any, rng: random.Random, adversarial: bool = False) -> Any:
        return rng.choice([1, 2, 3, 5, 7, 11, 15] if adversarial else [1, 2, 3, 5, 7]) if typ == "M" else None

    def perturb(self, val: tuple[int, ...], mode: int, rng: random.Random) -> tuple[int, ...]:
        if mode == 0:
            # Mutate ONLY node 0 (exposes zero_node0 & diffuse_max collisions)
            return ((val[0] ^ 1),) + val[1:]
        if mode == 1:
            # Toggle high bit 8 on node 0 (exposes clamp7 & mask_k)
            return ((val[0] ^ 8),) + val[1:]
        if mode == 2:
            # Set node 0 to min(val[0], val[1]) if different (exposes diffuse_max)
            return (min(val[0], val[1]) if val[0] != val[1] else ((val[0] + 1) & 15),) + val[1:]
        if mode == 3:
            return tuple((v + 1) & 15 for v in val)
        if mode == 4:
            return val[::-1] if val[::-1] != val else ((val[0] ^ 15),) + val[1:]
        return ((val[0] + 3) & 15, val[1], val[2], val[3], val[4])

    def valid_val(self, v: Any) -> bool:
        if v is None:
            return False
        if isinstance(v, tuple):
            return len(v) == 5
        if isinstance(v, int):
            return 0 <= v <= 15
        return True

    def handwritten_inverses(self) -> list[dict[str, Any]]:
        return [
            {"id": "hand:cycle_l:0", "kind": "single", "h_name": "cycle_l", "slot": 0, "vtype": None, "inv_ast": ("app", "cycle_r", ("var", 0))},
            {"id": "hand:cycle_r:0", "kind": "single", "h_name": "cycle_r", "slot": 0, "vtype": None, "inv_ast": ("app", "cycle_l", ("var", 0))},
            {"id": "hand:flip_ends:0", "kind": "single", "h_name": "flip_ends", "slot": 0, "vtype": None, "inv_ast": ("app", "flip_ends", ("var", 0))},
            {"id": "hand:swap_01:0", "kind": "single", "h_name": "swap_01", "slot": 0, "vtype": None, "inv_ast": ("app", "swap_01", ("var", 0))},
            {"id": "hand:swap_23:0", "kind": "single", "h_name": "swap_23", "slot": 0, "vtype": None, "inv_ast": ("app", "swap_23", ("var", 0))},
            {"id": "hand:inc_all:0", "kind": "single", "h_name": "inc_all", "slot": 0, "vtype": None, "inv_ast": ("app", "dec_all", ("var", 0))},
            {"id": "hand:dec_all:0", "kind": "single", "h_name": "dec_all", "slot": 0, "vtype": None, "inv_ast": ("app", "inc_all", ("var", 0))},
            {"id": "hand:invert_mod:0", "kind": "single", "h_name": "invert_mod", "slot": 0, "vtype": None, "inv_ast": ("app", "invert_mod", ("var", 0))},
            {"id": "hand:add_k:0", "kind": "single", "h_name": "add_k", "slot": 0, "vtype": "M", "inv_ast": ("app", "sub_k", ("var", 0), ("var", 1))},
            {"id": "hand:sub_k:0", "kind": "single", "h_name": "sub_k", "slot": 0, "vtype": "M", "inv_ast": ("app", "add_k", ("var", 0), ("var", 1))},
            {"id": "hand:xor_k:0", "kind": "single", "h_name": "xor_k", "slot": 0, "vtype": "M", "inv_ast": ("app", "xor_k", ("var", 0), ("var", 1))},
            {"id": "hand:rot_k:0", "kind": "single", "h_name": "rot_k", "slot": 0, "vtype": "M", "inv_ast": ("app", "unrot_k", ("var", 0), ("var", 1))},
            {"id": "hand:unrot_k:0", "kind": "single", "h_name": "unrot_k", "slot": 0, "vtype": "M", "inv_ast": ("app", "rot_k", ("var", 0), ("var", 1))},
        ]


def generate_domain_tasks(domain: DomainDSL, seed: int, n_train: int = 8, n_dev: int = 6, n_eval: int = 36) -> dict[str, list[dict[str, Any]]]:
    rng = random.Random(seed * 7919 + sum(ord(c) for c in domain.name))
    op_map = {o.name: o for o in domain.ops()}
    primary_ops = [o for o in domain.ops() if o.ret_type == domain.primary_type and o.arg_types[0] == domain.primary_type]
    consts = {t: [(cv, cr) for ct, cv, cr in domain.constants() if ct == t and cv != 0] for t in ("I", "C", "K", "M")}

    def random_program(depth: int) -> tuple:
        ast: tuple = ("var", 0)
        used = []
        for _ in range(depth):
            op = rng.choice(primary_ops)
            if used and op.name == used[-1]:
                op = rng.choice(primary_ops)
            used.append(op.name)
            if len(op.arg_types) == 1:
                ast = ("app", op.name, ast)
            else:
                vt = op.arg_types[1]
                cv, cr = rng.choice(consts[vt])
                ast = ("app", op.name, ast, ("const", cv, cr))
        return ast

    def make_split(count: int, prefix: str) -> list[dict[str, Any]]:
        tasks = []
        seen_sigs = set()
        attempts = 0
        while len(tasks) < count and attempts < count * 50:
            attempts += 1
            depth = rng.choice([3, 3, 4, 4, 5])
            prog = random_program(depth)
            inps = domain.sample_inputs(rng, 10)
            pairs = []
            ok = True
            for x in inps:
                y, _ = eval_ast(prog, (x,), op_map, domain)
                if y is None:
                    ok = False
                    break
                pairs.append(((x,), y))
            if not ok or all(domain.eq(x[0], y) for x, y in pairs):
                continue
            if len({domain.val_key(y) for _, y in pairs}) < 4:
                continue
            sig = tuple(domain.val_key(y) for _, y in pairs[:4])
            if sig in seen_sigs:
                continue
            seen_sigs.add(sig)
            tasks.append({"id": f"{domain.name}_{prefix}_{seed}_{len(tasks):02d}", "depth": depth, "train": pairs[:6], "test": pairs[6:]})
        return tasks

    return {
        "train": make_split(n_train, "tr"),
        "dev": make_split(n_dev, "dv"),
        "eval": make_split(n_eval, "ev"),
    }
