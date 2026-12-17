"""Height experience, an extension of the Ene pilot. Python 3.11+, numpy, BioAI.
One projection may be isolated during a probe. No target is clamped in a probe.
All integer event times are in model milliseconds, relative to their own trial.
"""

from pathlib import Path
import numpy as np
import ene

HERE = Path(__file__).resolve().parent
RESULTS = HERE.parent / "results"
M = 20
V = np.linspace(0, 1, M)
Q = np.geomspace(1, 10, M)
DT = 0.001  # seconds per tick
READ, RATE, DECAY, THRESH = 18, 0.002, 0.5 * DT, 0.13
MODES = (
    "body",
    "none",
    "wrong",
    "sync",
    "mirror",
    "shuffled",
    "low",
    "high",
    "fixed",
    "direct",
    "shuffled_stress",
)
SEEDS = tuple(range(2801, 2811))
K = 3000
LIFT_LEVELS = np.arange(1, 21) / 20


def average_ranks(x):
    """Assign the mean ordinal rank to ties."""
    vals, inv, counts = np.unique(x, return_inverse=True, return_counts=True)
    return (np.cumsum(counts) - 0.5 * (counts - 1))[inv]


# V and Q are explicitly coded, they do not emerge from raw images or words.
def tuning(values, is_q=False):
    a = np.asarray(values)[..., None]
    return np.exp(-0.5 * ((np.log(Q / a) / 0.15) if is_q else ((V - a) / 0.08)) ** 2)


def bursts(rng, values, n, duration, is_q=False):
    """Fixed spike count on both sides to avoid unequal input budgets.
    Conditional on level, spike locations follow the specified tuning curves.
    Unique times within a sample exclude duplicate spikes at the same tick.
    """
    prob = tuning(values, is_q)
    cmf = np.cumsum(prob, axis=1)
    cmf /= cmf[:, -1:]
    ids = (rng.random((len(values), n, 1)) > cmf[:, None, :]).sum(2)
    times = rng.random((len(values), duration)).argsort(axis=1)[:, :n]
    return np.sort(20 * times + ids, axis=1).astype(int)


class Pathway:
    """Physical Ene cells/axons, one experimentally isolated direction at a time."""

    def __init__(self, delay):
        self.nn = ene.SpikingNN(0, 0)
        self.inputs = [self.nn.add_cell(THRESH, 1, 0.5, f"i{i}") for i in range(M)]
        self.outputs = [self.nn.add_cell(THRESH, 1, 0.5, f"o{i}") for i in range(M)]
        self.delay = delay
        self.links = {}

    def set(self, weights):
        for i, j in list(self.links):
            if weights[i, j] == 0:
                self.nn.remove_axon(self.links.pop((i, j)))
        for i, j in zip(*np.nonzero(weights)):
            w = float(weights[i, j])
            if (i, j) not in self.links:
                self.links[i, j] = self.nn.connect(
                    self.inputs[i],
                    self.outputs[j],
                    (int(self.delay[i, j]) - 1e-8) * DT * ene.SIGNAL_SPEED,
                    w,
                )
            else:
                self.links[i, j].weight = w

    def fire(self, packed, length=READ):
        for c in self.nn.cells:
            c.value = 0.0
            c.fired_count = 0
        for a in self.nn.axons:
            a.signals.clear()
        source = [[] for _ in range(length)]
        for z in packed:
            source[z // 20].append(int(z % 20))
        result = []
        for t, group in enumerate(source):
            for i in group:
                self.inputs[i].receive(1.0)
            before = [c.fired_count for c in self.outputs]
            self.nn.update(DT)
            result.extend(
                t * 20 + j
                for j, c in enumerate(self.outputs)
                if c.fired_count > before[j]
            )
        return np.asarray(result, dtype=int)


def calibrate(rng):
    """Explore a lift with 20 discrete mechanical stops, channel labels permuted.
    When it stops, proprioceptor P fires first, then the visual V feedback arrives.
    No Q layer, block labels, or information on number in this stage.
    """
    positions = rng.permutation(M)  # command p reaches height (positions[p]+1)/20
    delays = rng.integers(1, 5, (M, M))
    weights = rng.uniform(0.015, 0.045, (M, M))
    lift = Pathway(delays)
    targets = LIFT_LEVELS[1::2]
    checkpoints = []
    for epoch in range(25):
        if epoch:
            for p in rng.permutation(M):
                h = LIFT_LEVELS[positions[p]]
                seen = np.flatnonzero(rng.random(M) < tuning(h))
                t = rng.integers(7, 14, len(seen))
                delta = t - delays[p, seen] + 1
                weights[p, seen] += 0.013 * np.exp(-delta / 20 - (18 - t) / 500)
        lift.set(weights)
        responses = [lift.fire([p]) for p in range(M)]
        predicted = np.array(
            [V[s % 20].mean() if s.size else np.nan for s in responses]
        )
        # Without a spike-based prediction, try the nominal label of the motor.
        cost = np.abs(predicted[:, None] - targets)
        commands = (
            np.nan_to_num(cost, nan=2.0).argmin(axis=0)
            if np.isfinite(predicted).any()
            else np.arange(1, M, 2)
        )
        reached = LIFT_LEVELS[positions[commands]]
        checkpoints.append((commands, reached, float(np.abs(targets - reached).mean())))
    demo = [
        dict(
            target=float(h),
            before=float(checkpoints[0][1][i]),
            after=float(checkpoints[-1][1][i]),
            command_before=int(checkpoints[0][0][i] + 1),
            command_after=int(checkpoints[-1][0][i] + 1),
        )
        for i, h in enumerate(targets)
    ]
    return responses, demo, [r[2] for r in checkpoints], weights, positions


def contact_signal(heights, positions, prior):
    """A virtual stop switch reads the closest detent at the observed top.
    No count, nominal thickness, true height or answer is available here.
    positions is the simulator's fixed geometry, hidden from the learner.
    """
    stops = LIFT_LEVELS[positions]
    codes = np.abs(heights[:, None] - stops).argmin(axis=1)
    return [prior[p] for p in codes], stops[codes]


def center_burst(early, sensory):
    # Keep the entire burst together. Center near 34.5 ms, avoid duplicate
    # (cell, tick) with the sensory V stimulus using the nearest open offset.
    occupied = set(sensory)
    for delta in [0, 1, -1, 2, -2, 3, -3, 4, -4, 5, -5, 6, -6]:
        moved = early + M * (32 + delta)
        if occupied.isdisjoint(moved):
            return moved
    raise ValueError("No common free window")


def simulate(w, d, x, steps=READ, log=False):
    """Batched discrete-event implementation of the Ene receiver. Each row
    has a frozen graph. arrival = send + delay - 1; trigger at next update.
    w, d can have one row (many stimuli), x can have one row (many networks).
    """
    n = max(len(w), len(x))
    i = x % M
    k = np.arange(len(w))[:, None]
    ws = w[k, i, :]
    arr = (x // M)[..., None] + d[np.arange(len(d))[:, None], i, :] - 1
    # Match the order of summation in the real engine by source index.
    idx = arr * M + np.arange(M) + np.arange(n)[:, None, None] * (steps * M)
    valid = np.broadcast_to(arr < steps - 1, idx.shape)
    signals = np.bincount(
        idx[valid], weights=ws[valid], minlength=n * steps * M
    ).reshape(n, steps, M)
    v = np.zeros((n, M))
    total = np.zeros((n, M), dtype=int)
    events = []
    for t in range(steps):
        v = np.maximum(0.0, v - DECAY)
        act = v > THRESH
        if log:
            events.append(act.copy())
        total += act
        v[act] = 0.0
        v += signals[:, t, :]
    if log:
        return total, np.array(events).transpose(1, 0, 2)
    return total


def decode(counts, preferences):
    k = counts.sum(-1)
    return np.divide(
        counts @ preferences, k, out=np.full(k.shape, np.nan), where=k != 0
    )


def plasticity(a, b, d):
    """Two clamped populations. d[0,i,j] and d[1,j,i] have the same delay.
    For disconnected pairs this is a local coincidence proposal for a synapse.
    """
    t, i = np.divmod(a[:, None], M)
    s, j = np.divmod(b[None, :], M)
    lag = d[i, j] - 1

    def one(pre, post, src, dst):
        arrival = pre + lag
        dt = post - arrival
        trace = np.where(
            arrival < 50,
            np.sign(dt)
            * np.exp(-abs(dt) / 20 - (50 - np.maximum(post, arrival)) / 500),
            0.0,
        )
        return np.bincount(
            (src * M + dst).ravel(), weights=trace.ravel(), minlength=M * M
        ).reshape(M, M)

    return np.stack((one(t, s, i, j), one(s, t, j, i)))


def rewire(w, delta, eta, proposals, allowed):
    """Existing weights follow STDP. Vacant sites may acquire a weak new
    axon after positive coincidence. Very weak axons are explicitly removed.
    Same random draws per pair across conditions, independent of direction bias.
    """
    alive = w > 0.0
    next_w = np.clip(w + eta[:, None, None, None] * delta, 0.0, 1.0)
    birth = (~alive) & (proposals < 0.012 * np.maximum(delta, 0.0)) & allowed
    loss = alive & (next_w < 0.014) & allowed
    new = np.where(birth, 0.035, np.where(alive & ~loss, np.maximum(next_w, 1e-8), 0.0))
    return new, birth.sum((1, 2, 3)), loss.sum((1, 2, 3))


def probe_batch(w, d, stimuli, steps=READ, log=False):
    """Both directions on the same level but in separate, reset trials."""
    c = []
    for direction, x in enumerate(stimuli):
        c.append(simulate(w[:, direction], d[direction : direction + 1], x, steps, log))
    return c


def snapshot(step, w, s, born, lost, eta):
    return dict(
        step=step,
        stress=float(s),
        eta=float(eta),
        born=int(born),
        lost=int(lost),
        A=w[0].ravel().tolist(),
        B=w[1].ravel().tolist(),
    )


def fit(seed):
    seeds = np.random.SeedSequence(seed).spawn(10)
    r0, r1, r2, r3, rg, rs, rt, rc, _, rv = [np.random.default_rng(s) for s in seeds]
    prior, lift, lift_error, lift_w, positions = calibrate(r0)
    base = r1.uniform(0.035, 0.085, (M, M)) * (r1.random((M, M)) < 0.55)
    delays = r1.integers(1, 21, (M, M))
    d = np.stack((delays, delays.T))
    init = np.stack((base, base.T))
    n = np.tile(np.arange(1, 11), K // 10)
    h = np.clip(n / 10 + r2.normal(0, 0.03, K), 0.0, 1.0)
    cues, measured = contact_signal(h, positions, prior)
    # Equal input budgets for the two populations. Same 30 ms sensory interval.
    vh = bursts(r2, h, 6, 30) + 400
    q = bursts(r2, n, 6, 30, True) + 400
    px = bursts(r2, h, 6, READ)
    py = bursts(r2, n, 6, READ, True)
    perm = np.concatenate([r2.permutation(100) + a for a in range(0, K, 100)])
    # Same number of early spikes across the entire wrong-height series.
    wrong = r3.permutation(K)
    active = len(MODES) - 1
    w = np.repeat(init[None], active, axis=0)
    allowed = (np.array(MODES[:-1]) != "fixed")[:, None, None, None]
    s = np.zeros(active)
    born = np.zeros(active, dtype=int)
    lost = born.copy()
    frames = [snapshot(0, init, 0, 0, 0, 0.0002)]
    rates = np.empty((K, len(MODES)))
    history = []
    stored = np.empty((K, 2, M, M))
    last = w.copy()
    table = np.array([0, 1, 2, 3, 4, 5, 0, 0, 0, 6])

    def advance(epoch, cur, prev, stress, rate, b, l, labels):
        for j, m in enumerate(labels):
            history.append(
                dict(
                    seed=seed,
                    step=epoch,
                    mode=m,
                    stress=float(stress[j]),
                    eta=float(rate[j]),
                    born=int(b[j]),
                    lost=int(l[j]),
                    links=int((cur[j] > 0).sum()),
                    change=float(
                        np.abs(cur[j] - prev[j]).sum() / max(prev[j].sum(), 1e-12)
                    ),
                )
            )

    for t in range(K):
        # Without the contact cue, no signal from P is used in the test.
        early = cues[t]
        bad = cues[wrong[t]]
        lagged = center_burst(early, vh[t])
        # Timing control: the early burst instead codes Q. This is a supplied
        # mirror signal, not a second learned motor skill.
        prob = tuning(n[t], True)
        direct_prob = tuning(measured[t])
        times = early // 20
        earlier_q = np.empty_like(early)
        direct_v = np.empty_like(early)
        for at in np.unique(times):
            use = times == at
            earlier_q[use] = at * 20 + rc.choice(
                M, size=use.sum(), p=prob / prob.sum(), replace=False
            )
            direct_v[use] = at * 20 + rv.choice(
                M, size=use.sum(), p=direct_prob / direct_prob.sum(), replace=False
            )
        mix = perm[t]
        raw = plasticity(vh[t], q[t], delays)
        lead = plasticity(early, q[t], delays)
        data = np.stack(
            (
                raw + lead,
                raw,
                raw + plasticity(bad, q[t], delays),
                raw + plasticity(lagged, q[t], delays),
                raw + plasticity(vh[t], earlier_q, delays),
                plasticity(np.r_[vh[mix], cues[mix]], q[t], delays),
                raw + plasticity(direct_v, q[t], delays),
            )
        )
        delta = np.clip(data[table], -1, 1)
        stored[t] = delta[0]
        sx = np.repeat(px[t : t + 1], active, axis=0)
        sx[5] = px[mix]
        ca, cb = probe_batch(w, d, (sx, py[t : t + 1]))
        av = decode(ca, Q)
        bv = decode(cb, V) * 10
        truth = np.full(active, n[t])
        truth[5] = n[mix]
        ea = np.nan_to_num(np.minimum(abs(av - n[t]) / 3, 1.0), nan=1.0)
        eb = np.nan_to_num(np.minimum(abs(bv - truth) / 3, 1.0), nan=1.0)
        s = 0.8 * s + 0.1 * (ea + eb)
        rate = RATE * (0.1 + 0.9 * s)
        rate[6:8] = 0.0002, 0.002
        rates[t, :active] = rate
        proposals = rg.random((2, M, M))
        w, added, removed = rewire(w, delta, rate, proposals, allowed)
        born += added
        lost += removed
        if (t + 1) % 100 == 0:
            advance(t + 1, w, last, s, rate, born, lost, MODES[:-1])
            last = w.copy()
            frames.append(snapshot(t + 1, w[0], s[0], born[0], lost[0], rate[0]))
    # Control replay: same distribution of learning rates, same proposal stream.
    rates[:, -1] = rs.permutation(rates[:, 0])
    rg = np.random.default_rng(seeds[4])
    shuffled = init[None].copy()
    last = shuffled.copy()
    b, l = np.zeros(1, dtype=int), np.zeros(1, dtype=int)
    for t, delta in enumerate(stored):
        rate = rates[t, -1:]
        shuffled, ad, rm = rewire(
            shuffled, delta[None], rate, rg.random((2, M, M)), True
        )
        b += ad
        l += rm
        if (t + 1) % 100 == 0:
            advance(
                t + 1,
                shuffled,
                last,
                (rate / RATE - 0.1) / 0.9,
                rate,
                b,
                l,
                ["shuffled_stress"],
            )
            last = shuffled.copy()
    assert np.array_equal(np.sort(rates[:, 0]), np.sort(rates[:, -1]))
    w = np.concatenate((w, shuffled, init[None]))
    demo = dict(
        seed=int(seed),
        seeds=len(SEEDS),
        V=V.tolist(),
        Q=Q.tolist(),
        lift=lift,
        lift_error=lift_error,
        delays={m: dl.ravel().tolist() for m, dl in zip("AB", d)},
        frames=frames,
    )
    return (
        dict(w=w, d=d, lift_w=lift_w, positions=positions, rates=rates),
        demo,
        history,
        rt,
    )
