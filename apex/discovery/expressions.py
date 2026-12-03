"""Bounded symbolic grammar with explicit operators; no eval or generated code."""
from dataclasses import dataclass
import random
import numpy as np


@dataclass(frozen=True)
class Expr:
    op: str
    args: tuple = ()
    index: int = -1

    @property
    def size(self):
        return 1 + sum(a.size for a in self.args)

    def text(self, names):
        if self.op == "x":
            return names[self.index]
        return self.op + "(" + ",".join(a.text(names) for a in self.args) + ")"

    def json(self):
        if self.op == "x":
            return {"op": "x", "index": self.index}
        return {"op": self.op, "args": [a.json() for a in self.args]}

    @classmethod
    def from_json(cls, obj):
        op = obj["op"]
        arity = {"x": 0, "sq": 1, "tanh": 1, "slog": 1,
                 "add": 2, "sub": 2, "mul": 2, "div1p": 2}
        if op not in arity or len(obj.get("args", [])) != arity[op]:
            raise ValueError("Unsupported expression or arity")
        if op == "x":
            if not isinstance(obj.get("index"), int) or obj["index"] < 0:
                raise ValueError("Invalid feature index")
            return cls("x", index=obj["index"])
        e = cls(op, tuple(cls.from_json(a) for a in obj["args"]))
        if e.size > 9:
            raise ValueError("Expression exceeds nine nodes")
        return e

    def compute(self, X, cache=None):
        if cache is None:
            cache = {}
        if self in cache:
            return cache[self]
        if self.op == "x":
            z = X[:, self.index]
        else:
            a = self.args[0].compute(X, cache)
            if self.op == "sq": z = a * a
            elif self.op == "slog": z = np.sign(a) * np.log1p(np.abs(a))
            elif self.op == "tanh": z = np.tanh(a)
            else:
                b = self.args[1].compute(X, cache)
                if self.op == "add": z = a + b
                elif self.op == "sub": z = a - b
                elif self.op == "mul": z = a * b
                elif self.op == "div1p": z = a / (1.0 + np.abs(b))
                else: raise ValueError(self.op)
        # Fixed numerical protection, independent of future observations.
        z = np.clip(z, -1e6, 1e6)
        cache[self] = z
        return z


def binary(op, a, b):
    if op in ("add", "mul") and repr(a) > repr(b):
        a, b = b, a
    return Expr(op, (a, b))


def generate(n_features, budget=4096, seed=20261202):
    if n_features < 1 or budget < n_features:
        raise ValueError("Budget must cover all features")
    seen, candidates = set(), []
    def add(e):
        if e not in seen and len(candidates) < budget:
            candidates.append(e); seen.add(e)
    leaves = [Expr("x", index=i) for i in range(n_features)]
    for a in leaves:
        add(a)
        for op in ("sq", "slog", "tanh"):
            add(Expr(op, (a,)))
    for i, a in enumerate(leaves):
        for b in leaves[i + 1:]:
            for op in ("mul", "add", "sub", "div1p"):
                add(binary(op, a, b))
    rng = random.Random(seed)
    atoms = leaves + [Expr(op, (a,)) for a in leaves for op in ("sq", "slog", "tanh")]
    attempts = 0
    while len(candidates) < budget:
        a, b = rng.choice(atoms), rng.choice(atoms)
        e = binary(rng.choice(("mul", "add", "sub", "div1p")), a, b)
        if rng.random() < .35:
            e = binary(rng.choice(("mul", "add", "sub", "div1p")), e, rng.choice(atoms))
        if e.size <= 9: add(e)
        attempts += 1
        if attempts > budget * 100:
            raise ValueError("Budget exceeds supported grammar diversity")
    return candidates
