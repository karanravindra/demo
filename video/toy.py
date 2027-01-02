"""A real 1-D run of the paper's recipe: Langevin chains, a drift toward data, and the direct path update.

Energy = weak bowl + 40 Gaussian bumps with learned heights. Identity features, drift with a Gaussian kernel.
Run `uv run python video/toy.py` to retrain; results are cached in video/toy.npz.
"""
import pathlib

import numpy as np

C = np.linspace(-3.4, 3.4, 40)
W = 0.22
S, T = 0.05, 0.1          # step size and temperature
MU, SD, P = (-1.3, 1.4), 0.24, 0.7
FILE = pathlib.Path(__file__).with_name("toy.npz")


def data(n, rng):
    left = rng.random(n) < P
    return np.where(left, MU[0], MU[1]) + SD * rng.standard_normal(n)


def phi(x):
    return np.exp(-(np.asarray(x)[..., None] - C) ** 2 / (2 * W * W))


def energy(w, x):
    return phi(x) @ w + 0.02 * np.asarray(x) ** 2


def dphi(x):
    return -phi(x) * (np.asarray(x)[..., None] - C) / (W * W)


def roll(w, x, n, rng):
    """All positions visited, shape (n+1, len(x))."""
    path = [x]
    for _ in range(n):
        x = x - S * np.clip(dphi(x) @ w + 0.04 * x, -12, 12) + np.sqrt(2 * S * T) * rng.standard_normal(x.shape)
        path.append(x)
    return np.array(path)


def drift(z, y, scales=(0.3, 1.5)):
    def pull(to, h, skip=False):
        d = to[None] - z[:, None]
        k = np.exp(-np.abs(d) / h)
        if skip:
            np.fill_diagonal(k, 0)
        return (k * d).sum(1) / (k.sum(1) + 1e-9)
    return sum(pull(y, h) - pull(z, h, True) for h in scales)


def train(horizons, iters=1500, lr=0.25, n=256, seed=0):
    rng = np.random.default_rng(seed)
    p = 1 / np.array(horizons, float)
    w, snaps, ema = np.zeros(len(C)), [], np.zeros(len(C))
    for i in range(iters):
        N = rng.choice(horizons, p=p / p.sum())
        path = roll(w, rng.standard_normal(n), N, rng)
        V = drift(path[-1], data(n, rng))
        g = 2 * S * np.einsum("n,knj->j", V, dphi(path[:-1])) / n
        w = w - lr * g
        ema = 0.98 * ema + 0.02 * w
        if i % 50 == 0:
            snaps.append(w.copy())
    return np.array(snaps + [ema])


def gap(x, rng):
    """Wasserstein-1 distance to the data."""
    return np.abs(np.sort(x) - np.sort(data(len(x), rng))).mean()


if __name__ == "__main__":
    out = {}
    # Short chains give weaker gradients, so the one-horizon run gets more and larger steps until it matches at step 8.
    for name, hs, kw in (("one", [8], dict(iters=6000, lr=1.0)), ("many", [8, 16, 32, 64, 96], {})):
        out[name] = train(hs, **kw)
        rng = np.random.default_rng(9)
        path = roll(out[name][-1], rng.standard_normal(4000), 400, rng)
        for k in (0, 4, 8, 16, 32, 64, 96, 200, 400):
            x = path[k]
            print(name, k, "W1 %.3f" % gap(x, rng), "left %.2f" % (x < 0).mean(),
                  "sd %.2f %.2f" % (x[x < 0].std(), x[x > 0].std()), "mu %.2f %.2f" % (x[x < 0].mean(), x[x > 0].mean()))
    np.savez(FILE, **out)
