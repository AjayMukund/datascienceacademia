"""Reinforcement Learning — portal course enhancement (Dec 2026 review).

    python tools/course_enhancements/rl_course.py            content + notebooks + SQL
    python tools/course_enhancements/rl_course.py --sql-only

Idempotent. Writes:
  content/lessons/rl-content.js     new exercises, diagrams, common-mistake boxes, "Go deeper" links, Colab links
  assets/notebooks/rl/week-N.ipynb  one practice notebook per week
  admin/seed-rl-course.html         an updated lesson title + a note that the quizzes now come from SQL
  docs/private/sql/rl-course.sql    lesson title + 80 quiz questions with explanations (owner pastes into Supabase)
Order: code fixes → tools/diagrams/rl_course.py → this script →
       tools/lesson_runner.py rl-content.js --fix --add-out --charts-dir assets/lessons/rl/charts
       --prelude tools/curation/preludes/mlops_prelude.py   (E:\\dsa-scratch\\mlops313 python: gymnasium 1.4, SB3 2.9)
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lessonkit import LessonFile  # noqa: E402
import genai_course as G  # noqa: E402

FILE = "rl-content.js"
COURSE = "Reinforcement Learning"
PREFIX = "rl"
D = "assets/lessons/rl/diagrams/"
LESSON_TITLES = {"rl-w1-l5": "Gymnasium — Setting Up Your RL Environment"}

HINT = "Start from the lesson's code above — the solution reuses the same building blocks. Compare your printed results with the solution's."
X = lambda title, body, solution, hint=HINT: {"type": "exercise", "title": title, "body": body, "hint": hint, "solution": solution.strip("\n")}

FL = r'''
def frozenlake_model(map_name="4x4", is_slippery=True):
    env = gym.make("FrozenLake-v1", map_name=map_name, is_slippery=is_slippery)
    nS, nA = env.observation_space.n, env.action_space.n
    P, R = np.zeros((nS, nA, nS)), np.zeros((nS, nA))
    for s in range(nS):
        for a in range(nA):
            for p, s2, r, _ in env.unwrapped.P[s][a]:
                P[s, a, s2] += p
                R[s, a] += p * r
    return P, R
'''.strip("\n")

RW = r'''
def random_walk_episode(rng, n=19):
    """One episode of the n-state random walk: list of (state, reward, next_state, done)."""
    s, steps = (n + 1) // 2, []
    while True:
        s2 = s + rng.choice((-1, 1))
        done = s2 in (0, n + 1)
        steps.append((s, 1.0 if s2 == n + 1 else 0.0, s2, done))
        if done:
            return steps
        s = s2
'''.strip("\n")

EXERCISES = {
    # ── Week 1 ──
    "rl-w1-l1": X("Beat the Random Agent by Hand", "Write a one-line heuristic policy for CartPole — push the cart the way the pole is falling (use the pole angle and angular velocity). Compare its mean return over 20 seeded episodes with a random policy.", r'''
import gymnasium as gym
import numpy as np

def run(policy, n=20):
    env, returns = gym.make("CartPole-v1"), []
    env.action_space.seed(0)
    for ep in range(n):
        obs, _ = env.reset(seed=ep)
        total = 0
        while True:
            obs, r, term, trunc, _ = env.step(policy(obs, env))
            total += r
            if term or trunc:
                break
        returns.append(total)
    return np.mean(returns)

random_policy = lambda obs, env: env.action_space.sample()
lean_policy = lambda obs, env: int(obs[2] + 0.5 * obs[3] > 0)     # angle + a little angular velocity
print(f"random: {run(random_policy):.1f} · heuristic: {run(lean_policy):.1f} (max 500)")
'''),
    "rl-w1-l2": X("How Far Does an Agent Look Ahead?", "For γ in 0.5, 0.9, 0.99 and 0.999, print the 'effective horizon' 1/(1−γ), the weight γᵏ of a reward 100 steps away, and the return of a constant reward of 1 per step forever (r/(1−γ)). Check the last one numerically by summing 10,000 steps.", r'''
for gamma in (0.5, 0.9, 0.99, 0.999):
    horizon = 1 / (1 - gamma)
    numeric = sum(gamma**k for k in range(10_000))
    print(f"γ={gamma:<6} horizon ≈ {horizon:7.1f} steps · weight at 100 steps {gamma**100:.2e} · "
          f"Σγᵏ = {1 / (1 - gamma):8.1f} (numeric {numeric:8.1f})")
'''),
    "rl-w1-l3": X("Solve the Bellman Equation Exactly", "For a fixed policy, the Bellman equation is linear: V = R_π + γ P_π V, so V = (I − γ P_π)⁻¹ R_π. Build P_π and R_π for the random policy on slippery FrozenLake and solve the system with <code>np.linalg.solve</code>. Check that iterating the Bellman update 2,000 times gives the same answer.", r'''
import gymnasium as gym
import numpy as np

''' + FL + r'''

P, R = frozenlake_model()
pi = np.full((16, 4), 0.25)
P_pi = np.einsum("sa,sat->st", pi, P)
R_pi = (pi * R).sum(axis=1)
gamma = 0.99
V_exact = np.linalg.solve(np.eye(16) - gamma * P_pi, R_pi)
V_iter = np.zeros(16)
for _ in range(2_000):
    V_iter = R_pi + gamma * P_pi @ V_iter
print(V_exact.reshape(4, 4).round(4))
print("max difference:", np.abs(V_exact - V_iter).max())
'''),
    "rl-w1-l4": X("Optimistic Initial Values", "Replace exploration with optimism: a purely greedy agent whose Q-values start at +5 (far above any real reward). Compare it with ε-greedy (ε = 0.1, Q starting at 0) on the 10-armed testbed — % optimal action over the last 500 of 1,000 steps, averaged over 200 runs. Why does optimism stop helping in non-stationary problems?", r'''
import numpy as np

def run(q0, epsilon, runs=200, steps=1_000, k=10, alpha=0.1):
    rng, best = np.random.default_rng(0), np.zeros(steps)
    for _ in range(runs):
        means, q = rng.normal(0, 1, k), np.full(k, q0)
        for t in range(steps):
            a = int(rng.integers(k)) if rng.random() < epsilon else int(np.argmax(q))
            q[a] += alpha * (rng.normal(means[a], 1) - q[a])          # constant step size
            best[t] += a == np.argmax(means)
    return best / runs

print(f"optimistic greedy (Q₀=5, ε=0): {run(5.0, 0.0)[-500:].mean():.0%} optimal")
print(f"realistic ε-greedy (Q₀=0, ε=0.1): {run(0.0, 0.1)[-500:].mean():.0%} optimal")
print("Optimism only explores at the START — once the estimates settle it stops, so it can't track changes.")
'''),
    # ── Week 2 ──
    "rl-w2-l1": X("Evaluate a Fixed Plan", "Evaluate the policy 'always move right, then down' (right in the top row, down elsewhere) on FrozenLake — first non-slippery, then slippery. What is V(start) in each case, and why does slipperiness change it so much?", r'''
import gymnasium as gym
import numpy as np

''' + FL + r'''

policy = np.zeros((16, 4))
for s in range(16):
    policy[s, 2 if s < 3 else 1] = 1.0          # 2 = right, 1 = down
for slippery in (False, True):
    P, R = frozenlake_model(is_slippery=slippery)
    V = np.zeros(16)
    for _ in range(2_000):
        V = np.einsum("sa,sa->s", policy, R + 0.99 * P @ V)
    print(f"slippery={slippery!s:<5} V(start) = {V[0]:.3f}")
'''),
    "rl-w2-l2": X("Policy Iteration on the 8×8 Map", "Run policy iteration on slippery 8×8 FrozenLake for γ = 0.5, 0.9 and 0.99. How many improvement steps does each take, and how does V(start) change? Why does a small γ give a 'lazier' policy?", r'''
import gymnasium as gym
import numpy as np

''' + FL + r'''

P, R = frozenlake_model("8x8")
for gamma in (0.5, 0.9, 0.99):
    policy = np.full((64, 4), 0.25)
    for it in range(1, 100):
        V = np.zeros(64)
        for _ in range(5_000):
            V_new = np.einsum("sa,sa->s", policy, R + gamma * P @ V)
            if np.abs(V_new - V).max() < 1e-10:
                break
            V = V_new
        new = np.zeros_like(policy); new[np.arange(64), (R + gamma * P @ V).argmax(1)] = 1
        if np.array_equal(new, policy):
            break
        policy = new
    print(f"γ = {gamma}: {it} improvement steps · V(start) = {V[0]:.4f}")
'''),
    "rl-w2-l3": X("Is the Optimal Policy Really Optimal?", "Run value iteration on slippery 8×8 FrozenLake (γ = 0.99), then play 2,000 seeded episodes with the greedy policy and with a random policy. Report both success rates.", r'''
import gymnasium as gym
import numpy as np

''' + FL + r'''

P, R = frozenlake_model("8x8")
V = np.zeros(64)
while True:
    Q = R + 0.99 * P @ V
    if np.abs(Q.max(1) - V).max() < 1e-10:
        break
    V = Q.max(1)
policy = Q.argmax(1)

def success(choose, n=2_000):
    env, wins = gym.make("FrozenLake-v1", map_name="8x8"), 0
    rng = np.random.default_rng(0)
    for ep in range(n):
        s, _ = env.reset(seed=ep)
        while True:
            s, r, term, trunc, _ = env.step(choose(s, rng))
            if term or trunc:
                wins += r
                break
    return wins / n

print(f"value-iteration policy: {success(lambda s, rng: int(policy[s])):.1%} · random: {success(lambda s, rng: int(rng.integers(4))):.1%}")
'''),
    "rl-w2-l4": X("Truncated Evaluation (Modified Policy Iteration)", "Generalised policy iteration doesn't need full evaluation. On slippery 4×4 FrozenLake, alternate k evaluation sweeps with one greedy improvement, for k = 1, 3, 10 and 100. Count the total sweeps until the greedy policy stops changing for 5 rounds.", r'''
import gymnasium as gym
import numpy as np

''' + FL + r'''

P, R = frozenlake_model()
for k in (1, 3, 10, 100):
    V, policy, stable, sweeps = np.zeros(16), np.zeros(16, dtype=int), 0, 0
    while stable < 5:
        for _ in range(k):                                  # k sweeps of evaluation
            V = (R + 0.99 * P @ V)[np.arange(16), policy]
            sweeps += 1
        new = (R + 0.99 * P @ V).argmax(1)                  # one improvement
        stable = stable + 1 if np.array_equal(new, policy) else 0
        policy = new
    print(f"k = {k:>3}: {sweeps:>4} sweeps in total · policy {''.join('←↓→↑'[a] for a in policy)}")
'''),
    "rl-w2-l5": X("Learn a Model From Experience", "Model-based RL starts by estimating P(s'|s,a). Take 20,000 random steps on slippery FrozenLake, count transitions to estimate P̂, and compare it with the true P: report the largest absolute error. How many samples does each (s, a) pair get?", r'''
import gymnasium as gym
import numpy as np

''' + FL + r'''

P, _ = frozenlake_model()
env, rng = gym.make("FrozenLake-v1"), np.random.default_rng(0)
counts = np.zeros((16, 4, 16))
s, _ = env.reset(seed=0)
for t in range(20_000):
    a = int(rng.integers(4))
    s2, r, term, trunc, _ = env.step(a)
    counts[s, a, s2] += 1
    s = s2 if not (term or trunc) else env.reset(seed=t)[0]
visits = counts.sum(axis=2)
seen = visits > 0
P_hat = np.where(seen[..., None], counts / np.maximum(visits[..., None], 1), 0)
print(f"(s, a) pairs seen: {seen.sum()} of 64 · samples per pair: min {visits[seen].min():.0f}, median {np.median(visits[seen]):.0f}")
print(f"largest |P̂ − P| over seen pairs: {np.abs(P_hat - P)[seen].max():.3f}")
'''),
    # ── Week 3 ──
    "rl-w3-l1": X("First-Visit vs Every-Visit", "On the 19-state random walk, estimate V with first-visit and every-visit Monte Carlo (sample averages) after 20 episodes, averaged over 100 runs. Which has lower RMS error, and why can every-visit be biased early on?", r'''
import numpy as np

''' + RW + r'''

true_v = np.arange(1, 20) / 20
def mc(first_visit, episodes=20, seed=0):
    rng = np.random.default_rng(seed)
    total, count = np.zeros(21), np.zeros(21)
    for _ in range(episodes):
        steps = random_walk_episode(rng)
        G = steps[-1][1]                                  # γ = 1: the return is the final reward
        seen = set()
        for s, *_ in steps:
            if first_visit and s in seen:
                continue
            seen.add(s); total[s] += G; count[s] += 1
    V = np.where(count > 0, total / np.maximum(count, 1), 0.5)
    return np.sqrt(np.mean((V[1:20] - true_v) ** 2))

for fv in (True, False):
    print(f"{'first-visit' if fv else 'every-visit':<11}: RMS error {np.mean([mc(fv, seed=s) for s in range(100)]):.3f}")
'''),
    "rl-w3-l2": X("MC Control on FrozenLake", "Use on-policy first-visit MC control (ε = 0.1) on non-slippery 4×4 FrozenLake for 3,000 episodes. Then play the greedy policy: does it reach the goal? Print the greedy action in each state.", r'''
import gymnasium as gym
import numpy as np

env, rng = gym.make("FrozenLake-v1", is_slippery=False), np.random.default_rng(0)
Q, N = np.zeros((16, 4)), np.zeros((16, 4))
for ep in range(3_000):
    s, _ = env.reset(seed=ep)
    episode = []
    while True:
        a = int(rng.integers(4)) if rng.random() < 0.1 else int(rng.choice(np.flatnonzero(Q[s] == Q[s].max())))
        s2, r, term, trunc, _ = env.step(a)
        episode.append((s, a, r)); s = s2
        if term or trunc:
            break
    G, first = 0.0, {(s, a): i for i, (s, a, _) in reversed(list(enumerate(episode)))}
    for t in reversed(range(len(episode))):
        s, a, r = episode[t]
        G = r + 0.99 * G
        if first[(s, a)] == t:
            N[s, a] += 1; Q[s, a] += (G - Q[s, a]) / N[s, a]

s, _ = env.reset(seed=0)
for _ in range(20):
    s, r, term, trunc, _ = env.step(int(Q[s].argmax()))
    if term or trunc:
        break
print("greedy policy reaches the goal:", bool(r == 1))
print("policy:", "".join("←↓→↑"[a] for a in Q.argmax(1)))
'''),
    "rl-w3-l3": X("Why Long Episodes Break Importance Sampling", "Behaviour b picks the target's action with probability 0.5 at every step. For episode lengths 1, 5, 10 and 20, simulate 100,000 episodes and print the mean and the standard deviation of the importance ratio ρ = Π π/b. The mean should stay 1 — what happens to the spread?", r'''
import numpy as np

rng = np.random.default_rng(0)
for T in (1, 5, 10, 20):
    followed = rng.random((100_000, T)) < 0.5
    rho = np.where(followed.all(axis=1), 2.0 ** T, 0.0)     # 1/b per step while following π, else 0
    print(f"T = {T:>2}: mean ρ = {rho.mean():6.3f} · std ρ = {rho.std():10.1f} · episodes with ρ > 0: {(rho > 0).mean():.4%}")
'''),
    "rl-w3-l4": X("Constant α vs 1/N", "Run TD(0) on the 5-state random walk for 500 episodes with a constant α = 0.1 and with a decaying α = 1/N(s) (the number of visits). Compare the final RMS error over 100 runs. Which one keeps jittering, and which one can adapt if the world changes?", r'''
import numpy as np

true_v = np.arange(1, 6) / 6
def td0(decay, episodes=500, seed=0):
    rng = np.random.default_rng(seed)
    V, N = np.full(7, 0.5), np.zeros(7)
    V[0] = V[6] = 0.0
    for _ in range(episodes):
        s = 3
        while True:
            s2 = s + rng.choice((-1, 1)); r = 1.0 if s2 == 6 else 0.0
            N[s] += 1
            alpha = 1 / N[s] if decay else 0.1
            V[s] += alpha * (r + V[s2] - V[s])
            s = s2
            if s in (0, 6):
                break
    return np.sqrt(np.mean((V[1:6] - true_v) ** 2))

for decay in (False, True):
    print(f"{'α = 1/N' if decay else 'α = 0.1'}: RMS error after 500 episodes {np.mean([td0(decay, seed=s) for s in range(100)]):.4f}")
'''),
    "rl-w3-l5": X("MC Return vs TD Target, by Hand", "For the trajectory below (rewards and current value estimates given), compute for every step the Monte Carlo return G_t and the TD(0) target r + γV(s'). Use γ = 0.9. Which target uses information from the end of the episode?", r'''
rewards = [0, 0, 1, 0, 5]                 # r_1 … r_5; the episode ends after r_5
V_next = [0.4, 0.6, 0.2, 2.0, 0.0]        # current estimate V(s_{t+1}); 0 for the terminal state
gamma = 0.9

G, mc = 0.0, []
for r in reversed(rewards):
    G = r + gamma * G
    mc.insert(0, G)
for t, (r, v) in enumerate(zip(rewards, V_next)):
    print(f"t={t}: MC return {mc[t]:.3f} · TD target {r + gamma * v:.3f}")
'''),
    # ── Week 4 ──
    "rl-w4-l1": X("SARSA With Decaying ε", "Run SARSA on CliffWalking-v1 for 1,000 episodes while ε decays from 0.1 to 0.001. Does the greedy path now become the 13-step optimal path along the edge? Explain why.", r'''
import gymnasium as gym
import numpy as np

env, rng = gym.make("CliffWalking-v1"), np.random.default_rng(0)
Q = np.zeros((48, 4))
for ep in range(1_000):
    eps = max(0.001, 0.1 * (1 - ep / 800))
    pick = lambda s: int(rng.integers(4)) if rng.random() < eps else int(rng.choice(np.flatnonzero(Q[s] == Q[s].max())))
    s, _ = env.reset(seed=ep); a = pick(s)
    while True:
        s2, r, term, trunc, _ = env.step(a); a2 = pick(s2)
        Q[s, a] += 0.5 * (r + (0 if term else Q[s2, a2]) - Q[s, a])
        s, a = s2, a2
        if term or trunc:
            break
s, _ = env.reset(seed=0); steps = 0
while steps < 100:
    s, r, term, _, _ = env.step(int(Q[s].argmax())); steps += 1
    if term:
        break
print(f"greedy path: {steps} steps (optimal: 13)")
print("In theory SARSA reaches the optimal path as ε → 0 (GLIE), but values learned while exploring\n"
      "near the cliff fade slowly — after 1,000 episodes it still prefers the safe path.")
'''),
    "rl-w4-l2": X("Q-Learning on Slippery FrozenLake", "Train tabular Q-learning (α = 0.1, γ = 0.99, ε decaying from 1 to 0.05) on slippery 4×4 FrozenLake for 20,000 episodes. Play the greedy policy for 2,000 seeded episodes and compare its success rate with the value-iteration optimum (≈ 74%).", r'''
import gymnasium as gym
import numpy as np

env, rng = gym.make("FrozenLake-v1"), np.random.default_rng(0)
Q = np.zeros((16, 4))
for ep in range(20_000):
    eps = max(0.05, 1 - ep / 10_000)
    s, _ = env.reset(seed=ep)
    while True:
        a = int(rng.integers(4)) if rng.random() < eps else int(rng.choice(np.flatnonzero(Q[s] == Q[s].max())))
        s2, r, term, trunc, _ = env.step(a)
        Q[s, a] += 0.1 * (r + (0 if term else 0.99 * Q[s2].max()) - Q[s, a])
        s = s2
        if term or trunc:
            break
wins = 0
for ep in range(2_000):
    s, _ = env.reset(seed=100_000 + ep)
    while True:
        s, r, term, trunc, _ = env.step(int(Q[s].argmax()))
        if term or trunc:
            wins += r
            break
print(f"Q-learning greedy policy success rate: {wins / 2_000:.1%}")
'''),
    "rl-w4-l3": X("Expected SARSA on CliffWalking", "Implement Expected SARSA (the target averages Q(s', ·) under the ε-greedy policy) and compare its online return on CliffWalking with SARSA's for α = 0.5 and α = 1.0, over 500 episodes and 10 seeds.", r'''
import gymnasium as gym
import numpy as np

def run(expected, alpha, seed, episodes=500, eps=0.1):
    env, rng, Q = gym.make("CliffWalking-v1"), np.random.default_rng(seed), np.zeros((48, 4))
    pick = lambda s: int(rng.integers(4)) if rng.random() < eps else int(rng.choice(np.flatnonzero(Q[s] == Q[s].max())))
    totals = []
    for ep in range(episodes):
        s, _ = env.reset(seed=seed * 1_000 + ep); a = pick(s); total = 0
        while True:
            s2, r, term, trunc, _ = env.step(a); a2 = pick(s2)
            if expected:
                probs = np.full(4, eps / 4); probs[Q[s2].argmax()] += 1 - eps
                nxt = probs @ Q[s2]
            else:
                nxt = Q[s2, a2]
            Q[s, a] += alpha * (r + (0 if term else nxt) - Q[s, a])
            s, a, total = s2, a2, total + r
            if term or trunc:
                break
        totals.append(total)
    return np.mean(totals[-100:])

for alpha in (0.5, 1.0):
    sarsa = np.mean([run(False, alpha, s) for s in range(10)])
    exp_sarsa = np.mean([run(True, alpha, s) for s in range(10)])
    print(f"α = {alpha}: SARSA {sarsa:6.1f} · Expected SARSA {exp_sarsa:6.1f}")
'''),
    "rl-w4-l4": X("n-Step Returns by Hand", "Write <code>n_step_return(rewards, values, t, n, gamma)</code>. Check on a short trajectory that n = 1 equals the TD(0) target and that n ≥ the remaining length equals the Monte Carlo return.", r'''
def n_step_return(rewards, values, t, n, gamma=0.9):
    """rewards[k] = r_{k+1}; values[k] = V(s_k) (0 for the terminal state at the end)."""
    T = len(rewards)
    G = sum(gamma ** (k - t) * rewards[k] for k in range(t, min(t + n, T)))
    if t + n < T:
        G += gamma ** n * values[t + n]
    return G

rewards = [0.0, 1.0, 0.0, 2.0]
values = [0.5, 0.8, 0.3, 1.5, 0.0]
td_target = rewards[0] + 0.9 * values[1]
mc_return = sum(0.9 ** k * r for k, r in enumerate(rewards))
print(f"n=1: {n_step_return(rewards, values, 0, 1):.4f} = TD target {td_target:.4f}")
print(f"n=10: {n_step_return(rewards, values, 0, 10):.4f} = MC return {mc_return:.4f}")
for n in (2, 3):
    print(f"n={n}: {n_step_return(rewards, values, 0, n):.4f}")
'''),
    "rl-w4-l5": X("Replacing vs Accumulating Traces", "With accumulating traces a state visited twice gets a trace of nearly 2; with replacing traces it is reset to 1. On the 19-state random walk with λ = 0.9, compare the RMS error after 10 episodes for α = 0.2, 0.4, 0.6 and 0.8 (50 runs each). Which kind is more robust to large α?", r'''
import numpy as np

''' + RW + r'''

true_v = np.arange(1, 20) / 20
def td_lambda(replacing, alpha, seed, lam=0.9):
    rng, V = np.random.default_rng(seed), np.zeros(21)
    for _ in range(10):
        e = np.zeros(21)
        for s, r, s2, done in random_walk_episode(rng):
            delta = r + (0 if done else V[s2]) - V[s]
            e *= lam
            e[s] = 1.0 if replacing else e[s] + 1.0
            V += alpha * delta * e
    err = np.sqrt(np.mean((V[1:20] - true_v) ** 2))
    return err if err < 10 else np.inf                    # treat blow-ups as divergence

fmt = lambda e: "diverged" if np.isinf(e) else f"{e:.3f}"
for alpha in (0.2, 0.4, 0.6, 0.8):
    acc = np.mean([td_lambda(False, alpha, s) for s in range(50)])
    rep = np.mean([td_lambda(True, alpha, s) for s in range(50)])
    print(f"α = {alpha}: accumulating {fmt(acc)} · replacing {fmt(rep)}")
'''),
    # ── Week 5 ──
    "rl-w5-l1": X("Linear Function Approximation by State Aggregation", "Approximate V on the 19-state random walk with only 4 weights: group the states into 4 bins and learn one value per bin with semi-gradient TD(0) (α = 0.1, 2,000 episodes). Print the learned value of each state next to the true one. What does aggregation cost?", r'''
import numpy as np

''' + RW + r'''

rng = np.random.default_rng(0)
group = lambda s: min((s - 1) * 4 // 19, 3)              # states 1..19 → bins 0..3
w = np.zeros(4)
for _ in range(2_000):
    for s, r, s2, done in random_walk_episode(rng):
        v_next = 0.0 if done else w[group(s2)]
        w[group(s)] += 0.1 * (r + v_next - w[group(s)])   # gradient of w·x(s) w.r.t. w is the one-hot x(s)
true_v = np.arange(1, 20) / 20
for s in (1, 5, 10, 15, 19):
    print(f"state {s:>2}: approx {w[group(s)]:.3f} · true {true_v[s - 1]:.3f}")
print("4 numbers describe 19 states: values are a staircase — generalisation trades accuracy for size")
'''),
    "rl-w5-l2": X("See the Correlation Replay Removes", "Collect 5,000 random CartPole steps. Compare the average correlation between the cart positions of consecutive steps with that of randomly sampled pairs from the same data. Why does this matter for gradient descent?", r'''
import gymnasium as gym
import numpy as np

env, rng = gym.make("CartPole-v1"), np.random.default_rng(0)
s, _ = env.reset(seed=0); xs = []
for t in range(5_000):
    s, r, term, trunc, _ = env.step(int(rng.integers(2)))
    xs.append(s[2])                                   # pole angle
    if term or trunc:
        s, _ = env.reset(seed=t)
xs = np.array(xs)
consecutive = np.corrcoef(xs[:-1], xs[1:])[0, 1]
idx = rng.permutation(len(xs))
shuffled = np.corrcoef(xs[idx[:-1]], xs[idx[1:]])[0, 1]
print(f"correlation of consecutive samples: {consecutive:.3f} · of randomly sampled pairs: {shuffled:.3f}")
'''),
    "rl-w5-l3": X("Hard vs Soft Target Updates", "Simulate an online network whose weights take a random step each update. Track the distance between online and target weights over 2,000 updates for (a) hard copies every 200 updates and (b) soft updates with τ = 0.005. Which target moves smoothly?", r'''
import numpy as np

rng = np.random.default_rng(0)
online = np.zeros(100)
hard, soft = online.copy(), online.copy()
dist_hard, dist_soft = [], []
for step in range(1, 2_001):
    online += rng.normal(0, 0.01, 100)                 # an SGD step
    if step % 200 == 0:
        hard = online.copy()
    soft = 0.995 * soft + 0.005 * online
    dist_hard.append(np.linalg.norm(online - hard)); dist_soft.append(np.linalg.norm(online - soft))
print(f"hard: distance ranges {min(dist_hard[200:]):.3f}–{max(dist_hard[200:]):.3f} (saw-tooth)")
print(f"soft: distance ranges {min(dist_soft[200:]):.3f}–{max(dist_soft[200:]):.3f} (steady lag)")
'''),
    "rl-w5-l4": X("A Sum-Tree for Prioritised Replay", "Sampling proportionally to priority with a plain list costs O(n). Implement a sum-tree (a binary tree whose nodes store the sum of their children) with <code>update(i, p)</code> and <code>sample(u)</code> in O(log n). Check that 100,000 samples hit each item in proportion to its priority.", r'''
import numpy as np

class SumTree:
    def __init__(self, capacity):
        self.n, self.tree = capacity, np.zeros(2 * capacity)

    def update(self, i, p):
        j = i + self.n
        self.tree[j] = p
        while j > 1:
            j //= 2
            self.tree[j] = self.tree[2 * j] + self.tree[2 * j + 1]

    def sample(self, u):                       # u in [0, total)
        j = 1
        while j < self.n:
            left = self.tree[2 * j]
            j, u = (2 * j, u) if u < left else (2 * j + 1, u - left)
        return j - self.n

tree, priorities = SumTree(8), [1, 2, 4, 1, 8, 0.5, 0.5, 3]
for i, p in enumerate(priorities):
    tree.update(i, p)
rng = np.random.default_rng(0)
counts = np.bincount([tree.sample(u) for u in rng.random(100_000) * tree.tree[1]], minlength=8)
print("expected:", np.round(np.array(priorities) / sum(priorities), 3))
print("observed:", np.round(counts / counts.sum(), 3))
'''),
    "rl-w5-l5": X("Tuned DQN With Stable-Baselines3", "SB3's default DQN settings barely learn CartPole in 50k steps. Train it with the RL Baselines3 Zoo's tuned CartPole hyperparameters (below) and evaluate the greedy policy on 10 seeded episodes. What changed most compared with the defaults?", r'''
import gymnasium as gym
from stable_baselines3 import DQN
from stable_baselines3.common.evaluation import evaluate_policy

model = DQN("MlpPolicy", gym.make("CartPole-v1"), learning_rate=2.3e-3, batch_size=64, buffer_size=100_000,
            learning_starts=1_000, gamma=0.99, target_update_interval=10, train_freq=256, gradient_steps=128,
            exploration_fraction=0.16, exploration_final_eps=0.04, policy_kwargs={"net_arch": [256, 256]},
            seed=0, device="cpu", verbose=0)
model.learn(total_timesteps=50_000)
eval_env = gym.make("CartPole-v1"); eval_env.reset(seed=123)
mean, std = evaluate_policy(model, eval_env, n_eval_episodes=10, deterministic=True)
print(f"tuned DQN after 50,000 steps: {mean:.0f} ± {std:.0f}")
'''),
    # ── Week 6 ──
    "rl-w6-l1": X("REINFORCE With a Learned Baseline", "Add a value network V(s) to REINFORCE and use G_t − V(s_t) as the weight (training V by regression on G_t). Compare 300 episodes on CartPole against REINFORCE without any baseline (raw returns, no normalisation). Report the mean return of the last 50 episodes for both.", r'''
import gymnasium as gym
import numpy as np
import torch
import torch.nn as nn

def train(baseline, episodes=300, seed=0):
    torch.manual_seed(seed)
    env = gym.make("CartPole-v1")
    pi = nn.Sequential(nn.Linear(4, 64), nn.ReLU(), nn.Linear(64, 2))
    v = nn.Sequential(nn.Linear(4, 64), nn.ReLU(), nn.Linear(64, 1))
    opt = torch.optim.Adam(list(pi.parameters()) + list(v.parameters()), lr=3e-3)
    returns = []
    for ep in range(episodes):
        s, _ = env.reset(seed=seed * 1_000 + ep); S, LP, R = [], [], []
        while True:
            d = torch.distributions.Categorical(logits=pi(torch.as_tensor(s)))
            a = d.sample(); S.append(s); LP.append(d.log_prob(a))
            s, r, term, trunc, _ = env.step(int(a)); R.append(r)
            if term or trunc:
                break
        G, Gs = 0.0, []
        for r in reversed(R):
            G = r + 0.99 * G; Gs.insert(0, G)
        Gs = torch.tensor(Gs)
        values = v(torch.as_tensor(np.array(S))).squeeze(1)
        weight = (Gs - values.detach()) if baseline else Gs
        loss = -(torch.stack(LP) * weight).sum() + (((values - Gs) ** 2).mean() if baseline else 0)
        opt.zero_grad(); loss.backward(); opt.step()
        returns.append(sum(R))
    return np.mean(returns[-50:])

print(f"no baseline: {train(False):.1f} · learned baseline: {train(True):.1f}")
'''),
    "rl-w6-l2": X("GAE: Between TD and Monte Carlo", "Implement GAE for a rollout and show that λ = 0 gives exactly the one-step TD errors, while λ = 1 gives the Monte Carlo return minus V. Use the rewards and values below (γ = 0.99, the episode ends after the last step).", r'''
import numpy as np

rewards = np.array([1.0, 0.0, 2.0, 1.0])
values = np.array([0.5, 1.2, 0.8, 1.0])          # V(s_t)
next_values = np.r_[values[1:], 0.0]               # terminal at the end

def gae(lam, gamma=0.99):
    adv, running = np.zeros(4), 0.0
    for t in reversed(range(4)):
        delta = rewards[t] + gamma * next_values[t] - values[t]
        running = delta + gamma * lam * running
        adv[t] = running
    return adv

td_errors = rewards + 0.99 * next_values - values
mc_minus_v = np.array([sum(0.99 ** k * r for k, r in enumerate(rewards[t:])) for t in range(4)]) - values
print("λ=0:", gae(0).round(4), "= TD errors", td_errors.round(4))
print("λ=1:", gae(1).round(4), "= MC − V   ", mc_minus_v.round(4))
print("λ=0.95:", gae(0.95).round(4))
'''),
    "rl-w6-l3": X("PPO Diagnostics: Approximate KL and Clip Fraction", "Given old and new log-probabilities for a batch, compute two numbers PPO implementations log every update: the approximate KL ((ratio − 1) − log ratio, averaged) and the clip fraction (share of samples with |ratio − 1| > ε). Stop the update early if KL exceeds 0.015. Try three simulated updates of increasing size.", r'''
import numpy as np

rng = np.random.default_rng(0)
logp_old = rng.normal(-1.0, 0.3, 2_048)
for size in (0.02, 0.1, 0.3):
    logp_new = logp_old + rng.normal(0, size, 2_048)
    ratio = np.exp(logp_new - logp_old)
    approx_kl = np.mean((ratio - 1) - np.log(ratio))
    clip_frac = np.mean(np.abs(ratio - 1) > 0.2)
    print(f"update size {size}: approx KL {approx_kl:.4f} · clip fraction {clip_frac:.1%}"
          + ("  → stop this epoch early" if approx_kl > 0.015 else ""))
'''),
    "rl-w6-l4": X("Conjugate Gradient vs a Direct Solve", "TRPO solves F x = g without ever forming F⁻¹. Implement conjugate gradient for a random 50×50 symmetric positive-definite matrix and compare with <code>np.linalg.solve</code> after 5, 20 and 50 iterations.", r'''
import numpy as np

rng = np.random.default_rng(0)
M = rng.normal(size=(50, 50)); A = M @ M.T + 50 * np.eye(50)       # symmetric positive-definite
b = rng.normal(size=50)
x_true = np.linalg.solve(A, b)

def conjugate_gradient(A, b, iters):
    x, r = np.zeros_like(b), b.copy(); p = r.copy()
    for _ in range(iters):
        Ap = A @ p
        alpha = (r @ r) / (p @ Ap)
        x, r_new = x + alpha * p, r - alpha * Ap
        p, r = r_new + (r_new @ r_new) / (r @ r) * p, r_new
    return x

for k in (5, 20, 50):
    print(f"{k:>2} iterations: relative error {np.linalg.norm(conjugate_gradient(A, b, k) - x_true) / np.linalg.norm(x_true):.2e}")
print("CG only needs matrix–vector products — exactly what a Fisher-vector product provides")
'''),
    "rl-w6-l5": X("Does the Entropy Term Matter?", "Train SB3 SAC on Pendulum-v1 for 6,000 steps twice: with the automatic entropy coefficient and with <code>ent_coef=0.0</code> (no entropy bonus). Evaluate both on 5 seeded episodes.", r'''
import gymnasium as gym
from stable_baselines3 import SAC
from stable_baselines3.common.evaluation import evaluate_policy

for ent in ("auto", 0.0):
    model = SAC("MlpPolicy", gym.make("Pendulum-v1"), ent_coef=ent, seed=0, device="cpu", verbose=0)
    model.learn(total_timesteps=6_000)
    eval_env = gym.make("Pendulum-v1"); eval_env.reset(seed=123)
    mean, std = evaluate_policy(model, eval_env, n_eval_episodes=5, deterministic=True)
    print(f"ent_coef={ent!s:<5}: {mean:7.1f} ± {std:5.1f}")
'''),
    # ── Week 7 ──
    "rl-w7-l1": X("Fit a Dynamics Model and Watch It Drift", "For the 1-D system x' = 0.95·x + 0.1·a + noise, fit a linear model by least squares from 500 random transitions. Then roll the model forward open-loop for 50 steps next to the real system (same actions) and print the error at 1, 10 and 50 steps.", r'''
import numpy as np

rng = np.random.default_rng(0)
step = lambda x, a: 0.95 * x + 0.1 * a + rng.normal(0, 0.02)
X, Y = [], []
x = 0.0
for _ in range(500):
    a = rng.uniform(-1, 1); x2 = step(x, a)
    X.append([x, a]); Y.append(x2); x = x2
coef, *_ = np.linalg.lstsq(np.array(X), np.array(Y), rcond=None)
print("learned:", coef.round(4), "· true: [0.95, 0.1]")

x_real = x_model = 1.0
for t in range(1, 51):
    a = rng.uniform(-1, 1)
    x_real, x_model = step(x_real, a), coef @ [x_model, a]
    if t in (1, 10, 50):
        print(f"{t:>2} steps: |model − real| = {abs(x_model - x_real):.4f}")
'''),
    "rl-w7-l2": X("Independent Learners in the Prisoner's Dilemma", "Two independent ε-greedy Q-learners play the prisoner's dilemma (both cooperate: 3 each; both defect: 1 each; defector vs cooperator: 5 vs 0) for 5,000 rounds. Over 100 seeds, how often do they end up both defecting, even though mutual cooperation pays more?", r'''
import numpy as np

PAY = {(0, 0): (3, 3), (0, 1): (0, 5), (1, 0): (5, 0), (1, 1): (1, 1)}      # 0 = cooperate, 1 = defect

def run(seed, rounds=5_000):
    rng, Q = np.random.default_rng(seed), [np.zeros(2), np.zeros(2)]
    for _ in range(rounds):
        acts = [int(rng.integers(2)) if rng.random() < 0.1 else int(np.argmax(q)) for q in Q]
        rewards = PAY[tuple(acts)]
        for i in range(2):
            Q[i][acts[i]] += 0.1 * (rewards[i] - Q[i][acts[i]])
    return tuple(int(np.argmax(q)) for q in Q)

outcomes = [run(s) for s in range(100)]
print(f"both defect: {outcomes.count((1, 1))}% · both cooperate: {outcomes.count((0, 0))}%")
print("Defecting is each agent's best response whatever the other does — the dilemma in action.")
'''),
    "rl-w7-l3": X("Hindsight Relabelling in a Bit-Flipping World", "In an n-bit world where each action flips one bit and the only reward is reaching a random target bit-string, a random policy almost never succeeds. Collect 1,000 random episodes of 10 steps with n = 10, and count successful transitions before and after hindsight relabelling (pretending the state you reached was the goal).", r'''
import numpy as np

rng, n = np.random.default_rng(0), 10
real_successes = relabelled_successes = 0
for _ in range(1_000):
    state, goal = rng.integers(0, 2, n), rng.integers(0, 2, n)
    states = []
    for _ in range(10):
        state = state.copy(); state[rng.integers(n)] ^= 1
        states.append(state)
        real_successes += np.array_equal(state, goal)
    achieved = states[-1]                                    # 'final' strategy from the HER paper
    relabelled_successes += sum(np.array_equal(s, achieved) for s in states)
print(f"transitions with reward, original goals: {real_successes} · after relabelling: {relabelled_successes}")
'''),
    "rl-w7-l4": X("Potential-Based Shaping Keeps the Optimal Policy", "Ng, Harada and Russell (1999) proved that adding F = γΦ(s') − Φ(s) never changes the optimal policy. Check it: run value iteration on slippery FrozenLake with the original reward and with a shaped reward (Φ = minus the grid distance to the goal), and compare the greedy policies.", r'''
import gymnasium as gym
import numpy as np

env = gym.make("FrozenLake-v1")
gamma, nS = 0.99, 16
phi = lambda s: -((3 - s // 4) + (3 - s % 4))
def solve(shaped):
    P = np.zeros((nS, 4, nS)); R = np.zeros((nS, 4))
    for s in range(nS):
        for a in range(4):
            for p, s2, r, done in env.unwrapped.P[s][a]:
                bonus = (gamma * (0 if done else phi(s2)) - phi(s)) if shaped else 0.0
                P[s, a, s2] += p; R[s, a] += p * (r + bonus)
    terminal = [s for s in range(nS) if all(env.unwrapped.P[s][a][0][3] and env.unwrapped.P[s][a][0][1] == s for a in range(4))]
    V = np.zeros(nS)
    for _ in range(3_000):
        Q = R + gamma * P @ V
        V = Q.max(1); V[terminal] = 0
    return Q.argmax(1), terminal

plain, terminal = solve(False)
shaped, _ = solve(True)
active = [s for s in range(nS) if s not in terminal]
print("same greedy action in every non-terminal state:", bool(np.all(plain[active] == shaped[active])))
'''),
    "rl-w7-l5": X("How Many Preferences Does a Reward Model Need?", "Train the Bradley–Terry reward model from the lesson on 30, 300 and 3,000 preference pairs and measure its accuracy on 5,000 fresh held-out pairs. What does this suggest about labelling budgets?", r'''
import numpy as np
import torch
import torch.nn as nn

rng, true_w = np.random.default_rng(0), np.array([2.0, 1.0, -0.5])
def pairs(n):
    A, B = rng.normal(size=(n, 3)), rng.normal(size=(n, 3))
    pref = rng.random(n) < 1 / (1 + np.exp(-(A - B) @ true_w))
    c, r = np.where(pref[:, None], A, B), np.where(pref[:, None], B, A)
    return torch.tensor(c, dtype=torch.float32), torch.tensor(r, dtype=torch.float32)

test_c, test_r = pairs(5_000)
for n in (30, 300, 3_000):
    torch.manual_seed(0)
    c, r = pairs(n); rm = nn.Linear(3, 1, bias=False); opt = torch.optim.Adam(rm.parameters(), lr=0.05)
    for _ in range(300):
        loss = -torch.nn.functional.logsigmoid(rm(c) - rm(r)).mean()
        opt.zero_grad(); loss.backward(); opt.step()
    acc = (rm(test_c) > rm(test_r)).float().mean().item()
    print(f"{n:>5} pairs → held-out accuracy {acc:.1%}")
print("Accuracy plateaus at the labels' own noise ceiling: humans disagree too, so no model can reach 100%.")
'''),
    # ── Week 8 ──
    "rl-w8-l1": X("Perfect Play With Minimax", "Tic-tac-toe is small enough to solve exactly. Write minimax with memoisation, confirm that the empty board's value is a draw, count the distinct positions it evaluates, and check that the minimax player never loses to a random player in 200 games.", r'''
import random
from functools import lru_cache

LINES = [(0, 1, 2), (3, 4, 5), (6, 7, 8), (0, 3, 6), (1, 4, 7), (2, 5, 8), (0, 4, 8), (2, 4, 6)]
def winner(b):
    for i, j, k in LINES:
        if b[i] != "." and b[i] == b[j] == b[k]:
            return b[i]
    return "draw" if "." not in b else None

@lru_cache(maxsize=None)
def value(b, player):                      # +1 X wins, 0 draw, −1 O wins, with perfect play from here
    w = winner(b)
    if w:
        return {"X": 1, "O": -1, "draw": 0}[w]
    vals = [value(b[:m] + player + b[m + 1:], "O" if player == "X" else "X") for m in range(9) if b[m] == "."]
    return max(vals) if player == "X" else min(vals)

def best_move(b, player):
    moves = [m for m in range(9) if b[m] == "."]
    key = lambda m: value(b[:m] + player + b[m + 1:], "O" if player == "X" else "X")
    return max(moves, key=key) if player == "X" else min(moves, key=key)

print("value of the empty board:", value("." * 9, "X"), "(0 = draw)")
print("positions evaluated:", value.cache_info().currsize)
rng, losses = random.Random(0), 0
for g in range(200):
    b, p = "." * 9, "X"
    while winner(b) is None:
        m = best_move(b, p) if p == "X" else rng.choice([i for i in range(9) if b[i] == "."])
        b, p = b[:m] + p + b[m + 1:], "O" if p == "X" else "X"
    losses += winner(b) == "O"
print("losses against a random player:", losses)
'''),
    "rl-w8-l2": X("Stress-Test a Policy", "Train SB3 PPO on CartPole for 30,000 steps twice — on the normal environment and with the lesson's randomised physics (r = 0.5). Then stress-test both on 'real worlds' with a heavier pole and a coarser simulation time step (<code>tau</code> × 1.5, 2, 2.5, 3). Where do they start to fail, and does randomisation help?", r'''
import gymnasium as gym
import numpy as np
from stable_baselines3 import PPO
from stable_baselines3.common.evaluation import evaluate_policy

class RandomPhysics(gym.Wrapper):
    def __init__(self, env, r=0.5):
        super().__init__(env); u = env.unwrapped
        self.base, self.r = {"masspole": u.masspole, "length": u.length, "force_mag": u.force_mag}, r
    def reset(self, *, seed=None, options=None):
        obs, info = self.env.reset(seed=seed, options=options); u = self.env.unwrapped
        for k, v in self.base.items():
            setattr(u, k, v * self.np_random.uniform(1 - self.r, 1 + self.r))
        u.total_mass, u.polemass_length = u.masspole + u.masscart, u.masspole * u.length
        return obs, info

def real_world(tau_mult):
    env = gym.make("CartPole-v1"); u = env.unwrapped
    u.masspole *= 1.5; u.tau *= tau_mult              # heavier pole, coarser physics step
    u.total_mass, u.polemass_length = u.masspole + u.masscart, u.masspole * u.length
    env.reset(seed=123)
    return env

models = {name: PPO("MlpPolicy", env, seed=0, device="cpu", verbose=0).learn(30_000)
          for name, env in [("normal", gym.make("CartPole-v1")), ("randomised", RandomPhysics(gym.make("CartPole-v1")))]}
for tau_mult in (1.5, 2.0, 2.5, 3.0):
    scores = {n: evaluate_policy(m, real_world(tau_mult), n_eval_episodes=10, deterministic=True)[0] for n, m in models.items()}
    print(f"tau × {tau_mult}: " + " · ".join(f"{n} {v:.0f}" for n, v in scores.items()))
print("CartPole policies are surprisingly robust; gaps appear only at the extremes. On real robots — contacts,\n"
      "delays, sensor noise — the sim-to-real gap is far larger, which is why randomisation matters there.")
'''),
    "rl-w8-l3": X("Evaluate a New Policy Offline (IPS)", "You have logs from a uniformly random recommender (5 items, so each was shown with probability 0.2). Estimate the click-through rate a new policy WOULD have had, using inverse propensity scoring: average of reward × 1[new policy picks the logged item] / 0.2. Compare with the true CTR from simulating the new policy online.", r'''
import numpy as np

rng = np.random.default_rng(0)
theta = rng.normal(size=(5, 4))
p_click = lambda item, ctx: 1 / (1 + np.exp(-(theta[item] @ ctx)))
new_policy = lambda ctx: int(np.argmax(theta @ ctx + rng.normal(0, 1, 5)))     # a decent but noisy policy

# logged data from the uniform logging policy
logs = []
for _ in range(20_000):
    ctx = rng.normal(size=4); item = int(rng.integers(5))
    logs.append((ctx, item, float(rng.random() < p_click(item, ctx))))
ips = np.mean([r * (new_policy(ctx) == item) / 0.2 for ctx, item, r in logs])

online = np.mean([float(rng.random() < p_click(new_policy(c), c)) for c in rng.normal(size=(20_000, 4))])
print(f"IPS estimate from logs: {ips:.3f} · true online CTR: {online:.3f} · logging policy CTR: {np.mean([r for *_, r in logs]):.3f}")
'''),
    "rl-w8-l4": X("Report Results Like a Researcher", "Ten seeds of an algorithm scored the returns below. Report the mean, the median, the interquartile mean (IQM — the mean of the middle 50%), and a 95% bootstrap confidence interval for the mean. Why do RL papers increasingly report IQM with intervals?", r'''
import numpy as np

scores = np.array([500, 487, 500, 132, 500, 455, 41, 500, 498, 476])
rng = np.random.default_rng(0)
q1, q3 = np.percentile(scores, [25, 75])
iqm = scores[(scores >= q1) & (scores <= q3)].mean()
boot = [rng.choice(scores, len(scores)).mean() for _ in range(10_000)]
lo, hi = np.percentile(boot, [2.5, 97.5])
print(f"mean {scores.mean():.1f} · median {np.median(scores):.1f} · IQM {iqm:.1f} · 95% CI for the mean [{lo:.1f}, {hi:.1f}]")
print("Two bad seeds pull the mean down a lot; IQM is robust, and the interval shows how uncertain 10 seeds are.")
'''),
}

FIGURES = [
    ("rl-w1-l1", D + "agent-env.svg", "The agent acts; the environment returns the next state and a reward", "The loop every RL algorithm lives in.", 0),
    ("rl-w1-l2", D + "mdp.svg", "A three-state MDP with move and slip probabilities and a reward at the goal", "States, actions, probabilities, rewards.", 0),
    ("rl-w1-l3", D + "backup.svg", "Backup diagrams for the Bellman expectation and optimality equations", "Average for V^π, maximise for V*.", 1),
    ("rl-w1-l5", D + "gym-api.svg", "Gymnasium's reset and step calls, with terminated versus truncated", "Two calls, one interface for every environment.", 0),
    ("rl-w2-l2", D + "policy-iteration.svg", "Policy iteration alternates evaluation and greedy improvement", "Few loops, each a strictly better policy.", 0),
    ("rl-w2-l4", D + "gpi.svg", "Generalised policy iteration converging to the optimal policy and value", "Evaluation and improvement meet at the optimum.", 1),
    ("rl-w3-l2", D + "mc-control.svg", "Monte Carlo control: play, compute returns, average, improve", "No model, but whole episodes.", 0),
    ("rl-w3-l5", D + "dp-mc-td.svg", "Backups of DP, Monte Carlo and TD compared", "What each method looks at to update one state.", 0),
    ("rl-w4-l1", D + "cliff.svg", "CliffWalking with the optimal edge path and the safer path", "Same problem, two different answers.", 0),
    ("rl-w5-l1", D + "function-approx.svg", "A Q-table replaced by a network that generalises", "From tables to function approximation.", 1),
    ("rl-w5-l2", D + "dqn-arch.svg", "The Atari DQN network: stacked frames, three convolutions, a dense layer, one output per action", "Pixels in, Q-values out.", 0),
    ("rl-w5-l3", D + "replay-target.svg", "Replay buffer feeding an online network trained against a target network", "The two tricks that made deep Q-learning stable.", 0),
    ("rl-w5-l4", D + "dueling.svg", "Dueling head: value and advantage streams combined into Q", "Q = V + A − mean A.", 0),
    ("rl-w6-l2", D + "actor-critic.svg", "The critic's TD error weights the actor's update", "Actor chooses, critic judges.", 0),
    ("rl-w6-l3", D + "ppo-clip.svg", "PPO's clipped objective for positive and negative advantages", "No incentive to move the policy too far.", 1),
    ("rl-w6-l4", D + "trust-region.svg", "A KL trust region around the old policy", "Natural-gradient steps stay on its boundary.", 1),
    ("rl-w6-l5", D + "sac.svg", "SAC: replay buffer, twin critics, Gaussian actor, auto-tuned temperature", "Reward plus entropy, learned off-policy.", 0),
    ("rl-w7-l2", D + "ctde.svg", "Centralised critic with decentralised actors", "Train together, act alone.", 1),
    ("rl-w7-l3", D + "hrl.svg", "A manager sets subgoals; a worker reaches them", "Two timescales.", 0),
    ("rl-w7-l5", D + "rlhf.svg", "RLHF pipeline and the DPO shortcut", "From preferences to a better policy.", 0),
    ("rl-w8-l1", D + "mcts.svg", "Monte Carlo Tree Search: select, expand, evaluate, back up", "AlphaZero swaps rollouts for a value network.", 1),
    ("rl-w8-l2", D + "sim-to-real.svg", "Policies trained on randomised simulations transfer to a real robot", "Make the real world just another variation.", 0),
]

M = lambda title, wrong, right, why: {"title": title, "wrong": wrong, "right": right, "why": why}
MISTAKES = {
    "rl-w1-l1": [M("Optimising the next reward", "pick the action with the best immediate reward", "maximise the discounted return", "Good moves often pay off many steps later."),
                 M("Unseeded experiments", "env.reset()", "env.reset(seed=42); env.action_space.seed(42)", "Without seeds you can't tell an improvement from luck.")],
    "rl-w1-l2": [M("γ = 1 on a never-ending task", "gamma = 1.0", "gamma = 0.99", "Undiscounted returns can be infinite on continuing tasks."),
                 M("Rows of P that don't sum to 1", "P[s, a] = [0.9, 0.0, 0.0]", "assert np.allclose(P.sum(axis=2), 1)", "Every (s, a) must lead somewhere with total probability 1.")],
    "rl-w1-l3": [M("Giving a terminal state a value", "V[goal] = 1", "V[terminal] = 0; reward on the transition in", "The return after the episode ends is zero."),
                 M("Confusing V and Q", "π(s) = argmax V(s)", "π(s) = argmax_a Q(s, a)", "V has no actions to choose between.")],
    "rl-w1-l4": [M("Never exploring", "epsilon = 0", "epsilon = 0.1 (or optimistic init / UCB)", "Greedy agents lock onto the first decent arm."),
                 M("Sample average on a changing problem", "q += (r − q) / n", "q += alpha * (r − q)", "1/n stops adapting; a constant α tracks change.")],
    "rl-w1-l5": [M("Using the global RNG in an env", "np.random.normal(...)", "self.np_random.normal(...)", "Only self.np_random is seeded by reset(seed=...)."),
                 M("Old Gym API", "obs, reward, done, info = env.step(a)", "obs, reward, terminated, truncated, info = env.step(a)", "Gymnasium splits 'done' into terminated and truncated.")],
    "rl-w2-l1": [M("Forgetting the probabilities", "V[s] = R[s, a] + γ V[s']", "V[s] = Σ_a π(a|s) (R[s,a] + γ Σ_s' P V)", "Stochastic policies and dynamics need expectations."),
                 M("Stopping after a fixed number of sweeps", "for _ in range(10)", "loop until max |ΔV| < θ", "Convergence speed depends on γ and the problem.")],
    "rl-w2-l2": [M("Comparing policies with ==", "if new_policy == policy", "np.array_equal(new_policy, policy)", "== on arrays is element-wise and ambiguous in an if."),
                 M("Reading V as a success probability", "V(start) = 0.54 → 54% success", "V is discounted; simulate to measure success", "With γ < 1, late wins count for less.")],
    "rl-w2-l3": [M("Extracting the policy from a stale V", "policy from V before convergence", "one more Q = R + γPV after convergence", "Greedy actions need the final values."),
                 M("Value iteration on huge state spaces", "loop over every state of an image", "function approximation (Week 5)", "Sweeping all states is impossible beyond small MDPs.")],
    "rl-w2-l4": [M("Thinking GPI is an algorithm", "implement 'GPI'", "pick how to evaluate and how to improve", "GPI is the pattern; algorithms fill it in."),
                 M("Full evaluation every round", "evaluate to convergence before each improvement", "a few sweeps are usually enough", "Truncated evaluation reaches the same policy faster.")],
    "rl-w2-l5": [M("Trusting a model far into the future", "plan 100 steps with a learned model", "short rollouts, re-plan often", "Model errors compound with each step."),
                 M("Planning before any experience", "n_planning=50 from step 0", "plan from transitions you have actually seen", "An empty model has nothing to replay.")],
    "rl-w3-l1": [M("MC on a continuing task", "wait for the episode to end", "use TD methods", "There is no end, so no return to average."),
                 M("Every-visit when you want unbiased estimates", "update every visit", "first-visit MC", "Repeated visits share one return, biasing early estimates.")],
    "rl-w3-l2": [M("Greedy policy during learning", "always argmax Q", "ε-greedy (ε-soft) policy", "Unvisited actions never get a value."),
                 M("Too few episodes for the state space", "10,000 Blackjack hands", "hundreds of thousands, or TD", "MC estimates are noisy; rare states stay unreliable.")],
    "rl-w3-l3": [M("Off-policy MC on long episodes", "importance ratios over 500 steps", "short episodes or off-policy TD (Q-learning)", "Ratios explode or vanish exponentially."),
                 M("Forgetting to stop at a deviation", "keep updating after π ≠ a", "break when the target policy wouldn't take a", "The ratio is zero from there on.")],
    "rl-w3-l4": [M("Bootstrapping from a terminal state", "target = r + γ V[s_next] always", "target = r if terminated else r + γ V[s_next]", "Terminal states have no future value."),
                 M("Treating truncation like termination", "if terminated or truncated: V_next = 0", "only terminated zeroes V_next", "A time limit doesn't make the future worthless.")],
    "rl-w3-l5": [M("Calling TD unbiased", "TD target = true return", "TD target is biased (uses estimates)", "Its low variance is what makes it fast."),
                 M("Using DP without a model", "value iteration from samples", "TD or MC from samples", "DP needs P and R.")],
    "rl-w4-l1": [M("Choosing a' after the update", "update Q(s,a) then pick a'", "pick a' first, use Q(s', a') in the target, then act with a'", "SARSA's target must use the action it will actually take."),
                 M("Ties always to action 0", "np.argmax(Q[s]) with all zeros", "break ties at random", "The agent keeps trying the same action early on.")],
    "rl-w4-l2": [M("Expecting Q-learning to be safe while exploring", "deploy the ε-greedy learner near the cliff", "SARSA, or explore in simulation", "Q-learning values the greedy path, not the exploratory one."),
                 M("Constant ε forever", "epsilon = 0.1 at evaluation", "evaluate with ε = 0", "Exploration noise lowers measured performance.")],
    "rl-w4-l3": [M("One table for selection and evaluation", "target = r + γ max Q(s')", "Double Q: argmax with one table, value from the other", "Max over noisy estimates is biased upwards."),
                 M("Sampling the next action in Expected SARSA", "Q[s', a2]", "Σ π(a'|s') Q(s', a')", "The expectation removes sampling noise.")],
    "rl-w4-l4": [M("Bootstrapping past the episode end", "G += γⁿ V(s_{t+n}) always", "only if t + n < T", "After termination there is nothing to bootstrap."),
                 M("Same α for every n", "alpha = 0.5 for n = 1 and n = 32", "smaller α for larger n", "Longer returns have higher variance.")],
    "rl-w4-l5": [M("Not resetting traces", "e carries over between episodes", "e = 0 at every episode start", "Old episodes would receive credit for new rewards."),
                 M("Large α with λ near 1", "alpha = 0.9, lam = 1.0", "smaller α as λ grows", "Accumulating traces can diverge.")],
    "rl-w5-l1": [M("Differentiating through the target", "loss = (Q(s) − (r + γ Q(s'))) ** 2 with gradients on both", "compute the target under torch.no_grad()", "Semi-gradient TD is what's stable."),
                 M("Unscaled inputs", "raw positions in metres and velocities", "normalise observations", "Networks learn poorly from wildly different scales.")],
    "rl-w5-l2": [M("Training on consecutive steps", "update on the last transition only", "sample random minibatches from replay", "Correlated samples make gradients biased."),
                 M("Learning before the buffer has data", "train from step 1", "warm up (e.g. 1,000 steps) first", "Early minibatches are tiny and repetitive.")],
    "rl-w5-l3": [M("Target = online network", "target = q_net(s2).max(1)", "target = target_net(s2) …", "A target that moves with every update chases itself."),
                 M("Max with the target net only", "target_net(s2).max(1)", "Double DQN: argmax with q_net, value from target_net", "Reduces overestimation for free.")],
    "rl-w5-l4": [M("Forgetting importance weights in PER", "loss.mean()", "(weights * loss).mean()", "Prioritised sampling biases the gradient otherwise."),
                 M("Dueling without centring", "Q = V + A", "Q = V + A − A.mean()", "V and A are not identifiable without it.")],
    "rl-w5-l5": [M("Judging DQN by one evaluation", "stop when the last eval hit 500", "keep the best checkpoint; average several evals and seeds", "DQN performance oscillates."),
                 M("Using 'done' for truncation", "done = terminated or truncated in the target", "use terminated in (1 − done)", "Time limits aren't real terminal states.")],
    "rl-w6-l1": [M("Raw returns as weights", "loss = −Σ log π · G", "subtract a baseline (or normalise)", "Huge variance; learning is slow and erratic."),
                 M("Softmax then Categorical(probs)", "Categorical(probs=softmax(x))", "Categorical(logits=x)", "Logits are numerically safer.")],
    "rl-w6-l2": [M("Gradients through the advantage", "actor_loss = −(logp * advantage)", "advantage.detach()", "The actor shouldn't change the critic's estimate."),
                 M("No entropy bonus", "loss = actor + critic", "loss = actor + 0.5·critic − 0.01·entropy", "The policy collapses to one action too early.")],
    "rl-w6-l3": [M("Recomputing old log-probs", "old_logp = policy(states) inside the update", "store old_logp when collecting the rollout", "The ratio must compare with the policy that acted."),
                 M("Unnormalised advantages", "use raw GAE values", "normalise per mini-batch", "Scale differences destabilise the clipped objective.")],
    "rl-w6-l4": [M("KL of a distribution with itself", "kl_divergence(dist, dist)", "kl_divergence(old_dist_detached, new_dist)", "KL(p‖p) is identically zero — so are its derivatives."),
                 M("Inverting the Fisher matrix", "np.linalg.inv(F) @ g", "conjugate gradient with F·v products", "F has millions of rows for real networks.")],
    "rl-w6-l5": [M("Forgetting the tanh correction", "log_prob = dist.log_prob(x)", "log_prob − log(1 − tanh(x)² + ε)", "Squashing changes the density."),
                 M("Fixed α for every task", "ent_coef = 0.2", "ent_coef='auto'", "The right entropy weight depends on the reward scale.")],
    "rl-w7-l1": [M("Long imagined rollouts", "train only on 100-step model rollouts", "short rollouts mixed with real data", "Errors compound with horizon."),
                 M("Index 0 treated as 'none'", "idx = idx or random()", "idx if idx is not None else random()", "0 is a valid ensemble member.")],
    "rl-w7-l2": [M("Ignoring non-stationarity", "each agent treats others as fixed", "centralised critics, opponent modelling, self-play", "The others keep learning."),
                 M("Joint action spaces in a table", "Q over all agents' actions", "factorise (QMIX) or decentralise", "kᴺ joint actions blow up.")],
    "rl-w7-l3": [M("HRL for short dense-reward tasks", "manager + worker for CartPole", "flat PPO/SAC", "Hierarchy adds complexity without benefit."),
                 M("Stale high-level transitions", "reuse old (goal, outcome) pairs as-is", "relabel goals (HIRO, HER)", "The worker has changed since then.")],
    "rl-w7-l4": [M("Bonus for being near the goal", "+0.1 while close", "F = γΦ(s') − Φ(s)", "Agents loiter to farm the bonus."),
                 M("Shaping that changes the optimum", "reward partial progress arbitrarily", "potential-based shaping only", "Only potential-based shaping is guaranteed safe.")],
    "rl-w7-l5": [M("No KL penalty in RLHF", "maximise reward model score", "score − β·KL(π ‖ π_SFT)", "The policy finds reward-model exploits."),
                 M("Trusting the reward model everywhere", "optimise until the score stops rising", "hold out human evals; watch for reward hacking", "A proxy is only good near its training data.")],
    "rl-w8-l1": [M("Picking the move with the best average", "max by W/N", "max by visit count N", "Visit counts are the more robust signal."),
                 M("Backing up values from one player's view", "same sign at every level", "flip perspective each ply", "Each node must score from the mover's point of view.")],
    "rl-w8-l2": [M("Training on one simulator setting", "default physics only", "randomise mass, friction, delays", "The real robot is never exactly the simulator."),
                 M("Changing a parameter but not its derived values", "u.masspole *= 2", "also update total_mass and polemass_length", "CartPole caches values computed from them.")],
    "rl-w8-l3": [M("Evaluating a new policy on its own logs", "average reward of logged actions", "inverse propensity scoring (or a real A/B test)", "Logs reflect the old policy's choices."),
                 M("Optimising clicks only", "reward = click", "include long-term signals (retention, satisfaction)", "Clickbait wins short-term metrics.")],
    "rl-w8-l4": [M("One seed", "train once, report the score", "≥ 5 seeds, mean ± CI (or IQM)", "RL results vary wildly between seeds."),
                 M("Evaluating with exploration on", "report training returns with ε = 0.1", "separate deterministic evaluation", "Exploration noise hides the policy's skill.")],
    "rl-w8-l5": [M("Updating a different network than the one acting", "agent = PPOAgent(...) inside the loop", "one model collects data and is updated", "The policy never improves otherwise."),
                 M("Treating time limits as failures", "done = terminated or truncated, V_next = 0", "bootstrap V(s') when truncated", "CartPole's 500-step cut-off is not a crash.")],
}

R_ = lambda title, url, kind: {"title": title, "url": url, "kind": kind}
SB = "http://incompleteideas.net/book/the-book-2nd.html"
AX = "https://arxiv.org/abs/"
RESOURCES = {
    "rl-w1-l1": [R_("Sutton & Barto — Reinforcement Learning: An Introduction (2nd ed., free)", SB, "Book"), R_("Hugging Face Deep RL course", "https://huggingface.co/learn/deep-rl-course/unit0/introduction", "Course")],
    "rl-w1-l2": [R_("David Silver's RL course — lecture 2: MDPs", "https://www.davidsilver.uk/teaching/", "Course"), R_("Spinning Up: key concepts", "https://spinningup.openai.com/en/latest/spinningup/rl_intro.html", "Guide")],
    "rl-w1-l3": [R_("Sutton & Barto, chapter 3: finite MDPs", SB, "Book"), R_("Spinning Up: value functions and Bellman equations", "https://spinningup.openai.com/en/latest/spinningup/rl_intro.html", "Guide")],
    "rl-w1-l4": [R_("Sutton & Barto, chapter 2: multi-armed bandits", SB, "Book"), R_("Finite-time Analysis of the Multiarmed Bandit Problem (UCB1)", "https://link.springer.com/article/10.1023/A:1013689704352", "Paper")],
    "rl-w1-l5": [R_("Gymnasium documentation", "https://gymnasium.farama.org/", "Docs"), R_("Gymnasium: create a custom environment", "https://gymnasium.farama.org/introduction/create_custom_env/", "Docs")],
    "rl-w2-l1": [R_("Sutton & Barto, chapter 4: dynamic programming", SB, "Book"), R_("FrozenLake environment", "https://gymnasium.farama.org/environments/toy_text/frozen_lake/", "Docs")],
    "rl-w2-l2": [R_("Sutton & Barto, section 4.3: policy iteration", SB, "Book"), R_("David Silver's RL course — lecture 3: planning by DP", "https://www.davidsilver.uk/teaching/", "Course")],
    "rl-w2-l3": [R_("Sutton & Barto, section 4.4: value iteration", SB, "Book"), R_("Hugging Face Deep RL course, unit 2", "https://huggingface.co/learn/deep-rl-course/unit2/introduction", "Course")],
    "rl-w2-l4": [R_("Sutton & Barto, section 4.6: generalised policy iteration", SB, "Book"), R_("Spinning Up: kinds of RL algorithms", "https://spinningup.openai.com/en/latest/spinningup/rl_intro2.html", "Guide")],
    "rl-w2-l5": [R_("Sutton & Barto, chapter 8: planning and learning (Dyna)", SB, "Book"), R_("Model-Based Reinforcement Learning: A Survey", AX + "2006.16712", "Paper")],
    "rl-w3-l1": [R_("Sutton & Barto, chapter 5: Monte Carlo methods", SB, "Book"), R_("Blackjack environment", "https://gymnasium.farama.org/environments/toy_text/blackjack/", "Docs")],
    "rl-w3-l2": [R_("Sutton & Barto, section 5.3–5.4: MC control", SB, "Book"), R_("Gymnasium tutorial: solving Blackjack with Q-learning", "https://gymnasium.farama.org/introduction/train_agent/", "Tutorial")],
    "rl-w3-l3": [R_("Sutton & Barto, sections 5.5–5.7: importance sampling", SB, "Book"), R_("Safe and Efficient Off-Policy Reinforcement Learning (Retrace)", AX + "1606.02647", "Paper")],
    "rl-w3-l4": [R_("Sutton & Barto, chapter 6: temporal-difference learning", SB, "Book"), R_("Learning to Predict by the Methods of Temporal Differences (Sutton, 1988)", "https://link.springer.com/article/10.1007/BF00115009", "Paper")],
    "rl-w3-l5": [R_("Sutton & Barto, section 6.2: advantages of TD", SB, "Book"), R_("David Silver's RL course — lecture 4: model-free prediction", "https://www.davidsilver.uk/teaching/", "Course")],
    "rl-w4-l1": [R_("Sutton & Barto, section 6.4: SARSA", SB, "Book"), R_("CliffWalking environment", "https://gymnasium.farama.org/environments/toy_text/cliff_walking/", "Docs")],
    "rl-w4-l2": [R_("Q-learning (Watkins & Dayan, 1992)", "https://link.springer.com/article/10.1007/BF00992698", "Paper"), R_("Sutton & Barto, section 6.5: Q-learning", SB, "Book")],
    "rl-w4-l3": [R_("Double Q-learning (van Hasselt, 2010)", "https://papers.nips.cc/paper/3964-double-q-learning", "Paper"), R_("Sutton & Barto, sections 6.6–6.7", SB, "Book")],
    "rl-w4-l4": [R_("Sutton & Barto, chapter 7: n-step bootstrapping", SB, "Book"), R_("David Silver's RL course — lecture 4", "https://www.davidsilver.uk/teaching/", "Course")],
    "rl-w4-l5": [R_("Sutton & Barto, chapter 12: eligibility traces", SB, "Book"), R_("True Online TD(λ) (van Seijen & Sutton)", AX + "1512.04087", "Paper")],
    "rl-w5-l1": [R_("Sutton & Barto, chapter 9: on-policy prediction with approximation", SB, "Book"), R_("Spinning Up: deep RL resources", "https://spinningup.openai.com/en/latest/spinningup/keypapers.html", "Guide")],
    "rl-w5-l2": [R_("Playing Atari with Deep Reinforcement Learning (Mnih et al., 2013)", AX + "1312.5602", "Paper"), R_("Human-level control through deep RL (Nature, 2015)", "https://www.nature.com/articles/nature14236", "Paper")],
    "rl-w5-l3": [R_("Deep RL with Double Q-learning (van Hasselt et al.)", AX + "1509.06461", "Paper"), R_("CleanRL DQN implementation", "https://docs.cleanrl.dev/rl-algorithms/dqn/", "Code")],
    "rl-w5-l4": [R_("Dueling Network Architectures (Wang et al.)", AX + "1511.06581", "Paper"), R_("Prioritized Experience Replay (Schaul et al.)", AX + "1511.05952", "Paper")],
    "rl-w5-l5": [R_("Rainbow: Combining Improvements in Deep RL", AX + "1710.02298", "Paper"), R_("Stable-Baselines3 DQN", "https://stable-baselines3.readthedocs.io/en/master/modules/dqn.html", "Docs")],
    "rl-w6-l1": [R_("Policy Gradient Methods for RL with Function Approximation (Sutton et al., 1999)", "https://papers.nips.cc/paper/1713-policy-gradient-methods-for-reinforcement-learning-with-function-approximation", "Paper"), R_("Spinning Up: vanilla policy gradient", "https://spinningup.openai.com/en/latest/algorithms/vpg.html", "Guide")],
    "rl-w6-l2": [R_("Asynchronous Methods for Deep RL (A3C)", AX + "1602.01783", "Paper"), R_("High-Dimensional Continuous Control Using GAE", AX + "1506.02438", "Paper")],
    "rl-w6-l3": [R_("Proximal Policy Optimization Algorithms", AX + "1707.06347", "Paper"), R_("The 37 Implementation Details of PPO", "https://iclr-blog-track.github.io/2022/03/25/ppo-implementation-details/", "Article")],
    "rl-w6-l4": [R_("Trust Region Policy Optimization", AX + "1502.05477", "Paper"), R_("Spinning Up: TRPO", "https://spinningup.openai.com/en/latest/algorithms/trpo.html", "Guide")],
    "rl-w6-l5": [R_("Soft Actor-Critic Algorithms and Applications", AX + "1812.05905", "Paper"), R_("Addressing Function Approximation Error in Actor-Critic Methods (TD3)", AX + "1802.09477", "Paper")],
    "rl-w7-l1": [R_("When to Trust Your Model: MBPO", AX + "1906.08253", "Paper"), R_("Mastering Diverse Domains through World Models (DreamerV3)", AX + "2301.04104", "Paper")],
    "rl-w7-l2": [R_("Multi-Agent Actor-Critic for Mixed Environments (MADDPG)", AX + "1706.02275", "Paper"), R_("PettingZoo", "https://pettingzoo.farama.org/", "Docs")],
    "rl-w7-l3": [R_("Data-Efficient Hierarchical RL (HIRO)", AX + "1805.08296", "Paper"), R_("Hindsight Experience Replay", AX + "1707.01495", "Paper")],
    "rl-w7-l4": [R_("Policy invariance under reward transformations (Ng, Harada & Russell, 1999)", "https://people.eecs.berkeley.edu/~pabbeel/cs287-fa09/readings/NgHaradaRussell-shaping-ICML1999.pdf", "Paper"), R_("Generative Adversarial Imitation Learning", AX + "1606.03476", "Paper")],
    "rl-w7-l5": [R_("Training language models to follow instructions with human feedback (InstructGPT)", AX + "2203.02155", "Paper"), R_("Direct Preference Optimization", AX + "2305.18290", "Paper")],
    "rl-w8-l1": [R_("Mastering the game of Go with deep neural networks and tree search (Nature, 2016)", "https://www.nature.com/articles/nature16961", "Paper"), R_("MuZero: Mastering Atari, Go, Chess and Shogi by Planning with a Learned Model", AX + "1911.08265", "Paper")],
    "rl-w8-l2": [R_("Domain Randomization for Sim-to-Real Transfer", AX + "1703.06907", "Paper"), R_("Solving Rubik's Cube with a Robot Hand (OpenAI)", AX + "1910.07113", "Paper")],
    "rl-w8-l3": [R_("A Contextual-Bandit Approach to News Article Recommendation (LinUCB)", AX + "1003.0146", "Paper"), R_("Top-K Off-Policy Correction for a REINFORCE Recommender System", AX + "1812.02353", "Paper")],
    "rl-w8-l4": [R_("Deep Reinforcement Learning that Matters", AX + "1709.06560", "Paper"), R_("Deep RL at the Edge of the Statistical Precipice (rliable)", AX + "2108.13264", "Paper")],
    "rl-w8-l5": [R_("Stable-Baselines3 PPO", "https://stable-baselines3.readthedocs.io/en/master/modules/ppo.html", "Docs"), R_("CleanRL PPO implementation", "https://docs.cleanrl.dev/rl-algorithms/ppo/", "Code")],
}

Q = lambda q, right, wrong, why, code=None: {"q": q, "right": right, "wrong": wrong, "why": why, "code": code}
QUIZZES = {
    1: [Q("What does an RL agent try to maximise?", "The expected (discounted) return", ["The next reward", "The number of steps", "The accuracy of its predictions"], "Good actions often pay off later."),
        Q("What is the credit assignment problem?", "Working out which earlier actions caused a later reward", ["Splitting rewards between agents", "Paying for compute", "Choosing a learning rate"], "Rewards can arrive long after the actions that earned them."),
        Q("What does the Markov property say?", "The next state depends only on the current state and action", ["All states are equally likely", "Rewards are always positive", "The policy never changes"], "The current state summarises the past."),
        Q("With γ = 0.99, roughly how much is a reward 100 steps away worth?", "About 37% of an immediate reward", ["Nothing", "99%", "1%"], "0.99¹⁰⁰ ≈ 0.366."),
        Q("How is V^π(s) defined?", "The expected return starting in s and following π", ["The reward in s", "The best action in s", "The probability of visiting s"], "It's an expectation over future rewards."),
        Q("Why is Q* enough to act optimally?", "π*(s) = argmax_a Q*(s, a)", ["Q* stores the policy table", "Q* includes the model", "It isn't — you also need V*"], "Pick the action with the highest optimal value."),
        Q("In the 10-armed testbed, why does pure greedy do badly?", "It never explores, so it locks onto a suboptimal arm", ["It explores too much", "It needs a GPU", "It can't compute averages"], "Exploration finds the best arm."),
        Q("What does UCB add to each action's estimate?", "A bonus that grows for rarely tried actions", ["Random noise", "A penalty for new actions", "The discount factor"], "Uncertainty is treated as opportunity."),
        Q("What does Gymnasium's step() return?", "obs, reward, terminated, truncated, info", ["obs, reward, done, info", "action, reward", "state, value"], "terminated and truncated replaced Gym's done."),
        Q("Which random generator should a custom environment use?", "self.np_random, seeded by reset(seed=...)", ["np.random", "random.random", "time.time()"], "Otherwise seeding the env doesn't make it repeatable."),
        ],
    2: [Q("What does dynamic programming need that model-free RL doesn't?", "The transition probabilities and reward function", ["A neural network", "A replay buffer", "Human demonstrations"], "DP plans with a known model."),
        Q("Why does iterative policy evaluation converge?", "The Bellman operator is a γ-contraction", ["It visits every state once", "It uses random sampling", "The policy is deterministic"], "Each sweep shrinks the error by a factor of γ."),
        Q("What does the policy improvement step do?", "Makes the policy greedy with respect to the current values", ["Adds random noise", "Re-estimates the model", "Lowers γ"], "The new policy is never worse."),
        Q("Why does policy iteration stop after finitely many steps?", "There are finitely many deterministic policies and each step strictly improves", ["γ < 1", "It uses a time limit", "Values are bounded by 1"], "No policy can repeat."),
        Q("Value iteration replaces the policy-evaluation sum with…", "A max over actions", ["An average over states", "A random sample", "A neural network"], "It applies the Bellman optimality equation."),
        Q("On slippery FrozenLake, why is V(start) lower than the success rate?", "V is discounted, so late wins count less", ["The simulator is wrong", "V includes holes twice", "Success rates are inflated"], "With γ = 0.99 a win after 40 steps is worth 0.99⁴⁰."),
        Q("What is generalised policy iteration?", "Any interleaving of evaluation and improvement", ["A specific algorithm", "Policy iteration with neural nets", "A way to pick γ"], "Most RL algorithms fit the pattern."),
        Q("How does a smaller γ affect value iteration?", "It converges in fewer sweeps", ["It never converges", "It needs more sweeps", "It has no effect"], "The contraction is faster."),
        Q("What does Dyna-Q add to Q-learning?", "Extra updates from transitions replayed out of a learned model", ["A target network", "Importance sampling", "Eligibility traces"], "Planning reuses each real step many times."),
        Q("What is the main risk of model-based RL?", "Model errors compound over long imagined rollouts", ["It can't use rewards", "It needs human labels", "It ignores the state"], "Short rollouts and ensembles help."),
        ],
    3: [Q("When can Monte Carlo methods update a state's value?", "Only after the episode ends", ["After every step", "Before the episode starts", "Never"], "They need the complete return."),
        Q("Why is the MC estimate unbiased?", "It averages real returns, not estimates", ["It uses a model", "It uses γ = 1", "It bootstraps"], "No estimate feeds into the target."),
        Q("What does exploring starts guarantee?", "Every state–action pair is the start of some episodes", ["Faster episodes", "A deterministic policy", "No discounting"], "So every Q(s, a) gets estimated."),
        Q("In off-policy MC, what is the importance ratio?", "Π π(a|s) / b(a|s) along the trajectory", ["Σ rewards", "The discount factor", "The episode length"], "It reweights returns from b to look like π."),
        Q("Why does weighted IS usually beat ordinary IS?", "Much lower variance", ["It is unbiased", "It needs fewer episodes to start", "It doesn't need b"], "It's biased early but far more stable."),
        Q("What happens to importance ratios on long episodes?", "Their variance explodes", ["They converge to 1 exactly", "They shrink to 0 always", "Nothing"], "Products of many ratios are extreme."),
        Q("What is the TD(0) error?", "r + γV(s') − V(s)", ["G − V(s)", "V(s') − V(s)", "r − V(s)"], "Target minus current estimate after one step."),
        Q("Why does TD often learn faster than MC?", "Lower-variance targets that update every step", ["It is unbiased", "It uses a model", "It ignores rewards"], "Bootstrapping trades a little bias for much less variance."),
        Q("Which method works for continuing (never-ending) tasks?", "TD", ["Monte Carlo", "Exploring starts", "First-visit MC"], "TD doesn't wait for an episode to end."),
        Q("When bootstrapping, how should a time-limit truncation be treated?", "Still bootstrap from V(s')", ["Set V(s') to 0", "Discard the episode", "Treat it as a goal"], "The task didn't end — the clock did."),
        ],
    4: [Q("Why is SARSA called on-policy?", "Its target uses the action the behaviour policy actually takes next", ["It needs a model", "It never explores", "It uses importance sampling"], "It learns the value of the policy it follows."),
        Q("On CliffWalking with ε = 0.1, which method earns more return while training?", "SARSA", ["Q-learning", "Both the same", "Neither ever finishes"], "SARSA learns a path that survives exploration."),
        Q("Which greedy path does Q-learning learn on CliffWalking?", "The shortest path along the cliff edge", ["The top row", "A random path", "No path"], "It values the greedy policy, ignoring exploration risk."),
        Q("What is maximisation bias?", "max over noisy estimates is biased upwards", ["Rewards are clipped", "Learning rates are too high", "Discounting is too strong"], "Noise above zero gets picked."),
        Q("How does Double Q-learning remove it?", "One table picks the action, the other estimates its value", ["It doubles the learning rate", "It uses two agents", "It averages two rewards"], "Selection and evaluation use independent noise."),
        Q("What does Expected SARSA average over?", "The next action under the policy", ["The next state under the model", "Past episodes", "Random seeds"], "That removes sampling noise from a'."),
        Q("What does n = 1 n-step TD equal?", "TD(0)", ["Monte Carlo", "Value iteration", "Q-learning"], "n = ∞ is Monte Carlo."),
        Q("On the 19-state random walk, which n learned fastest in the lesson?", "An intermediate n (8)", ["n = 1", "n = 32", "All the same"], "Intermediate n balances bias and variance."),
        Q("What does an eligibility trace record?", "How recently and often each state was visited", ["The reward of each state", "The policy", "The model"], "Recent states share in each TD error."),
        Q("What can happen to TD(λ) with λ = 1 and a large α?", "It can diverge", ["It becomes Q-learning", "It always converges faster", "It stops updating"], "Accumulating traces amplify updates."),
        ],
    5: [Q("Why is the update 'semi-gradient'?", "The target r + γV(s') is treated as a constant", ["Only half the weights update", "It uses half the data", "It skips the bias"], "Differentiating through the target is unstable."),
        Q("What is the deadly triad?", "Function approximation, bootstrapping and off-policy learning together", ["Exploration, exploitation and reward", "Actor, critic and target", "CPU, GPU and RAM"], "Combined, they can make values diverge."),
        Q("What does experience replay fix?", "Correlated consecutive samples", ["Reward scaling", "The exploration rate", "Model errors"], "Random minibatches are close to independent."),
        Q("What does a target network provide?", "A slowly changing target for the TD update", ["Faster exploration", "A second policy", "A model of the environment"], "The online net stops chasing itself."),
        Q("What does Double DQN change?", "The online network selects a', the target network scores it", ["It adds a second replay buffer", "It doubles the batch size", "It uses two environments"], "A one-line fix for overestimation."),
        Q("What does the dueling architecture estimate separately?", "State value V(s) and advantages A(s, a)", ["Rewards and costs", "Policy and model", "Mean and variance"], "Combined as Q = V + A − mean A."),
        Q("Why does prioritised replay need importance weights?", "Non-uniform sampling biases the gradient", ["To save memory", "To speed up sampling", "They are optional decoration"], "Weights correct the bias, annealed by β."),
        Q("How did the 2015 DQN agent perform across 49 Atari games?", "Human-level on 29 of them, with one set of hyperparameters", ["Superhuman on all", "It only played one game", "It used game-specific features"], "A single architecture for every game."),
        Q("Why stack 4 frames as DQN's input?", "So the network can see motion", ["To save memory", "To add noise", "To slow the game down"], "A single frame has no velocity information."),
        Q("Why keep the best checkpoint when training DQN?", "Performance can collapse and recover during training", ["The last one is always worse", "Checkpoints are free", "SB3 requires it"], "Learning curves oscillate."),
        ],
    6: [Q("What does the policy gradient theorem give you?", "∇J = E[∇ log π(a|s) · return] without differentiating the state distribution", ["The optimal policy directly", "A model of the environment", "The value function"], "That makes policy gradients practical."),
        Q("Why subtract a baseline in REINFORCE?", "It lowers variance without adding bias", ["It adds exploration", "It speeds up the environment", "It removes the need for returns"], "Any state-dependent baseline keeps the gradient unbiased."),
        Q("In actor-critic, what does the critic provide?", "A low-variance estimate of how good an action was (the advantage)", ["The actions", "The rewards", "The environment model"], "Usually via the TD error."),
        Q("What does the entropy bonus do?", "Keeps the policy exploratory", ["Speeds up the critic", "Reduces variance", "Clips the ratio"], "Without it the policy can collapse early."),
        Q("What does PPO clip?", "The probability ratio π_new / π_old", ["The reward", "The gradient norm only", "The learning rate"], "Outside [1 − ε, 1 + ε] there's no incentive to move further."),
        Q("Which GAE λ gives one-step TD errors as advantages?", "0", ["1", "0.95", "γ"], "λ = 1 gives Monte Carlo returns minus V."),
        Q("What does TRPO constrain?", "The KL divergence between old and new policies", ["The reward", "The number of epochs", "The batch size"], "It's a trust region in policy space."),
        Q("How does TRPO apply F⁻¹ without forming it?", "Conjugate gradient with Fisher-vector products", ["Matrix inversion", "Random search", "Line search only"], "Only F·v products are needed."),
        Q("What does SAC add to the RL objective?", "An entropy term weighted by α", ["A KL penalty to a reference", "A reward model", "A clipping term"], "Maximise reward AND randomness."),
        Q("Why does SAC use two critics?", "Taking the minimum reduces overestimation", ["Two actions per step", "To double the batch", "One for each GPU"], "Clipped double-Q, from TD3."),
        ],
    7: [Q("Why do model-based agents use short imagined rollouts?", "Model errors compound with horizon", ["Long rollouts are illegal", "To save disk space", "Models can only predict one step"], "MBPO uses just a few steps."),
        Q("What does ensemble disagreement indicate?", "Where the model is uncertain", ["The reward scale", "The best action", "The learning rate"], "Use it to stop or penalise rollouts."),
        Q("Why is multi-agent learning non-stationary?", "The other agents keep changing their policies", ["The environment has no states", "Rewards are random", "γ changes"], "Each agent's world is moving."),
        Q("What is CTDE?", "Centralised training with decentralised execution", ["Central tree depth expansion", "Constant temporal difference estimates", "Continuous training, discrete evaluation"], "Shared critic in training, local actors at run time."),
        Q("In the stag hunt, what decides which equilibrium independent learners reach?", "How they explore (e.g. optimistic initial values)", ["The discount factor only", "The number of agents", "Nothing — always the best one"], "Both outcomes are equilibria."),
        Q("In HIRO-style hierarchical RL, what does the manager output?", "Subgoals for the worker", ["Primitive actions", "Rewards", "Model parameters"], "The worker is rewarded for reaching them."),
        Q("Which reward shaping is guaranteed not to change the optimal policy?", "Potential-based: F = γΦ(s') − Φ(s)", ["Any positive bonus", "A bonus near the goal", "Clipping rewards"], "Ng, Harada and Russell (1999)."),
        Q("What does GAIL use as the reward?", "A discriminator's judgement of how expert-like (s, a) looks", ["Human ratings", "The environment's reward", "A fixed constant"], "No hand-written reward needed."),
        Q("What loss trains an RLHF reward model?", "Bradley–Terry: −log σ(r_chosen − r_rejected)", ["Mean squared error to 1", "Cross-entropy over tokens", "Hinge loss on lengths"], "It learns from pairwise preferences."),
        Q("What does DPO remove from RLHF?", "The separate reward model and the RL loop", ["The preference data", "The reference model", "The base LLM"], "It optimises the policy directly on preference pairs."),
        ],
    8: [Q("In AlphaZero, what replaces MCTS's random rollouts?", "The value head of the neural network", ["Human games", "A heuristic score", "Minimax"], "And the policy head guides selection."),
        Q("Which move does MCTS usually play after searching?", "The most-visited move", ["The move with the best single rollout", "A random move", "The first expanded move"], "Visit counts are robust."),
        Q("What did MuZero learn that AlphaZero was given?", "A model of the game's dynamics", ["The reward", "The board size", "The policy"], "It plans inside a learned latent model."),
        Q("What is domain randomisation?", "Training across many simulated variations of physics and visuals", ["Randomising the reward", "Random initial weights", "Random seeds only"], "So the real world is just another variation."),
        Q("Which simulators are current for robot learning?", "MuJoCo / MJX and NVIDIA Isaac Lab", ["OpenAI Gym robotics only", "Isaac Gym (still developed)", "PyBullet only"], "Isaac Lab succeeded Isaac Gym."),
        Q("What does LinUCB add to a linear estimate of an item's reward?", "An uncertainty bonus for the current context", ["A random reward", "A popularity score", "A discount"], "Optimism under uncertainty, per context."),
        Q("Which RL algorithm did YouTube's 2019 recommender paper use?", "REINFORCE with off-policy correction", ["DQN", "AlphaZero", "SARSA"], "Chen et al., 'Top-K Off-Policy Correction'."),
        Q("What is CartPole-v1's 'solved' threshold?", "An average return of 475", ["195", "500 in one episode", "1,000"], "195 was the threshold for the old v0."),
        Q("Why report results over several seeds?", "Single runs vary hugely in RL", ["Seeds make training faster", "Libraries require it", "To use more GPUs"], "Report mean ± interval or IQM."),
        Q("In the capstone PPO loop, why bootstrap at a time-limit truncation?", "The episode was cut short, not failed — future value remains", ["To speed up training", "Gymnasium requires it", "It reduces memory"], "Treating truncation as failure biases values down."),
        ],
}
QUIZ_WEEK_NAMES = {1: "RL Foundations", 2: "Dynamic Programming", 3: "Monte Carlo Methods", 4: "Temporal Difference Learning",
                   5: "Deep Q-Networks", 6: "Policy Gradient Methods", 7: "Advanced RL", 8: "RL in Practice"}
INSTALLS = {w: '%pip install -q "gymnasium[classic-control,toy-text,box2d]" stable-baselines3' for w in range(1, 9)}


def apply_content() -> list[str]:
    lf, log = LessonFile(FILE), []
    for key, ex in EXERCISES.items():
        if not re.search(r"type:\s*'exercise'", lf.body(key)):
            lf.insert_after(key, -1, ex)
            log.append(f"exercise {key}")
    for key, src, alt, cap, pos in FIGURES:
        if not lf.has(key, src):
            obj = {"type": "figure", "src": src, "alt": alt, "caption": cap}
            lf.insert_before_exercise(key, obj) if pos == "ex" else lf.insert_after(key, pos, obj)
            log.append(f"figure   {key} ← {Path(src).stem}")
    for key, items in MISTAKES.items():
        if not (lf.has(key, "type:`mistakes`") or lf.has(key, "type:'mistakes'")):
            lf.insert_after(key, -1, {"type": "mistakes", "lang": "python", "items": items})
    for key, items in RESOURCES.items():
        if not (lf.has(key, "type:`resources`") or lf.has(key, "type:'resources'")):
            lf.insert_after(key, -1, {"type": "resources", "items": items})
    for k, wk in re.findall(rf"\nL\['({PREFIX}-w(\d)-l\d)'\]", lf.text):
        lf.set_top_field(k, "colab", f"assets/notebooks/{PREFIX}/week-{wk}.ipynb")
    lf.save()
    txt = lf.path.read_text(encoding="utf-8")
    lf.path.write_text(re.sub(r"\{ type:`(\w+)`", r"{ type:'\1'", txt), encoding="utf-8", newline="\n")
    return log


def _bind():
    for name in ("FILE", "COURSE", "PREFIX", "LESSON_TITLES", "QUIZZES", "INSTALLS"):
        setattr(G, name, globals()[name])
    G.WEEK_NAMES = QUIZ_WEEK_NAMES
    G.DB_TITLES = None
    G.NB_TIP = ("> Tip: **File → Save a copy in Drive** first. Everything runs on the free CPU runtime; cells that train "
                "agents (DQN, REINFORCE, PPO, SAC) take one to three minutes each. Results are seeded, so you should see the "
                "same numbers as the lesson.")


if __name__ == "__main__":
    assert all(len(v) == 10 for v in QUIZZES.values()) and len(QUIZZES) == 8 and len(EXERCISES) == 38, len(EXERCISES)
    assert len(MISTAKES) == 40 and len(RESOURCES) == 40
    _bind()
    if "--sql-only" not in sys.argv:
        for line in apply_content() + G.update_seed():
            print(" ", line)
        if "--no-notebooks" not in sys.argv:
            for line in G.build_notebooks():
                print(" ", line)
    print("  SQL ->", G.build_sql())
