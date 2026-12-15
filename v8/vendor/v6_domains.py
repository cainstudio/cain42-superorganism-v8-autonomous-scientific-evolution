#!/usr/bin/env python3
"""CAIN-42 Superorganism V6 — Two Genuinely Distinct Non-List Development Domains.

ZERO protected benchmark data accessed (NO SyGuS PBE Strings, NO SRBench Equations).
Both domains are 100% synthetic, deterministic, self-contained development domains for
testing G0 -> G1 -> G2 -> G3 recursive improvement and cold-start cross-domain transfer:
  1. StringCipherDSL (symbolic string transforms + ciphers + lossy distractors)
  2. BitvectorAlgebraDSL (8-bit byte-vector modular & bitwise algebra + lossy distractors)
"""
from __future__ import annotations

import random
from typing import Any

from v6_discovery_core import DomainDSL, OpSpec, eval_ast


# ============================================================================
# DOMAIN 1: Symbolic String / Cipher Transform DSL (synthetic dev domain)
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
            # Unary injective / bijective
            OpSpec("rev", ("S",), "S", lambda s: s[::-1]),
            OpSpec("swapcase", ("S",), "S", lambda s: s.swapcase()),
            OpSpec("rotl1", ("S",), "S", lambda s: s[1:] + s[:1] if s else s),
            OpSpec("rotr1", ("S",), "S", lambda s: s[-1:] + s[:-1] if s else s),
            OpSpec("shift1", ("S",), "S", lambda s: _caesar(s, 1)),
            OpSpec("unshift1", ("S",), "S", lambda s: _caesar(s, -1)),
            # Binary injective
            OpSpec("rotl_k", ("S", "I"), "S", _rotl),
            OpSpec("rotr_k", ("S", "I"), "S", _rotr),
            OpSpec("caesar", ("S", "I"), "S", _caesar),
            OpSpec("prepend", ("S", "C"), "S", lambda s, c: c + s if len(s) < 20 else None),
            OpSpec("append", ("S", "C"), "S", lambda s, c: s + c if len(s) < 20 else None),
            # Composite injective combiners (require 2-step or R2 bidirectional synthesis to invert!)
            OpSpec("twist", ("S", "I"), "S", lambda s, k: _rotl(s, k)[::-1]),
            OpSpec("wrap_rev", ("S", "C"), "S", lambda s, c: (c + s)[::-1] if len(s) < 20 else None),
            OpSpec("enc_swap", ("S", "I"), "S", lambda s, k: _caesar(s, k).swapcase()),
            # Lossy non-injective combiners (injectivity probe MUST reject!)
            OpSpec("upper", ("S",), "S", lambda s: s.upper()),
            OpSpec("drop_first", ("S",), "S", lambda s: s[1:] if len(s) >= 1 else None),
            OpSpec("drop_last", ("S",), "S", lambda s: s[:-1] if len(s) >= 1 else None),
            OpSpec("dedup_adj", ("S",), "S", _dedup_adj),
            # Scalar helper
            OpSpec("neg_i", ("I",), "I", lambda k: -k),
        ]

    def constants(self) -> list[tuple[str, Any, str]]:
        return [
            ("I", 0, "0"),
            ("I", 1, "1"),
            ("I", 2, "2"),
            ("I", 3, "3"),
            ("C", "a", "'a'"),
            ("C", "z", "'z'"),
        ]

    def sample_inputs(self, rng: random.Random, n: int) -> list[str]:
        alpha = "abcdefgxyzABCDEFGXYZ"
        out = []
        for _ in range(n):
            ln = rng.randint(3, 8)
            out.append("".join(rng.choice(alpha) for _ in range(ln)))
        return out

    def adversarial_inputs(self) -> list[str]:
        return [
            "a", "Z", "ab", "aa", "AbCd", "xyzXYZ", "aabbcc", "mNoPqR",
            "zZaA", "bcdefg", "Q", "pQrSt", "aaab", "baaa", "CdEfGh", "XyZ", "kLm", "rStUv",
        ]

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
            # Mutate ONLY the first character (exposes drop_first non-injectivity)
            ch = "z" if val[0] != "z" else "a"
            return ch + val[1:]
        if mode == 1:
            # Mutate ONLY the last character (exposes drop_last non-injectivity)
            ch = "z" if val[-1] != "z" else "a"
            return val[:-1] + ch
        if mode == 2:
            # Case-only perturbation (exposes upper/lower non-injectivity)
            return val.swapcase() if val.swapcase() != val else val + "a"
        if mode == 3:
            # Duplicate first character (exposes dedup_adj non-injectivity)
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
        """Strong human-authored single-step inverses (analog of B_HAND; no algebraic laws,
        no composite combiners' inverses, no 2-step macros)."""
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
# DOMAIN 2: 8-Bit Byte-Vector / Modular Algebra DSL (Cold-Start Dev Domain)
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
            # Unary bijective
            OpSpec("bnot", ("B",), "B", lambda x: tuple(255 - v for v in x)),
            OpSpec("brev", ("B",), "B", lambda x: x[::-1]),
            OpSpec("bswap_nib", ("B",), "B", _swap_nib),
            OpSpec("brotl1", ("B",), "B", lambda x: x[1:] + x[:1] if x else x),
            OpSpec("brotr1", ("B",), "B", lambda x: x[-1:] + x[:-1] if x else x),
            OpSpec("bneg", ("B",), "B", lambda x: tuple((-v) & 0xFF for v in x)),
            # Binary injective
            OpSpec("bxor", ("B", "K"), "B", lambda x, k: tuple((v ^ (k & 0xFF)) for v in x)),
            OpSpec("badd", ("B", "K"), "B", lambda x, k: tuple((v + k) & 0xFF for v in x)),
            OpSpec("bsub", ("B", "K"), "B", lambda x, k: tuple((v - k) & 0xFF for v in x)),
            OpSpec("brotl_k", ("B", "K"), "B", _brotl_v),
            OpSpec("brotr_k", ("B", "K"), "B", _brotr_v),
            # Composite injective combiners (targets for R2 recursive synthesis!)
            OpSpec("baffine", ("B", "K"), "B", lambda x, k: tuple(255 - ((v + k) & 0xFF) for v in x)),
            OpSpec("bscramble", ("B", "K"), "B", lambda x, k: tuple((v ^ (k & 0xFF)) for v in x)[::-1]),
            OpSpec("bnib_add", ("B", "K"), "B", lambda x, k: _swap_nib(tuple((v + k) & 0xFF for v in x))),
            # Lossy non-injective combiners (injectivity probe MUST reject!)
            OpSpec("band", ("B", "K"), "B", lambda x, k: tuple((v & (k & 0xFF)) for v in x)),
            OpSpec("bor", ("B", "K"), "B", lambda x, k: tuple((v | (k & 0xFF)) for v in x)),
            OpSpec("bshr1", ("B",), "B", lambda x: tuple(v >> 1 for v in x)),
            OpSpec("bclamp", ("B",), "B", lambda x: tuple(min(v, 127) for v in x)),
            # Scalar helper
            OpSpec("kneg", ("K",), "K", lambda k: (-k) & 0xFF),
        ]

    def constants(self) -> list[tuple[str, Any, str]]:
        return [
            ("K", 0, "0"),
            ("K", 1, "1"),
            ("K", 3, "3"),
            ("K", 7, "7"),
            ("K", 15, "15"),
            ("K", 85, "85"),
        ]

    def sample_inputs(self, rng: random.Random, n: int) -> list[tuple[int, ...]]:
        out = []
        for _ in range(n):
            ln = rng.randint(3, 6)
            out.append(tuple(rng.randrange(0, 256) for _ in range(ln)))
        return out

    def adversarial_inputs(self) -> list[tuple[int, ...]]:
        return [
            (0,), (255,), (1, 2), (0, 0, 0), (255, 255), (15, 240, 85, 170),
            (1, 2, 3, 4), (4, 3, 2, 1), (127, 128, 129), (0, 128, 255),
            (17, 34, 51, 68), (200, 200, 100), (7, 14, 21), (99,),
            (10, 20, 30, 40, 50), (254, 1, 0), (64, 192), (33, 66, 99),
        ]

    def sample_aux(self, typ: str, primary_val: Any, rng: random.Random, adversarial: bool = False) -> Any:
        if typ == "K":
            return rng.choice([1, 3, 7, 15, 85, 128, 255] if adversarial else [1, 3, 7, 15, 85])
        return None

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
        """Strong human-authored single-step inverses (analog of B_HAND; no algebraic laws,
        no composite combiners' inverses, no 2-step macros)."""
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


def generate_domain_tasks(domain: DomainDSL, seed: int, n_train: int = 12, n_dev: int = 6, n_eval: int = 24) -> dict[str, list[dict[str, Any]]]:
    """Deterministically generates depth-3 to depth-5 target programs with non-trivial
    compositions (including multi-step bijective chains and composite combiners) plus
    distinct train (6 ex) and test (4 ex) IO pairs per task."""
    rng = random.Random(seed * 7919 + sum(ord(c) for c in domain.name))
    op_map = {o.name: o for o in domain.ops()}
    primary_ops = [o for o in domain.ops() if o.ret_type == domain.primary_type and o.arg_types[0] == domain.primary_type]
    consts = {t: [(cv, cr) for ct, cv, cr in domain.constants() if ct == t and cv != 0] for t in ("I", "C", "K")}

    def random_program(depth: int) -> tuple:
        ast: tuple = ("var", 0)
        used = []
        for _ in range(depth):
            # Avoid immediate trivial cancellations so targets are genuinely depth-d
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
        while len(tasks) < count and attempts < count * 40:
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
            if not ok:
                continue
            # Require non-identity and non-constant behavior
            if all(domain.eq(x[0], y) for x, y in pairs):
                continue
            if len({domain.val_key(y) for _, y in pairs}) < 4:
                continue
            sig = tuple(domain.val_key(y) for _, y in pairs[:4])
            if sig in seen_sigs:
                continue
            seen_sigs.add(sig)
            tasks.append({
                "id": f"{domain.name}_{prefix}_{seed}_{len(tasks):02d}",
                "depth": depth,
                "train": pairs[:6],
                "test": pairs[6:],
            })
        return tasks

    return {
        "train": make_split(n_train, "tr"),
        "dev": make_split(n_dev, "dv"),
        "eval": make_split(n_eval, "ev"),
    }
