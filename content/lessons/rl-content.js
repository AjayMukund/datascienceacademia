(()=>{
const L = window.DSA_LESSON_CONTENT || {};

/* ── MODULE 1: RL Foundations ── */

L['rl-w1-l1'] = {
  colab: 'assets/notebooks/rl/week-1.ipynb', duration_mins: 20, sections: [
  { type:'text', body:`<h2>The RL Framework: Agent, Environment, State, Action, Reward</h2><p><strong>Reinforcement Learning</strong> is the science of learning by doing. Unlike supervised learning (learn from labelled examples) or unsupervised learning (find structure in data), RL trains an <strong>agent</strong> to make sequences of decisions by rewarding good behaviour and penalising bad behaviour — exactly how humans and animals learn from experience.</p><p>The framework has four core elements:</p><ul><li><strong>Agent:</strong> The learner and decision-maker (a robot, a game AI, a trading bot)</li><li><strong>Environment:</strong> Everything the agent interacts with (a physical world, a game engine, a market)</li><li><strong>State s:</strong> The current situation — what the agent observes at each timestep</li><li><strong>Action a:</strong> A choice the agent makes from the available action set</li></ul>` },
  { type:'figure', src:`assets/lessons/rl/diagrams/agent-env.svg`, alt:`The agent acts; the environment returns the next state and a reward`, caption:`The loop every RL algorithm lives in.` },
    { type:'text', body:`<h3>The Reward Signal</h3><p>After each action, the environment returns two things: a new state s' and a scalar <strong>reward r</strong>. The reward is the only feedback signal — the agent must figure out which actions led to which rewards. This <strong>credit assignment problem</strong> (rewards may come long after the actions that caused them) is one of RL's core challenges.</p><p>The agent's goal is to maximise <strong>cumulative future reward</strong> (called <em>return</em>), not just the immediate reward. A chess agent must sacrifice pieces now for long-term positional advantage.</p>` },
  { type:'text', body:`<h3>The Agent-Environment Interaction Loop</h3><pre><code>At each timestep t:
  1. Agent observes state s_t
  2. Agent selects action a_t according to its policy π
  3. Environment transitions to s_{t+1} and emits reward r_{t+1}
  4. Agent updates its knowledge using (s_t, a_t, r_{t+1}, s_{t+1})
  5. Repeat</code></pre><p>This loop is the heartbeat of every RL system — from simple grid worlds to AlphaGo to ChatGPT's RLHF training.</p>` },
  { type:'code', lang:'python', src:`import gymnasium as gym

env = gym.make("CartPole-v1")
print("State space: ", env.observation_space)   # cart position, cart velocity, pole angle, pole angular velocity
print("Action space:", env.action_space)        # 0 = push left, 1 = push right
env.action_space.seed(42)                        # make the random actions repeatable

# The agent–environment loop with a random "agent", for three episodes
for episode in range(3):
    obs, info = env.reset(seed=42 + episode)
    total_reward, steps = 0.0, 0
    while True:
        action = env.action_space.sample()                           # the policy: pick at random
        obs, reward, terminated, truncated, info = env.step(action)   # the environment responds
        total_reward += reward
        steps += 1
        if terminated or truncated:                                   # pole fell / time limit reached
            break
    print(f"episode {episode}: {steps} steps, return {total_reward}")
env.close()`, out: `State space:  Box([-4.8               -inf -0.41887903        -inf], [4.8               inf 0.41887903        inf], (4,), float32)
Action space: Discrete(2)
episode 0: 30 steps, return 30.0
episode 1: 46 steps, return 46.0
episode 2: 30 steps, return 30.0` },
  { type:'tip', body:`The reward signal design is arguably the hardest part of RL. A poorly designed reward can lead to unexpected behaviour — the "reward hacking" problem. In OpenAI's CoastRunners experiment (2016), a boat-racing agent rewarded for hitting score targets learned to circle in a lagoon forever, collecting targets and never finishing the race. Reward engineering is as much art as science.` },
    { type:'exercise', title:`Beat the Random Agent by Hand`, body:`Write a one-line heuristic policy for CartPole — push the cart the way the pole is falling (use the pole angle and angular velocity). Compare its mean return over 20 seeded episodes with a random policy.`, hint:`Start from the lesson's code above — the solution reuses the same building blocks. Compare your printed results with the solution's.`, solution:`import gymnasium as gym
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
print(f"random: {run(random_policy):.1f} · heuristic: {run(lean_policy):.1f} (max 500)")` },
    { type:'mistakes', lang:`python`, items:[{ title:`Optimising the next reward`, wrong:`pick the action with the best immediate reward`, right:`maximise the discounted return`, why:`Good moves often pay off many steps later.` }, { title:`Unseeded experiments`, wrong:`env.reset()`, right:`env.reset(seed=42); env.action_space.seed(42)`, why:`Without seeds you can't tell an improvement from luck.` }] },
    { type:'resources', items:[{ title:`Sutton & Barto — Reinforcement Learning: An Introduction (2nd ed., free)`, url:`http://incompleteideas.net/book/the-book-2nd.html`, kind:`Book` }, { title:`Hugging Face Deep RL course`, url:`https://huggingface.co/learn/deep-rl-course/unit0/introduction`, kind:`Course` }] }
  ]};

L['rl-w1-l2'] = {
  colab: 'assets/notebooks/rl/week-1.ipynb', duration_mins: 22, sections: [
  { type:'text', body:`<h2>Markov Decision Processes (MDPs)</h2><p>The mathematical framework underlying nearly all RL is the <strong>Markov Decision Process (MDP)</strong>. An MDP is a tuple (S, A, P, R, γ) where:</p><ul><li><strong>S:</strong> State space — the set of all possible states</li><li><strong>A:</strong> Action space — the set of all possible actions</li><li><strong>P(s'|s,a):</strong> Transition probability — the probability of moving to state s' from state s after taking action a</li><li><strong>R(s,a,s'):</strong> Reward function — the expected reward for transition (s,a,s')</li><li><strong>γ ∈ [0,1):</strong> Discount factor — how much to weight future rewards vs immediate rewards</li></ul>` },
  { type:'figure', src:`assets/lessons/rl/diagrams/mdp.svg`, alt:`A three-state MDP with move and slip probabilities and a reward at the goal`, caption:`States, actions, probabilities, rewards.` },
    { type:'text', body:`<h3>The Markov Property</h3><p>MDPs satisfy the <strong>Markov property</strong>: the future depends only on the current state, not on the history. Formally: P(s_{t+1}|s_t, a_t) = P(s_{t+1}|s_0,a_0,…,s_t,a_t). The current state is a sufficient statistic for the future.</p><p>This assumption is often violated in practice (partial observability, memory-dependent dynamics) but is a useful simplification. Environments where the agent can't fully observe the state are called <strong>POMDPs</strong> (Partially Observable MDPs).</p>` },
  { type:'text', body:`<h3>The Discount Factor γ</h3><p>The <strong>return</strong> G_t is the discounted sum of future rewards:</p><pre><code>G_t = r_{t+1} + γ·r_{t+2} + γ²·r_{t+3} + … = Σ_{k=0}^∞ γᵏ · r_{t+k+1}</code></pre><p>γ = 0: only care about immediate reward (myopic). γ → 1: care equally about all future rewards. γ = 0.99 is common — rewards 100 steps away are worth 37% of immediate rewards. Discounting also ensures G_t is finite for infinite-horizon problems.</p>` },
  { type:'code', lang:'python', src:`import numpy as np

# 1. The discounted return G_t for one reward sequence, at different γ
rewards = [0, 0, 0, 0, 10]                    # a reward of 10 arrives on the 5th step
for gamma in (0.0, 0.5, 0.9, 0.99):
    G = sum(gamma**k * r for k, r in enumerate(rewards))
    print(f"γ = {gamma:<4}  G_0 = {G:6.3f}")
print(f"\\nA reward 100 steps away at γ = 0.99 is worth {0.99**100:.0%} of an immediate one")

# 2. A tiny MDP written down as arrays: P[s, a, s'] and R[s, a]
#    states: 0 = start, 1 = middle, 2 = goal (absorbing);  actions: 0 = stay, 1 = move right
P = np.zeros((3, 2, 3))
P[0, 0, 0] = 1.0
P[0, 1, 1], P[0, 1, 0] = 0.9, 0.1            # moving right usually works…
P[1, 0, 1] = 1.0
P[1, 1, 2], P[1, 1, 1] = 0.9, 0.1            # …but slips 10% of the time
P[2, :, 2] = 1.0
R = np.zeros((3, 2))
R[1, 1] = 0.9 * 1.0                          # expected reward: +1 on reaching the goal, which happens 90% of the time

assert np.allclose(P.sum(axis=2), 1), "each (s, a) row must be a probability distribution"
print("\\nP(s'=1 | s=0, a=right) =", P[0, 1, 1])
print("expected one-step reward from s=1, a=right:", R[1, 1])`, out: `γ = 0.0   G_0 =  0.000
γ = 0.5   G_0 =  0.625
γ = 0.9   G_0 =  6.561
γ = 0.99  G_0 =  9.606

A reward 100 steps away at γ = 0.99 is worth 37% of an immediate one

P(s'=1 | s=0, a=right) = 0.9
expected one-step reward from s=1, a=right: 0.9` },
  { type:'tip', body:`In most deep RL settings, the true transition model P(s'|s,a) is unknown — the agent learns purely through interaction. Dynamic programming methods (next lesson) require knowing P; model-free methods like Q-learning don't. This distinction drives most of RL algorithm design.` },
    { type:'exercise', title:`How Far Does an Agent Look Ahead?`, body:`For γ in 0.5, 0.9, 0.99 and 0.999, print the 'effective horizon' 1/(1−γ), the weight γᵏ of a reward 100 steps away, and the return of a constant reward of 1 per step forever (r/(1−γ)). Check the last one numerically by summing 10,000 steps.`, hint:`Start from the lesson's code above — the solution reuses the same building blocks. Compare your printed results with the solution's.`, solution:`for gamma in (0.5, 0.9, 0.99, 0.999):
    horizon = 1 / (1 - gamma)
    numeric = sum(gamma**k for k in range(10_000))
    print(f"γ={gamma:<6} horizon ≈ {horizon:7.1f} steps · weight at 100 steps {gamma**100:.2e} · "
          f"Σγᵏ = {1 / (1 - gamma):8.1f} (numeric {numeric:8.1f})")` },
    { type:'mistakes', lang:`python`, items:[{ title:`γ = 1 on a never-ending task`, wrong:`gamma = 1.0`, right:`gamma = 0.99`, why:`Undiscounted returns can be infinite on continuing tasks.` }, { title:`Rows of P that don't sum to 1`, wrong:`P[s, a] = [0.9, 0.0, 0.0]`, right:`assert np.allclose(P.sum(axis=2), 1)`, why:`Every (s, a) must lead somewhere with total probability 1.` }] },
    { type:'resources', items:[{ title:`David Silver's RL course — lecture 2: MDPs`, url:`https://www.davidsilver.uk/teaching/`, kind:`Course` }, { title:`Spinning Up: key concepts`, url:`https://spinningup.openai.com/en/latest/spinningup/rl_intro.html`, kind:`Guide` }] }
  ]};

L['rl-w1-l3'] = {
  colab: 'assets/notebooks/rl/week-1.ipynb', duration_mins: 22, sections: [
  { type:'text', body:`<h2>Policies, Value Functions & the Bellman Equation</h2><p>A <strong>policy</strong> π is the agent's decision rule — a mapping from states to actions (or distributions over actions). π(a|s) = probability of taking action a in state s. The goal of RL is to find the optimal policy π* that maximises expected return from any starting state.</p><h3>State Value Function V^π(s)</h3><p>V^π(s) is the expected return when starting in state s and following policy π thereafter:</p><pre><code>V^π(s) = E_π[G_t | s_t = s] = E_π[r_{t+1} + γ·V^π(s_{t+1}) | s_t = s]</code></pre><p>This recursive relationship is the <strong>Bellman equation</strong> for V^π — the value of a state equals the immediate reward plus the discounted value of the next state.</p>` },
  { type:'text', body:`<h3>Action Value Function Q^π(s, a)</h3><p>Q^π(s, a) is the expected return starting from state s, taking action a, then following π:</p><pre><code>Q^π(s,a) = E_π[G_t | s_t=s, a_t=a] = E_π[r_{t+1} + γ·Q^π(s_{t+1}, a_{t+1}) | s_t=s, a_t=a]</code></pre><p>The Q-function is fundamental to most RL algorithms — knowing Q*(s,a) for all (s,a) immediately gives the optimal policy: π*(s) = argmax_a Q*(s,a).</p><h3>Bellman Optimality Equations</h3><p>The optimal value functions V* and Q* satisfy:</p><pre><code>V*(s)   = max_a Σ_{s'} P(s'|s,a)[R(s,a,s') + γ·V*(s')]
Q*(s,a) = Σ_{s'} P(s'|s,a)[R(s,a,s') + γ·max_{a'} Q*(s',a')]</code></pre>` },
  { type:'figure', src:`assets/lessons/rl/diagrams/backup.svg`, alt:`Backup diagrams for the Bellman expectation and optimality equations`, caption:`Average for V^π, maximise for V*.` },
    { type:'code', lang:'python', src:`import numpy as np

# Bellman expectation equation on a 4-state chain:  s0 → s1 → s2 → s3 (goal, terminal)
# The policy always moves right; the reward is +1 for the step INTO the goal.
gamma, n_states = 0.99, 4
reward_on_entering = np.array([0.0, 0.0, 0.0, 1.0])     # reward for arriving in each state
terminal = np.array([False, False, False, True])

def evaluate(n_iter=100):
    V = np.zeros(n_states)
    for _ in range(n_iter):
        V_new = V.copy()
        for s in range(n_states):
            if terminal[s]:
                continue                                   # V(terminal) = 0 by definition
            s_next = s + 1
            V_new[s] = reward_on_entering[s_next] + gamma * V[s_next]   # V(s) = r + γ·V(s')
        V = V_new
    return V

V = evaluate()
for s, v in enumerate(V):
    print(f"V(s{s}) = {v:.4f}" + ("   (terminal)" if terminal[s] else f"   = γ^{n_states - 2 - s} · 1"))`, out: `V(s0) = 0.9801   = γ^2 · 1
V(s1) = 0.9900   = γ^1 · 1
V(s2) = 1.0000   = γ^0 · 1
V(s3) = 0.0000   (terminal)` },
  { type:'tip', body:`The Bellman equation is the foundation of all RL algorithms. Policy evaluation uses the Bellman expectation equation (for a fixed π). Q-learning uses the Bellman optimality equation (for the optimal Q*). Policy gradient methods don't use Bellman equations directly — they optimise the policy parameters directly via gradient ascent on expected return.` },
    { type:'exercise', title:`Solve the Bellman Equation Exactly`, body:`For a fixed policy, the Bellman equation is linear: V = R_π + γ P_π V, so V = (I − γ P_π)⁻¹ R_π. Build P_π and R_π for the random policy on slippery FrozenLake and solve the system with <code>np.linalg.solve</code>. Check that iterating the Bellman update 2,000 times gives the same answer.`, hint:`Start from the lesson's code above — the solution reuses the same building blocks. Compare your printed results with the solution's.`, solution:`import gymnasium as gym
import numpy as np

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
print("max difference:", np.abs(V_exact - V_iter).max())` },
    { type:'mistakes', lang:`python`, items:[{ title:`Giving a terminal state a value`, wrong:`V[goal] = 1`, right:`V[terminal] = 0; reward on the transition in`, why:`The return after the episode ends is zero.` }, { title:`Confusing V and Q`, wrong:`π(s) = argmax V(s)`, right:`π(s) = argmax_a Q(s, a)`, why:`V has no actions to choose between.` }] },
    { type:'resources', items:[{ title:`Sutton & Barto, chapter 3: finite MDPs`, url:`http://incompleteideas.net/book/the-book-2nd.html`, kind:`Book` }, { title:`Spinning Up: value functions and Bellman equations`, url:`https://spinningup.openai.com/en/latest/spinningup/rl_intro.html`, kind:`Guide` }] }
  ]};

L['rl-w1-l4'] = {
  colab: 'assets/notebooks/rl/week-1.ipynb', duration_mins: 18, sections: [
  { type:'text', body:`<h2>Exploration vs Exploitation</h2><p>Should the agent exploit what it already knows (take the action with the highest estimated value) or explore to potentially discover better actions? This is the <strong>exploration-exploitation dilemma</strong> — the fundamental tension in RL. Over-exploiting means missing better strategies; over-exploring wastes time on already-understood actions.</p><h3>ε-Greedy</h3><p>The simplest approach: with probability ε, take a random action (explore); with probability 1-ε, take the greedy action (exploit). ε is typically annealed from high (0.9–1.0 at the start) to low (0.01–0.1 at convergence) — explore heavily early, exploit more as the value estimates improve.</p>` },
  { type:'code', lang:'python', src:`import numpy as np
import matplotlib.pyplot as plt


class EpsilonGreedy:
    def __init__(self, n_actions, epsilon=0.1, rng=None):
        self.n, self.epsilon, self.rng = n_actions, epsilon, rng or np.random.default_rng()
        self.q, self.counts = np.zeros(n_actions), np.zeros(n_actions)

    def select_action(self):
        if self.rng.random() < self.epsilon:
            return int(self.rng.integers(self.n))       # explore
        return int(np.argmax(self.q))                   # exploit

    def update(self, a, reward):
        self.counts[a] += 1
        self.q[a] += (reward - self.q[a]) / self.counts[a]   # incremental mean


class UCB:
    def __init__(self, n_actions, c=2.0, rng=None):
        self.n, self.c = n_actions, c
        self.q, self.counts, self.t = np.zeros(n_actions), np.zeros(n_actions), 0

    def select_action(self):
        self.t += 1
        if 0 in self.counts:                            # try every arm once first
            return int(np.argmin(self.counts))
        return int(np.argmax(self.q + self.c * np.sqrt(np.log(self.t) / self.counts)))

    def update(self, a, reward):
        self.counts[a] += 1
        self.q[a] += (reward - self.q[a]) / self.counts[a]


def run(make_agent, n_runs=200, steps=1000, k=10):
    """The 10-armed testbed: average reward per step and how often the best arm is chosen."""
    rng = np.random.default_rng(0)
    rewards, best = np.zeros(steps), np.zeros(steps)
    for _ in range(n_runs):
        true_means = rng.normal(0, 1, k)
        agent = make_agent(rng)
        for t in range(steps):
            a = agent.select_action()
            r = rng.normal(true_means[a], 1)
            agent.update(a, r)
            rewards[t] += r
            best[t] += a == np.argmax(true_means)
    return rewards / n_runs, best / n_runs


results = {
    "greedy (ε = 0)":   run(lambda rng: EpsilonGreedy(10, 0.0, rng)),
    "ε-greedy, ε = 0.1": run(lambda rng: EpsilonGreedy(10, 0.1, rng)),
    "UCB, c = 2":        run(lambda rng: UCB(10, 2.0, rng)),
}
for name, (r, b) in results.items():
    print(f"{name:<18} avg reward (last 200 steps) {r[-200:].mean():.2f} · best arm chosen {b[-200:].mean():.0%}")

fig, ax = plt.subplots(figsize=(8, 3.4))
for (name, (_, b)), color in zip(results.items(), ["#B0413E", "#10263D", "#C9A970"]):
    ax.plot(np.convolve(b, np.ones(20) / 20, mode="valid"), label=name, color=color)
ax.set_xlabel("step"); ax.set_ylabel("% optimal action"); ax.legend()
ax.set_title("10-armed bandit: pure greed gets stuck; exploration finds the best arm")
plt.tight_layout(); plt.show()`, out: `greedy (ε = 0)     avg reward (last 200 steps) 1.01 · best arm chosen 34%
ε-greedy, ε = 0.1  avg reward (last 200 steps) 1.38 · best arm chosen 79%
UCB, c = 2         avg reward (last 200 steps) 1.47 · best arm chosen 85%` },
    { type:'figure', src:'assets/lessons/rl/charts/rl-w1-l4-0.webp', alt:'Chart: 10-armed bandit: pure greed gets stuck; exploration finds the best arm', caption:'What you should see when you run the code above.' },
  { type:'text', body:`<h3>Other Exploration Strategies</h3><ul><li><strong>Boltzmann/Softmax exploration:</strong> Select actions proportionally to exp(Q(s,a)/τ). Temperature τ controls exploration — high τ = nearly uniform, low τ = near-greedy.</li><li><strong>Thompson Sampling:</strong> Maintain a distribution over Q values; sample from it to select actions. Bayesian approach — elegant but expensive.</li><li><strong>Intrinsic curiosity:</strong> Add a bonus reward for visiting novel states (count-based or prediction-error-based). Effective in sparse-reward environments where extrinsic rewards are rare.</li><li><strong>Parameter space noise:</strong> Add noise to network weights rather than actions — produces more consistent exploration across a trajectory.</li></ul>` },
  { type:'tip', body:`In deep RL, ε-greedy with annealing is the most widely used for discrete actions. For continuous action spaces (robotics, control), adding Gaussian noise to the action or using entropy regularisation (SAC) is more common. The choice of exploration strategy can be as important as the choice of algorithm.` },
    { type:'exercise', title:`Optimistic Initial Values`, body:`Replace exploration with optimism: a purely greedy agent whose Q-values start at +5 (far above any real reward). Compare it with ε-greedy (ε = 0.1, Q starting at 0) on the 10-armed testbed — % optimal action over the last 500 of 1,000 steps, averaged over 200 runs. Why does optimism stop helping in non-stationary problems?`, hint:`Start from the lesson's code above — the solution reuses the same building blocks. Compare your printed results with the solution's.`, solution:`import numpy as np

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
print("Optimism only explores at the START — once the estimates settle it stops, so it can't track changes.")` },
    { type:'mistakes', lang:`python`, items:[{ title:`Never exploring`, wrong:`epsilon = 0`, right:`epsilon = 0.1 (or optimistic init / UCB)`, why:`Greedy agents lock onto the first decent arm.` }, { title:`Sample average on a changing problem`, wrong:`q += (r − q) / n`, right:`q += alpha * (r − q)`, why:`1/n stops adapting; a constant α tracks change.` }] },
    { type:'resources', items:[{ title:`Sutton & Barto, chapter 2: multi-armed bandits`, url:`http://incompleteideas.net/book/the-book-2nd.html`, kind:`Book` }, { title:`Finite-time Analysis of the Multiarmed Bandit Problem (UCB1)`, url:`https://link.springer.com/article/10.1023/A:1013689704352`, kind:`Paper` }] }
  ]};

L['rl-w1-l5'] = {
  colab: 'assets/notebooks/rl/week-1.ipynb', duration_mins: 18, sections: [
  { type:'text', body:`<h2>Gymnasium: Setting Up Your RL Environment</h2><p><strong>Gymnasium</strong> — the Farama Foundation's maintained successor to OpenAI Gym (which OpenAI stopped maintaining in 2022) — is the standard library for RL environments — a Python API with hundreds of environments from simple toy problems to complex robotics simulations. Every Gymnasium environment exposes the same interface, making it easy to swap environments and compare algorithms.</p>` },
  { type:'figure', src:`assets/lessons/rl/diagrams/gym-api.svg`, alt:`Gymnasium's reset and step calls, with terminated versus truncated`, caption:`Two calls, one interface for every environment.` },
    { type:'code', lang:'python', src:`import gymnasium as gym                 # pip install "gymnasium[classic-control,box2d]"

# A few classic environments (all share the same API)
envs = {
    "CartPole-v1":      "balance a pole (discrete actions)",
    "MountainCar-v0":   "drive up a hill (sparse reward)",
    "LunarLander-v3":   "land a spacecraft (discrete; needs gymnasium[box2d])",
    "BipedalWalker-v3": "walk a 2-D robot (continuous; gymnasium[box2d])",
    "Pendulum-v1":      "swing up a pendulum (continuous)",
    "Ant-v5":           "3-D four-legged robot (continuous; gymnasium[mujoco])",
}

env = gym.make("LunarLander-v3")
print("LunarLander observation space:", env.observation_space.shape, "— x, y, vx, vy, angle, angular velocity, 2 leg contacts")
print("LunarLander action space:     ", env.action_space, "— 0 nothing, 1 left engine, 2 main engine, 3 right engine")

# Wrappers change behaviour without touching the environment's code
from gymnasium.wrappers import RecordEpisodeStatistics

env = RecordEpisodeStatistics(gym.make("CartPole-v1", max_episode_steps=200))   # time limit + statistics
obs, _ = env.reset(seed=0)
env.action_space.seed(0)
while True:
    obs, reward, terminated, truncated, info = env.step(env.action_space.sample())
    if terminated or truncated:
        ep = info["episode"]
        print(f"episode return {ep['r']:.0f}, length {ep['l']}")   # info['episode']['t'] is wall-clock time
        break`, out: `LunarLander observation space: (8,) — x, y, vx, vy, angle, angular velocity, 2 leg contacts
LunarLander action space:      Discrete(4) — 0 nothing, 1 left engine, 2 main engine, 3 right engine
episode return 18, length 18` },
  { type:'code', lang:'python', src:`# A custom environment: implement reset() and step() and Gymnasium does the rest
import gymnasium as gym
import numpy as np
from gymnasium import spaces


class SimpleBanditEnv(gym.Env):
    """A 3-armed bandit as a Gymnasium environment."""
    metadata = {"render_modes": []}

    def __init__(self):
        self.action_space = spaces.Discrete(3)
        self.observation_space = spaces.Discrete(1)          # a single, unchanging state
        self.true_means = np.array([0.2, 0.5, 0.8])

    def reset(self, seed=None, options=None):
        super().reset(seed=seed)                            # seeds self.np_random
        return 0, {}

    def step(self, action):
        reward = float(self.np_random.normal(self.true_means[action], 0.1))   # use the env's own RNG
        return 0, reward, False, False, {}


gym.register(id="SimpleBandit-v0", entry_point=SimpleBanditEnv, max_episode_steps=100)
env = gym.make("SimpleBandit-v0")
env.reset(seed=1)
for a in range(3):
    rewards = [env.step(a)[1] for _ in range(200)]
    print(f"arm {a}: mean reward {np.mean(rewards):.3f}  (true mean {env.unwrapped.true_means[a]})")`, out: `arm 0: mean reward 0.193  (true mean 0.2)
arm 1: mean reward 0.491  (true mean 0.5)
arm 2: mean reward 0.803  (true mean 0.8)` },
  { type:'exercise', title:'Implement an Episode Runner', body:`Write a function run_episode(env, policy_fn) that runs a complete episode (until terminated or truncated) and returns the total reward and list of (s, a, r) transitions. Test it with a random policy on CartPole-v1. Then modify it to print the average return over 100 episodes.`, hint:`Use env.reset() to get the initial observation. Call policy_fn(obs) to get the action. Step until terminated or truncated is True.`, solution:`import gymnasium as gym
import numpy as np

def run_episode(env, policy_fn):
    obs, _ = env.reset()
    transitions, total_reward = [], 0
    while True:
        action = policy_fn(obs)
        next_obs, reward, terminated, truncated, _ = env.step(action)
        transitions.append((obs, action, reward))
        total_reward += reward
        obs = next_obs
        if terminated or truncated:
            break
    return total_reward, transitions

env = gym.make('CartPole-v1')
env.reset(seed=0); env.action_space.seed(0)
random_policy = lambda obs: env.action_space.sample()
returns = [run_episode(env, random_policy)[0] for _ in range(100)]
print(f"Random policy — mean return: {np.mean(returns):.1f} ± {np.std(returns):.1f}")` },
    { type:'mistakes', lang:`python`, items:[{ title:`Using the global RNG in an env`, wrong:`np.random.normal(...)`, right:`self.np_random.normal(...)`, why:`Only self.np_random is seeded by reset(seed=...).` }, { title:`Old Gym API`, wrong:`obs, reward, done, info = env.step(a)`, right:`obs, reward, terminated, truncated, info = env.step(a)`, why:`Gymnasium splits 'done' into terminated and truncated.` }] },
    { type:'resources', items:[{ title:`Gymnasium documentation`, url:`https://gymnasium.farama.org/`, kind:`Docs` }, { title:`Gymnasium: create a custom environment`, url:`https://gymnasium.farama.org/introduction/create_custom_env/`, kind:`Docs` }] }
  ]};

L['rl-w1-quiz'] = { duration_mins: 10, sections: [
  { type:'text', body:`<h2>Module 1 Quiz</h2><p>Test your understanding of the RL framework, MDPs, and exploration strategies.</p>` }
]};

/* ── MODULE 2: Dynamic Programming ── */

L['rl-w2-l1'] = {
  colab: 'assets/notebooks/rl/week-2.ipynb', duration_mins: 20, sections: [
  { type:'text', body:`<h2>Policy Evaluation — Computing V^π</h2><p><strong>Dynamic Programming (DP)</strong> methods solve MDPs by exploiting the Bellman equations when the full model (transition probabilities P and reward function R) is known. DP gives us exact solutions to the optimal policy problem — but requires complete knowledge of the environment, which is often unavailable in practice.</p><p><strong>Policy evaluation</strong> (also called the <em>prediction problem</em>) computes the value function V^π for a given policy π. We start with V(s) = 0 for all states and apply the Bellman expectation equation repeatedly until convergence:</p><pre><code>V_{k+1}(s) = Σ_a π(a|s) · Σ_{s'} P(s'|s,a) · [R(s,a,s') + γ · V_k(s')]</code></pre>` },
  { type:'code', lang:'python', src:`import gymnasium as gym
import numpy as np
import matplotlib.pyplot as plt

def frozenlake_model(is_slippery=True):
    """Read FrozenLake's exact model into arrays: P[s, a, s'] and expected reward R[s, a]."""
    env = gym.make("FrozenLake-v1", is_slippery=is_slippery)
    nS, nA = env.observation_space.n, env.action_space.n
    P, R = np.zeros((nS, nA, nS)), np.zeros((nS, nA))
    for s in range(nS):
        for a in range(nA):
            for prob, s_next, reward, done in env.unwrapped.P[s][a]:   # the true dynamics
                P[s, a, s_next] += prob
                R[s, a] += prob * reward
    return P, R


def policy_evaluation(policy, P, R, gamma=0.99, theta=1e-8):
    """Iterative policy evaluation (in place). policy[s, a] = π(a|s)."""
    V = np.zeros(P.shape[0])
    sweeps = 0
    while True:
        delta = 0.0
        for s in range(P.shape[0]):
            v = sum(policy[s, a] * (R[s, a] + gamma * P[s, a] @ V) for a in range(P.shape[1]))
            delta = max(delta, abs(v - V[s]))
            V[s] = v
        sweeps += 1
        if delta < theta:
            return V, sweeps


P, R = frozenlake_model()                       # 4×4 slippery FrozenLake: S start, H holes, G goal (+1)
random_policy = np.full((16, 4), 0.25)
V, sweeps = policy_evaluation(random_policy, P, R)
print(f"converged after {sweeps} sweeps")
print("V of the random policy:\\n", V.reshape(4, 4).round(3))

plt.figure(figsize=(4.2, 3.6))
plt.imshow(V.reshape(4, 4), cmap="Blues")
for i, ch in enumerate("SFFFFHFHFFFHHFFG"):
    plt.text(i % 4, i // 4, f"{ch}\\n{V[i]:.3f}", ha="center", va="center", fontsize=9,
             color="white" if V[i] > V.max() / 2 else "black")
plt.xticks([]); plt.yticks([]); plt.title("V^π of a random policy on FrozenLake")
plt.colorbar(fraction=0.046); plt.tight_layout(); plt.show()`, out: `converged after 54 sweeps
V of the random policy:
 [[0.012 0.01  0.019 0.009]
 [0.015 0.    0.039 0.   ]
 [0.033 0.084 0.138 0.   ]
 [0.    0.17  0.434 0.   ]]` },
    { type:'figure', src:'assets/lessons/rl/charts/rl-w2-l1-0.webp', alt:'Chart: V^π of a random policy on FrozenLake', caption:'What you should see when you run the code above.' },
  { type:'text', body:`<h3>Convergence Guarantee</h3><p>Iterative policy evaluation is guaranteed to converge to V^π because the Bellman expectation operator is a contraction mapping (with contraction factor γ < 1). Each iteration brings V closer to the true V^π. Convergence speed depends on γ — values close to 1 converge more slowly.</p>` },
  { type:'tip', body:`In practice, full policy evaluation (to convergence) before each policy improvement is wasteful. Policy iteration converges with just one sweep of policy evaluation per improvement step — this is called "modified policy iteration" or "policy iteration with truncated evaluation." Q-learning takes this to the extreme: one-step TD update per experience.` },
    { type:'exercise', title:`Evaluate a Fixed Plan`, body:`Evaluate the policy 'always move right, then down' (right in the top row, down elsewhere) on FrozenLake — first non-slippery, then slippery. What is V(start) in each case, and why does slipperiness change it so much?`, hint:`Start from the lesson's code above — the solution reuses the same building blocks. Compare your printed results with the solution's.`, solution:`import gymnasium as gym
import numpy as np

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

policy = np.zeros((16, 4))
for s in range(16):
    policy[s, 2 if s < 3 else 1] = 1.0          # 2 = right, 1 = down
for slippery in (False, True):
    P, R = frozenlake_model(is_slippery=slippery)
    V = np.zeros(16)
    for _ in range(2_000):
        V = np.einsum("sa,sa->s", policy, R + 0.99 * P @ V)
    print(f"slippery={slippery!s:<5} V(start) = {V[0]:.3f}")` },
    { type:'mistakes', lang:`python`, items:[{ title:`Forgetting the probabilities`, wrong:`V[s] = R[s, a] + γ V[s']`, right:`V[s] = Σ_a π(a|s) (R[s,a] + γ Σ_s' P V)`, why:`Stochastic policies and dynamics need expectations.` }, { title:`Stopping after a fixed number of sweeps`, wrong:`for _ in range(10)`, right:`loop until max |ΔV| < θ`, why:`Convergence speed depends on γ and the problem.` }] },
    { type:'resources', items:[{ title:`Sutton & Barto, chapter 4: dynamic programming`, url:`http://incompleteideas.net/book/the-book-2nd.html`, kind:`Book` }, { title:`FrozenLake environment`, url:`https://gymnasium.farama.org/environments/toy_text/frozen_lake/`, kind:`Docs` }] }
  ]};

L['rl-w2-l2'] = {
  colab: 'assets/notebooks/rl/week-2.ipynb', duration_mins: 20, sections: [
  { type:'text', body:`<h2>Policy Improvement & Policy Iteration</h2><p>Once we have V^π, we can ask: <em>could we do better?</em> The <strong>policy improvement theorem</strong> says: given policy π and its value function V^π, if we greedily select actions based on V^π, the resulting policy π' is at least as good as π:</p><pre><code>π'(s) = argmax_a Σ_{s'} P(s'|s,a)[R(s,a,s') + γ·V^π(s')]</code></pre><p>This is called a <strong>greedy improvement</strong>. If π' = π for all states, we've found the optimal policy. Otherwise, π' is strictly better, and we evaluate V^{π'} and improve again.</p>` },
  { type:'figure', src:`assets/lessons/rl/diagrams/policy-iteration.svg`, alt:`Policy iteration alternates evaluation and greedy improvement`, caption:`Few loops, each a strictly better policy.` },
    { type:'code', lang:'python', src:`import gymnasium as gym
import numpy as np

def frozenlake_model(is_slippery=True):
    """Read FrozenLake's exact model into arrays: P[s, a, s'] and expected reward R[s, a]."""
    env = gym.make("FrozenLake-v1", is_slippery=is_slippery)
    nS, nA = env.observation_space.n, env.action_space.n
    P, R = np.zeros((nS, nA, nS)), np.zeros((nS, nA))
    for s in range(nS):
        for a in range(nA):
            for prob, s_next, reward, done in env.unwrapped.P[s][a]:   # the true dynamics
                P[s, a, s_next] += prob
                R[s, a] += prob * reward
    return P, R


def policy_evaluation(policy, P, R, gamma=0.99, theta=1e-8):
    V = np.zeros(P.shape[0])
    while True:
        V_new = np.einsum("sa,sa->s", policy, R + gamma * P @ V)   # all states at once
        if np.max(np.abs(V_new - V)) < theta:
            return V_new
        V = V_new


def policy_improvement(V, P, R, gamma=0.99):
    Q = R + gamma * P @ V                         # Q[s, a] = R[s, a] + γ Σ P(s'|s,a) V(s')
    policy = np.zeros_like(R)
    policy[np.arange(len(V)), Q.argmax(axis=1)] = 1.0
    return policy


def policy_iteration(P, R, gamma=0.99):
    policy = np.full(R.shape, 1 / R.shape[1])     # start from the random policy
    for iteration in range(1, 100):
        V = policy_evaluation(policy, P, R, gamma)
        new_policy = policy_improvement(V, P, R, gamma)
        print(f"iteration {iteration}: V(start) = {V[0]:.3f}")
        if np.array_equal(new_policy, policy):
            return policy, V, iteration
        policy = new_policy


P, R = frozenlake_model()
policy, V, n = policy_iteration(P, R)
arrows = np.array(list("←↓→↑"))[policy.argmax(axis=1)]
grid = np.where(np.array(list("SFFFFHFHFFFHHFFG")) == "H", "H", arrows)
grid[15] = "G"
print(f"\\nstable after {n} iterations; optimal policy:")
print("\\n".join(" ".join(row) for row in grid.reshape(4, 4)))

# Does it work? Play 1,000 episodes with the policy
env = gym.make("FrozenLake-v1", is_slippery=True)
wins = 0
for ep in range(1_000):
    s, _ = env.reset(seed=ep)
    while True:
        s, r, terminated, truncated, _ = env.step(int(policy[s].argmax()))
        if terminated or truncated:
            wins += r
            break
print(f"success rate {wins / 1000:.1%} — V(start) = {V[0]:.3f} is lower because it is DISCOUNTED (γ = 0.99): "
      "a win after many slips is worth less than an immediate one")`, out: `iteration 1: V(start) = 0.012
iteration 2: V(start) = 0.532
iteration 3: V(start) = 0.542

stable after 3 iterations; optimal policy:
← ↑ ↑ ↑
← H ← H
↑ ↓ ← H
H → ↓ G
success rate 75.5% — V(start) = 0.542 is lower because it is DISCOUNTED (γ = 0.99): a win after many slips is worth less than an immediate one` },
  { type:'text', body:`<h3>Convergence</h3><p>Policy iteration converges in a finite number of steps because: (1) there are a finite number of deterministic policies (|A|^|S|), (2) each improvement step produces a strictly better policy (unless already optimal), so the same policy cannot be visited twice. For a 4×4 grid with 4 actions, that's at most 4^16 ≈ 4.3 billion deterministic policies — yet, as above, policy iteration usually needs only a handful of iterations.</p>` },
  { type:'tip', body:`Policy iteration is more efficient than value iteration for problems where policy improvement provides large jumps. Value iteration is simpler to implement and often faster in practice. Modern deep RL doesn't use DP at all (no known P), but the policy evaluation → policy improvement loop concept lives on in actor-critic methods.` },
    { type:'exercise', title:`Policy Iteration on the 8×8 Map`, body:`Run policy iteration on slippery 8×8 FrozenLake for γ = 0.5, 0.9 and 0.99. How many improvement steps does each take, and how does V(start) change? Why does a small γ give a 'lazier' policy?`, hint:`Start from the lesson's code above — the solution reuses the same building blocks. Compare your printed results with the solution's.`, solution:`import gymnasium as gym
import numpy as np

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
    print(f"γ = {gamma}: {it} improvement steps · V(start) = {V[0]:.4f}")` },
    { type:'mistakes', lang:`python`, items:[{ title:`Comparing policies with ==`, wrong:`if new_policy == policy`, right:`np.array_equal(new_policy, policy)`, why:`== on arrays is element-wise and ambiguous in an if.` }, { title:`Reading V as a success probability`, wrong:`V(start) = 0.54 → 54% success`, right:`V is discounted; simulate to measure success`, why:`With γ < 1, late wins count for less.` }] },
    { type:'resources', items:[{ title:`Sutton & Barto, section 4.3: policy iteration`, url:`http://incompleteideas.net/book/the-book-2nd.html`, kind:`Book` }, { title:`David Silver's RL course — lecture 3: planning by DP`, url:`https://www.davidsilver.uk/teaching/`, kind:`Course` }] }
  ]};

L['rl-w2-l3'] = {
  colab: 'assets/notebooks/rl/week-2.ipynb', duration_mins: 18, sections: [
  { type:'text', body:`<h2>Value Iteration</h2><p><strong>Value iteration</strong> combines policy evaluation and improvement into a single update, applying the Bellman optimality equation directly:</p><pre><code>V_{k+1}(s) = max_a Σ_{s'} P(s'|s,a)[R(s,a,s') + γ·V_k(s')]</code></pre><p>This is equivalent to doing policy improvement at every step — it directly pursues the optimal value function V* without maintaining an explicit policy during iteration. Extract the policy only at the end: π*(s) = argmax_a Σ_{s'} P(s'|s,a)[R(s,a,s') + γ·V*(s')].</p>` },
  { type:'code', lang:'python', src:`import gymnasium as gym
import numpy as np
import matplotlib.pyplot as plt

def frozenlake_model(is_slippery=True):
    """Read FrozenLake's exact model into arrays: P[s, a, s'] and expected reward R[s, a]."""
    env = gym.make("FrozenLake-v1", is_slippery=is_slippery)
    nS, nA = env.observation_space.n, env.action_space.n
    P, R = np.zeros((nS, nA, nS)), np.zeros((nS, nA))
    for s in range(nS):
        for a in range(nA):
            for prob, s_next, reward, done in env.unwrapped.P[s][a]:   # the true dynamics
                P[s, a, s_next] += prob
                R[s, a] += prob * reward
    return P, R


def value_iteration(P, R, gamma=0.99, theta=1e-8):
    V, deltas = np.zeros(P.shape[0]), []
    while True:
        Q = R + gamma * P @ V                 # one Bellman OPTIMALITY backup for every (s, a)
        V_new = Q.max(axis=1)
        deltas.append(np.max(np.abs(V_new - V)))
        V = V_new
        if deltas[-1] < theta:
            return V, Q.argmax(axis=1), deltas


P, R = frozenlake_model()
V, policy, deltas = value_iteration(P, R)
print(f"value iteration converged in {len(deltas)} sweeps (θ = 1e-8)")
print("V*:\\n", V.reshape(4, 4).round(3))
print("greedy policy:", "".join("←↓→↑"[a] for a in policy))

for gamma in (0.9, 0.99):
    print(f"γ = {gamma}: {len(value_iteration(P, R, gamma)[2])} sweeps")

plt.figure(figsize=(6.5, 3))
plt.semilogy(deltas, color="#10263D")
plt.xlabel("sweep"); plt.ylabel("max |V_new − V|")
plt.title("Value iteration converges geometrically (rate ≈ γ)")
plt.tight_layout(); plt.show()`, out: `value iteration converged in 438 sweeps (θ = 1e-8)
V*:
 [[0.542 0.499 0.471 0.457]
 [0.558 0.    0.358 0.   ]
 [0.592 0.643 0.615 0.   ]
 [0.    0.742 0.863 0.   ]]
greedy policy: ←↑↑↑←←←←↑↓←←←→↓←
γ = 0.9: 112 sweeps
γ = 0.99: 438 sweeps` },
    { type:'figure', src:'assets/lessons/rl/charts/rl-w2-l3-0.webp', alt:'Chart: Value iteration converges geometrically (rate ≈ γ)', caption:'What you should see when you run the code above.' },
  { type:'text', body:`<h3>Value Iteration vs Policy Iteration</h3><table style="width:100%;border-collapse:collapse;font-size:.85rem;"><thead><tr style="background:rgba(255,255,255,.05)"><th style="padding:.5rem;text-align:left;">Aspect</th><th style="padding:.5rem;text-align:left;">Value Iteration</th><th style="padding:.5rem;text-align:left;">Policy Iteration</th></tr></thead><tbody><tr><td style="padding:.5rem;border-top:1px solid rgba(255,255,255,.07)">Updates per iteration</td><td style="padding:.5rem;border-top:1px solid rgba(255,255,255,.07)">One Bellman optimality sweep</td><td style="padding:.5rem;border-top:1px solid rgba(255,255,255,.07)">Full policy eval + one improvement</td></tr><tr><td style="padding:.5rem;border-top:1px solid rgba(255,255,255,.07)">Convergence rate</td><td style="padding:.5rem;border-top:1px solid rgba(255,255,255,.07)">More iterations needed</td><td style="padding:.5rem;border-top:1px solid rgba(255,255,255,.07)">Fewer iterations</td></tr><tr><td style="padding:.5rem;border-top:1px solid rgba(255,255,255,.07)">Cost per iteration</td><td style="padding:.5rem;border-top:1px solid rgba(255,255,255,.07)">One sweep (cheaper)</td><td style="padding:.5rem;border-top:1px solid rgba(255,255,255,.07)">Full eval (expensive)</td></tr><tr><td style="padding:.5rem;border-top:1px solid rgba(255,255,255,.07)">Implementation</td><td style="padding:.5rem;border-top:1px solid rgba(255,255,255,.07)">Simpler</td><td style="padding:.5rem;border-top:1px solid rgba(255,255,255,.07)">Slightly more code</td></tr></tbody></table>` },
  { type:'tip', body:`Value iteration is typically the default choice for small tabular MDPs. For large or continuous state spaces (the realistic case), both are intractable — we need function approximation (neural networks) and model-free methods. DP's main value today is conceptual: it establishes the correctness target that approximate methods try to approach.` },
    { type:'exercise', title:`Is the Optimal Policy Really Optimal?`, body:`Run value iteration on slippery 8×8 FrozenLake (γ = 0.99), then play 2,000 seeded episodes with the greedy policy and with a random policy. Report both success rates.`, hint:`Start from the lesson's code above — the solution reuses the same building blocks. Compare your printed results with the solution's.`, solution:`import gymnasium as gym
import numpy as np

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

print(f"value-iteration policy: {success(lambda s, rng: int(policy[s])):.1%} · random: {success(lambda s, rng: int(rng.integers(4))):.1%}")` },
    { type:'mistakes', lang:`python`, items:[{ title:`Extracting the policy from a stale V`, wrong:`policy from V before convergence`, right:`one more Q = R + γPV after convergence`, why:`Greedy actions need the final values.` }, { title:`Value iteration on huge state spaces`, wrong:`loop over every state of an image`, right:`function approximation (Week 5)`, why:`Sweeping all states is impossible beyond small MDPs.` }] },
    { type:'resources', items:[{ title:`Sutton & Barto, section 4.4: value iteration`, url:`http://incompleteideas.net/book/the-book-2nd.html`, kind:`Book` }, { title:`Hugging Face Deep RL course, unit 2`, url:`https://huggingface.co/learn/deep-rl-course/unit2/introduction`, kind:`Course` }] }
  ]};

L['rl-w2-l4'] = {
  colab: 'assets/notebooks/rl/week-2.ipynb', duration_mins: 18, sections: [
  { type:'text', body:`<h2>Generalised Policy Iteration (GPI)</h2><p><strong>Generalised Policy Iteration</strong> is the overarching framework that unifies virtually all RL algorithms. The idea: maintain both a value function estimate V (or Q) and a policy π, and continuously improve both — evaluation makes V consistent with π; improvement makes π greedy with respect to V. As long as both processes run (even partially), the system converges toward V* and π*.</p><p>GPI is a framework, not an algorithm. Policy iteration and value iteration are special cases. Q-learning, actor-critic, PPO — all can be understood as GPI with different implementations of the evaluation and improvement steps.</p>` },
  { type:'text', body:`<h3>The GPI Picture</h3><p>Two processes run side by side. <strong>Evaluation</strong> makes the value function consistent with the current policy; <strong>improvement</strong> makes the policy greedy with respect to the current values. Each one moves the target of the other, yet together they settle only at the optimal pair (π*, V*). The diagram below shows the loop.</p>` },
  { type:'figure', src:`assets/lessons/rl/diagrams/gpi.svg`, alt:`Generalised policy iteration converging to the optimal policy and value`, caption:`Evaluation and improvement meet at the optimum.` },
    { type:'code', lang:'python', src:`# GPI is a meta-framework — here's how different algorithms map to it

gpi_algorithms = {
    "Policy Iteration": {
        "Evaluation": "Run full policy eval until convergence (many sweeps)",
        "Improvement": "One greedy policy update",
        "Cycle": "Alternating (eval → improve → eval → …)"
    },
    "Value Iteration": {
        "Evaluation": "One Bellman optimality sweep (partial eval + immediate improvement)",
        "Improvement": "Implicit — max operator = greedy improvement",
        "Cycle": "Single interleaved step"
    },
    "Q-Learning": {
        "Evaluation": "One TD update per step (partial eval)",
        "Improvement": "Implicit — ε-greedy selection from Q",
        "Cycle": "Every environment step"
    },
    "Actor-Critic": {
        "Evaluation": "Critic network (neural net) approximates V or Q",
        "Improvement": "Actor network directly parameterises π, updated via policy gradient",
        "Cycle": "Simultaneous continuous updates"
    }
}
for algo, details in gpi_algorithms.items():
    print(f"\\n{algo}:")
    for k, v in details.items():
        print(f"  {k}: {v}")`,out:`
Policy Iteration:
  Evaluation: Run full policy eval until convergence (many sweeps)
  Improvement: One greedy policy update
  Cycle: Alternating (eval → improve → eval → …)

Value Iteration:
  Evaluation: One Bellman optimality sweep (partial eval + immediate improvement)
  Improvement: Implicit — max operator = greedy improvement
  Cycle: Single interleaved step

Q-Learning:
  Evaluation: One TD update per step (partial eval)
  Improvement: Implicit — ε-greedy selection from Q
  Cycle: Every environment step

Actor-Critic:
  Evaluation: Critic network (neural net) approximates V or Q
  Improvement: Actor network directly parameterises π, updated via policy gradient
  Cycle: Simultaneous continuous updates`},
  { type:'tip', body:`Understanding GPI as the common thread across RL algorithms is the key to navigating the RL landscape. When you encounter a new algorithm, ask: "How does it do evaluation?" and "How does it do improvement?" The answer locates the algorithm within the GPI framework and immediately clarifies what it's doing and why.` },
    { type:'exercise', title:`Truncated Evaluation (Modified Policy Iteration)`, body:`Generalised policy iteration doesn't need full evaluation. On slippery 4×4 FrozenLake, alternate k evaluation sweeps with one greedy improvement, for k = 1, 3, 10 and 100. Count the total sweeps until the greedy policy stops changing for 5 rounds.`, hint:`Start from the lesson's code above — the solution reuses the same building blocks. Compare your printed results with the solution's.`, solution:`import gymnasium as gym
import numpy as np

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
    print(f"k = {k:>3}: {sweeps:>4} sweeps in total · policy {''.join('←↓→↑'[a] for a in policy)}")` },
    { type:'mistakes', lang:`python`, items:[{ title:`Thinking GPI is an algorithm`, wrong:`implement 'GPI'`, right:`pick how to evaluate and how to improve`, why:`GPI is the pattern; algorithms fill it in.` }, { title:`Full evaluation every round`, wrong:`evaluate to convergence before each improvement`, right:`a few sweeps are usually enough`, why:`Truncated evaluation reaches the same policy faster.` }] },
    { type:'resources', items:[{ title:`Sutton & Barto, section 4.6: generalised policy iteration`, url:`http://incompleteideas.net/book/the-book-2nd.html`, kind:`Book` }, { title:`Spinning Up: kinds of RL algorithms`, url:`https://spinningup.openai.com/en/latest/spinningup/rl_intro2.html`, kind:`Guide` }] }
  ]};

L['rl-w2-l5'] = {
  colab: 'assets/notebooks/rl/week-2.ipynb', duration_mins: 18, sections: [
  { type:'text', body:`<h2>Model-Based vs Model-Free RL</h2><p>All RL algorithms fall into one of two broad categories based on whether they use a model of the environment.</p><h3>Model-Based RL</h3><p>The agent either is given or learns a model: P(s'|s,a) and R(s,a). With a model, the agent can <em>plan</em> — simulate future trajectories and compute value functions without taking real actions. Dynamic programming methods are model-based (require exact P). Model-based methods are sample-efficient (can simulate many rollouts from one real experience) but require a good model.</p>` },
  { type:'text', body:`<h3>Model-Free RL</h3><p>The agent learns directly from experience (sequences of s, a, r, s') without building an explicit model. The value function or policy is learned directly from sampled transitions. Model-free methods are simpler and more broadly applicable but are <strong>sample-inefficient</strong> — they may need millions of environment interactions to learn a good policy.</p><h3>The Sample Efficiency–Generality Tradeoff</h3><table style="width:100%;border-collapse:collapse;font-size:.85rem;"><thead><tr style="background:rgba(255,255,255,.05)"><th style="padding:.5rem;text-align:left;">Criterion</th><th style="padding:.5rem;text-align:left;">Model-Based</th><th style="padding:.5rem;text-align:left;">Model-Free</th></tr></thead><tbody><tr><td style="padding:.5rem;border-top:1px solid rgba(255,255,255,.07)">Sample efficiency</td><td style="padding:.5rem;border-top:1px solid rgba(255,255,255,.07)">High</td><td style="padding:.5rem;border-top:1px solid rgba(255,255,255,.07)">Low</td></tr><tr><td style="padding:.5rem;border-top:1px solid rgba(255,255,255,.07)">Model requirement</td><td style="padding:.5rem;border-top:1px solid rgba(255,255,255,.07)">Must learn or know model</td><td style="padding:.5rem;border-top:1px solid rgba(255,255,255,.07)">None</td></tr><tr><td style="padding:.5rem;border-top:1px solid rgba(255,255,255,.07)">Compounding errors</td><td style="padding:.5rem;border-top:1px solid rgba(255,255,255,.07)">Model errors compound</td><td style="padding:.5rem;border-top:1px solid rgba(255,255,255,.07)">No model errors</td></tr><tr><td style="padding:.5rem;border-top:1px solid rgba(255,255,255,.07)">Applicability</td><td style="padding:.5rem;border-top:1px solid rgba(255,255,255,.07)">Works where model is learnable</td><td style="padding:.5rem;border-top:1px solid rgba(255,255,255,.07)">Universal</td></tr><tr><td style="padding:.5rem;border-top:1px solid rgba(255,255,255,.07)">Examples</td><td style="padding:.5rem;border-top:1px solid rgba(255,255,255,.07)">AlphaZero, MBPO, Dreamer</td><td style="padding:.5rem;border-top:1px solid rgba(255,255,255,.07)">DQN, PPO, SAC</td></tr></tbody></table>` },
  { type:'code', lang:'python', src:`# Dyna-Q: model-free Q-learning + planning with a learned model (Sutton, 1991),
# on the classic 6×9 Dyna maze from Sutton & Barto (S = start, G = goal, # = wall)
import numpy as np
import matplotlib.pyplot as plt

ROWS, COLS = 6, 9
START, GOAL = (2, 0), (0, 8)
WALLS = {(1, 2), (2, 2), (3, 2), (4, 5), (0, 7), (1, 7), (2, 7)}
MOVES = [(-1, 0), (1, 0), (0, -1), (0, 1)]                 # up, down, left, right


def step(s, a):
    r, c = s[0] + MOVES[a][0], s[1] + MOVES[a][1]
    if not (0 <= r < ROWS and 0 <= c < COLS) or (r, c) in WALLS:
        r, c = s                                            # bumping into a wall: stay put
    return (r, c), float((r, c) == GOAL), (r, c) == GOAL


def dyna_q(n_planning, episodes=50, alpha=0.1, gamma=0.95, epsilon=0.1, seed=0):
    rng = np.random.default_rng(seed)
    Q, model, steps = np.zeros((ROWS, COLS, 4)), {}, []
    for _ in range(episodes):
        s, t = START, 0
        while True:
            q = Q[s]
            a = int(rng.integers(4)) if rng.random() < epsilon else int(rng.choice(np.flatnonzero(q == q.max())))
            s2, r, done = step(s, a)
            Q[s][a] += alpha * (r + gamma * (0 if done else Q[s2].max()) - Q[s][a])     # learn from real experience
            model[(s, a)] = (r, s2, done)                                                # remember what happened
            keys = list(model)
            for _ in range(n_planning):                                                  # replay imagined experience
                ps, pa = keys[rng.integers(len(keys))]
                pr, ps2, pdone = model[(ps, pa)]
                Q[ps][pa] += alpha * (pr + gamma * (0 if pdone else Q[ps2].max()) - Q[ps][pa])
            s, t = s2, t + 1
            if done:
                break
        steps.append(t)
    return steps


plt.figure(figsize=(8, 3.4))
for n, color in [(0, "#B0413E"), (5, "#2E7A72"), (50, "#10263D")]:
    curve = np.mean([dyna_q(n, seed=s) for s in range(10)], axis=0)      # average over 10 runs
    print(f"{n:>2} planning steps: average steps in episodes 2–10 = {curve[1:10].mean():4.0f} · last 10 = {curve[-10:].mean():.1f}")
    plt.plot(range(2, 51), curve[1:], color=color, label=f"{n} planning steps per real step")
plt.yscale("log"); plt.xlabel("episode"); plt.ylabel("steps to reach the goal")
plt.legend(); plt.title("Dyna maze: planning with a learned model needs far fewer real steps")
plt.tight_layout(); plt.show()`, out: ` 0 planning steps: average steps in episodes 2–10 =  284 · last 10 = 17.5
 5 planning steps: average steps in episodes 2–10 =   43 · last 10 = 16.4
50 planning steps: average steps in episodes 2–10 =   20 · last 10 = 17.5` },
    { type:'figure', src:'assets/lessons/rl/charts/rl-w2-l5-0.webp', alt:'Chart: Dyna-Q on 8×8 FrozenLake: planning with a model saves real experience', caption:'What you should see when you run the code above.' },
    { type:'tip', body:`AlphaGo/AlphaZero are model-based: they use Monte Carlo Tree Search (MCTS) with a learned model of the game to plan deeply. Most robotics and game-playing agents use model-free methods because the dynamics are too complex to model accurately. Dyna-Q (Sutton, 1991) was an early hybrid: model-free Q-learning augmented with simulated experience from a learned model.` },
    { type:'exercise', title:`Learn a Model From Experience`, body:`Model-based RL starts by estimating P(s'|s,a). Take 20,000 random steps on slippery FrozenLake, count transitions to estimate P̂, and compare it with the true P: report the largest absolute error. How many samples does each (s, a) pair get?`, hint:`Start from the lesson's code above — the solution reuses the same building blocks. Compare your printed results with the solution's.`, solution:`import gymnasium as gym
import numpy as np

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
print(f"largest |P̂ − P| over seen pairs: {np.abs(P_hat - P)[seen].max():.3f}")` },
    { type:'mistakes', lang:`python`, items:[{ title:`Trusting a model far into the future`, wrong:`plan 100 steps with a learned model`, right:`short rollouts, re-plan often`, why:`Model errors compound with each step.` }, { title:`Planning before any experience`, wrong:`n_planning=50 from step 0`, right:`plan from transitions you have actually seen`, why:`An empty model has nothing to replay.` }] },
    { type:'resources', items:[{ title:`Sutton & Barto, chapter 8: planning and learning (Dyna)`, url:`http://incompleteideas.net/book/the-book-2nd.html`, kind:`Book` }, { title:`Model-Based Reinforcement Learning: A Survey`, url:`https://arxiv.org/abs/2006.16712`, kind:`Paper` }] }
  ]};

L['rl-w2-quiz'] = { duration_mins: 10, sections: [
  { type:'text', body:`<h2>Module 2 Quiz</h2><p>Test your knowledge of dynamic programming, policy iteration, value iteration, and model-based RL.</p>` }
]};

/* ── MODULE 3: Monte Carlo Methods ── */

L['rl-w3-l1'] = {
  colab: 'assets/notebooks/rl/week-3.ipynb', duration_mins: 20, sections: [
  { type:'text', body:`<h2>Monte Carlo Prediction</h2><p><strong>Monte Carlo (MC) methods</strong> learn from <em>complete episodes</em> — they run the environment to termination and use the actual returns to update value estimates. Unlike DP, they require no model. Unlike TD methods, they don't bootstrap (update from estimates of other states); they update only from the true return G_t.</p><p>For MC prediction (estimating V^π), the update rule is simple: run many episodes, keep track of the returns observed from each state, and average them:</p><pre><code>V(s) ← V(s) + α·(G_t − V(s))</code></pre><p>where G_t = r_{t+1} + γ·r_{t+2} + … is the actual discounted return from timestep t.</p>` },
  { type:'code', lang:'python', src:`import gymnasium as gym
import numpy as np
import matplotlib.pyplot as plt
from collections import defaultdict


def mc_prediction(env, policy, n_episodes=50_000, gamma=1.0, first_visit=True, seed=0):
    """Estimate V^π by averaging the returns that follow each state."""
    returns_sum, returns_count = defaultdict(float), defaultdict(int)
    for ep in range(n_episodes):
        obs, _ = env.reset(seed=seed + ep)
        episode = []
        while True:                                         # 1. play a whole episode
            action = policy(obs)
            next_obs, reward, terminated, truncated, _ = env.step(action)
            episode.append((obs, reward))
            obs = next_obs
            if terminated or truncated:
                break
        G, first_index = 0.0, {s: i for i, (s, _) in reversed(list(enumerate(episode)))}
        for t in reversed(range(len(episode))):             # 2. walk backwards accumulating G
            state, reward = episode[t]
            G = reward + gamma * G
            if not first_visit or first_index[state] == t:
                returns_sum[state] += G
                returns_count[state] += 1
    return {s: returns_sum[s] / returns_count[s] for s in returns_sum}


env = gym.make("Blackjack-v1")
stick_on_20 = lambda obs: 0 if obs[0] >= 20 else 1        # obs = (player sum, dealer card, usable ace); 0 = stick, 1 = hit
V = mc_prediction(env, stick_on_20)

for state in [(20, 10, False), (21, 10, False), (13, 2, False), (19, 7, False)]:
    print(f"V(player {state[0]:>2}, dealer shows {state[1]:>2}, usable ace={state[2]!s:<5}) = {V[state]:+.3f}")

grid = np.array([[V.get((p, d, False), np.nan) for d in range(1, 11)] for p in range(12, 22)])
plt.figure(figsize=(6, 4))
plt.imshow(grid, origin="lower", cmap="RdBu", vmin=-1, vmax=1, extent=[0.5, 10.5, 11.5, 21.5], aspect="auto")
plt.colorbar(label="V(s)"); plt.xlabel("dealer's showing card (1 = ace)"); plt.ylabel("player sum")
plt.title("Blackjack, 'stick on 20 or 21' policy, no usable ace — MC estimate")
plt.tight_layout(); plt.show()`, out: `V(player 20, dealer shows 10, usable ace=False) = +0.419
V(player 21, dealer shows 10, usable ace=False) = +0.891
V(player 13, dealer shows  2, usable ace=False) = -0.596
V(player 19, dealer shows  7, usable ace=False) = -0.738` },
    { type:'figure', src:'assets/lessons/rl/charts/rl-w3-l1-0.webp', alt:'Chart: Blackjack, ’stick on 20 or 21’ policy, no usable ace — MC estimate', caption:'What you should see when you run the code above.' },
  { type:'text', body:`<h3>First-Visit vs Every-Visit MC</h3><p><strong>First-visit MC:</strong> Update V(s) only on the first time state s is visited in each episode. <strong>Every-visit MC:</strong> Update V(s) for every visit. Both converge to V^π but with different bias-variance properties. First-visit has lower variance; every-visit uses more data. Sutton &amp; Barto use first-visit MC for their Blackjack example (as in the code above); both converge to V^π as the number of visits grows.</p>` },
  { type:'tip', body:`MC methods shine where episodes are short and complete — board games, inventory management, financial simulations. They struggle with long episodes (slow learning) and non-episodic (continuing) tasks (can't compute returns). The high variance of MC returns is the main reason TD methods (which bootstrap) typically converge faster in practice.` },
    { type:'exercise', title:`First-Visit vs Every-Visit`, body:`On the 19-state random walk, estimate V with first-visit and every-visit Monte Carlo (sample averages) after 20 episodes, averaged over 100 runs. Which has lower RMS error, and why can every-visit be biased early on?`, hint:`Start from the lesson's code above — the solution reuses the same building blocks. Compare your printed results with the solution's.`, solution:`import numpy as np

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
    print(f"{'first-visit' if fv else 'every-visit':<11}: RMS error {np.mean([mc(fv, seed=s) for s in range(100)]):.3f}")` },
    { type:'mistakes', lang:`python`, items:[{ title:`MC on a continuing task`, wrong:`wait for the episode to end`, right:`use TD methods`, why:`There is no end, so no return to average.` }, { title:`Every-visit when you want unbiased estimates`, wrong:`update every visit`, right:`first-visit MC`, why:`Repeated visits share one return, biasing early estimates.` }] },
    { type:'resources', items:[{ title:`Sutton & Barto, chapter 5: Monte Carlo methods`, url:`http://incompleteideas.net/book/the-book-2nd.html`, kind:`Book` }, { title:`Blackjack environment`, url:`https://gymnasium.farama.org/environments/toy_text/blackjack/`, kind:`Docs` }] }
  ]};

L['rl-w3-l2'] = {
  colab: 'assets/notebooks/rl/week-3.ipynb', duration_mins: 18, sections: [
  { type:'text', body:`<h2>Monte Carlo Control</h2><p><strong>MC control</strong> extends prediction to find optimal policies. The challenge: to improve a policy we need Q(s,a) (not just V(s)) to know which action to take when. So MC control estimates Q^π(s,a) by averaging returns following each (s,a) pair, then improves π greedily with respect to Q.</p><p><strong>Exploring starts</strong> guarantees all (s,a) pairs are visited: randomly start each episode from a randomly selected (s,a) pair. This is only practical in simulated environments where we control the initial state.</p>` },
  { type:'figure', src:`assets/lessons/rl/diagrams/mc-control.svg`, alt:`Monte Carlo control: play, compute returns, average, improve`, caption:`No model, but whole episodes.` },
    { type:'code', lang:'python', src:`import gymnasium as gym
import numpy as np
from collections import defaultdict


def mc_control(env, n_episodes=200_000, gamma=1.0, epsilon=0.1, seed=0):
    """On-policy first-visit MC control with an ε-greedy (ε-soft) policy."""
    rng = np.random.default_rng(seed)
    nA = env.action_space.n
    Q = defaultdict(lambda: np.zeros(nA))
    N = defaultdict(lambda: np.zeros(nA))
    for ep in range(n_episodes):
        obs, _ = env.reset(seed=seed + ep)
        episode = []
        while True:
            greedy = int(np.argmax(Q[obs]))
            action = int(rng.integers(nA)) if rng.random() < epsilon else greedy
            next_obs, reward, terminated, truncated, _ = env.step(action)
            episode.append((obs, action, reward))
            obs = next_obs
            if terminated or truncated:
                break
        G, seen = 0.0, set()
        first = {(s, a): i for i, (s, a, _) in reversed(list(enumerate(episode)))}
        for t in reversed(range(len(episode))):
            s, a, r = episode[t]
            G = r + gamma * G
            if first[(s, a)] == t:                              # first visit to (s, a)
                N[s][a] += 1
                Q[s][a] += (G - Q[s][a]) / N[s][a]               # running average of returns
    return Q


def win_rate(env, policy, n=20_000):
    total = 0.0
    for ep in range(n):
        obs, _ = env.reset(seed=10**6 + ep)
        while True:
            obs, r, terminated, truncated, _ = env.step(policy(obs))
            if terminated or truncated:
                total += r
                break
    return total / n


env = gym.make("Blackjack-v1")
Q = mc_control(env)
learned = lambda obs: int(np.argmax(Q[obs]))
print(f"average reward per hand (1 = win, -1 = loss):")
print(f"  random play:      {win_rate(env, lambda obs: int(obs[0] * 7 % 2)):+.3f}")
print(f"  stick on 20+:     {win_rate(env, lambda obs: 0 if obs[0] >= 20 else 1):+.3f}")
print(f"  MC control:       {win_rate(env, learned):+.3f}   (the house edge remains — no policy beats it)")

print("\\nlearned policy, no usable ace (S = stick, H = hit); columns = dealer card A,2..10")
for player in range(21, 11, -1):
    print(f"{player:>2} " + " ".join("S" if learned((player, d, False)) == 0 else "H" for d in range(1, 11)))
print("(a few cells near the boundary are still noisy after 200,000 hands — the textbook optimum\n"
      " hits on 12–16 against a dealer 7, 8, 9, 10 or ace, and sticks against 2–6 from 13 up)")`, out: `average reward per hand (1 = win, -1 = loss):
  random play:      -0.405
  stick on 20+:     -0.345
  MC control:       -0.062   (the house edge remains — no policy beats it)

learned policy, no usable ace (S = stick, H = hit); columns = dealer card A,2..10
21 S S S S S S S S S S
20 S S S S S S S S S S
19 S S S S S S S S S S
18 S S S S S S S S S S
17 S S S S S S S S S S
16 H S S S S S H H H H
15 S S S S S S S H S S
14 H S S S S S H H H H
13 H S S S S S H H H H
12 H H H S H S H H H H
(a few cells near the boundary are still noisy after 200,000 hands — the textbook optimumn hits on 12–16 against a dealer 7, 8, 9, 10 or ace, and sticks against 2–6 from 13 up)` },
  { type:'tip', body:`MC control is commonly used in Blackjack and other card games where the Markov assumption holds exactly and episodes are short. Sutton & Barto's textbook uses Blackjack as the canonical MC control example — the optimal policy (a 3D state-value surface) visualised from MC is one of RL's classic results.` },
    { type:'exercise', title:`MC Control on FrozenLake`, body:`Use on-policy first-visit MC control (ε = 0.1) on non-slippery 4×4 FrozenLake for 3,000 episodes. Then play the greedy policy: does it reach the goal? Print the greedy action in each state.`, hint:`Start from the lesson's code above — the solution reuses the same building blocks. Compare your printed results with the solution's.`, solution:`import gymnasium as gym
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
print("policy:", "".join("←↓→↑"[a] for a in Q.argmax(1)))` },
    { type:'mistakes', lang:`python`, items:[{ title:`Greedy policy during learning`, wrong:`always argmax Q`, right:`ε-greedy (ε-soft) policy`, why:`Unvisited actions never get a value.` }, { title:`Too few episodes for the state space`, wrong:`10,000 Blackjack hands`, right:`hundreds of thousands, or TD`, why:`MC estimates are noisy; rare states stay unreliable.` }] },
    { type:'resources', items:[{ title:`Sutton & Barto, section 5.3–5.4: MC control`, url:`http://incompleteideas.net/book/the-book-2nd.html`, kind:`Book` }, { title:`Gymnasium tutorial: solving Blackjack with Q-learning`, url:`https://gymnasium.farama.org/introduction/train_agent/`, kind:`Tutorial` }] }
  ]};

L['rl-w3-l3'] = {
  colab: 'assets/notebooks/rl/week-3.ipynb', duration_mins: 20, sections: [
  { type:'text', body:`<h2>Off-Policy MC with Importance Sampling</h2><p>So far, MC control used an <strong>on-policy</strong> approach: the policy we're evaluating is the same policy we use to generate data. <strong>Off-policy</strong> methods separate the <em>behaviour policy</em> b (used to collect data) from the <em>target policy</em> π (being optimised). This enables:</p><ul><li>Learning from data collected by a different (or older) policy</li><li>Learning multiple policies from the same data</li><li>Learning the optimal deterministic policy (π*) while using an exploratory behaviour policy</li></ul><p>The key tool is <strong>importance sampling</strong>: reweight returns from b to look as if they came from π.</p>` },
  { type:'text', body:`<h3>Importance Sampling Ratio</h3><p>For a trajectory τ = (s_t, a_t, …, s_T), the probability ratio between target π and behaviour b is:</p><pre><code>ρ_{t:T-1} = Π_{k=t}^{T-1} π(a_k|s_k) / b(a_k|s_k)</code></pre><p>The ordinary IS estimator: V(s) = Σ_t ρ_t · G_t / n. The weighted IS estimator: V(s) = Σ_t ρ_t · G_t / Σ_t ρ_t. Ordinary IS is unbiased; weighted IS has lower variance. Weighted IS is almost always preferred in practice.</p>` },
  { type:'code', lang:'python', src:`import numpy as np
import matplotlib.pyplot as plt

# Ordinary vs weighted importance sampling on Sutton & Barto's "one-state" estimate:
# a 5-step episode, behaviour policy b picks the target action with probability 0.5,
# target policy π always picks it. The return is 1 only when every step followed π.
rng = np.random.default_rng(0)
T, p_b, true_value = 5, 0.5, 1.0


def run_estimates(n_episodes):
    ordinary, weighted, num, den = [], [], 0.0, 0.0
    for k in range(1, n_episodes + 1):
        followed = rng.random(T) < p_b                       # did each step match π?
        G = 1.0 if followed.all() else 0.0
        rho = np.prod(np.where(followed, 1.0 / p_b, 0.0))    # π(a|s) / b(a|s); 0 once b deviates
        num += rho * G
        den += rho
        ordinary.append(num / k)                             # unbiased, high variance
        weighted.append(num / den if den else 0.0)          # biased (at first), low variance
    return np.array(ordinary), np.array(weighted)


runs = [run_estimates(300) for _ in range(200)]
ordinary = np.array([r[0] for r in runs]); weighted = np.array([r[1] for r in runs])
for n in (10, 100, 300):
    print(f"after {n:>3} episodes  mean squared error — ordinary IS {np.mean((ordinary[:, n-1] - true_value)**2):.3f}"
          f" · weighted IS {np.mean((weighted[:, n-1] - true_value)**2):.3f}")

plt.figure(figsize=(7.5, 3.3))
plt.plot(np.mean((ordinary - true_value) ** 2, axis=0), color="#B0413E", label="ordinary importance sampling")
plt.plot(np.mean((weighted - true_value) ** 2, axis=0), color="#10263D", label="weighted importance sampling")
plt.xscale("log"); plt.xlabel("episodes"); plt.ylabel("mean squared error (200 runs)")
plt.legend(); plt.title("Weighted IS: far lower error from the same off-policy data")
plt.tight_layout(); plt.show()`, out: `after  10 episodes  mean squared error — ordinary IS 2.626 · weighted IS 0.735
after 100 episodes  mean squared error — ordinary IS 0.350 · weighted IS 0.050
after 300 episodes  mean squared error — ordinary IS 0.103 · weighted IS 0.000` },
    { type:'figure', src:'assets/lessons/rl/charts/rl-w3-l3-0.webp', alt:'Chart: Weighted IS: far lower error from the same off-policy data', caption:'What you should see when you run the code above.' },
  { type:'code', lang:'python', src:`# Off-policy MC CONTROL with weighted importance sampling (Sutton & Barto, section 5.7)
import gymnasium as gym
from collections import defaultdict


def off_policy_mc_control(env, n_episodes=200_000, gamma=1.0, seed=0):
    rng = np.random.default_rng(seed)
    nA = env.action_space.n
    Q = defaultdict(lambda: np.zeros(nA))
    C = defaultdict(lambda: np.zeros(nA))                  # cumulative importance weights
    for ep in range(n_episodes):
        obs, _ = env.reset(seed=seed + ep)
        episode = []
        while True:                                         # behaviour policy: uniform random
            action = int(rng.integers(nA))
            next_obs, reward, terminated, truncated, _ = env.step(action)
            episode.append((obs, action, reward))
            obs = next_obs
            if terminated or truncated:
                break
        G, W = 0.0, 1.0
        for s, a, r in reversed(episode):
            G = gamma * G + r
            C[s][a] += W
            Q[s][a] += (W / C[s][a]) * (G - Q[s][a])
            if a != int(np.argmax(Q[s])):                  # target (greedy) policy wouldn't take a → ratio 0
                break
            W *= 1.0 / (1.0 / nA)                           # π(a|s) = 1, b(a|s) = 1/nA
    return Q


env = gym.make("Blackjack-v1")
Q = off_policy_mc_control(env)
greedy = lambda obs: int(np.argmax(Q[obs]))
total = 0.0
for ep in range(20_000):
    obs, _ = env.reset(seed=10**6 + ep)
    while True:
        obs, r, term, trunc, _ = env.step(greedy(obs))
        if term or trunc:
            total += r
            break
print(f"greedy policy learned from purely RANDOM play: average reward per hand {total / 20_000:+.3f}")`, out: `greedy policy learned from purely RANDOM play: average reward per hand -0.044` },
    { type:'tip', body:`Importance sampling variance grows exponentially with episode length — ratios of probabilities multiplied over 100s of steps can be astronomically large or small. This makes off-policy MC impractical for long episodes. TD methods (Q-learning) handle off-policy learning much more stably because they bootstrap step-by-step, avoiding long IS chains.` },
    { type:'exercise', title:`Why Long Episodes Break Importance Sampling`, body:`Behaviour b picks the target's action with probability 0.5 at every step. For episode lengths 1, 5, 10 and 20, simulate 100,000 episodes and print the mean and the standard deviation of the importance ratio ρ = Π π/b. The mean should stay 1 — what happens to the spread?`, hint:`Start from the lesson's code above — the solution reuses the same building blocks. Compare your printed results with the solution's.`, solution:`import numpy as np

rng = np.random.default_rng(0)
for T in (1, 5, 10, 20):
    followed = rng.random((100_000, T)) < 0.5
    rho = np.where(followed.all(axis=1), 2.0 ** T, 0.0)     # 1/b per step while following π, else 0
    print(f"T = {T:>2}: mean ρ = {rho.mean():6.3f} · std ρ = {rho.std():10.1f} · episodes with ρ > 0: {(rho > 0).mean():.4%}")` },
    { type:'mistakes', lang:`python`, items:[{ title:`Off-policy MC on long episodes`, wrong:`importance ratios over 500 steps`, right:`short episodes or off-policy TD (Q-learning)`, why:`Ratios explode or vanish exponentially.` }, { title:`Forgetting to stop at a deviation`, wrong:`keep updating after π ≠ a`, right:`break when the target policy wouldn't take a`, why:`The ratio is zero from there on.` }] },
    { type:'resources', items:[{ title:`Sutton & Barto, sections 5.5–5.7: importance sampling`, url:`http://incompleteideas.net/book/the-book-2nd.html`, kind:`Book` }, { title:`Safe and Efficient Off-Policy Reinforcement Learning (Retrace)`, url:`https://arxiv.org/abs/1606.02647`, kind:`Paper` }] }
  ]};

L['rl-w3-l4'] = {
  colab: 'assets/notebooks/rl/week-3.ipynb', duration_mins: 20, sections: [
  { type:'text', body:`<h2>TD(0) — Temporal Difference Learning</h2><p><strong>Temporal Difference (TD) learning</strong> combines the best of Monte Carlo (no model needed) and Dynamic Programming (bootstrapping — update from current estimates, don't wait for episode end). The simplest TD method, <strong>TD(0)</strong>, updates V(s) after every single step:</p><pre><code>V(s_t) ← V(s_t) + α·[r_{t+1} + γ·V(s_{t+1}) − V(s_t)]</code></pre><p>The term in brackets is the <strong>TD error</strong> δ_t = r_{t+1} + γ·V(s_{t+1}) − V(s_t). It measures the difference between the TD target (r + γV(s')) and the current estimate V(s). The TD target is a biased but low-variance estimate of the true return G_t.</p>` },
  { type:'code', lang:'python', src:`import numpy as np
import matplotlib.pyplot as plt

class RandomWalk:
    """Sutton & Barto's random walk: states 1..n in a row, start in the middle, step left/right at random.
    Falling off the right end gives +1, off the left end 0. True values: V(i) = i / (n + 1)."""

    def __init__(self, n=5, seed=0):
        self.n, self.rng = n, np.random.default_rng(seed)

    def reset(self):
        self.s = (self.n + 1) // 2
        return self.s

    def step(self):
        self.s += self.rng.choice((-1, 1))
        if self.s == 0:
            return self.s, 0.0, True
        if self.s == self.n + 1:
            return self.s, 1.0, True
        return self.s, 0.0, False


TRUE_V = np.arange(1, 6) / 6                            # 1/6 … 5/6


def td0(episodes, alpha, seed):
    env, V = RandomWalk(5, seed), np.full(7, 0.5)
    V[0] = V[6] = 0.0                                    # terminal states
    errors = []
    for _ in range(episodes):
        s = env.reset()
        while True:
            s2, r, done = env.step()
            V[s] += alpha * (r + V[s2] - V[s])            # TD(0): update after EVERY step (γ = 1)
            s = s2
            if done:
                break
        errors.append(np.sqrt(np.mean((V[1:6] - TRUE_V) ** 2)))
    return errors


def mc(episodes, alpha, seed):
    env, V = RandomWalk(5, seed), np.full(7, 0.5)
    errors = []
    for _ in range(episodes):
        s, visited = env.reset(), []
        while True:
            visited.append(s)
            s, r, done = env.step()
            if done:
                break
        for state in visited:                            # MC: wait for the end, then use the real return
            V[state] += alpha * (r - V[state])
        errors.append(np.sqrt(np.mean((V[1:6] - TRUE_V) ** 2)))
    return errors


plt.figure(figsize=(7.5, 3.4))
for name, fn, alpha, color in [("TD(0), α = 0.1", td0, 0.1, "#10263D"), ("MC, α = 0.02", mc, 0.02, "#B0413E"),
                               ("TD(0), α = 0.05", td0, 0.05, "#2E7A72"), ("MC, α = 0.04", mc, 0.04, "#C9A970")]:
    err = np.mean([fn(100, alpha, seed) for seed in range(100)], axis=0)
    print(f"{name:<16} RMS error after 100 episodes: {err[-1]:.3f}")
    plt.plot(err, label=name, color=color)
plt.xlabel("episodes"); plt.ylabel("RMS error (100 runs)"); plt.legend()
plt.title("Random walk: TD(0) learns faster than Monte Carlo")
plt.tight_layout(); plt.show()`, out: `TD(0), α = 0.1   RMS error after 100 episodes: 0.054
MC, α = 0.02     RMS error after 100 episodes: 0.076
TD(0), α = 0.05  RMS error after 100 episodes: 0.036
MC, α = 0.04     RMS error after 100 episodes: 0.103` },
    { type:'figure', src:'assets/lessons/rl/charts/rl-w3-l4-0.webp', alt:'Chart: Random walk: TD(0) learns faster than Monte Carlo', caption:'What you should see when you run the code above.' },
  { type:'text', body:`<h3>TD vs MC: Bias-Variance Tradeoff</h3><p>MC returns G_t have <strong>zero bias</strong> (actual return) but <strong>high variance</strong> (depends on entire random trajectory). TD targets r + γV(s') have <strong>some bias</strong> (V(s') is an estimate, not the true value) but <strong>low variance</strong> (depends only on one transition). In practice, TD's lower variance often makes it converge faster and more stably than MC.</p>` },
  { type:'tip', body:`The TD error δ_t is directly related to dopamine signaling in the brain — neuroscientists discovered this in the 1990s. Dopamine neurons fire proportionally to prediction errors (unexpected rewards), not to rewards themselves. This biological parallel is one reason RL has attracted so much interest beyond computer science.` },
    { type:'exercise', title:`Constant α vs 1/N`, body:`Run TD(0) on the 5-state random walk for 500 episodes with a constant α = 0.1 and with a decaying α = 1/N(s) (the number of visits). Compare the final RMS error over 100 runs. Which one keeps jittering, and which one can adapt if the world changes?`, hint:`Start from the lesson's code above — the solution reuses the same building blocks. Compare your printed results with the solution's.`, solution:`import numpy as np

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
    print(f"{'α = 1/N' if decay else 'α = 0.1'}: RMS error after 500 episodes {np.mean([td0(decay, seed=s) for s in range(100)]):.4f}")` },
    { type:'mistakes', lang:`python`, items:[{ title:`Bootstrapping from a terminal state`, wrong:`target = r + γ V[s_next] always`, right:`target = r if terminated else r + γ V[s_next]`, why:`Terminal states have no future value.` }, { title:`Treating truncation like termination`, wrong:`if terminated or truncated: V_next = 0`, right:`only terminated zeroes V_next`, why:`A time limit doesn't make the future worthless.` }] },
    { type:'resources', items:[{ title:`Sutton & Barto, chapter 6: temporal-difference learning`, url:`http://incompleteideas.net/book/the-book-2nd.html`, kind:`Book` }, { title:`Learning to Predict by the Methods of Temporal Differences (Sutton, 1988)`, url:`https://link.springer.com/article/10.1007/BF00115009`, kind:`Paper` }] }
  ]};

L['rl-w3-l5'] = {
  colab: 'assets/notebooks/rl/week-3.ipynb', duration_mins: 18, sections: [
  { type:'text', body:`<h2>TD vs MC vs DP: A Comparison</h2><p>All three method families solve the prediction problem (estimate V^π) but differ fundamentally in what information they use and how they update.</p><table style="width:100%;border-collapse:collapse;font-size:.84rem;"><thead><tr style="background:rgba(255,255,255,.05)"><th style="padding:.5rem;text-align:left;">Property</th><th style="padding:.5rem;text-align:left;">DP</th><th style="padding:.5rem;text-align:left;">Monte Carlo</th><th style="padding:.5rem;text-align:left;">TD</th></tr></thead><tbody><tr><td style="padding:.5rem;border-top:1px solid rgba(255,255,255,.07)">Model required?</td><td style="padding:.5rem;border-top:1px solid rgba(255,255,255,.07)">Yes</td><td style="padding:.5rem;border-top:1px solid rgba(255,255,255,.07)">No</td><td style="padding:.5rem;border-top:1px solid rgba(255,255,255,.07)">No</td></tr><tr><td style="padding:.5rem;border-top:1px solid rgba(255,255,255,.07)">Bootstrap?</td><td style="padding:.5rem;border-top:1px solid rgba(255,255,255,.07)">Yes</td><td style="padding:.5rem;border-top:1px solid rgba(255,255,255,.07)">No</td><td style="padding:.5rem;border-top:1px solid rgba(255,255,255,.07)">Yes</td></tr><tr><td style="padding:.5rem;border-top:1px solid rgba(255,255,255,.07)">Complete episodes?</td><td style="padding:.5rem;border-top:1px solid rgba(255,255,255,.07)">No</td><td style="padding:.5rem;border-top:1px solid rgba(255,255,255,.07)">Required</td><td style="padding:.5rem;border-top:1px solid rgba(255,255,255,.07)">No (online)</td></tr><tr><td style="padding:.5rem;border-top:1px solid rgba(255,255,255,.07)">Bias</td><td style="padding:.5rem;border-top:1px solid rgba(255,255,255,.07)">Zero (exact)</td><td style="padding:.5rem;border-top:1px solid rgba(255,255,255,.07)">Zero</td><td style="padding:.5rem;border-top:1px solid rgba(255,255,255,.07)">Some (bootstraps)</td></tr><tr><td style="padding:.5rem;border-top:1px solid rgba(255,255,255,.07)">Variance</td><td style="padding:.5rem;border-top:1px solid rgba(255,255,255,.07)">Zero (deterministic)</td><td style="padding:.5rem;border-top:1px solid rgba(255,255,255,.07)">High</td><td style="padding:.5rem;border-top:1px solid rgba(255,255,255,.07)">Low</td></tr></tbody></table>` },
  { type:'figure', src:`assets/lessons/rl/diagrams/dp-mc-td.svg`, alt:`Backups of DP, Monte Carlo and TD compared`, caption:`What each method looks at to update one state.` },
    { type:'text', body:`<h3>The n-Step Bridge</h3><p>MC and TD(0) are extremes of a spectrum. <strong>n-step TD</strong> updates from n-step returns:</p><pre><code>G_{t:t+n} = r_{t+1} + γ·r_{t+2} + … + γ^{n-1}·r_{t+n} + γⁿ·V(s_{t+n})</code></pre><p>n=1 gives TD(0); n=∞ gives MC. Intermediate values (n=5 or n=20) often give the best bias-variance balance. TD(λ) (eligibility traces) elegantly interpolates across all n simultaneously.</p>` },
  { type:'tip', body:`In practice: use TD methods (Q-learning, TD(0)) for most control problems; use MC for problems with short, well-defined episodes (card games, trading) where unbiased returns matter more than speed; use DP only when the model is known (small MDPs, planning problems). Modern deep RL is almost exclusively TD-based.` },
    { type:'exercise', title:`MC Return vs TD Target, by Hand`, body:`For the trajectory below (rewards and current value estimates given), compute for every step the Monte Carlo return G_t and the TD(0) target r + γV(s'). Use γ = 0.9. Which target uses information from the end of the episode?`, hint:`Start from the lesson's code above — the solution reuses the same building blocks. Compare your printed results with the solution's.`, solution:`rewards = [0, 0, 1, 0, 5]                 # r_1 … r_5; the episode ends after r_5
V_next = [0.4, 0.6, 0.2, 2.0, 0.0]        # current estimate V(s_{t+1}); 0 for the terminal state
gamma = 0.9

G, mc = 0.0, []
for r in reversed(rewards):
    G = r + gamma * G
    mc.insert(0, G)
for t, (r, v) in enumerate(zip(rewards, V_next)):
    print(f"t={t}: MC return {mc[t]:.3f} · TD target {r + gamma * v:.3f}")` },
    { type:'mistakes', lang:`python`, items:[{ title:`Calling TD unbiased`, wrong:`TD target = true return`, right:`TD target is biased (uses estimates)`, why:`Its low variance is what makes it fast.` }, { title:`Using DP without a model`, wrong:`value iteration from samples`, right:`TD or MC from samples`, why:`DP needs P and R.` }] },
    { type:'resources', items:[{ title:`Sutton & Barto, section 6.2: advantages of TD`, url:`http://incompleteideas.net/book/the-book-2nd.html`, kind:`Book` }, { title:`David Silver's RL course — lecture 4: model-free prediction`, url:`https://www.davidsilver.uk/teaching/`, kind:`Course` }] }
  ]};

L['rl-w3-quiz'] = { duration_mins: 10, sections: [
  { type:'text', body:`<h2>Module 3 Quiz</h2><p>Test your understanding of Monte Carlo methods, TD learning, and their differences.</p>` }
]};

/* ── MODULE 4: Temporal Difference Learning ── */

L['rl-w4-l1'] = {
  colab: 'assets/notebooks/rl/week-4.ipynb', duration_mins: 20, sections: [
  { type:'text', body:`<h2>SARSA: On-Policy TD Control</h2><p><strong>SARSA</strong> (State-Action-Reward-State-Action) is the on-policy TD control algorithm. It directly estimates Q^π(s,a) and improves the policy by acting ε-greedily. The update uses the actual action taken in the next state:</p><pre><code>Q(s_t, a_t) ← Q(s_t, a_t) + α·[r_{t+1} + γ·Q(s_{t+1}, a_{t+1}) − Q(s_t, a_t)]</code></pre><p>The name SARSA comes from the quintuple (s_t, a_t, r_{t+1}, s_{t+1}, a_{t+1}) — all five elements are needed for each update. Crucially, a_{t+1} is the action <em>actually selected</em> by the current ε-greedy policy — not the greedy one.</p>` },
  { type:'figure', src:`assets/lessons/rl/diagrams/cliff.svg`, alt:`CliffWalking with the optimal edge path and the safer path`, caption:`Same problem, two different answers.` },
    { type:'code', lang:'python', src:`import gymnasium as gym
import numpy as np


def epsilon_greedy(Q, s, epsilon, rng):
    if rng.random() < epsilon:
        return int(rng.integers(Q.shape[1]))
    return int(rng.choice(np.flatnonzero(Q[s] == Q[s].max())))   # break ties at random


def sarsa(env, n_episodes=500, alpha=0.5, gamma=1.0, epsilon=0.1, seed=0):
    rng = np.random.default_rng(seed)
    Q = np.zeros((env.observation_space.n, env.action_space.n))
    returns = []
    for ep in range(n_episodes):
        s, _ = env.reset(seed=seed + ep)
        a = epsilon_greedy(Q, s, epsilon, rng)
        total = 0
        while True:
            s2, r, terminated, truncated, _ = env.step(a)
            a2 = epsilon_greedy(Q, s2, epsilon, rng)              # the action we WILL take next
            target = r + gamma * (0 if terminated else Q[s2, a2])
            Q[s, a] += alpha * (target - Q[s, a])                 # SARSA: (s, a, r, s', a')
            s, a, total = s2, a2, total + r
            if terminated or truncated:
                break
        returns.append(total)
    return Q, returns


env = gym.make("CliffWalking-v1")          # 4×12 grid; −1 per step, −100 for stepping off the cliff
Q, returns = sarsa(env)
print(f"SARSA, average return over the last 100 training episodes: {np.mean(returns[-100:]):.1f}")

greedy_path = []
s, _ = env.reset(seed=0)
for _ in range(100):
    s, r, terminated, truncated, _ = env.step(int(Q[s].argmax()))
    greedy_path.append(s)
    if terminated:
        break
print(f"greedy path after training: {len(greedy_path)} steps (the shortest path, along the cliff edge, is 13)")`, out: `SARSA, average return over the last 100 training episodes: -26.2
greedy path after training: 17 steps (the shortest path, along the cliff edge, is 13)` },
  { type:'text', body:`<h3>When SARSA Is Preferred Over Q-Learning</h3><p>SARSA learns the value of the actual behaviour policy (including exploration). In environments with risky states near the optimal path (the "cliff walking" problem), SARSA learns a safer, slightly suboptimal path that avoids the cliff even during exploration. Q-learning learns the optimal path but falls off the cliff during ε-greedy exploration. If safety during training matters, SARSA is preferred.</p>` },
  { type:'tip', body:`Expected SARSA (next lesson) is a drop-in improvement over SARSA that reduces variance by averaging over all possible next actions rather than sampling one. It often outperforms SARSA with the same computational budget. Q-learning is a special case of Expected SARSA where the policy is greedy (max over actions).` },
    { type:'exercise', title:`SARSA With Decaying ε`, body:`Run SARSA on CliffWalking-v1 for 1,000 episodes while ε decays from 0.1 to 0.001. Does the greedy path now become the 13-step optimal path along the edge? Explain why.`, hint:`Start from the lesson's code above — the solution reuses the same building blocks. Compare your printed results with the solution's.`, solution:`import gymnasium as gym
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
print("In theory SARSA reaches the optimal path as ε → 0 (GLIE), but values learned while exploring\\n"
      "near the cliff fade slowly — after 1,000 episodes it still prefers the safe path.")` },
    { type:'mistakes', lang:`python`, items:[{ title:`Choosing a' after the update`, wrong:`update Q(s,a) then pick a'`, right:`pick a' first, use Q(s', a') in the target, then act with a'`, why:`SARSA's target must use the action it will actually take.` }, { title:`Ties always to action 0`, wrong:`np.argmax(Q[s]) with all zeros`, right:`break ties at random`, why:`The agent keeps trying the same action early on.` }] },
    { type:'resources', items:[{ title:`Sutton & Barto, section 6.4: SARSA`, url:`http://incompleteideas.net/book/the-book-2nd.html`, kind:`Book` }, { title:`CliffWalking environment`, url:`https://gymnasium.farama.org/environments/toy_text/cliff_walking/`, kind:`Docs` }] }
  ]};

L['rl-w4-l2'] = {
  colab: 'assets/notebooks/rl/week-4.ipynb', duration_mins: 20, sections: [
  { type:'text', body:`<h2>Q-Learning: Off-Policy TD Control</h2><p><strong>Q-learning</strong> (Watkins, 1989) is arguably the most important algorithm in RL. It directly learns Q*(s,a) — the optimal action-value function — without needing to follow the optimal policy. The key: the update uses the greedy action in the next state, regardless of what action the behaviour policy actually took:</p><pre><code>Q(s_t, a_t) ← Q(s_t, a_t) + α·[r_{t+1} + γ·max_{a'} Q(s_{t+1}, a') − Q(s_t, a_t)]</code></pre><p>This makes Q-learning <strong>off-policy</strong>: the target uses max Q (the optimal policy) even when the behaviour is ε-greedy. The agent can explore freely and still converge to Q*.</p>` },
  { type:'code', lang:'python', src:`import gymnasium as gym
import numpy as np
import matplotlib.pyplot as plt


def run(method, n_episodes=500, alpha=0.5, gamma=1.0, epsilon=0.1, seed=0):
    """method = 'sarsa' or 'q_learning' (same loop, different TD target)."""
    env = gym.make("CliffWalking-v1")
    rng = np.random.default_rng(seed)
    Q = np.zeros((48, 4))
    pick = lambda s: int(rng.integers(4)) if rng.random() < epsilon else int(rng.choice(np.flatnonzero(Q[s] == Q[s].max())))
    returns = []
    for ep in range(n_episodes):
        s, _ = env.reset(seed=seed + ep)
        a, total = pick(s), 0
        while True:
            s2, r, terminated, truncated, _ = env.step(a)
            a2 = pick(s2)
            if method == "q_learning":
                target = r + gamma * (0 if terminated else Q[s2].max())     # off-policy: the BEST next action
            else:
                target = r + gamma * (0 if terminated else Q[s2, a2])       # on-policy: the action taken
            Q[s, a] += alpha * (target - Q[s, a])
            s, a, total = s2, a2, total + r
            if terminated or truncated:
                break
        returns.append(total)
    greedy_len, s = 0, env.reset(seed=0)[0]
    while greedy_len < 100:
        s, _, terminated, _, _ = env.step(int(Q[s].argmax())); greedy_len += 1
        if terminated:
            break
    return np.array(returns), greedy_len


plt.figure(figsize=(8, 3.4))
for method, color in [("sarsa", "#2E7A72"), ("q_learning", "#10263D")]:
    results = [run(method, seed=s) for s in range(20)]
    curve = np.mean([r[0] for r in results], axis=0)
    print(f"{method:<11} online return (last 100 episodes, ε = 0.1): {curve[-100:].mean():6.1f} · "
          f"greedy path: {results[0][1]} steps")
    plt.plot(np.convolve(curve, np.ones(10) / 10, mode="valid"), label=method, color=color)
plt.ylim(-120, 0); plt.xlabel("episode"); plt.ylabel("return during training")
plt.legend(); plt.title("CliffWalking: Q-learning learns the risky edge, SARSA the safe path")
plt.tight_layout(); plt.show()`, out: `sarsa       online return (last 100 episodes, ε = 0.1):  -26.5 · greedy path: 17 steps
q_learning  online return (last 100 episodes, ε = 0.1):  -50.5 · greedy path: 13 steps` },
    { type:'figure', src:'assets/lessons/rl/charts/rl-w4-l2-0.webp', alt:'Chart: CliffWalking: Q-learning learns the risky edge, SARSA the safe path', caption:'What you should see when you run the code above.' },
  { type:'text', body:`<h3>Convergence Guarantee</h3><p>Q-learning converges to Q* with probability 1 if: (1) all (s,a) pairs are visited infinitely often, (2) the learning rate satisfies the Robbins-Monro conditions: Σ α_t = ∞ and Σ α_t² < ∞. A decaying schedule α_t = 1/(1+visits(s,a)) works. In practice, a small constant α (0.001–0.01 for deep RL) works well — it doesn't guarantee exact convergence but is more stable.</p>` },
  { type:'tip', body:`Q-learning is the foundation of DQN (Deep Q-Network). When you use a neural network to represent Q(s,a;θ) instead of a table, the result is DQN. Most of the enhancements in DQN (experience replay, target networks) address stability issues that arise specifically from combining Q-learning with neural network function approximation.` },
    { type:'exercise', title:`Q-Learning on Slippery FrozenLake`, body:`Train tabular Q-learning (α = 0.1, γ = 0.99, ε decaying from 1 to 0.05) on slippery 4×4 FrozenLake for 20,000 episodes. Play the greedy policy for 2,000 seeded episodes and compare its success rate with the value-iteration optimum (≈ 74%).`, hint:`Start from the lesson's code above — the solution reuses the same building blocks. Compare your printed results with the solution's.`, solution:`import gymnasium as gym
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
print(f"Q-learning greedy policy success rate: {wins / 2_000:.1%}")` },
    { type:'mistakes', lang:`python`, items:[{ title:`Expecting Q-learning to be safe while exploring`, wrong:`deploy the ε-greedy learner near the cliff`, right:`SARSA, or explore in simulation`, why:`Q-learning values the greedy path, not the exploratory one.` }, { title:`Constant ε forever`, wrong:`epsilon = 0.1 at evaluation`, right:`evaluate with ε = 0`, why:`Exploration noise lowers measured performance.` }] },
    { type:'resources', items:[{ title:`Q-learning (Watkins & Dayan, 1992)`, url:`https://link.springer.com/article/10.1007/BF00992698`, kind:`Paper` }, { title:`Sutton & Barto, section 6.5: Q-learning`, url:`http://incompleteideas.net/book/the-book-2nd.html`, kind:`Book` }] }
  ]};

L['rl-w4-l3'] = {
  colab: 'assets/notebooks/rl/week-4.ipynb', duration_mins: 18, sections: [
  { type:'text', body:`<h2>Expected SARSA & Double Q-Learning</h2><h3>Expected SARSA</h3><p>Standard SARSA samples a_t+1 from the policy, introducing variance. <strong>Expected SARSA</strong> instead takes the expectation over all next actions under π:</p><pre><code>Q(s,a) ← Q(s,a) + α·[r + γ·Σ_{a'} π(a'|s')·Q(s',a') − Q(s,a)]</code></pre><p>This eliminates the variance from sampling a_t+1. Q-learning is a special case where π is greedy (the expectation collapses to a max). In Sutton &amp; Barto's experiments (e.g. CliffWalking) Expected SARSA performs as well as or better than SARSA across step sizes, and Q-learning is the special case where π is greedy.</p>` },
  { type:'text', body:`<h3>Double Q-Learning & the Maximisation Bias</h3><p>Q-learning suffers from <strong>maximisation bias</strong>: using max_a Q(s',a) as the target systematically overestimates Q values. Why? If Q values have any noise, max picks the highest-noise value, leading to upward bias in the target. Overestimated Q values slow down learning and can cause instability.</p><p><strong>Double Q-learning</strong> uses two Q tables (Q_A and Q_B). Use Q_A to select the action, Q_B to evaluate it:</p><pre><code>target = r + γ·Q_B(s', argmax_{a'} Q_A(s', a'))</code></pre><p>The action selection and evaluation are decoupled — bias is dramatically reduced.</p>` },
  { type:'code', lang:'python', src:`import numpy as np
import matplotlib.pyplot as plt

# Sutton & Barto, Example 6.7: from A, "right" ends with reward 0; "left" goes to B,
# where 10 actions each end with reward ~ N(−0.1, 1). Going left is worse on average —
# but max over noisy estimates makes B look GOOD to Q-learning.
N_B = 10


def run(double, episodes=300, alpha=0.1, gamma=1.0, epsilon=0.1, seed=0):
    rng = np.random.default_rng(seed)
    QA = {"A": np.zeros(2), "B": np.zeros(N_B)}
    QB = {"A": np.zeros(2), "B": np.zeros(N_B)}
    lefts = []
    for _ in range(episodes):
        s = "A"
        while s is not None:
            q = QA[s] + QB[s] if double else QA[s]
            a = int(rng.integers(len(q))) if rng.random() < epsilon else int(rng.choice(np.flatnonzero(q == q.max())))
            if s == "A":
                lefts.append(a == 0)
                s2, r = ("B", 0.0) if a == 0 else (None, 0.0)
            else:
                s2, r = None, rng.normal(-0.1, 1.0)
            if not double:
                target = r + (gamma * QA[s2].max() if s2 else 0.0)
                QA[s][a] += alpha * (target - QA[s][a])
            else:                                                     # Double Q: one table picks, the other scores
                Q1, Q2 = (QA, QB) if rng.random() < 0.5 else (QB, QA)
                target = r + (gamma * Q2[s2][int(np.argmax(Q1[s2]))] if s2 else 0.0)
                Q1[s][a] += alpha * (target - Q1[s][a])
            s = s2
    return np.array(lefts, dtype=float)


q = np.mean([run(False, seed=s) for s in range(1_000)], axis=0)
dq = np.mean([run(True, seed=s) for s in range(1_000)], axis=0)
print(f"share of 'left' (the worse action) in episodes 1–20:   Q-learning {q[:20].mean():.0%} · Double Q {dq[:20].mean():.0%}")
print(f"share of 'left' in the last 100 episodes:            Q-learning {q[-100:].mean():.0%} · Double Q {dq[-100:].mean():.0%}")
print("optimal with ε = 0.1 exploration: 5%")

plt.figure(figsize=(7.5, 3.3))
plt.plot(q, color="#B0413E", label="Q-learning"); plt.plot(dq, color="#10263D", label="Double Q-learning")
plt.axhline(0.05, ls="--", color="#2E7A72", label="optimal (ε = 0.1)")
plt.xlabel("episode"); plt.ylabel("% 'left' from A (1,000 runs)"); plt.legend()
plt.title("Maximisation bias: Q-learning is lured into a bad state")
plt.tight_layout(); plt.show()`, out: `share of 'left' (the worse action) in episodes 1–20:   Q-learning 80% · Double Q 45%
share of 'left' in the last 100 episodes:            Q-learning 14% · Double Q 7%
optimal with ε = 0.1 exploration: 5%` },
    { type:'figure', src:'assets/lessons/rl/charts/rl-w4-l3-0.webp', alt:'Chart: Maximisation bias: Q-learning is lured into a bad state', caption:'What you should see when you run the code above.' },
  { type:'tip', body:`Maximisation bias is pervasive in Q-learning. Double DQN (one of the easiest improvements to implement) uses the online network to select actions and the target network to evaluate them — achieving the same debiasing effect without maintaining two separate full models. It is now standard in most DQN implementations.` },
    { type:'exercise', title:`Expected SARSA on CliffWalking`, body:`Implement Expected SARSA (the target averages Q(s', ·) under the ε-greedy policy) and compare its online return on CliffWalking with SARSA's for α = 0.5 and α = 1.0, over 500 episodes and 10 seeds.`, hint:`Start from the lesson's code above — the solution reuses the same building blocks. Compare your printed results with the solution's.`, solution:`import gymnasium as gym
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
    print(f"α = {alpha}: SARSA {sarsa:6.1f} · Expected SARSA {exp_sarsa:6.1f}")` },
    { type:'mistakes', lang:`python`, items:[{ title:`One table for selection and evaluation`, wrong:`target = r + γ max Q(s')`, right:`Double Q: argmax with one table, value from the other`, why:`Max over noisy estimates is biased upwards.` }, { title:`Sampling the next action in Expected SARSA`, wrong:`Q[s', a2]`, right:`Σ π(a'|s') Q(s', a')`, why:`The expectation removes sampling noise.` }] },
    { type:'resources', items:[{ title:`Double Q-learning (van Hasselt, 2010)`, url:`https://papers.nips.cc/paper/3964-double-q-learning`, kind:`Paper` }, { title:`Sutton & Barto, sections 6.6–6.7`, url:`http://incompleteideas.net/book/the-book-2nd.html`, kind:`Book` }] }
  ]};

L['rl-w4-l4'] = {
  colab: 'assets/notebooks/rl/week-4.ipynb', duration_mins: 18, sections: [
  { type:'text', body:`<h2>n-Step TD Methods</h2><p>TD(0) bootstraps after just one step; MC uses the full return. <strong>n-step TD</strong> finds middle ground: accumulate rewards for n real steps, then bootstrap:</p><pre><code>G_{t:t+n} = r_{t+1} + γ·r_{t+2} + … + γ^{n-1}·r_{t+n} + γⁿ·V(s_{t+n})</code></pre><p>The update: V(s_t) ← V(s_t) + α·[G_{t:t+n} − V(s_t)]. This is a genuine interpolation: n=1 is TD(0), n=∞ is MC. The best n usually lies in between — on the 19-state random walk below, n = 8 does best.</p>` },
  { type:'code', lang:'python', src:`import numpy as np
import matplotlib.pyplot as plt

class RandomWalk:
    """Sutton & Barto's random walk: states 1..n in a row, start in the middle, step left/right at random.
    Falling off the right end gives +1, off the left end 0. True values: V(i) = i / (n + 1)."""

    def __init__(self, n=5, seed=0):
        self.n, self.rng = n, np.random.default_rng(seed)

    def reset(self):
        self.s = (self.n + 1) // 2
        return self.s

    def step(self):
        self.s += self.rng.choice((-1, 1))
        if self.s == 0:
            return self.s, 0.0, True
        if self.s == self.n + 1:
            return self.s, 1.0, True
        return self.s, 0.0, False


def n_step_td(n, alpha, episodes=10, n_states=19, seed=0, gamma=1.0):
    """n-step TD prediction (Sutton & Barto, section 7.1). Returns RMS error after \`episodes\` episodes."""
    env = RandomWalk(n_states, seed)
    V = np.zeros(n_states + 2)
    true_v = np.arange(1, n_states + 1) / (n_states + 1)
    for _ in range(episodes):
        states, rewards = [env.reset()], [0.0]
        T, t = float("inf"), 0
        while True:
            if t < T:
                s2, r, done = env.step()
                states.append(s2); rewards.append(r)
                if done:
                    T = t + 1
            tau = t - n + 1                                   # the time whose estimate we update now
            if tau >= 0:
                G = sum(gamma ** (i - tau - 1) * rewards[i] for i in range(tau + 1, int(min(tau + n, T)) + 1))
                if tau + n < T:
                    G += gamma ** n * V[states[tau + n]]      # bootstrap from n steps ahead
                V[states[tau]] += alpha * (G - V[states[tau]])
            if tau == T - 1:
                break
            t += 1
    return np.sqrt(np.mean((V[1:-1] - true_v) ** 2))


alphas = np.linspace(0.05, 1.0, 12)
plt.figure(figsize=(7.5, 3.6))
for n, color in zip([1, 2, 4, 8, 16, 32], ["#B0413E", "#C9A970", "#2E7A72", "#10263D", "#6B7B8C", "#9AA5B1"]):
    errs = [np.mean([n_step_td(n, a, seed=s) for s in range(50)]) for a in alphas]
    best = int(np.argmin(errs))
    print(f"n = {n:>2}: best α = {alphas[best]:.2f}, RMS error after 10 episodes = {errs[best]:.3f}")
    plt.plot(alphas, errs, label=f"n = {n}", color=color)
plt.ylim(0.15, 0.6); plt.xlabel("step size α"); plt.ylabel("RMS error (19-state walk, 10 episodes)")
plt.legend(ncol=3, fontsize=8); plt.title("n-step TD: intermediate n beats both TD(0) and Monte Carlo")
plt.tight_layout(); plt.show()`, out: `n =  1: best α = 0.91, RMS error after 10 episodes = 0.352
n =  2: best α = 0.74, RMS error after 10 episodes = 0.239
n =  4: best α = 0.57, RMS error after 10 episodes = 0.201
n =  8: best α = 0.31, RMS error after 10 episodes = 0.181
n = 16: best α = 0.22, RMS error after 10 episodes = 0.184
n = 32: best α = 0.14, RMS error after 10 episodes = 0.195` },
    { type:'figure', src:'assets/lessons/rl/charts/rl-w4-l4-0.webp', alt:'Chart: n-step TD: intermediate n beats both TD(0) and Monte Carlo', caption:'What you should see when you run the code above.' },
  { type:'tip', body:`n-step returns are the basis for Advantage functions in actor-critic methods (A2C uses n-step returns for the critic). GAE (Generalised Advantage Estimation, used in PPO) is an exponentially weighted average of all n-step advantage estimates — essentially n-step TD with λ-weighting, applied to the advantage function.` },
    { type:'exercise', title:`n-Step Returns by Hand`, body:`Write <code>n_step_return(rewards, values, t, n, gamma)</code>. Check on a short trajectory that n = 1 equals the TD(0) target and that n ≥ the remaining length equals the Monte Carlo return.`, hint:`Start from the lesson's code above — the solution reuses the same building blocks. Compare your printed results with the solution's.`, solution:`def n_step_return(rewards, values, t, n, gamma=0.9):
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
    print(f"n={n}: {n_step_return(rewards, values, 0, n):.4f}")` },
    { type:'mistakes', lang:`python`, items:[{ title:`Bootstrapping past the episode end`, wrong:`G += γⁿ V(s_{t+n}) always`, right:`only if t + n < T`, why:`After termination there is nothing to bootstrap.` }, { title:`Same α for every n`, wrong:`alpha = 0.5 for n = 1 and n = 32`, right:`smaller α for larger n`, why:`Longer returns have higher variance.` }] },
    { type:'resources', items:[{ title:`Sutton & Barto, chapter 7: n-step bootstrapping`, url:`http://incompleteideas.net/book/the-book-2nd.html`, kind:`Book` }, { title:`David Silver's RL course — lecture 4`, url:`https://www.davidsilver.uk/teaching/`, kind:`Course` }] }
  ]};

L['rl-w4-l5'] = {
  colab: 'assets/notebooks/rl/week-4.ipynb', duration_mins: 20, sections: [
  { type:'text', body:`<h2>TD(λ) & Eligibility Traces</h2><p><strong>TD(λ)</strong> elegantly unifies all n-step TD methods. Instead of choosing a single n, it computes a weighted average of all n-step returns, with exponentially decreasing weights controlled by λ ∈ [0,1]:</p><pre><code>G_t^λ = (1-λ) Σ_{n=1}^∞ λ^{n-1} · G_{t:t+n}</code></pre><p>λ=0 gives TD(0); λ=1 gives MC. Intermediate λ (often 0.9) typically gives the best performance. The weights decay geometrically — 1-step returns get weight (1-λ), 2-step returns (1-λ)λ, n-step (1-λ)λ^{n-1}.</p>` },
  { type:'text', body:`<h3>Eligibility Traces</h3><p>Computing the TD(λ) return directly requires storing all future rewards — infeasible online. <strong>Eligibility traces</strong> are an online equivalent: a vector e(s) that tracks recently visited states and decays over time. At each step:</p><pre><code>e_t(s) = γλ·e_{t-1}(s) + 1(s_t = s)   [accumulating trace]
V(s)   ← V(s) + α·δ_t·e_t(s)  for all s</code></pre><p>where δ_t is the TD error. States visited more recently or frequently have higher eligibility — they receive larger updates when a reward arrives. This is the <strong>backward view</strong> of TD(λ).</p>` },
  { type:'code', lang:'python', src:`import numpy as np
import matplotlib.pyplot as plt

class RandomWalk:
    """Sutton & Barto's random walk: states 1..n in a row, start in the middle, step left/right at random.
    Falling off the right end gives +1, off the left end 0. True values: V(i) = i / (n + 1)."""

    def __init__(self, n=5, seed=0):
        self.n, self.rng = n, np.random.default_rng(seed)

    def reset(self):
        self.s = (self.n + 1) // 2
        return self.s

    def step(self):
        self.s += self.rng.choice((-1, 1))
        if self.s == 0:
            return self.s, 0.0, True
        if self.s == self.n + 1:
            return self.s, 1.0, True
        return self.s, 0.0, False


def td_lambda(lam, alpha, episodes=10, n_states=19, seed=0, gamma=1.0):
    """Tabular TD(λ) with accumulating eligibility traces (backward view)."""
    env = RandomWalk(n_states, seed)
    V = np.zeros(n_states + 2)
    true_v = np.arange(1, n_states + 1) / (n_states + 1)
    for _ in range(episodes):
        e = np.zeros_like(V)                             # traces reset every episode
        s = env.reset()
        while True:
            s2, r, done = env.step()
            delta = r + (0.0 if done else gamma * V[s2]) - V[s]
            e[s] += 1.0                                  # accumulating trace
            V += alpha * delta * e                       # every recently visited state learns
            e *= gamma * lam                             # traces fade
            s = s2
            if done:
                break
    err = np.sqrt(np.mean((V[1:-1] - true_v) ** 2))
    return err if np.isfinite(err) else np.inf          # large α with λ near 1 can blow up


alphas = np.linspace(0.05, 1.0, 12)
plt.figure(figsize=(7.5, 3.6))
for lam, color in zip([0.0, 0.4, 0.8, 0.9, 0.95, 1.0], ["#B0413E", "#C9A970", "#2E7A72", "#10263D", "#6B7B8C", "#9AA5B1"]):
    errs = [np.mean([td_lambda(lam, a, seed=s) for s in range(50)]) for a in alphas]
    best = int(np.argmin(errs))
    diverged = sum(np.isinf(errs))
    print(f"λ = {lam:<4}: best α = {alphas[best]:.2f}, RMS error after 10 episodes = {errs[best]:.3f}"
          + (f"  (diverged for the {diverged} largest α)" if diverged else ""))
    plt.plot(alphas, np.where(np.isinf(errs), np.nan, errs), label=f"λ = {lam}", color=color)
plt.ylim(0.15, 0.6); plt.xlabel("step size α"); plt.ylabel("RMS error (19-state walk, 10 episodes)")
plt.legend(ncol=3, fontsize=8); plt.title("TD(λ): an intermediate λ learns fastest")
plt.tight_layout(); plt.show()`, out: `λ = 0.0 : best α = 0.91, RMS error after 10 episodes = 0.352
λ = 0.4 : best α = 0.91, RMS error after 10 episodes = 0.236
λ = 0.8 : best α = 0.40, RMS error after 10 episodes = 0.176
λ = 0.9 : best α = 0.22, RMS error after 10 episodes = 0.172
λ = 0.95: best α = 0.14, RMS error after 10 episodes = 0.180
λ = 1.0 : best α = 0.05, RMS error after 10 episodes = 0.313  (diverged for the 7 largest α)` },
    { type:'figure', src:'assets/lessons/rl/charts/rl-w4-l5-0.webp', alt:'Chart: TD(λ): an intermediate λ learns fastest', caption:'What you should see when you run the code above.' },
  { type:'tip', body:`Eligibility traces are less common in deep RL (gradient descent updates can't be cleanly combined with per-state traces for large state spaces), but the λ-return concept lives on in GAE (PPO uses λ≈0.95). On the random walk above, λ around 0.8–0.9 learns fastest, while λ = 1 (Monte Carlo-like) is very sensitive to α and diverges when α is large.` },
    { type:'exercise', title:`Replacing vs Accumulating Traces`, body:`With accumulating traces a state visited twice gets a trace of nearly 2; with replacing traces it is reset to 1. On the 19-state random walk with λ = 0.9, compare the RMS error after 10 episodes for α = 0.2, 0.4, 0.6 and 0.8 (50 runs each). Which kind is more robust to large α?`, hint:`Start from the lesson's code above — the solution reuses the same building blocks. Compare your printed results with the solution's.`, solution:`import numpy as np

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
    print(f"α = {alpha}: accumulating {fmt(acc)} · replacing {fmt(rep)}")` },
    { type:'mistakes', lang:`python`, items:[{ title:`Not resetting traces`, wrong:`e carries over between episodes`, right:`e = 0 at every episode start`, why:`Old episodes would receive credit for new rewards.` }, { title:`Large α with λ near 1`, wrong:`alpha = 0.9, lam = 1.0`, right:`smaller α as λ grows`, why:`Accumulating traces can diverge.` }] },
    { type:'resources', items:[{ title:`Sutton & Barto, chapter 12: eligibility traces`, url:`http://incompleteideas.net/book/the-book-2nd.html`, kind:`Book` }, { title:`True Online TD(λ) (van Seijen & Sutton)`, url:`https://arxiv.org/abs/1512.04087`, kind:`Paper` }] }
  ]};

L['rl-w4-quiz'] = { duration_mins: 10, sections: [
  { type:'text', body:`<h2>Module 4 Quiz</h2><p>Test your understanding of SARSA, Q-learning, Expected SARSA, and TD(λ).</p>` }
]};

/* ── MODULE 5: Deep Q-Networks ── */

L['rl-w5-l1'] = {
  colab: 'assets/notebooks/rl/week-5.ipynb', duration_mins: 20, sections: [
  { type:'text', body:`<h2>Function Approximation in RL</h2><p>Tabular RL methods (Q-tables, V tables) break down when the state space is large or continuous. A 210×160 Atari screen has ~256^(210×160) possible states — impossibly large for a table. <strong>Function approximation</strong> replaces the table with a parameterised function f(s; θ) that generalises across similar states.</p><p>The goal: find parameters θ such that V̂(s; θ) ≈ V^π(s) for all states s. With linear function approximation, V̂(s; θ) = θᵀφ(s) where φ(s) is a feature vector. With neural networks, the mapping is learned end-to-end.</p>` },
  { type:'text', body:`<h3>The TD Update with Function Approximation</h3><p>With a parameterised value function V̂(s; θ), the semi-gradient TD(0) update is:</p><pre><code>θ ← θ + α·δ_t·∇_θ V̂(s_t; θ)</code></pre><p>where δ_t = r_{t+1} + γ·V̂(s_{t+1}; θ) − V̂(s_t; θ) is the TD error. "Semi-gradient" because the target r + γV̂(s';θ) also depends on θ, but we don't differentiate through it — this simplification is critical for stability (differentiating through the target leads to divergence).</p>` },
  { type:'figure', src:`assets/lessons/rl/diagrams/function-approx.svg`, alt:`A Q-table replaced by a network that generalises`, caption:`From tables to function approximation.` },
    { type:'code', lang:'python', src:`import torch
import torch.nn as nn
import torch.optim as optim
import numpy as np

class LinearQNetwork(nn.Module):
    """Linear function approximation for Q-values."""
    def __init__(self, state_dim, n_actions):
        super().__init__()
        self.linear = nn.Linear(state_dim, n_actions)

    def forward(self, x):
        return self.linear(x)

class DeepQNetwork(nn.Module):
    """Deep neural network for Q-value approximation."""
    def __init__(self, state_dim, n_actions, hidden=128):
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(state_dim, hidden),
            nn.ReLU(),
            nn.Linear(hidden, hidden),
            nn.ReLU(),
            nn.Linear(hidden, n_actions)
        )

    def forward(self, x):
        return self.net(x)

# CartPole: state_dim=4, n_actions=2
torch.manual_seed(0)                                  # same initial weights every run
model = DeepQNetwork(state_dim=4, n_actions=2)
optimizer = optim.Adam(model.parameters(), lr=1e-3)

# Sample TD update
state  = torch.FloatTensor([[0.1, -0.5, 0.05, 0.3]])
action = torch.LongTensor([1])
reward = torch.FloatTensor([1.0])
next_state = torch.FloatTensor([[0.12, -0.4, 0.06, 0.4]])

with torch.no_grad():
    next_q = model(next_state).max(1)[0]  # detach target
td_target = reward + 0.99 * next_q
current_q = model(state).gather(1, action.unsqueeze(1)).squeeze()
loss = nn.MSELoss()(current_q, td_target)
optimizer.zero_grad(); loss.backward(); optimizer.step()        # semi-gradient: no gradient through the target
print(f"Q(s, a=1) = {current_q.item():.4f} · TD target = {td_target.item():.4f} · TD loss = {loss.item():.4f}")
with torch.no_grad():
    print(f"after one update, Q(s, a=1) = {model(state)[0, 1].item():.4f}  (moved towards the target)")`,out:`Q(s, a=1) = -0.0378 · TD target = 0.9790 · TD loss = 1.0339
after one update, Q(s, a=1) = 0.0220  (moved towards the target)`},
  { type:'tip', body:`The "deadly triad" of RL instability: (1) function approximation, (2) bootstrapping, and (3) off-policy learning. Using all three together (as in Q-learning with neural networks) can cause divergence. DQN's experience replay and target networks specifically address instabilities from combining these three ingredients.` },
    { type:'exercise', title:`Linear Function Approximation by State Aggregation`, body:`Approximate V on the 19-state random walk with only 4 weights: group the states into 4 bins and learn one value per bin with semi-gradient TD(0) (α = 0.1, 2,000 episodes). Print the learned value of each state next to the true one. What does aggregation cost?`, hint:`Start from the lesson's code above — the solution reuses the same building blocks. Compare your printed results with the solution's.`, solution:`import numpy as np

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
print("4 numbers describe 19 states: values are a staircase — generalisation trades accuracy for size")` },
    { type:'mistakes', lang:`python`, items:[{ title:`Differentiating through the target`, wrong:`loss = (Q(s) − (r + γ Q(s'))) ** 2 with gradients on both`, right:`compute the target under torch.no_grad()`, why:`Semi-gradient TD is what's stable.` }, { title:`Unscaled inputs`, wrong:`raw positions in metres and velocities`, right:`normalise observations`, why:`Networks learn poorly from wildly different scales.` }] },
    { type:'resources', items:[{ title:`Sutton & Barto, chapter 9: on-policy prediction with approximation`, url:`http://incompleteideas.net/book/the-book-2nd.html`, kind:`Book` }, { title:`Spinning Up: deep RL resources`, url:`https://spinningup.openai.com/en/latest/spinningup/keypapers.html`, kind:`Guide` }] }
  ]};

L['rl-w5-l2'] = {
  colab: 'assets/notebooks/rl/week-5.ipynb', duration_mins: 25, sections: [
  { type:'text', body:`<h2>Deep Q-Network (DQN): Architecture & Experience Replay</h2><p><strong>DQN</strong> (Mnih et al., DeepMind, 2013/2015) was the breakthrough that launched deep RL. The 2015 Nature paper trained one network design, with the same hyperparameters, on 49 Atari games from raw pixels and reached human-level play (75%+ of a professional tester's score) on 29 of them. Two innovations made Q-learning with neural networks stable: experience replay and target networks.</p><h3>The DQN Architecture (Atari)</h3><p>Input: 4 stacked 84×84 grayscale frames (action history). Three convolutional layers extract spatial features. Two fully connected layers output Q-values for all actions. The stacking of 4 frames gives the network a sense of velocity and motion direction (the Markov property is approximate with single frames).</p>` },
  { type:'figure', src:`assets/lessons/rl/diagrams/dqn-arch.svg`, alt:`The Atari DQN network: stacked frames, three convolutions, a dense layer, one output per action`, caption:`Pixels in, Q-values out.` },
    { type:'text', body:`<h3>Experience Replay</h3><p>Naive Q-learning updates on sequential experiences are problematic: consecutive experiences are highly correlated (s_t and s_{t+1} differ by just one step), making gradient updates correlated and causing the network to overfit to recent trajectories.</p><p><strong>Experience replay</strong>: store transitions (s, a, r, s', done) in a circular buffer of size N (typically 1M). At each update step, sample a random minibatch of 32–64 transitions from the buffer and compute the loss on this batch. Benefits:</p><ul><li>Breaks temporal correlations — random samples are nearly i.i.d.</li><li>Data efficiency — each experience is used multiple times</li><li>Stable gradient estimates from random minibatches</li></ul>` },
  { type:'code', lang:'python', src:`import random
from collections import deque
import gymnasium as gym
import numpy as np
import torch
import torch.nn as nn


class ReplayBuffer:
    def __init__(self, capacity=100_000):
        self.buffer = deque(maxlen=capacity)            # oldest transitions fall out automatically

    def push(self, state, action, reward, next_state, done):
        self.buffer.append((state, action, reward, next_state, done))

    def sample(self, batch_size=64):
        states, actions, rewards, next_states, dones = zip(*random.sample(self.buffer, batch_size))
        return (torch.as_tensor(np.array(states), dtype=torch.float32), torch.as_tensor(actions),
                torch.as_tensor(rewards, dtype=torch.float32),
                torch.as_tensor(np.array(next_states), dtype=torch.float32), torch.as_tensor(dones, dtype=torch.float32))

    def __len__(self):
        return len(self.buffer)


def train_step(q_net, target_net, buffer, optimizer, gamma=0.99, batch_size=64):
    states, actions, rewards, next_states, dones = buffer.sample(batch_size)
    with torch.no_grad():                                         # targets come from the frozen network
        targets = rewards + gamma * target_net(next_states).max(1).values * (1 - dones)
    current_q = q_net(states).gather(1, actions.unsqueeze(1)).squeeze(1)
    loss = nn.functional.smooth_l1_loss(current_q, targets)       # Huber loss
    optimizer.zero_grad(); loss.backward()
    nn.utils.clip_grad_norm_(q_net.parameters(), 10)
    optimizer.step()
    return loss.item()


# Fill a buffer with random CartPole experience and fit a Q-network to it
random.seed(0); torch.manual_seed(0)
env, buffer = gym.make("CartPole-v1"), ReplayBuffer(10_000)
s, _ = env.reset(seed=0)
for _ in range(5_000):
    a = random.randrange(2)
    s2, r, terminated, truncated, _ = env.step(a)
    buffer.push(s, a, r, s2, float(terminated))
    s = s2 if not (terminated or truncated) else env.reset()[0]

net = lambda: nn.Sequential(nn.Linear(4, 64), nn.ReLU(), nn.Linear(64, 2))
q_net = net(); target_net = net(); target_net.load_state_dict(q_net.state_dict())
opt = torch.optim.Adam(q_net.parameters(), lr=1e-3)
losses = [train_step(q_net, target_net, buffer, opt) for _ in range(1_000)]
print(f"buffer: {len(buffer):,} transitions; Huber loss: first 50 updates {np.mean(losses[:50]):.4f} → last 50 {np.mean(losses[-50:]):.4f}")`, out: `buffer: 5,000 transitions; Huber loss: first 50 updates 0.3382 → last 50 0.0017` },
  { type:'tip', body:`DQN hyperparameters that matter most: replay buffer size (100K–1M), warm-up steps before training begins (10K–50K), target network update frequency (every 1000–10000 steps), and learning rate (1e-4 for Adam). The Atari DQN used RMSProp (0.00025 lr); modern implementations typically use Adam.` },
    { type:'exercise', title:`See the Correlation Replay Removes`, body:`Collect 5,000 random CartPole steps. Compare the average correlation between the cart positions of consecutive steps with that of randomly sampled pairs from the same data. Why does this matter for gradient descent?`, hint:`Start from the lesson's code above — the solution reuses the same building blocks. Compare your printed results with the solution's.`, solution:`import gymnasium as gym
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
print(f"correlation of consecutive samples: {consecutive:.3f} · of randomly sampled pairs: {shuffled:.3f}")` },
    { type:'mistakes', lang:`python`, items:[{ title:`Training on consecutive steps`, wrong:`update on the last transition only`, right:`sample random minibatches from replay`, why:`Correlated samples make gradients biased.` }, { title:`Learning before the buffer has data`, wrong:`train from step 1`, right:`warm up (e.g. 1,000 steps) first`, why:`Early minibatches are tiny and repetitive.` }] },
    { type:'resources', items:[{ title:`Playing Atari with Deep Reinforcement Learning (Mnih et al., 2013)`, url:`https://arxiv.org/abs/1312.5602`, kind:`Paper` }, { title:`Human-level control through deep RL (Nature, 2015)`, url:`https://www.nature.com/articles/nature14236`, kind:`Paper` }] }
  ]};

L['rl-w5-l3'] = {
  colab: 'assets/notebooks/rl/week-5.ipynb', duration_mins: 22, sections: [
  { type:'text', body:`<h2>Target Networks & Double DQN</h2><h3>Target Networks</h3><p>In standard Q-learning, both the prediction and the target use the same network θ. But if the target r + γ·max_a Q(s',a;θ) moves with each update, the network chases a moving target — like a dog chasing its own tail. This causes oscillation and divergence.</p><p><strong>Target networks</strong> fix this: maintain two networks — the <em>online network</em> Q(·;θ) (updated every step) and the <em>target network</em> Q(·;θ⁻) (updated every C steps by copying θ). The target is computed using θ⁻, which is frozen between updates. This stabilises the target signal.</p>` },
  { type:'figure', src:`assets/lessons/rl/diagrams/replay-target.svg`, alt:`Replay buffer feeding an online network trained against a target network`, caption:`The two tricks that made deep Q-learning stable.` },
    { type:'code', lang:'python', src:`import copy
import torch
import torch.nn as nn

torch.manual_seed(0)
q_net = nn.Sequential(nn.Linear(4, 64), nn.ReLU(), nn.Linear(64, 2))
target_net = copy.deepcopy(q_net)                   # θ⁻ starts as a copy of θ
target_net.requires_grad_(False)


def hard_update(target, online):                     # DQN: copy every C steps
    target.load_state_dict(online.state_dict())


def soft_update(target, online, tau=0.005):          # DDPG/TD3/SAC: θ⁻ ← τθ + (1−τ)θ⁻ every step
    with torch.no_grad():
        for t, o in zip(target.parameters(), online.parameters()):
            t.mul_(1 - tau).add_(tau * o)


def dqn_target(r, s2, done, gamma=0.99):
    return r + gamma * target_net(s2).max(1).values * (1 - done)           # target net picks AND scores


def double_dqn_target(r, s2, done, gamma=0.99):
    best = q_net(s2).argmax(1, keepdim=True)                                # online net picks…
    return r + gamma * target_net(s2).gather(1, best).squeeze(1) * (1 - done)   # …target net scores


# Make the two networks disagree (as they do during training), then compare targets on a batch
with torch.no_grad():
    for p in q_net.parameters():
        p.add_(0.3 * torch.randn_like(p))
    s2, r, done = torch.randn(1_000, 4), torch.ones(1_000), torch.zeros(1_000)
    t_dqn, t_double = dqn_target(r, s2, done), double_dqn_target(r, s2, done)
print(f"mean DQN target        {t_dqn.mean():.4f}")
print(f"mean Double DQN target {t_double.mean():.4f}  (never higher: max ≥ any other choice)")
print("Double ≤ DQN for every sample:", bool((t_double <= t_dqn + 1e-6).all()))`, out: `mean DQN target        1.3582
mean Double DQN target 1.1785  (never higher: max ≥ any other choice)
Double ≤ DQN for every sample: True` },
  { type:'text', body:`<h3>Double DQN</h3><p>Original DQN uses the target network to both select AND evaluate the greedy action: target = r + γ·Q(s', argmax Q(s';θ⁻); θ⁻). This still overestimates Q because of maximisation bias. <strong>Double DQN</strong> decouples selection from evaluation: use the online network θ to select, target network θ⁻ to evaluate:</p><pre><code>target = r + γ·Q(s', argmax_a Q(s',a;θ); θ⁻)</code></pre><p>A one-line change to DQN, reducing overestimation and improving performance across nearly all Atari games.</p>` },
  { type:'tip', body:`Soft target updates (τ=0.001–0.01) vs hard updates (copy every C steps): hard updates are standard for DQN; soft updates are used in actor-critic methods (DDPG, TD3, SAC) for smoother target tracking. Soft updates can be more stable for continuous action environments where hard copy frequency is hard to tune.` },
    { type:'exercise', title:`Hard vs Soft Target Updates`, body:`Simulate an online network whose weights take a random step each update. Track the distance between online and target weights over 2,000 updates for (a) hard copies every 200 updates and (b) soft updates with τ = 0.005. Which target moves smoothly?`, hint:`Start from the lesson's code above — the solution reuses the same building blocks. Compare your printed results with the solution's.`, solution:`import numpy as np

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
print(f"soft: distance ranges {min(dist_soft[200:]):.3f}–{max(dist_soft[200:]):.3f} (steady lag)")` },
    { type:'mistakes', lang:`python`, items:[{ title:`Target = online network`, wrong:`target = q_net(s2).max(1)`, right:`target = target_net(s2) …`, why:`A target that moves with every update chases itself.` }, { title:`Max with the target net only`, wrong:`target_net(s2).max(1)`, right:`Double DQN: argmax with q_net, value from target_net`, why:`Reduces overestimation for free.` }] },
    { type:'resources', items:[{ title:`Deep RL with Double Q-learning (van Hasselt et al.)`, url:`https://arxiv.org/abs/1509.06461`, kind:`Paper` }, { title:`CleanRL DQN implementation`, url:`https://docs.cleanrl.dev/rl-algorithms/dqn/`, kind:`Code` }] }
  ]};

L['rl-w5-l4'] = {
  colab: 'assets/notebooks/rl/week-5.ipynb', duration_mins: 20, sections: [
  { type:'text', body:`<h2>Dueling DQN & Prioritized Experience Replay</h2><h3>Dueling Network Architecture</h3><p><strong>Dueling DQN</strong> (Wang et al., 2016) separates Q(s,a) into two streams: the <em>state value</em> V(s) (how good is this state, regardless of action?) and the <em>advantage</em> A(s,a) (how much better is action a than average in state s?). These combine via:</p><pre><code>Q(s,a;θ) = V(s;θ_V) + (A(s,a;θ_A) − max_{a'} A(s,a';θ_A))</code></pre><p>Or more stably: subtract the mean advantage: Q = V + (A − mean_a A). The intuition: in many states, knowing V(s) is more useful than knowing A(s,a) because the best action is obvious. Dueling networks can learn V(s) efficiently even from experiences where most actions are never tried.</p>` },
  { type:'figure', src:`assets/lessons/rl/diagrams/dueling.svg`, alt:`Dueling head: value and advantage streams combined into Q`, caption:`Q = V + A − mean A.` },
    { type:'code', lang:'python', src:`from collections import Counter
import numpy as np
import torch
import torch.nn as nn


class DuelingDQN(nn.Module):
    def __init__(self, state_dim, n_actions, hidden=128):
        super().__init__()
        self.feature = nn.Sequential(nn.Linear(state_dim, hidden), nn.ReLU())
        self.value = nn.Sequential(nn.Linear(hidden, 64), nn.ReLU(), nn.Linear(64, 1))              # V(s)
        self.advantage = nn.Sequential(nn.Linear(hidden, 64), nn.ReLU(), nn.Linear(64, n_actions))  # A(s, a)

    def forward(self, x):
        f = self.feature(x)
        V, A = self.value(f), self.advantage(f)
        return V + A - A.mean(dim=1, keepdim=True)     # subtracting the mean makes V and A identifiable


torch.manual_seed(0)
net = DuelingDQN(4, 3)
x = torch.randn(2, 4)
print("Q-values shape:", tuple(net(x).shape))
A = net.advantage(net.feature(x))
print("centred advantages average to zero in every row:", bool((A - A.mean(1, keepdim=True)).mean(1).abs().max() < 1e-6))


class PrioritizedBuffer:
    """Proportional prioritised replay (simplified: O(n) sampling; real ones use a sum-tree)."""

    def __init__(self, capacity=10_000, alpha=0.6, seed=0):
        self.buffer, self.priorities = [], []
        self.capacity, self.alpha, self.rng = capacity, alpha, np.random.default_rng(seed)

    def push(self, transition):
        p = max(self.priorities, default=1.0)              # new data gets the current max priority
        if len(self.buffer) >= self.capacity:
            self.buffer.pop(0); self.priorities.pop(0)
        self.buffer.append(transition); self.priorities.append(p)

    def sample(self, batch_size, beta=0.4):
        probs = np.array(self.priorities) ** self.alpha
        probs /= probs.sum()
        idx = self.rng.choice(len(self.buffer), batch_size, p=probs)
        weights = (len(self.buffer) * probs[idx]) ** (-beta)       # importance weights undo the bias
        return idx, weights / weights.max()

    def update_priorities(self, idx, td_errors, eps=1e-3):
        for i, e in zip(idx, td_errors):
            self.priorities[i] = abs(e) + eps


buf = PrioritizedBuffer()
for i in range(1_000):
    buf.push(i)
buf.update_priorities(range(1_000), [5.0 if i < 10 else 0.1 for i in range(1_000)])   # 10 'surprising' transitions
idx, w = buf.sample(5_000)
share = np.isin(idx, range(10)).mean()
print(f"10 of 1,000 transitions have big TD errors → they make up {share:.0%} of sampled minibatches (1% if uniform)")
print(f"their importance weight {w[np.isin(idx, range(10))].mean():.2f} vs others {w[~np.isin(idx, range(10))].mean():.2f}")`, out: `Q-values shape: (2, 3)
centred advantages average to zero in every row: True
10 of 1,000 transitions have big TD errors → they make up 10% of sampled minibatches
their importance weight 0.39 vs others 1.00` },
  { type:'tip', body:`The "Rainbow" agent (Hessel et al., 2017) combines six improvements: Double DQN, Prioritized Replay, Dueling Networks, n-step returns, Distributional RL (C51), and Noisy Networks. Each component helps, but PER and n-step returns give the biggest individual gains. Rainbow remains a strong baseline.` },
    { type:'exercise', title:`A Sum-Tree for Prioritised Replay`, body:`Sampling proportionally to priority with a plain list costs O(n). Implement a sum-tree (a binary tree whose nodes store the sum of their children) with <code>update(i, p)</code> and <code>sample(u)</code> in O(log n). Check that 100,000 samples hit each item in proportion to its priority.`, hint:`Start from the lesson's code above — the solution reuses the same building blocks. Compare your printed results with the solution's.`, solution:`import numpy as np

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
print("observed:", np.round(counts / counts.sum(), 3))` },
    { type:'mistakes', lang:`python`, items:[{ title:`Forgetting importance weights in PER`, wrong:`loss.mean()`, right:`(weights * loss).mean()`, why:`Prioritised sampling biases the gradient otherwise.` }, { title:`Dueling without centring`, wrong:`Q = V + A`, right:`Q = V + A − A.mean()`, why:`V and A are not identifiable without it.` }] },
    { type:'resources', items:[{ title:`Dueling Network Architectures (Wang et al.)`, url:`https://arxiv.org/abs/1511.06581`, kind:`Paper` }, { title:`Prioritized Experience Replay (Schaul et al.)`, url:`https://arxiv.org/abs/1511.05952`, kind:`Paper` }] }
  ]};

L['rl-w5-l5'] = {
  colab: 'assets/notebooks/rl/week-5.ipynb', duration_mins: 20, sections: [
  { type:'text', body:`<h2>DQN for Atari: Results & Lessons</h2><p>DeepMind's DQN paper (Nature, 2015) demonstrated that a single algorithm, with the same architecture and hyperparameters, could achieve human-level performance on 29 of 49 Atari 2600 games — learning purely from 84×84 pixel inputs and game scores. This was the first time a general algorithm beat humans at a broad range of complex tasks.</p><h3>The Atari Pre-processing Pipeline</h3><pre><code>Raw frame: 210×160×3 (RGB, 60fps)
→ Grayscale: 210×160×1
→ Resize: 84×84×1
→ Stack 4 frames: 84×84×4  (gives motion/velocity information)
→ Normalise: divide by 255 → [0, 1]
→ Input to CNN</code></pre>` },
  { type:'text', body:`<h3>Key Lessons from DQN</h3><ol><li><strong>Reward clipping:</strong> All positive rewards set to +1, all negatives to -1. Allows the same learning rate to work across games with different score scales. Downside: loses reward magnitude information.</li><li><strong>Frame skipping:</strong> Repeat each selected action for 4 frames. Makes the action space less dense and speeds up training (~4× fewer decisions).</li><li><strong>Evaluation vs training policy:</strong> DQN was evaluated with ε=0.05 (not 0 — some exploration even at test time to handle stochastic games).</li><li><strong>Sample inefficiency:</strong> DQN trained on 50 million frames per game — about 38 days of game time. Later agents (Rainbow, model-based agents such as MuZero and EfficientZero) reach comparable or better scores with far less experience.</li></ol>` },
  { type:'code', lang:'python', src:`# Double DQN on CartPole, from scratch — replay buffer, target network, ε-decay, Huber loss
import copy, random
from collections import deque
import gymnasium as gym
import matplotlib.pyplot as plt
import numpy as np
import torch
import torch.nn as nn

random.seed(0); np.random.seed(0); torch.manual_seed(0)
env, eval_env = gym.make("CartPole-v1"), gym.make("CartPole-v1")
q = nn.Sequential(nn.Linear(4, 128), nn.ReLU(), nn.Linear(128, 128), nn.ReLU(), nn.Linear(128, 2))
target = copy.deepcopy(q)
opt = torch.optim.Adam(q.parameters(), lr=5e-4)
buffer = deque(maxlen=50_000)
STEPS, WARMUP, BATCH, SYNC_EVERY, GAMMA = 50_000, 1_000, 64, 500, 0.99


def greedy(s):
    with torch.no_grad():
        return int(q(torch.as_tensor(s)).argmax())


def evaluate(n=5):                                   # greedy policy, separate env, fixed seeds
    total = 0.0
    for i in range(n):
        s, _ = eval_env.reset(seed=1_000 + i)
        while True:
            s, r, terminated, truncated, _ = eval_env.step(greedy(s))
            total += r
            if terminated or truncated:
                break
    return total / n


s, _ = env.reset(seed=0)
history = []
for step in range(1, STEPS + 1):
    epsilon = max(0.05, 1 - step / 10_000)                         # linear decay over 10k steps
    a = random.randrange(2) if random.random() < epsilon else greedy(s)
    s2, r, terminated, truncated, _ = env.step(a)
    buffer.append((s, a, r, s2, float(terminated)))                 # 'terminated', not 'truncated', ends the return
    s = s2 if not (terminated or truncated) else env.reset()[0]

    if len(buffer) >= WARMUP:
        S, A, R, S2, D = map(np.array, zip(*random.sample(buffer, BATCH)))
        S, S2 = torch.as_tensor(S, dtype=torch.float32), torch.as_tensor(S2, dtype=torch.float32)
        with torch.no_grad():                                        # Double DQN target
            best = q(S2).argmax(1, keepdim=True)
            y = torch.as_tensor(R, dtype=torch.float32) + GAMMA * target(S2).gather(1, best).squeeze(1) * (1 - torch.as_tensor(D, dtype=torch.float32))
        pred = q(S).gather(1, torch.as_tensor(A).unsqueeze(1)).squeeze(1)
        loss = nn.functional.smooth_l1_loss(pred, y)
        opt.zero_grad(); loss.backward(); nn.utils.clip_grad_norm_(q.parameters(), 10); opt.step()
    if step % SYNC_EVERY == 0:
        target.load_state_dict(q.state_dict())
    if step % 5_000 == 0:
        history.append((step, evaluate()))
        print(f"step {step:>6,} | ε = {epsilon:.2f} | greedy return (5 episodes) = {history[-1][1]:5.1f}")

steps, scores = zip(*history)
plt.figure(figsize=(7.5, 3.2))
plt.plot(steps, scores, "o-", color="#10263D")
plt.axhline(475, ls="--", color="#2E7A72", label="CartPole-v1 'solved' threshold (475)")
plt.xlabel("environment steps"); plt.ylabel("greedy return"); plt.legend()
plt.title("Double DQN on CartPole — note the dips: keep the best checkpoint")
plt.tight_layout(); plt.show()`, out: `step  5,000 | ε = 0.50 | greedy return (5 episodes) = 322.0
step 10,000 | ε = 0.05 | greedy return (5 episodes) = 115.6
step 15,000 | ε = 0.05 | greedy return (5 episodes) = 121.2
step 20,000 | ε = 0.05 | greedy return (5 episodes) =  99.2
step 25,000 | ε = 0.05 | greedy return (5 episodes) = 113.0
step 30,000 | ε = 0.05 | greedy return (5 episodes) = 121.8
step 35,000 | ε = 0.05 | greedy return (5 episodes) = 129.6
step 40,000 | ε = 0.05 | greedy return (5 episodes) = 274.8
step 45,000 | ε = 0.05 | greedy return (5 episodes) = 405.8
step 50,000 | ε = 0.05 | greedy return (5 episodes) = 500.0` },
    { type:'figure', src:'assets/lessons/rl/charts/rl-w5-l5-0.webp', alt:'Chart: Double DQN on CartPole — note the dips: keep the best checkpoint', caption:'What you should see when you run the code above.' },
  { type:'tip', body:`Learning curves like the one above are typical: DQN improves, collapses, recovers. Evaluate the greedy policy regularly and keep the best checkpoint. DQN works best for discrete action spaces (Atari, board games). For continuous actions (robotics, locomotion), use DDPG, TD3, or SAC — these extend the DQN idea with an explicit actor network that outputs a continuous action. DQN's core innovations (replay buffer, target network) carry over to all these algorithms.` },
    { type:'exercise', title:`Tuned DQN With Stable-Baselines3`, body:`SB3's default DQN settings barely learn CartPole in 50k steps. Train it with the RL Baselines3 Zoo's tuned CartPole hyperparameters (below) and evaluate the greedy policy on 10 seeded episodes. What changed most compared with the defaults?`, hint:`Start from the lesson's code above — the solution reuses the same building blocks. Compare your printed results with the solution's.`, solution:`import gymnasium as gym
from stable_baselines3 import DQN
from stable_baselines3.common.evaluation import evaluate_policy

model = DQN("MlpPolicy", gym.make("CartPole-v1"), learning_rate=2.3e-3, batch_size=64, buffer_size=100_000,
            learning_starts=1_000, gamma=0.99, target_update_interval=10, train_freq=256, gradient_steps=128,
            exploration_fraction=0.16, exploration_final_eps=0.04, policy_kwargs={"net_arch": [256, 256]},
            seed=0, device="cpu", verbose=0)
model.learn(total_timesteps=50_000)
eval_env = gym.make("CartPole-v1"); eval_env.reset(seed=123)
mean, std = evaluate_policy(model, eval_env, n_eval_episodes=10, deterministic=True)
print(f"tuned DQN after 50,000 steps: {mean:.0f} ± {std:.0f}")` },
    { type:'mistakes', lang:`python`, items:[{ title:`Judging DQN by one evaluation`, wrong:`stop when the last eval hit 500`, right:`keep the best checkpoint; average several evals and seeds`, why:`DQN performance oscillates.` }, { title:`Using 'done' for truncation`, wrong:`done = terminated or truncated in the target`, right:`use terminated in (1 − done)`, why:`Time limits aren't real terminal states.` }] },
    { type:'resources', items:[{ title:`Rainbow: Combining Improvements in Deep RL`, url:`https://arxiv.org/abs/1710.02298`, kind:`Paper` }, { title:`Stable-Baselines3 DQN`, url:`https://stable-baselines3.readthedocs.io/en/master/modules/dqn.html`, kind:`Docs` }] }
  ]};

L['rl-w5-quiz'] = { duration_mins: 10, sections: [
  { type:'text', body:`<h2>Module 5 Quiz</h2><p>Test your understanding of DQN architecture, experience replay, target networks, and Dueling/Double DQN improvements.</p>` }
]};

/* ── MODULE 6: Policy Gradient Methods ── */

L['rl-w6-l1'] = {
  colab: 'assets/notebooks/rl/week-6.ipynb', duration_mins: 22, sections: [
  { type:'text', body:`<h2>Policy Gradient Theorem & REINFORCE</h2><p>Q-learning and DQN are <em>value-based</em>: they estimate Q(s,a) and derive a policy implicitly (be greedy). <strong>Policy gradient</strong> methods directly parameterise the policy π(a|s; θ) and optimise the parameters θ to maximise expected return J(θ) = E_π[G_0]. The gradient is computed with respect to policy parameters, and gradient ascent is performed.</p><p>The <strong>policy gradient theorem</strong> (Sutton et al., 1999) gives a formula for ∇J(θ) that doesn't require differentiating the state distribution (which is hard):</p><pre><code>∇J(θ) = E_π[ Σ_t ∇_θ log π(a_t|s_t;θ) · G_t ]</code></pre>` },
  { type:'text', body:`<h3>REINFORCE Algorithm</h3><p>The simplest policy gradient algorithm: run complete episodes, compute returns G_t, and update:</p><pre><code>θ ← θ + α · Σ_t G_t · ∇_θ log π(a_t|s_t;θ)</code></pre><p>Intuition: increase the log-probability of actions that led to high returns; decrease it for actions that led to low returns. The term ∇_θ log π(a|s;θ) is the <em>score function</em> — the direction in parameter space that increases the probability of action a in state s.</p>` },
  { type:'code', lang:'python', src:`import gymnasium as gym
import matplotlib.pyplot as plt
import numpy as np
import torch
import torch.nn as nn


def reinforce(env, n_episodes=600, gamma=0.99, lr=1e-2, seed=0):
    torch.manual_seed(seed)
    policy = nn.Sequential(nn.Linear(env.observation_space.shape[0], 128), nn.ReLU(),
                           nn.Linear(128, env.action_space.n))          # outputs logits
    optimizer = torch.optim.Adam(policy.parameters(), lr=lr)
    episode_returns = []
    for ep in range(n_episodes):
        obs, _ = env.reset(seed=seed * 10_000 + ep)
        log_probs, rewards = [], []
        while True:                                                     # 1. play one episode with π_θ
            dist = torch.distributions.Categorical(logits=policy(torch.as_tensor(obs)))
            action = dist.sample()
            log_probs.append(dist.log_prob(action))
            obs, reward, terminated, truncated, _ = env.step(int(action))
            rewards.append(reward)
            if terminated or truncated:
                break
        G, returns = 0.0, []
        for r in reversed(rewards):                                     # 2. discounted return from each step
            G = r + gamma * G
            returns.insert(0, G)
        returns = torch.tensor(returns)
        returns = (returns - returns.mean()) / (returns.std() + 1e-8)  # normalising = a simple baseline
        loss = -(torch.stack(log_probs) * returns).sum()               # 3. ascend Σ G_t ∇ log π(a_t|s_t)
        optimizer.zero_grad(); loss.backward(); optimizer.step()
        episode_returns.append(sum(rewards))
        if (ep + 1) % 100 == 0:
            print(f"episodes {ep - 98:>3}–{ep + 1}: mean return {np.mean(episode_returns[-100:]):6.1f}")
    return episode_returns


returns = reinforce(gym.make("CartPole-v1"))
plt.figure(figsize=(7.5, 3.2))
plt.plot(returns, color="#9AA5B1", lw=0.8, label="episode return")
plt.plot(np.convolve(returns, np.ones(20) / 20, mode="valid"), color="#10263D", label="20-episode average")
plt.xlabel("episode"); plt.ylabel("return"); plt.legend()
plt.title("REINFORCE on CartPole: it learns — noisily")
plt.tight_layout(); plt.show()`, out: `episodes   1–100: mean return  111.0
episodes 101–200: mean return  120.4
episodes 201–300: mean return  236.3
episodes 301–400: mean return  107.9
episodes 401–500: mean return  342.9
episodes 501–600: mean return  500.0` },
    { type:'figure', src:'assets/lessons/rl/charts/rl-w6-l1-0.webp', alt:'Chart: REINFORCE on CartPole: it learns — noisily', caption:'What you should see when you run the code above.' },
  { type:'tip', body:`The baseline trick: subtracting a baseline b(s) from G_t reduces variance without introducing bias: update ∝ (G_t − b(s_t)). The baseline doesn't change the expected gradient (it can be any function of state). Using V(s_t) as the baseline gives the advantage A_t = G_t − V(s_t) — the foundation of Actor-Critic methods.` },
    { type:'exercise', title:`REINFORCE With a Learned Baseline`, body:`Add a value network V(s) to REINFORCE and use G_t − V(s_t) as the weight (training V by regression on G_t). Compare 300 episodes on CartPole against REINFORCE without any baseline (raw returns, no normalisation). Report the mean return of the last 50 episodes for both.`, hint:`Start from the lesson's code above — the solution reuses the same building blocks. Compare your printed results with the solution's.`, solution:`import gymnasium as gym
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

print(f"no baseline: {train(False):.1f} · learned baseline: {train(True):.1f}")` },
    { type:'mistakes', lang:`python`, items:[{ title:`Raw returns as weights`, wrong:`loss = −Σ log π · G`, right:`subtract a baseline (or normalise)`, why:`Huge variance; learning is slow and erratic.` }, { title:`Softmax then Categorical(probs)`, wrong:`Categorical(probs=softmax(x))`, right:`Categorical(logits=x)`, why:`Logits are numerically safer.` }] },
    { type:'resources', items:[{ title:`Policy Gradient Methods for RL with Function Approximation (Sutton et al., 1999)`, url:`https://papers.nips.cc/paper/1713-policy-gradient-methods-for-reinforcement-learning-with-function-approximation`, kind:`Paper` }, { title:`Spinning Up: vanilla policy gradient`, url:`https://spinningup.openai.com/en/latest/algorithms/vpg.html`, kind:`Guide` }] }
  ]};

L['rl-w6-l2'] = {
  colab: 'assets/notebooks/rl/week-6.ipynb', duration_mins: 22, sections: [
  { type:'text', body:`<h2>Actor-Critic Methods: A2C & A3C</h2><p>REINFORCE has high variance (uses Monte Carlo returns) and requires complete episodes. <strong>Actor-Critic</strong> combines policy gradient (actor) with value function estimation (critic) — the critic provides a low-variance bootstrap target for the actor update.</p><p>The actor π(a|s;θ) selects actions. The critic V(s;w) estimates state values and is trained with TD. The actor update uses the <strong>advantage</strong> A(s,a) = Q(s,a) − V(s) as the gradient weight — how much better is this action than average? Using the TD error δ_t as an estimate of the advantage: δ_t ≈ A(s_t, a_t).</p>` },
  { type:'figure', src:`assets/lessons/rl/diagrams/actor-critic.svg`, alt:`The critic's TD error weights the actor's update`, caption:`Actor chooses, critic judges.` },
    { type:'code', lang:'python', src:`import torch, torch.nn as nn
import gymnasium as gym, numpy as np

class ActorCritic(nn.Module):
    def __init__(self, state_dim, n_actions, hidden=256):
        super().__init__()
        self.shared = nn.Sequential(nn.Linear(state_dim, hidden), nn.ReLU())
        self.actor  = nn.Sequential(nn.Linear(hidden, n_actions))   # logits
        self.critic = nn.Sequential(nn.Linear(hidden, 1))            # V(s)

    def forward(self, x):
        features = self.shared(x)
        logits = self.actor(features)
        value  = self.critic(features)
        return logits, value

def a2c_update(model, optimizer, states, actions, rewards, next_states,
               dones, gamma=0.99, entropy_coef=0.01, value_coef=0.5):
    states_t      = torch.FloatTensor(np.array(states))
    actions_t     = torch.LongTensor(actions)
    rewards_t     = torch.FloatTensor(rewards)
    next_states_t = torch.FloatTensor(np.array(next_states))
    dones_t       = torch.FloatTensor(dones)

    logits, values = model(states_t)
    _, next_values = model(next_states_t)

    # TD targets and advantages
    td_targets = rewards_t + gamma * next_values.squeeze() * (1 - dones_t)
    advantages = (td_targets - values.squeeze()).detach()  # stop gradient through A

    # Actor loss: policy gradient with advantage
    dist = torch.distributions.Categorical(logits=logits)
    log_probs = dist.log_prob(actions_t)
    actor_loss = -(log_probs * advantages).mean()

    # Critic loss: MSE to TD target
    critic_loss = nn.functional.mse_loss(values.squeeze(), td_targets.detach())

    # Entropy bonus: encourages exploration
    entropy_loss = -dist.entropy().mean()

    loss = actor_loss + value_coef * critic_loss + entropy_coef * entropy_loss
    optimizer.zero_grad(); loss.backward(); optimizer.step()
    return actor_loss.item(), critic_loss.item()

# A2C (synchronous): collect n steps from several environments, then update once
# A3C (asynchronous): many workers update a shared network in parallel — A2C matches it and is simpler`},
  { type:'code', lang:'python', src:`# In practice: Stable-Baselines3's A2C (pip install stable-baselines3)
import gymnasium as gym
from stable_baselines3 import A2C
from stable_baselines3.common.evaluation import evaluate_policy

env = gym.make("CartPole-v1")
model = A2C("MlpPolicy", env, n_steps=5, ent_coef=0.0, seed=0, device="cpu", verbose=0)  # 5-step returns
eval_env = gym.make("CartPole-v1"); eval_env.reset(seed=123)          # seeded, so the numbers repeat
before, _ = evaluate_policy(model, eval_env, n_eval_episodes=10, deterministic=True)
model.learn(total_timesteps=30_000)
after, spread = evaluate_policy(model, eval_env, n_eval_episodes=10, deterministic=True)
print(f"A2C on CartPole: mean return {before:.0f} before training → {after:.0f} ± {spread:.0f} after 30,000 steps")` },
    { type:'tip', body:`The entropy bonus (−H[π]) encourages the policy to remain exploratory. Too little entropy → premature convergence to a suboptimal policy. Too much → fails to commit to good actions. entropy_coef=0.01 is a common default; tune up for complex environments with many actions, down for simple problems.` },
    { type:'exercise', title:`GAE: Between TD and Monte Carlo`, body:`Implement GAE for a rollout and show that λ = 0 gives exactly the one-step TD errors, while λ = 1 gives the Monte Carlo return minus V. Use the rewards and values below (γ = 0.99, the episode ends after the last step).`, hint:`Start from the lesson's code above — the solution reuses the same building blocks. Compare your printed results with the solution's.`, solution:`import numpy as np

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
print("λ=0.95:", gae(0.95).round(4))` },
    { type:'mistakes', lang:`python`, items:[{ title:`Gradients through the advantage`, wrong:`actor_loss = −(logp * advantage)`, right:`advantage.detach()`, why:`The actor shouldn't change the critic's estimate.` }, { title:`No entropy bonus`, wrong:`loss = actor + critic`, right:`loss = actor + 0.5·critic − 0.01·entropy`, why:`The policy collapses to one action too early.` }] },
    { type:'resources', items:[{ title:`Asynchronous Methods for Deep RL (A3C)`, url:`https://arxiv.org/abs/1602.01783`, kind:`Paper` }, { title:`High-Dimensional Continuous Control Using GAE`, url:`https://arxiv.org/abs/1506.02438`, kind:`Paper` }] }
  ]};

L['rl-w6-l3'] = {
  colab: 'assets/notebooks/rl/week-6.ipynb', duration_mins: 25, sections: [
  { type:'text', body:`<h2>Proximal Policy Optimization (PPO)</h2><p><strong>PPO</strong> (Schulman et al., OpenAI 2017) is the dominant policy gradient algorithm in practice — used to train ChatGPT (via RLHF), robotics systems, game agents, and more. It addresses the main failure mode of vanilla policy gradient: a single bad update can catastrophically change the policy, after which recovery is slow or impossible.</p><p>PPO solves this with a <strong>clipped surrogate objective</strong> that limits how far the policy can move in a single update:</p><pre><code>L^CLIP(θ) = E_t[ min( r_t(θ)·A_t,  clip(r_t(θ), 1−ε, 1+ε)·A_t ) ]</code></pre><p>where r_t(θ) = π(a_t|s_t;θ) / π(a_t|s_t;θ_old) is the probability ratio between new and old policy.</p>` },
  { type:'text', body:`<h3>The Clipping Mechanism</h3><p>If A_t > 0 (action was good): we want to increase its probability, but the clip prevents r_t from exceeding 1+ε — we can't increase the policy too aggressively. If A_t < 0 (action was bad): we want to decrease its probability, but r_t is clipped at 1−ε. The min ensures we always take the more conservative estimate. ε=0.2 is the standard default.</p>` },
  { type:'figure', src:`assets/lessons/rl/diagrams/ppo-clip.svg`, alt:`PPO's clipped objective for positive and negative advantages`, caption:`No incentive to move the policy too far.` },
    { type:'code', lang:'python', src:`import torch, torch.nn as nn, numpy as np

class ActorCritic(nn.Module):
    def __init__(self, state_dim, n_actions, hidden=64):
        super().__init__()
        self.shared = nn.Sequential(nn.Linear(state_dim, hidden), nn.Tanh())
        self.actor, self.critic = nn.Linear(hidden, n_actions), nn.Linear(hidden, 1)

    def forward(self, x):
        h = self.shared(x)
        return self.actor(h), self.critic(h)


class PPOAgent:
    def __init__(self, state_dim, n_actions, lr=3e-4, gamma=0.99,
                 lam=0.95, epsilon=0.2, n_epochs=10, batch_size=64):
        self.model = ActorCritic(state_dim, n_actions)
        self.optimizer = torch.optim.Adam(self.model.parameters(), lr=lr)
        self.gamma, self.lam, self.epsilon = gamma, lam, epsilon
        self.n_epochs, self.batch_size = n_epochs, batch_size

    def compute_gae(self, rewards, values, next_values, dones):
        """Generalised Advantage Estimation (GAE-λ)."""
        advantages, gae = [], 0
        for t in reversed(range(len(rewards))):
            delta = rewards[t] + self.gamma * next_values[t] * (1-dones[t]) - values[t]
            gae = delta + self.gamma * self.lam * (1-dones[t]) * gae
            advantages.insert(0, gae)
        return torch.FloatTensor(advantages)

    def update(self, states, actions, old_log_probs, returns, advantages):
        """PPO update: multiple epochs over collected rollout."""
        states_t  = torch.FloatTensor(np.array(states))
        actions_t = torch.LongTensor(actions)
        old_lp    = torch.FloatTensor(old_log_probs)
        returns_t = torch.FloatTensor(returns)
        adv_t     = (advantages - advantages.mean()) / (advantages.std() + 1e-8)

        for _ in range(self.n_epochs):
            # Mini-batch updates
            idx = torch.randperm(len(states_t))
            for start in range(0, len(states_t), self.batch_size):
                mb = idx[start:start+self.batch_size]
                logits, values = self.model(states_t[mb])
                dist = torch.distributions.Categorical(logits=logits)
                new_log_probs = dist.log_prob(actions_t[mb])
                entropy = dist.entropy().mean()

                # PPO clipped objective
                ratio = (new_log_probs - old_lp[mb]).exp()
                surr1 = ratio * adv_t[mb]
                surr2 = ratio.clamp(1-self.epsilon, 1+self.epsilon) * adv_t[mb]
                actor_loss  = -torch.min(surr1, surr2).mean()
                critic_loss = nn.functional.mse_loss(values.squeeze(), returns_t[mb])
                loss = actor_loss + 0.5 * critic_loss - 0.01 * entropy

                self.optimizer.zero_grad()
                loss.backward()
                nn.utils.clip_grad_norm_(self.model.parameters(), 0.5)
                self.optimizer.step()

# PPO collects a rollout (e.g. 2,048 steps), then trains on it for several epochs of mini-batches.
# The clipped ratio keeps every update close to the policy that collected the data.`},
  { type:'code', lang:'python', src:`# The clipped objective in numbers: how much can one update move the policy?
import torch

ratios = torch.tensor([0.5, 0.8, 1.0, 1.2, 1.5])           # π_new(a|s) / π_old(a|s)
for adv in (+1.0, -1.0):
    A = torch.full_like(ratios, adv)
    clipped = torch.min(ratios * A, ratios.clamp(0.8, 1.2) * A)
    print(f"advantage {adv:+.0f}: ratio {[round(x, 2) for x in ratios.tolist()]} → objective {[round(x, 2) for x in clipped.tolist()]}")
print("→ with A > 0 the gain stops at ratio 1.2; with A < 0 it stops at 0.8 — no incentive to move further")

# In practice: Stable-Baselines3's PPO
import gymnasium as gym
from stable_baselines3 import PPO
from stable_baselines3.common.evaluation import evaluate_policy

model = PPO("MlpPolicy", gym.make("CartPole-v1"), seed=0, device="cpu", verbose=0)   # clip_range=0.2, gae_lambda=0.95
model.learn(total_timesteps=30_000)
eval_env = gym.make("CartPole-v1"); eval_env.reset(seed=123)
mean, std = evaluate_policy(model, eval_env, n_eval_episodes=10, deterministic=True)
print(f"\\nPPO on CartPole after 30,000 steps: {mean:.0f} ± {std:.0f} (500 is the maximum)")`, out: `advantage +1: ratio [0.5, 0.800000011920929, 1.0, 1.2000000476837158, 1.5] → objective [0.5, 0.800000011920929, 1.0, 1.2000000476837158, 1.2000000476837158]
advantage -1: ratio [0.5, 0.800000011920929, 1.0, 1.2000000476837158, 1.5] → objective [-0.800000011920929, -0.800000011920929, -1.0, -1.2000000476837158, -1.5]
→ with A > 0 the gain stops at ratio 1.2; with A < 0 it stops at 0.8 — no incentive to move further

PPO on CartPole after 30,000 steps: 500 ± 0 (500 is the maximum)` },
    { type:'tip', body:`PPO's main hyperparameters: clip epsilon (0.1–0.3, default 0.2), GAE lambda (0.9–0.98, default 0.95), n_epochs (3–10), rollout length (512–4096). For most problems, the defaults work well. PPO is robust enough that it's often the first algorithm to try — if it doesn't work, the problem is usually reward design, not algorithm choice.` },
    { type:'exercise', title:`PPO Diagnostics: Approximate KL and Clip Fraction`, body:`Given old and new log-probabilities for a batch, compute two numbers PPO implementations log every update: the approximate KL ((ratio − 1) − log ratio, averaged) and the clip fraction (share of samples with |ratio − 1| > ε). Stop the update early if KL exceeds 0.015. Try three simulated updates of increasing size.`, hint:`Start from the lesson's code above — the solution reuses the same building blocks. Compare your printed results with the solution's.`, solution:`import numpy as np

rng = np.random.default_rng(0)
logp_old = rng.normal(-1.0, 0.3, 2_048)
for size in (0.02, 0.1, 0.3):
    logp_new = logp_old + rng.normal(0, size, 2_048)
    ratio = np.exp(logp_new - logp_old)
    approx_kl = np.mean((ratio - 1) - np.log(ratio))
    clip_frac = np.mean(np.abs(ratio - 1) > 0.2)
    print(f"update size {size}: approx KL {approx_kl:.4f} · clip fraction {clip_frac:.1%}"
          + ("  → stop this epoch early" if approx_kl > 0.015 else ""))` },
    { type:'mistakes', lang:`python`, items:[{ title:`Recomputing old log-probs`, wrong:`old_logp = policy(states) inside the update`, right:`store old_logp when collecting the rollout`, why:`The ratio must compare with the policy that acted.` }, { title:`Unnormalised advantages`, wrong:`use raw GAE values`, right:`normalise per mini-batch`, why:`Scale differences destabilise the clipped objective.` }] },
    { type:'resources', items:[{ title:`Proximal Policy Optimization Algorithms`, url:`https://arxiv.org/abs/1707.06347`, kind:`Paper` }, { title:`The 37 Implementation Details of PPO`, url:`https://iclr-blog-track.github.io/2022/03/25/ppo-implementation-details/`, kind:`Article` }] }
  ]};

L['rl-w6-l4'] = {
  colab: 'assets/notebooks/rl/week-6.ipynb', duration_mins: 20, sections: [
  { type:'text', body:`<h2>Trust Region Policy Optimization (TRPO)</h2><p><strong>TRPO</strong> (Schulman et al., 2015) is PPO's predecessor — theoretically principled but computationally expensive. TRPO constrains the KL divergence between old and new policies to be below a threshold δ:</p><pre><code>maximise  E_t[ r_t(θ) · A_t ]
subject to  E_t[ KL( π_old(·|s_t) ‖ π_new(·|s_t) ) ] ≤ δ</code></pre><p>This is a constrained optimisation problem. TRPO solves it approximately using a conjugate gradient method to compute the natural gradient, then a line search to ensure the constraint is satisfied. It provides a monotonic improvement guarantee.</p>` },
  { type:'text', body:`<h3>Natural Policy Gradient</h3><p>Standard gradient ascent moves in Euclidean parameter space, which doesn't respect the geometry of the policy distribution. The <strong>natural gradient</strong> multiplies the gradient by the inverse Fisher information matrix F⁻¹:</p><pre><code>θ ← θ + α · F⁻¹(θ) · ∇J(θ)</code></pre><p>This moves in the direction of steepest ascent in the space of policy <em>distributions</em> (measured by KL divergence), not raw parameter space. Natural gradient steps are much more efficient — fewer updates needed to reach the same performance.</p>` },
  { type:'figure', src:`assets/lessons/rl/diagrams/trust-region.svg`, alt:`A KL trust region around the old policy`, caption:`Natural-gradient steps stay on its boundary.` },
    { type:'code', lang:'python', src:`# The natural-gradient step at the heart of TRPO, on a small policy network
import torch
import torch.nn as nn

torch.manual_seed(0)
policy = nn.Sequential(nn.Linear(4, 32), nn.Tanh(), nn.Linear(32, 3))     # logits for 3 actions
params = list(policy.parameters())
states = torch.randn(256, 4)
actions = torch.randint(0, 3, (256,))
advantages = torch.randn(256)
flat = lambda grads: torch.cat([g.reshape(-1) for g in grads])

with torch.no_grad():
    old_logits = policy(states)                              # π_old, held fixed


def mean_kl():
    old = torch.distributions.Categorical(logits=old_logits)
    new = torch.distributions.Categorical(logits=policy(states))
    return torch.distributions.kl_divergence(old, new).mean()   # π_old is DETACHED: KL(π_old ‖ π_θ)


def fisher_vector_product(v, damping=0.1):
    """F·v via two backward passes (no F matrix): the Hessian of the KL at θ_old is the Fisher matrix."""
    g = flat(torch.autograd.grad(mean_kl(), params, create_graph=True))
    return flat(torch.autograd.grad(g @ v, params)) + damping * v


def conjugate_gradient(b, iters=10):
    x, r, p = torch.zeros_like(b), b.clone(), b.clone()
    for _ in range(iters):
        Ap = fisher_vector_product(p)
        alpha = (r @ r) / (p @ Ap)
        x, r_new = x + alpha * p, r - alpha * Ap
        p, r = r_new + (r_new @ r_new) / (r @ r) * p, r_new
    return x


# Surrogate objective gradient g, then natural direction x = F⁻¹g
dist = torch.distributions.Categorical(logits=policy(states))
surrogate = (dist.log_prob(actions) * advantages).mean()
g = flat(torch.autograd.grad(surrogate, params))
x = conjugate_gradient(g)
delta = 0.01                                                # the trust region: max KL per update
step = torch.sqrt(2 * delta / (x @ fisher_vector_product(x))) * x


def kl_after(direction):
    with torch.no_grad():
        start = 0
        for p in params:
            p.add_(direction[start:start + p.numel()].view_as(p)); start += p.numel()
        kl = mean_kl().item()
        start = 0
        for p in params:
            p.sub_(direction[start:start + p.numel()].view_as(p)); start += p.numel()
    return kl


plain = g * (step.norm() / g.norm())                         # a plain gradient step of the SAME length
print(f"natural-gradient step:  KL(π_old ‖ π_new) = {kl_after(step):.4f}  (target δ = {delta})")
print(f"plain gradient step:    KL(π_old ‖ π_new) = {kl_after(plain):.4f}  (same parameter distance, no control over KL)")`, out: `natural-gradient step:  KL(π_old ‖ π_new) = 0.0060  (target δ = 0.01)
plain gradient step:    KL(π_old ‖ π_new) = 0.0331  (same parameter distance, no control over KL)` },
  { type:'tip', body:`In practice, use PPO: it gets most of TRPO's stability with first-order gradients only, while TRPO needs Fisher-vector products, conjugate gradient and a line search (above). TRPO is still worth understanding. Understanding TRPO is valuable for research — many papers cite its guarantees to justify their design choices. The natural gradient insight (update in distribution space, not parameter space) is deeply important and shows up in second-order optimisation broadly.` },
    { type:'exercise', title:`Conjugate Gradient vs a Direct Solve`, body:`TRPO solves F x = g without ever forming F⁻¹. Implement conjugate gradient for a random 50×50 symmetric positive-definite matrix and compare with <code>np.linalg.solve</code> after 5, 20 and 50 iterations.`, hint:`Start from the lesson's code above — the solution reuses the same building blocks. Compare your printed results with the solution's.`, solution:`import numpy as np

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
print("CG only needs matrix–vector products — exactly what a Fisher-vector product provides")` },
    { type:'mistakes', lang:`python`, items:[{ title:`KL of a distribution with itself`, wrong:`kl_divergence(dist, dist)`, right:`kl_divergence(old_dist_detached, new_dist)`, why:`KL(p‖p) is identically zero — so are its derivatives.` }, { title:`Inverting the Fisher matrix`, wrong:`np.linalg.inv(F) @ g`, right:`conjugate gradient with F·v products`, why:`F has millions of rows for real networks.` }] },
    { type:'resources', items:[{ title:`Trust Region Policy Optimization`, url:`https://arxiv.org/abs/1502.05477`, kind:`Paper` }, { title:`Spinning Up: TRPO`, url:`https://spinningup.openai.com/en/latest/algorithms/trpo.html`, kind:`Guide` }] }
  ]};

L['rl-w6-l5'] = {
  colab: 'assets/notebooks/rl/week-6.ipynb', duration_mins: 22, sections: [
  { type:'text', body:`<h2>Soft Actor-Critic (SAC) & Maximum Entropy RL</h2><p><strong>SAC</strong> (Haarnoja et al., 2018) is one of the strongest model-free algorithms for continuous action spaces; in its paper it matched or beat DDPG, TD3 and PPO on the MuJoCo benchmarks, and it is notably robust to hyperparameters. It extends the RL objective with an entropy maximisation term:</p><pre><code>J(π) = E_π[ Σ_t r_t + α·H(π(·|s_t)) ]</code></pre><p>The agent is rewarded for taking high-reward actions AND for maintaining a high-entropy (diverse) policy. This elegant addition simultaneously handles exploration (high entropy prevents premature commitment) and robustness (diverse policies generalise better to perturbations).</p>` },
  { type:'figure', src:`assets/lessons/rl/diagrams/sac.svg`, alt:`SAC: replay buffer, twin critics, Gaussian actor, auto-tuned temperature`, caption:`Reward plus entropy, learned off-policy.` },
    { type:'code', lang:'python', src:`import torch, torch.nn as nn
import numpy as np

class SACPolicyNetwork(nn.Module):
    """Gaussian policy for continuous actions: outputs μ and log σ."""
    LOG_STD_MIN, LOG_STD_MAX = -5, 2

    def __init__(self, state_dim, action_dim, hidden=256):
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(state_dim, hidden), nn.ReLU(),
            nn.Linear(hidden, hidden), nn.ReLU()
        )
        self.mu_layer    = nn.Linear(hidden, action_dim)
        self.log_std_layer = nn.Linear(hidden, action_dim)

    def forward(self, state):
        features = self.net(state)
        mu = self.mu_layer(features)
        log_std = self.log_std_layer(features).clamp(self.LOG_STD_MIN, self.LOG_STD_MAX)
        std = log_std.exp()
        return mu, std

    def sample(self, state):
        mu, std = self.forward(state)
        dist = torch.distributions.Normal(mu, std)
        x = dist.rsample()              # reparameterised sample
        action = torch.tanh(x)         # squash to (-1, 1)
        # Correct log_prob for tanh squashing
        log_prob = dist.log_prob(x) - torch.log(1 - action.pow(2) + 1e-6)
        log_prob = log_prob.sum(-1, keepdim=True)
        return action, log_prob, torch.tanh(mu)  # action, log_prob, deterministic

class SACCritic(nn.Module):
    """Twin Q-networks to reduce overestimation bias (Clipped Double-Q)."""
    def __init__(self, state_dim, action_dim, hidden=256):
        super().__init__()
        def make_q():
            return nn.Sequential(
                nn.Linear(state_dim + action_dim, hidden), nn.ReLU(),
                nn.Linear(hidden, hidden), nn.ReLU(),
                nn.Linear(hidden, 1)
            )
        self.Q1, self.Q2 = make_q(), make_q()

    def forward(self, state, action):
        sa = torch.cat([state, action], dim=-1)
        return self.Q1(sa), self.Q2(sa)  # return both Q values

# SAC update:
# critic: minimise the Bellman error against soft targets  r + γ(min(Q1', Q2') − α log π)
# actor:  maximise  E[min(Q1, Q2) − α log π(a|s)]
# α: tuned automatically to keep the policy's entropy near a target (−|A|)`},
  { type:'code', lang:'python', src:`# Check the pieces, then train SAC for real with Stable-Baselines3 on Pendulum-v1
import gymnasium as gym
import torch
from stable_baselines3 import SAC
from stable_baselines3.common.evaluation import evaluate_policy

torch.manual_seed(0)
actor, critic = SACPolicyNetwork(3, 1), SACCritic(3, 1)
s = torch.randn(4, 3)
a, logp, mean_action = actor.sample(s)
q1, q2 = critic(s, a)
print("actions in (−1, 1):", bool((a.abs() < 1).all()), "· log π shape", tuple(logp.shape), "· twin Q shapes", tuple(q1.shape), tuple(q2.shape))

env = gym.make("Pendulum-v1")                       # swing up and balance; reward ≈ 0 is perfect, −1,500 is bad
model = SAC("MlpPolicy", env, seed=0, device="cpu", verbose=0)     # ent_coef='auto' tunes α
eval_env = gym.make("Pendulum-v1"); eval_env.reset(seed=123)
before, _ = evaluate_policy(model, eval_env, n_eval_episodes=5, deterministic=True)
model.learn(total_timesteps=8_000)
after, spread = evaluate_policy(model, eval_env, n_eval_episodes=5, deterministic=True)
print(f"SAC on Pendulum: mean return {before:.0f} before → {after:.0f} ± {spread:.0f} after 8,000 steps (40 episodes)")` },
    { type:'text', body:`<h3>SAC Highlights</h3><ul><li><strong>Twin critics (Clipped Double-Q):</strong> Use min(Q1, Q2) to prevent overestimation — inherited from TD3</li><li><strong>Automatic temperature tuning:</strong> α is optimised to maintain target entropy H_target = −dim(A). Removes a sensitive hyperparameter.</li><li><strong>Off-policy:</strong> Uses a replay buffer like DQN — highly sample efficient</li><li><strong>No need for ε-greedy:</strong> Entropy maximisation handles exploration intrinsically</li></ul>` },
  { type:'tip', body:`SAC is the default recommendation for continuous-action problems (robotics, locomotion, MuJoCo benchmarks). PPO works well too but is typically less sample-efficient. TD3 (a deterministic policy version without entropy) is slightly simpler to implement. For discrete action spaces, a discrete SAC variant exists but PPO/DQN are usually simpler choices.` },
    { type:'exercise', title:`Does the Entropy Term Matter?`, body:`Train SB3 SAC on Pendulum-v1 for 6,000 steps twice: with the automatic entropy coefficient and with <code>ent_coef=0.0</code> (no entropy bonus). Evaluate both on 5 seeded episodes.`, hint:`Start from the lesson's code above — the solution reuses the same building blocks. Compare your printed results with the solution's.`, solution:`import gymnasium as gym
from stable_baselines3 import SAC
from stable_baselines3.common.evaluation import evaluate_policy

for ent in ("auto", 0.0):
    model = SAC("MlpPolicy", gym.make("Pendulum-v1"), ent_coef=ent, seed=0, device="cpu", verbose=0)
    model.learn(total_timesteps=6_000)
    eval_env = gym.make("Pendulum-v1"); eval_env.reset(seed=123)
    mean, std = evaluate_policy(model, eval_env, n_eval_episodes=5, deterministic=True)
    print(f"ent_coef={ent!s:<5}: {mean:7.1f} ± {std:5.1f}")` },
    { type:'mistakes', lang:`python`, items:[{ title:`Forgetting the tanh correction`, wrong:`log_prob = dist.log_prob(x)`, right:`log_prob − log(1 − tanh(x)² + ε)`, why:`Squashing changes the density.` }, { title:`Fixed α for every task`, wrong:`ent_coef = 0.2`, right:`ent_coef='auto'`, why:`The right entropy weight depends on the reward scale.` }] },
    { type:'resources', items:[{ title:`Soft Actor-Critic Algorithms and Applications`, url:`https://arxiv.org/abs/1812.05905`, kind:`Paper` }, { title:`Addressing Function Approximation Error in Actor-Critic Methods (TD3)`, url:`https://arxiv.org/abs/1802.09477`, kind:`Paper` }] }
  ]};

L['rl-w6-quiz'] = { duration_mins: 10, sections: [
  { type:'text', body:`<h2>Module 6 Quiz</h2><p>Test your knowledge of policy gradient methods, REINFORCE, Actor-Critic, PPO, TRPO, and SAC.</p>` }
]};

/* ── MODULE 7: Advanced RL ── */

L['rl-w7-l1'] = {
  colab: 'assets/notebooks/rl/week-7.ipynb', duration_mins: 22, sections: [
  { type:'text', body:`<h2>Model-Based RL & World Models</h2><p>Model-free RL is sample-inefficient — DQN needs 50 million Atari frames to match human performance. <strong>Model-based RL (MBRL)</strong> builds an explicit model of the environment's dynamics f(s', r | s, a) and uses it for planning or to generate synthetic experience. Done well, it needs far less real experience: on the Atari 100k benchmark (about two hours of play per game), model-based agents such as EfficientZero reached human-level mean scores.</p><h3>Two Uses of Learned Models</h3><ul><li><strong>Planning:</strong> Use the model to simulate future trajectories and select actions (Dyna, MBPO, MuZero)</li><li><strong>Synthetic rollouts:</strong> Generate (s, a, r, s') transitions from the model and add them to the replay buffer (Dyna-Q, MBPO) — augments real data</li></ul>` },
  { type:'text', body:`<h3>MBPO (Model-Based Policy Optimisation)</h3><p>MBPO (Janner et al., 2019) learns an ensemble of probabilistic neural network world models, generates short rollouts from these models, adds them to a replay buffer, and trains SAC on the mixed real + synthetic data. Key insight: short model rollouts (1–5 steps) have low compounding error; longer rollouts drift away from reality. In its paper, MBPO matched SAC's final performance on MuJoCo tasks with several times fewer real samples.</p>` },
  { type:'code', lang:'python', src:`# World model with uncertainty — ensemble of neural networks
import torch, torch.nn as nn
import numpy as np

class EnsembleDynamicsModel(nn.Module):
    """Ensemble of K probabilistic neural network transition models."""
    def __init__(self, state_dim, action_dim, hidden=200, n_ensemble=7):
        super().__init__()
        self.n_ensemble = n_ensemble
        # Each ensemble member predicts (Δstate, reward) with uncertainty
        self.models = nn.ModuleList([
            nn.Sequential(
                nn.Linear(state_dim + action_dim, hidden), nn.SiLU(),
                nn.Linear(hidden, hidden), nn.SiLU(),
                nn.Linear(hidden, (state_dim + 1) * 2)  # mean + log_var
            ) for _ in range(n_ensemble)
        ])

    def forward(self, state, action):
        sa = torch.cat([state, action], dim=-1)
        predictions = []
        for model in self.models:
            out = model(sa)
            split = (state.shape[-1] + 1)
            mean, log_var = out[..., :split], out[..., split:]
            predictions.append((mean, log_var.exp()))
        return predictions

    def predict(self, state, action, use_ensemble_idx=None):
        predictions = self.forward(state, action)
        # Randomly sample from one ensemble member for rollouts
        idx = use_ensemble_idx if use_ensemble_idx is not None else np.random.randint(self.n_ensemble)   # 0 is a valid index!
        mean, var = predictions[idx]
        # Sample from Gaussian prediction
        sample = mean + torch.randn_like(mean) * var.sqrt()
        delta_state, reward = sample[..., :-1], sample[..., -1:]
        return state + delta_state, reward

# Ensemble disagreement = epistemic uncertainty: where members disagree, the data was thin.
# MBPO samples one member per rollout step and keeps rollouts short.`},
  { type:'code', lang:'python', src:`# Why short model rollouts: learn Pendulum's dynamics, then watch errors compound with the horizon
import gymnasium as gym
import matplotlib.pyplot as plt
import numpy as np
import torch
import torch.nn as nn

torch.manual_seed(0)
env = gym.make("Pendulum-v1")
X, Y, s = [], [], env.reset(seed=0)[0]
rng = np.random.default_rng(0)
for t in range(6_000):                                    # random-action data, 200-step episodes
    a = rng.uniform(-2, 2, size=1).astype(np.float32)
    s2, r, term, trunc, _ = env.step(a)
    X.append(np.r_[s, a]); Y.append(s2 - s)               # learn the CHANGE in state
    s = s2 if not (term or trunc) else env.reset(seed=t)[0]
X, Y = torch.tensor(np.array(X), dtype=torch.float32), torch.tensor(np.array(Y), dtype=torch.float32)

ensemble = [nn.Sequential(nn.Linear(4, 64), nn.SiLU(), nn.Linear(64, 64), nn.SiLU(), nn.Linear(64, 3)) for _ in range(5)]
for k, model in enumerate(ensemble):                      # each member sees a bootstrap resample
    idx = torch.randint(len(X), (len(X),), generator=torch.Generator().manual_seed(k))
    opt = torch.optim.Adam(model.parameters(), lr=3e-3)
    for _ in range(400):
        loss = ((model(X[idx]) - Y[idx]) ** 2).mean()
        opt.zero_grad(); loss.backward(); opt.step()

# Open-loop rollouts: start from real states, apply the same actions in reality and in the model
H, errors, spread = 30, np.zeros(30), np.zeros(30)
for trial in range(50):
    s, _ = env.reset(seed=10_000 + trial)
    actions = rng.uniform(-2, 2, size=(H, 1)).astype(np.float32)
    preds = [torch.tensor(s) for _ in ensemble]
    for h in range(H):
        s, *_ = env.step(actions[h])
        with torch.no_grad():
            preds = [p + m(torch.cat([p, torch.tensor(actions[h])])) for p, m in zip(preds, ensemble)]
        P = torch.stack(preds).numpy()
        errors[h] += np.linalg.norm(P.mean(0) - s) / 50
        spread[h] += P.std(0).mean() / 50
for h in (1, 5, 10, 30):
    print(f"{h:>2}-step rollout: error {errors[h - 1]:.3f} · ensemble disagreement {spread[h - 1]:.3f}")

fig, ax = plt.subplots(figsize=(7.5, 3.2))
ax.plot(range(1, H + 1), errors, color="#B0413E", label="prediction error (vs real env)")
ax.plot(range(1, H + 1), spread, color="#10263D", label="ensemble disagreement")
ax.set_xlabel("rollout length (steps)"); ax.legend()
ax.set_title("Model errors compound — and disagreement warns you")
plt.tight_layout(); plt.show()`, out: ` 1-step rollout: error 0.003 · ensemble disagreement 0.002
 5-step rollout: error 0.022 · ensemble disagreement 0.009
10-step rollout: error 0.049 · ensemble disagreement 0.020
30-step rollout: error 0.371 · ensemble disagreement 0.081` },
    { type:'figure', src:'assets/lessons/rl/charts/rl-w7-l1-1.webp', alt:'Chart: Model errors compound — and disagreement warns you', caption:'What you should see when you run the code above.' },
    { type:'text', body:`<h3>DreamerV3</h3><p><strong>DreamerV3</strong> (Hafner et al., 2023) learns all behaviours purely inside a compact latent world model — the RSSM (Recurrent State Space Model). The agent never needs the real environment during policy learning: train the world model on real data, imagine trajectories inside it, train actor-critic in imagination. Remarkably, the same algorithm and hyperparameters work across visual control, Atari, Minecraft, and robotics — a generalist MBRL agent.</p>` },
  { type:'tip', body:`Model-based RL's Achilles heel is compounding error: each predicted state feeds the next prediction, so small one-step errors snowball (see the chart above). The standard defences: short rollouts (MBPO uses just a few steps), ensembles whose disagreement flags unreliable predictions, mixing real and imagined data (Dyna), and model predictive control — re-plan at every real step instead of trusting a long imagined trajectory.` },
    { type:'exercise', title:`Fit a Dynamics Model and Watch It Drift`, body:`For the 1-D system x' = 0.95·x + 0.1·a + noise, fit a linear model by least squares from 500 random transitions. Then roll the model forward open-loop for 50 steps next to the real system (same actions) and print the error at 1, 10 and 50 steps.`, hint:`Start from the lesson's code above — the solution reuses the same building blocks. Compare your printed results with the solution's.`, solution:`import numpy as np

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
        print(f"{t:>2} steps: |model − real| = {abs(x_model - x_real):.4f}")` },
    { type:'mistakes', lang:`python`, items:[{ title:`Long imagined rollouts`, wrong:`train only on 100-step model rollouts`, right:`short rollouts mixed with real data`, why:`Errors compound with horizon.` }, { title:`Index 0 treated as 'none'`, wrong:`idx = idx or random()`, right:`idx if idx is not None else random()`, why:`0 is a valid ensemble member.` }] },
    { type:'resources', items:[{ title:`When to Trust Your Model: MBPO`, url:`https://arxiv.org/abs/1906.08253`, kind:`Paper` }, { title:`Mastering Diverse Domains through World Models (DreamerV3)`, url:`https://arxiv.org/abs/2301.04104`, kind:`Paper` }] }
  ]};

L['rl-w7-l2'] = {
  colab: 'assets/notebooks/rl/week-7.ipynb', duration_mins: 20, sections: [
  { type:'text', body:`<h2>Multi-Agent Reinforcement Learning (MARL)</h2><p>Most real-world problems involve multiple agents: autonomous vehicles sharing roads, trading bots competing in markets, robots collaborating in a warehouse, players in a game. <strong>MARL</strong> extends single-agent RL to settings with N agents that act simultaneously in a shared environment. The complexity explodes: each agent's optimal policy depends on the policies of all others — a moving target.</p><h3>Key Challenges</h3><ul><li><strong>Non-stationarity:</strong> As other agents learn, the environment (from any agent's perspective) is non-stationary — violating the MDP assumption</li><li><strong>Credit assignment:</strong> In cooperative tasks, which agent's actions caused the shared reward?</li><li><strong>Scalability:</strong> Joint action space grows exponentially: N agents with k actions = k^N joint actions</li><li><strong>Communication:</strong> Should agents communicate? If so, what and how?</li></ul>` },
  { type:'text', body:`<h3>Centralised Training, Decentralised Execution (CTDE)</h3><p>The dominant paradigm: during training, agents share information (full state, other agents' actions) via a centralised critic. During execution, each agent acts only on its local observations. This gives the best of both worlds: rich training signal, practical deployment. MADDPG, MAPPO, and QMIX all use CTDE.</p><h3>Game-Theoretic Setting</h3><p>Problems range from <em>fully cooperative</em> (all agents share one reward — robotic teams) to <em>fully competitive</em> (zero-sum — Chess, Poker) to <em>mixed</em> (social dilemmas — traffic, markets). Nash equilibrium is the solution concept: no agent can improve by unilaterally changing strategy. Finding Nash equilibria is computationally hard in general.</p>` },
  { type:'figure', src:`assets/lessons/rl/diagrams/ctde.svg`, alt:`Centralised critic with decentralised actors`, caption:`Train together, act alone.` },
    { type:'code', lang:'python', src:`# MAPPO: Multi-Agent PPO with centralised critic (simplified sketch)
import torch, torch.nn as nn

class CentralisedCritic(nn.Module):
    """Global critic that sees ALL agents' states and actions."""
    def __init__(self, n_agents, obs_dim, action_dim, hidden=256):
        super().__init__()
        # Input: concatenated observations and actions from all agents
        in_dim = n_agents * (obs_dim + action_dim)
        self.net = nn.Sequential(
            nn.Linear(in_dim, hidden), nn.ReLU(),
            nn.Linear(hidden, hidden), nn.ReLU(),
            nn.Linear(hidden, 1)   # shared value V(global_state)
        )
    def forward(self, global_obs, global_actions):
        x = torch.cat([global_obs.flatten(-2), global_actions.flatten(-2)], dim=-1)
        return self.net(x)

class DecentralisedActor(nn.Module):
    """Each agent acts on its local observation only."""
    def __init__(self, obs_dim, action_dim, hidden=128):
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(obs_dim, hidden), nn.ReLU(),
            nn.Linear(hidden, action_dim)
        )
    def forward(self, local_obs):
        return torch.softmax(self.net(local_obs), dim=-1)

# At test time: only decentralised actors are deployed.
# Centralised critic is discarded after training.

# CTDE: the centralised critic sees everything during training;
# at deployment only the decentralised actors run — no communication needed.`},
  { type:'code', lang:'python', src:`# Independent learners in a stag hunt: each agent's world changes as the other learns
import numpy as np

# payoffs (same for both): both STAG = 10, both HARE = 5, hare vs stag: hare gets 5, stag gets 0
PAYOFF = {("stag", "stag"): 10, ("stag", "hare"): 0, ("hare", "stag"): 5, ("hare", "hare"): 5}
ACTIONS = ["stag", "hare"]


def run(seed, episodes=2_000, alpha=0.1, epsilon=0.1, optimistic=0.0):
    rng = np.random.default_rng(seed)
    Q = [np.full(2, optimistic), np.full(2, optimistic)]          # one Q-table per agent
    for _ in range(episodes):
        acts = [int(rng.integers(2)) if rng.random() < epsilon else int(np.argmax(q)) for q in Q]
        for i in range(2):
            r = PAYOFF[(ACTIONS[acts[i]], ACTIONS[acts[1 - i]])]
            Q[i][acts[i]] += alpha * (r - Q[i][acts[i]])            # each treats the other as part of the env
    return tuple(ACTIONS[int(np.argmax(q))] for q in Q)


for label, opt in [("zero-initialised Q", 0.0), ("optimistic Q (start at 12)", 12.0)]:
    outcomes = [run(seed, optimistic=opt) for seed in range(200)]
    stag = sum(o == ("stag", "stag") for o in outcomes) / len(outcomes)
    hare = sum(o == ("hare", "hare") for o in outcomes) / len(outcomes)
    print(f"{label:<28} → both stag (best, risky): {stag:.0%} · both hare (safe): {hare:.0%}")
print("Both outcomes are Nash equilibria; which one independent learners find depends on exploration.")`, out: `zero-initialised Q           → both stag (best, risky): 88% · both hare (safe): 12%
optimistic Q (start at 12)   → both stag (best, risky): 95% · both hare (safe): 5%
Both outcomes are Nash equilibria; which one independent learners find depends on exploration.` },
    { type:'tip', body:`Popular MARL environments: SMACv2 (StarCraft) for cooperative control, OpenSpiel for game theory, Melting Pot for social dilemmas, and PettingZoo — the Farama Foundation's multi-agent counterpart to Gymnasium. MARL is active research — self-play (agents learn by competing against themselves) is the dominant training paradigm for competitive games (AlphaZero, OpenAI Five).` },
    { type:'exercise', title:`Independent Learners in the Prisoner's Dilemma`, body:`Two independent ε-greedy Q-learners play the prisoner's dilemma (both cooperate: 3 each; both defect: 1 each; defector vs cooperator: 5 vs 0) for 5,000 rounds. Over 100 seeds, how often do they end up both defecting, even though mutual cooperation pays more?`, hint:`Start from the lesson's code above — the solution reuses the same building blocks. Compare your printed results with the solution's.`, solution:`import numpy as np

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
print("Defecting is each agent's best response whatever the other does — the dilemma in action.")` },
    { type:'mistakes', lang:`python`, items:[{ title:`Ignoring non-stationarity`, wrong:`each agent treats others as fixed`, right:`centralised critics, opponent modelling, self-play`, why:`The others keep learning.` }, { title:`Joint action spaces in a table`, wrong:`Q over all agents' actions`, right:`factorise (QMIX) or decentralise`, why:`kᴺ joint actions blow up.` }] },
    { type:'resources', items:[{ title:`Multi-Agent Actor-Critic for Mixed Environments (MADDPG)`, url:`https://arxiv.org/abs/1706.02275`, kind:`Paper` }, { title:`PettingZoo`, url:`https://pettingzoo.farama.org/`, kind:`Docs` }] }
  ]};

L['rl-w7-l3'] = {
  colab: 'assets/notebooks/rl/week-7.ipynb', duration_mins: 18, sections: [
  { type:'text', body:`<h2>Hierarchical Reinforcement Learning</h2><p>Long-horizon tasks with sparse rewards are notoriously hard for flat RL agents: a robot must take thousands of steps before receiving any reward signal, making credit assignment nearly impossible. <strong>Hierarchical RL (HRL)</strong> decomposes the problem into a hierarchy of sub-problems at different timescales — a high-level manager sets goals; low-level workers pursue them.</p><h3>The Options Framework</h3><p>Sutton et al. (1999) formalised <strong>options</strong> — temporally extended actions. An option ω = (I, π, β) consists of: an initiation set I (states where the option can start), an intra-option policy π (how to act within the option), and a termination condition β (probability of ending the option in each state). Options can be thought of as skills or macro-actions composed over primitive actions.</p>` },
  { type:'figure', src:`assets/lessons/rl/diagrams/hrl.svg`, alt:`A manager sets subgoals; a worker reaches them`, caption:`Two timescales.` },
    { type:'text', body:`<h3>HIRO (Hierarchical RL with Off-Policy Correction)</h3><p>HIRO (Nachum et al., 2018) uses two levels: a high-level controller that sets <em>subgoal states</em> every c steps, and a low-level controller trained to reach those subgoals. The high-level operates at a slower timescale (updates every c steps), treating the low-level as a black box. Off-policy correction re-labels past high-level transitions to account for the low-level policy changing over time.</p>` },
  { type:'code', lang:'python', src:`# Hierarchical RL: two-level manager-worker architecture
import torch, torch.nn as nn
import numpy as np

class HighLevelManager(nn.Module):
    """Sets subgoals in state space every c steps."""
    def __init__(self, state_dim, goal_dim=8, hidden=256):
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(state_dim, hidden), nn.ReLU(),
            nn.Linear(hidden, goal_dim), nn.Tanh()  # goal in [-1, 1]^goal_dim
        )
    def forward(self, state):
        return self.net(state)

class LowLevelWorker(nn.Module):
    """Pursues the current subgoal set by the manager."""
    def __init__(self, state_dim, goal_dim, action_dim, hidden=256):
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(state_dim + goal_dim, hidden), nn.ReLU(),
            nn.Linear(hidden, hidden), nn.ReLU(),
            nn.Linear(hidden, action_dim), nn.Tanh()
        )
    def forward(self, state, goal):
        return self.net(torch.cat([state, goal], dim=-1))

# Intrinsic reward for the worker: negative distance to goal
def worker_intrinsic_reward(state, goal, next_state):
    """Worker is rewarded for moving toward the goal."""
    distance_before = ((state - goal) ** 2).sum(-1).sqrt()
    distance_after  = ((next_state - goal) ** 2).sum(-1).sqrt()
    return distance_before - distance_after  # positive if moving closer

# A quick check of the pieces: the manager proposes a goal every c steps, the worker is paid for progress
torch.manual_seed(0)
manager, worker = HighLevelManager(state_dim=8, goal_dim=8), LowLevelWorker(state_dim=8, goal_dim=8, action_dim=2)
state = torch.zeros(8)
for t in range(20):
    if t % 10 == 0:                                       # c = 10: a new subgoal
        goal = manager(state).detach()
        print(f"t={t:>2}: new subgoal {goal[:3].numpy().round(2)} …")
    action = worker(state, goal).detach()
    next_state = state + 0.2 * (goal - state) + 0.01 * torch.randn(8)   # a toy world that drifts towards actions
    r_int = worker_intrinsic_reward(state, goal, next_state)
    if t % 5 == 4:
        print(f"t={t:>2}: distance to goal {((next_state - goal) ** 2).sum().sqrt():.3f}, intrinsic reward {r_int:.3f}")
    state = next_state`,out:`t= 0: new subgoal [-0.12  0.01  0.13] …
t= 4: distance to goal 0.095, intrinsic reward 0.010
t= 9: distance to goal 0.050, intrinsic reward 0.018
t=10: new subgoal [-0.11 -0.    0.16] …
t=14: distance to goal 0.043, intrinsic reward 0.003
t=19: distance to goal 0.034, intrinsic reward -0.006`},
  { type:'tip', body:`HRL is most beneficial for long-horizon, sparse-reward tasks: robotic manipulation (grasp an object, place it, open a door), navigation (go to building X, room Y, interact with object Z), and multi-stage puzzles. For short-horizon dense-reward tasks, flat PPO/SAC is usually simpler and sufficient.` },
    { type:'exercise', title:`Hindsight Relabelling in a Bit-Flipping World`, body:`In an n-bit world where each action flips one bit and the only reward is reaching a random target bit-string, a random policy almost never succeeds. Collect 1,000 random episodes of 10 steps with n = 10, and count successful transitions before and after hindsight relabelling (pretending the state you reached was the goal).`, hint:`Start from the lesson's code above — the solution reuses the same building blocks. Compare your printed results with the solution's.`, solution:`import numpy as np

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
print(f"transitions with reward, original goals: {real_successes} · after relabelling: {relabelled_successes}")` },
    { type:'mistakes', lang:`python`, items:[{ title:`HRL for short dense-reward tasks`, wrong:`manager + worker for CartPole`, right:`flat PPO/SAC`, why:`Hierarchy adds complexity without benefit.` }, { title:`Stale high-level transitions`, wrong:`reuse old (goal, outcome) pairs as-is`, right:`relabel goals (HIRO, HER)`, why:`The worker has changed since then.` }] },
    { type:'resources', items:[{ title:`Data-Efficient Hierarchical RL (HIRO)`, url:`https://arxiv.org/abs/1805.08296`, kind:`Paper` }, { title:`Hindsight Experience Replay`, url:`https://arxiv.org/abs/1707.01495`, kind:`Paper` }] }
  ]};

L['rl-w7-l4'] = {
  colab: 'assets/notebooks/rl/week-7.ipynb', duration_mins: 18, sections: [
  { type:'text', body:`<h2>Reward Shaping & Inverse RL</h2><h3>Reward Shaping</h3><p>Sparse rewards (only +1 at goal) make learning extremely slow — the agent wanders randomly and rarely encounters the reward signal. <strong>Reward shaping</strong> adds auxiliary rewards to guide the agent without changing the optimal policy. A shaped reward F(s,a,s') is safe (doesn't change optimal policy) if it's a potential-based shaping: F = γ·Φ(s') − Φ(s) for any potential function Φ.</p><p>Non-potential-based shaping can introduce suboptimal attractors — the agent learns to maximise the shaped reward by exploiting the design rather than solving the real task (the "reward hacking" problem at its worst).</p>` },
  { type:'text', body:`<h3>Inverse Reinforcement Learning (IRL)</h3><p><strong>IRL</strong> (Russell, 1998; Abbeel & Ng, 2004) flips the RL problem: given demonstrations of expert behaviour, recover the reward function that the expert is implicitly optimising. Once the reward is inferred, standard RL can find the optimal policy.</p><p>Applications: learning reward functions from human demonstrations for robotics, autonomous driving, recommendation systems. <strong>GAIL</strong> (Generative Adversarial Imitation Learning) uses a discriminator to distinguish expert and agent trajectories — the discriminator's output serves as the reward signal, bypassing explicit reward recovery.</p>` },
  { type:'code', lang:'python', src:`# Potential-based shaping vs a naive "closer is better" bonus, on a 25-cell corridor
import numpy as np
import matplotlib.pyplot as plt

N, GOAL, GAMMA = 25, 24, 0.99
phi = lambda s: -abs(GOAL - s)                       # potential: minus the distance to the goal


def episode_reward(s, s2, mode):
    base = 1.0 if s2 == GOAL else 0.0                # sparse: +1 only at the goal
    if mode == "potential":
        return base + GAMMA * phi(s2) - phi(s)       # F = γΦ(s') − Φ(s): keeps the optimal policy
    if mode == "naive":
        return base + (0.1 if s2 >= GOAL - 3 else 0.0)   # bonus for being NEAR the goal…
    return base


def q_learning(mode, episodes=400, seed=0, alpha=0.5, epsilon=0.1, max_steps=200):
    rng = np.random.default_rng(seed)
    Q = np.zeros((N, 2))                             # actions: 0 = left, 1 = right
    lengths, reached = [], []
    for _ in range(episodes):
        s, t = 0, 0
        while t < max_steps:
            a = int(rng.integers(2)) if rng.random() < epsilon else int(rng.choice(np.flatnonzero(Q[s] == Q[s].max())))
            s2 = min(max(s + (1 if a else -1), 0), N - 1)
            r = episode_reward(s, s2, mode)
            done = s2 == GOAL
            Q[s, a] += alpha * (r + (0 if done else GAMMA * Q[s2].max()) - Q[s, a])
            s, t = s2, t + 1
            if done:
                break
        lengths.append(t); reached.append(s == GOAL)
    return np.array(lengths), np.array(reached)


plt.figure(figsize=(7.5, 3.2))
for mode, color in [("sparse", "#B0413E"), ("potential", "#10263D"), ("naive", "#C9A970")]:
    runs = [q_learning(mode, seed=s) for s in range(20)]
    lengths = np.mean([r[0] for r in runs], axis=0); success = np.mean([r[1] for r in runs], axis=0)
    print(f"{mode:<9} steps in first 10 episodes {lengths[:10].mean():5.1f} · last 20 {lengths[-20:].mean():5.1f} · reach goal (last 20) {success[-20:].mean():.0%}")
    plt.plot(lengths, label=mode, color=color)
plt.xlabel("episode"); plt.ylabel("steps (200 = gave up)"); plt.legend()
plt.xscale("log"); plt.title("Potential-based shaping learns fast and ends optimal; a naive bonus invites loitering")
plt.tight_layout(); plt.show()`, out: `sparse    steps in first 10 episodes 190.7 · last 20  26.5 · reach goal (last 20) 100%
potential steps in first 10 episodes  49.7 · last 20  26.7 · reach goal (last 20) 100%
naive     steps in first 10 episodes 188.5 · last 20  95.1 · reach goal (last 20) 88%` },
    { type:'figure', src:'assets/lessons/rl/charts/rl-w7-l4-0.webp', alt:'Chart: Potential-based shaping speeds learning; a naive bonus invites loitering', caption:'What you should see when you run the code above.' },
    { type:'code', lang:'python', src:`import torch, torch.nn as nn
import numpy as np

# GAIL: Generative Adversarial Imitation Learning
class Discriminator(nn.Module):
    """Classifies (s,a) pairs as expert or agent."""
    def __init__(self, state_dim, action_dim, hidden=128):
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(state_dim + action_dim, hidden), nn.Tanh(),
            nn.Linear(hidden, hidden), nn.Tanh(),
            nn.Linear(hidden, 1), nn.Sigmoid()  # probability of being expert
        )
    def forward(self, state, action):
        return self.net(torch.cat([state, action], dim=-1))

def gail_reward(discriminator, state, action):
    """Reward from discriminator: higher if looks more like expert."""
    with torch.no_grad():
        d = discriminator(state, action)
        # −log(1 − D): large when the discriminator thinks (s, a) came from the expert
        return -torch.log(1 - d + 1e-8).squeeze(-1)

# Training loop
def train_discriminator(disc, disc_optim, expert_data, agent_data):
    """Train discriminator to distinguish expert from agent."""
    # Expert: label 1; Agent: label 0
    states_e, actions_e = expert_data
    states_a, actions_a = agent_data
    pred_expert = disc(states_e, actions_e)
    pred_agent  = disc(states_a, actions_a)
    loss = -torch.log(pred_expert + 1e-8).mean() - torch.log(1 - pred_agent + 1e-8).mean()
    disc_optim.zero_grad(); loss.backward(); disc_optim.step()
    return loss.item()

# GAIL training loop:
# 1. roll out the current policy   2. train the discriminator (expert = 1, agent = 0)
# 3. reward = −log(1 − D(s, a))     4. update the policy with PPO/TRPO   5. repeat`},
  { type:'tip', body:`Reward shaping tips: use potential-based shaping (F = γΦ(s') − Φ(s)) to avoid changing the optimal policy; natural potential functions include negative distance to goal, number of completed subtasks, or expert value estimates. For complex tasks, consider IRL/GAIL to learn the reward from demonstrations rather than hand-engineering it.` },
    { type:'exercise', title:`Potential-Based Shaping Keeps the Optimal Policy`, body:`Ng, Harada and Russell (1999) proved that adding F = γΦ(s') − Φ(s) never changes the optimal policy. Check it: run value iteration on slippery FrozenLake with the original reward and with a shaped reward (Φ = minus the grid distance to the goal), and compare the greedy policies.`, hint:`Start from the lesson's code above — the solution reuses the same building blocks. Compare your printed results with the solution's.`, solution:`import gymnasium as gym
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
print("same greedy action in every non-terminal state:", bool(np.all(plain[active] == shaped[active])))` },
    { type:'mistakes', lang:`python`, items:[{ title:`Bonus for being near the goal`, wrong:`+0.1 while close`, right:`F = γΦ(s') − Φ(s)`, why:`Agents loiter to farm the bonus.` }, { title:`Shaping that changes the optimum`, wrong:`reward partial progress arbitrarily`, right:`potential-based shaping only`, why:`Only potential-based shaping is guaranteed safe.` }] },
    { type:'resources', items:[{ title:`Policy invariance under reward transformations (Ng, Harada & Russell, 1999)`, url:`https://people.eecs.berkeley.edu/~pabbeel/cs287-fa09/readings/NgHaradaRussell-shaping-ICML1999.pdf`, kind:`Paper` }, { title:`Generative Adversarial Imitation Learning`, url:`https://arxiv.org/abs/1606.03476`, kind:`Paper` }] }
  ]};

L['rl-w7-l5'] = {
  colab: 'assets/notebooks/rl/week-7.ipynb', duration_mins: 22, sections: [
  { type:'text', body:`<h2>RL from Human Feedback (RLHF)</h2><p><strong>RLHF</strong> is a key technique behind ChatGPT, Claude and other instruction-following LLMs (Anthropic also uses AI feedback guided by a written constitution). It trains AI systems to align with human preferences by using human feedback as the reward signal — rather than trying to hand-engineer what "good responses" look like.</p><h3>The Three-Stage Pipeline</h3><ol><li><strong>Supervised Fine-Tuning (SFT):</strong> Fine-tune a pre-trained LLM on a curated dataset of (prompt, ideal response) pairs. This gives the model baseline instruction-following capability.</li><li><strong>Reward Model Training:</strong> Collect human preference data: for the same prompt, show two responses and ask humans to rank them. Train a reward model R(prompt, response) → scalar to predict these rankings (Bradley-Terry model). The reward model is the "human-in-the-loop" in a scalable form.</li><li><strong>RL Fine-tuning (PPO):</strong> Fine-tune the SFT model using PPO. The reward = R(prompt, response) − β·KL(π_new ‖ π_SFT). The KL penalty prevents the RL policy from diverging too far from the SFT model (which would degrade fluency and coherence).</li></ol>` },
  { type:'figure', src:`assets/lessons/rl/diagrams/rlhf.svg`, alt:`RLHF pipeline and the DPO shortcut`, caption:`From preferences to a better policy.` },
    { type:'code', lang:'python', src:`# RLHF in miniature: learn a reward model from pairwise preferences (Bradley–Terry), then the DPO loss
import numpy as np
import torch
import torch.nn as nn

torch.manual_seed(0)
rng = np.random.default_rng(0)

# Each "response" is described by 3 features: helpfulness, politeness, length (all standardised).
# Hidden human taste: helpful and polite are good, very long is slightly bad.
true_w = np.array([2.0, 1.0, -0.5])
A, B = rng.normal(size=(2_000, 3)), rng.normal(size=(2_000, 3))
prefers_A = rng.random(2_000) < 1 / (1 + np.exp(-(A - B) @ true_w))      # noisy human labels
chosen = torch.tensor(np.where(prefers_A[:, None], A, B), dtype=torch.float32)
rejected = torch.tensor(np.where(prefers_A[:, None], B, A), dtype=torch.float32)

reward_model = nn.Linear(3, 1, bias=False)            # in practice: an LLM backbone + a scalar head
opt = torch.optim.Adam(reward_model.parameters(), lr=0.05)
for step in range(300):
    loss = -torch.nn.functional.logsigmoid(reward_model(chosen) - reward_model(rejected)).mean()   # Bradley–Terry
    opt.zero_grad(); loss.backward(); opt.step()
w = reward_model.weight.detach().numpy().ravel()
print("learned reward weights:", w.round(2), "· direction matches the hidden taste:",
      bool(np.all(np.sign(w) == np.sign(true_w))))
accuracy = ((reward_model(chosen) > reward_model(rejected)).float().mean()).item()
print(f"reward model agrees with the (noisy) human choice on {accuracy:.0%} of pairs")


def dpo_loss(pi_chosen, pi_rejected, ref_chosen, ref_rejected, beta=0.1):
    """DPO: log-probs of whole responses under the policy and the frozen reference model."""
    margin = beta * ((pi_chosen - ref_chosen) - (pi_rejected - ref_rejected))
    return -torch.nn.functional.logsigmoid(margin).mean()


ref = torch.tensor([-40.0, -42.0])                  # reference log-probs of (chosen, rejected)
for name, pi in [("policy = reference", ref), ("policy favours chosen", torch.tensor([-38.0, -45.0])),
                 ("policy favours rejected", torch.tensor([-45.0, -38.0]))]:
    print(f"DPO loss, {name:<24}: {dpo_loss(pi[0], pi[1], ref[0], ref[1]).item():.3f}")`, out: `learned reward weights: [ 1.98  0.99 -0.55] · direction matches the hidden taste: True
reward model agrees with the (noisy) human choice on 85% of pairs
DPO loss, policy = reference      : 0.693
DPO loss, policy favours chosen   : 0.474
DPO loss, policy favours rejected : 1.241` },
  { type:'text', body:`<h3>DPO: Direct Preference Optimisation</h3><p><strong>DPO</strong> (Rafailov et al., 2023) bypasses the RL step entirely. It shows that the RLHF objective has a closed-form optimal policy, and training directly on preference pairs is equivalent to the full PPO pipeline — but far simpler. DPO directly optimises:</p><pre><code>L_DPO = -log σ(β·[log π(y_w|x)/π_ref(y_w|x) - log π(y_l|x)/π_ref(y_l|x)])</code></pre><p>where y_w is the chosen response, y_l the rejected response. No separate reward model, no PPO loop — just a contrastive loss on paired preference data. DPO is widely used, especially for open models, because it is so much simpler; frontier labs still also use reinforcement-learning methods (PPO and newer variants such as GRPO), for example to train reasoning on verifiable rewards.</p>` },
  { type:'tip', body:`RLHF is a concrete application of RL (with PPO) and IRL (reward model from preference data) to LLMs. The reward model is the key bottleneck: it must accurately reflect human preferences, be robust to reward hacking, and generalise to unseen prompts. Constitutional AI (Anthropic) extends RLHF by using AI feedback (RLAIF) to reduce human labelling burden.` },
    { type:'exercise', title:`How Many Preferences Does a Reward Model Need?`, body:`Train the Bradley–Terry reward model from the lesson on 30, 300 and 3,000 preference pairs and measure its accuracy on 5,000 fresh held-out pairs. What does this suggest about labelling budgets?`, hint:`Start from the lesson's code above — the solution reuses the same building blocks. Compare your printed results with the solution's.`, solution:`import numpy as np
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
print("Accuracy plateaus at the labels' own noise ceiling: humans disagree too, so no model can reach 100%.")` },
    { type:'mistakes', lang:`python`, items:[{ title:`No KL penalty in RLHF`, wrong:`maximise reward model score`, right:`score − β·KL(π ‖ π_SFT)`, why:`The policy finds reward-model exploits.` }, { title:`Trusting the reward model everywhere`, wrong:`optimise until the score stops rising`, right:`hold out human evals; watch for reward hacking`, why:`A proxy is only good near its training data.` }] },
    { type:'resources', items:[{ title:`Training language models to follow instructions with human feedback (InstructGPT)`, url:`https://arxiv.org/abs/2203.02155`, kind:`Paper` }, { title:`Direct Preference Optimization`, url:`https://arxiv.org/abs/2305.18290`, kind:`Paper` }] }
  ]};

L['rl-w7-quiz'] = { duration_mins: 10, sections: [
  { type:'text', body:`<h2>Module 7 Quiz</h2><p>Test your knowledge of model-based RL, MARL, hierarchical RL, reward shaping, IRL, and RLHF.</p>` }
]};

/* ── MODULE 8: RL in Practice ── */

L['rl-w8-l1'] = {
  colab: 'assets/notebooks/rl/week-8.ipynb', duration_mins: 22, sections: [
  { type:'text', body:`<h2>AlphaGo, AlphaZero & MuZero</h2><p>DeepMind's AlphaGo series represents the pinnacle of RL achievement — mastering games once thought beyond AI, then generalising to a single algorithm that can master any game.</p><h3>AlphaGo (2016)</h3><p>Combined supervised learning (trained on 30 million human moves), RL (self-play to improve policy network), and Monte Carlo Tree Search (MCTS) to explore move sequences. Defeated Lee Sedol (9-dan world champion) 4-1. The first AI to beat a professional Go player — a milestone that surprised most experts by a decade.</p>` },
  { type:'text', body:`<h3>AlphaZero (2017)</h3><p>Radical simplification: no human data, no hand-crafted features, no game-specific knowledge except the rules. A single neural network f_θ(s) → (p, v) maps state s to a policy vector p (move probabilities) and value v (win probability). Trained entirely via self-play with MCTS:</p><ul><li><strong>Self-play:</strong> Play games against a copy of itself, generating training data</li><li><strong>MCTS:</strong> At each move, run ~800 simulations using the neural net to guide search. MCTS makes the policy more accurate; the improved policy trains the neural net.</li><li><strong>Training:</strong> Minimise: L = (z − v)² − πᵀ log p + λ‖θ‖² (value accuracy + policy accuracy + regularisation)</li></ul><p>In the 2017 preprint, AlphaZero overtook AlphaGo Lee after about 8 hours of training, Stockfish (chess) after about 4 hours and Elmo (shogi) in under 2 hours — on thousands of TPUs, with the same algorithm for all three games.</p>` },
  { type:'figure', src:`assets/lessons/rl/diagrams/mcts.svg`, alt:`Monte Carlo Tree Search: select, expand, evaluate, back up`, caption:`AlphaZero swaps rollouts for a value network.` },
    { type:'code', lang:'python', src:`# Monte Carlo Tree Search (UCT, random rollouts) playing tic-tac-toe — no neural network yet
import math
import random

LINES = [(0, 1, 2), (3, 4, 5), (6, 7, 8), (0, 3, 6), (1, 4, 7), (2, 5, 8), (0, 4, 8), (2, 4, 6)]


def winner(b):
    for i, j, k in LINES:
        if b[i] != "." and b[i] == b[j] == b[k]:
            return b[i]
    return "draw" if "." not in b else None


def moves(b):
    return [i for i, c in enumerate(b) if c == "."]


class Node:
    def __init__(self, board, player, parent=None, move=None):
        self.board, self.player, self.parent, self.move = board, player, parent, move   # player = who moves next
        self.children, self.untried, self.N, self.W = [], moves(board), 0, 0.0

    def ucb(self, c=1.4):                     # AlphaZero replaces this with Q + c·P·√N/(1+n), P from the network
        return self.W / self.N + c * math.sqrt(math.log(self.parent.N) / self.N)


def mcts(board, player, n_simulations, rng):
    root = Node(board, player)
    for _ in range(n_simulations):
        node = root
        while not node.untried and node.children:                 # 1. selection
            node = max(node.children, key=Node.ucb)
        if node.untried and winner(node.board) is None:           # 2. expansion
            m = node.untried.pop(rng.randrange(len(node.untried)))
            b = node.board[:m] + node.player + node.board[m + 1:]
            child = Node(b, "O" if node.player == "X" else "X", node, m)
            node.children.append(child); node = child
        b, p = node.board, node.player                            # 3. rollout (AlphaZero: the value network)
        while winner(b) is None:
            m = rng.choice(moves(b)); b = b[:m] + p + b[m + 1:]; p = "O" if p == "X" else "X"
        w = winner(b)
        while node:                                               # 4. backup (from the mover's point of view)
            mover = "O" if node.player == "X" else "X"
            node.N += 1
            node.W += 1.0 if w == mover else 0.5 if w == "draw" else 0.0
            node = node.parent
    return max(root.children, key=lambda ch: ch.N).move           # play the most-visited move


def play(n_sims, seed):
    rng = random.Random(seed)
    b, p = "." * 9, "X"                                           # MCTS is X and moves first
    while winner(b) is None:
        m = mcts(b, p, n_sims, rng) if p == "X" else rng.choice(moves(b))
        b, p = b[:m] + p + b[m + 1:], "O" if p == "X" else "X"
    return winner(b)


for sims in (5, 25, 200):
    results = [play(sims, seed) for seed in range(100)]
    print(f"MCTS with {sims:>3} simulations vs a random player: wins {results.count('X')}, draws {results.count('draw')}, losses {results.count('O')}")`, out: `MCTS with   5 simulations vs a random player: wins 67, draws 11, losses 22
MCTS with  25 simulations vs a random player: wins 96, draws 3, losses 1
MCTS with 200 simulations vs a random player: wins 100, draws 0, losses 0` },
  { type:'text', body:`<h3>MuZero (2020)</h3><p>AlphaZero requires knowing the game rules (to simulate). <strong>MuZero</strong> removes this constraint: it learns a latent dynamics model of the environment, enabling MCTS inside an imagined world model without access to the true rules. MuZero matched AlphaZero in Go, chess and shogi and set a new state of the art on the Atari benchmark — with the same algorithm.</p>` },
  { type:'tip', body:`AlphaZero's key insight: MCTS guided by a neural network creates a virtuous cycle — better policy → better self-play data → better neural network → better MCTS policy. This iterative improvement from nothing to superhuman is one of RL's most elegant demonstrations. The technique generalises beyond games to any planning problem.` },
    { type:'exercise', title:`Perfect Play With Minimax`, body:`Tic-tac-toe is small enough to solve exactly. Write minimax with memoisation, confirm that the empty board's value is a draw, count the distinct positions it evaluates, and check that the minimax player never loses to a random player in 200 games.`, hint:`Start from the lesson's code above — the solution reuses the same building blocks. Compare your printed results with the solution's.`, solution:`import random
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
print("losses against a random player:", losses)` },
    { type:'mistakes', lang:`python`, items:[{ title:`Picking the move with the best average`, wrong:`max by W/N`, right:`max by visit count N`, why:`Visit counts are the more robust signal.` }, { title:`Backing up values from one player's view`, wrong:`same sign at every level`, right:`flip perspective each ply`, why:`Each node must score from the mover's point of view.` }] },
    { type:'resources', items:[{ title:`Mastering the game of Go with deep neural networks and tree search (Nature, 2016)`, url:`https://www.nature.com/articles/nature16961`, kind:`Paper` }, { title:`MuZero: Mastering Atari, Go, Chess and Shogi by Planning with a Learned Model`, url:`https://arxiv.org/abs/1911.08265`, kind:`Paper` }] }
  ]};

L['rl-w8-l2'] = {
  colab: 'assets/notebooks/rl/week-8.ipynb', duration_mins: 22, sections: [
  { type:'text', body:`<h2>RL for Robotics & Continuous Control</h2><p>Robotics is RL's most practically impactful domain — and its hardest. Robots operate in the physical world: states and actions are continuous, rewards are sparse (did the robot grasp the object?), the dynamics are complex and variable, and bad policies can damage hardware. Key algorithms: PPO and SAC for low-dimensional state spaces; image-based variants for visual control.</p><h3>Sim-to-Real Transfer</h3><p>Training RL directly on real hardware is slow (physical interaction) and risky (crashes break robots). <strong>Sim-to-real</strong> trains in simulation then transfers to the real robot. The challenge: the simulation doesn't perfectly match reality (the "sim-to-real gap"). Key strategies:</p><ul><li><strong>Domain randomisation:</strong> Randomise simulation parameters (friction, mass, damping, delays) during training, so the real world looks like just another variation. OpenAI's Dactyl hand (2019) learned to manipulate a Rubik's Cube this way, with the solution sequence coming from a classic solver.</li><li><strong>Domain adaptation:</strong> Learn a mapping between sim and real observations (visual appearance transfer)</li><li><strong>Privileged information:</strong> Teacher policy in sim has access to privileged info (perfect state); student policy for real robot distilled from teacher on visual observations</li></ul>` },
  { type:'figure', src:`assets/lessons/rl/diagrams/sim-to-real.svg`, alt:`Policies trained on randomised simulations transfer to a real robot`, caption:`Make the real world just another variation.` },
    { type:'code', lang:'python', src:`# Domain randomisation on CartPole: different physics every episode
import gymnasium as gym
import numpy as np


class RandomPhysics(gym.Wrapper):
    """Scale pole mass, pole length and push force by a random factor in [1 − r, 1 + r] each episode."""

    def __init__(self, env, r=0.3):
        super().__init__(env)
        u = env.unwrapped
        self.base = {"masspole": u.masspole, "length": u.length, "force_mag": u.force_mag}
        self.r = r

    def reset(self, *, seed=None, options=None):
        obs, info = self.env.reset(seed=seed, options=options)
        u = self.env.unwrapped
        for name, value in self.base.items():
            setattr(u, name, value * self.np_random.uniform(1 - self.r, 1 + self.r))
        u.total_mass, u.polemass_length = u.masspole + u.masscart, u.masspole * u.length   # derived values
        info["physics"] = {k: round(getattr(u, k), 3) for k in self.base}
        return obs, info


def controller(obs, k=(1.0, 1.0, 10.0, 2.0)):                 # a hand-tuned linear controller
    return int(np.dot(k, obs) > 0)


env = RandomPhysics(gym.make("CartPole-v1"), r=0.5)
returns = []
for ep in range(6):
    obs, info = env.reset(seed=ep)
    total = 0
    while True:
        obs, r, terminated, truncated, _ = env.step(controller(obs))
        total += r
        if terminated or truncated:
            break
    returns.append(total)
    print(f"episode {ep}: physics {info['physics']} → return {total:.0f}")
print("A policy that keeps working across these variations is far more likely to survive the real world.")`, out: `episode 0: physics {'masspole': 0.131, 'length': 0.706, 'force_mag': 11.066} → return 500
episode 1: physics {'masspole': 0.081, 'length': 0.462, 'force_mag': 13.277} → return 500
episode 2: physics {'masspole': 0.11, 'length': 0.614, 'force_mag': 6.879} → return 500
episode 3: physics {'masspole': 0.059, 'length': 0.467, 'force_mag': 9.791} → return 500
episode 4: physics {'masspole': 0.111, 'length': 0.438, 'force_mag': 13.019} → return 500
episode 5: physics {'masspole': 0.055, 'length': 0.442, 'force_mag': 9.085} → return 500
A policy that keeps working across these variations is far more likely to survive the real world.` },
  { type:'tip', body:`For real-robot RL: start in simulation (MuJoCo / MuJoCo MJX, NVIDIA Isaac Lab — Isaac Gym's successor); use domain randomisation; then fine-tune on the real robot with safe RL methods (constrained policy optimisation to prevent damage). SAC is preferred over PPO for robotics due to its higher sample efficiency and off-policy nature (replay buffer = fewer real robot interactions needed).` },
    { type:'exercise', title:`Stress-Test a Policy`, body:`Train SB3 PPO on CartPole for 30,000 steps twice — on the normal environment and with the lesson's randomised physics (r = 0.5). Then stress-test both on 'real worlds' with a heavier pole and a coarser simulation time step (<code>tau</code> × 1.5, 2, 2.5, 3). Where do they start to fail, and does randomisation help?`, hint:`Start from the lesson's code above — the solution reuses the same building blocks. Compare your printed results with the solution's.`, solution:`import gymnasium as gym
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
print("CartPole policies are surprisingly robust; gaps appear only at the extremes. On real robots — contacts,\\n"
      "delays, sensor noise — the sim-to-real gap is far larger, which is why randomisation matters there.")` },
    { type:'mistakes', lang:`python`, items:[{ title:`Training on one simulator setting`, wrong:`default physics only`, right:`randomise mass, friction, delays`, why:`The real robot is never exactly the simulator.` }, { title:`Changing a parameter but not its derived values`, wrong:`u.masspole *= 2`, right:`also update total_mass and polemass_length`, why:`CartPole caches values computed from them.` }] },
    { type:'resources', items:[{ title:`Domain Randomization for Sim-to-Real Transfer`, url:`https://arxiv.org/abs/1703.06907`, kind:`Paper` }, { title:`Solving Rubik's Cube with a Robot Hand (OpenAI)`, url:`https://arxiv.org/abs/1910.07113`, kind:`Paper` }] }
  ]};

L['rl-w8-l3'] = {
  colab: 'assets/notebooks/rl/week-8.ipynb', duration_mins: 18, sections: [
  { type:'text', body:`<h2>RL for Recommendations & Business Optimisation</h2><p>RL is increasingly deployed in production for sequential decision-making problems where actions affect future states — recommendation systems, ad bidding, supply chain management, and clinical treatment optimisation.</p><h3>Recommendation Systems as MDPs</h3><p>A recommendation system can be modelled as an MDP: state = user context (history, preferences, demographics); action = item to recommend; reward = click/purchase/engagement; transition = user's evolving preferences in response to recommendations. The challenge: greedy recommendations optimise immediate clicks but ignore long-term user satisfaction and diversity.</p>` },
  { type:'code', lang:'python', src:`# RL recommender: contextual bandit (one-step) → full MDP (multi-step)

import numpy as np
import torch, torch.nn as nn

# Stage 1: Contextual Bandit (stateless RL — single recommendation)
class LinUCB:
    """Linear UCB for contextual bandits — simple, interpretable, production-ready."""
    def __init__(self, n_items, context_dim, alpha=1.0):
        self.alpha = alpha
        self.n_items = n_items
        self.A = [np.eye(context_dim) for _ in range(n_items)]  # feature covariance
        self.b = [np.zeros(context_dim) for _ in range(n_items)]  # reward accumulator

    def select(self, context):
        scores = []
        for i in range(self.n_items):
            A_inv = np.linalg.inv(self.A[i])
            theta = A_inv @ self.b[i]        # estimated weights
            ucb = theta @ context + self.alpha * np.sqrt(context @ A_inv @ context)
            scores.append(ucb)
        return np.argmax(scores)

    def update(self, item, context, reward):
        self.A[item] += np.outer(context, context)
        self.b[item] += reward * context

# Stage 2: Full MDP with user state — a Q-network over items (one way to model long-term value)
class RecommenderDQN(nn.Module):
    def __init__(self, user_state_dim, n_items, hidden=256):
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(user_state_dim, hidden), nn.ReLU(),
            nn.Linear(hidden, hidden), nn.ReLU(),
            nn.Linear(hidden, n_items)   # Q(user_state, item) for each item
        )
    def forward(self, user_state):
        return self.net(user_state)

# Simulate: 5 items, 4-dimensional user context, hidden click probabilities
import matplotlib.pyplot as plt

rng = np.random.default_rng(0)
true_theta = rng.normal(size=(5, 4))
click_prob = lambda item, ctx: 1 / (1 + np.exp(-(true_theta[item] @ ctx)))


def simulate(policy_name, T=3_000):
    bandit, clicks, regret = LinUCB(5, 4, alpha=0.5), 0.0, []
    total_regret = 0.0
    for t in range(T):
        ctx = rng.normal(size=4)
        if policy_name == "LinUCB":
            item = bandit.select(ctx)
        else:
            item = int(rng.integers(5))
        p = click_prob(item, ctx)
        reward = float(rng.random() < p)
        if policy_name == "LinUCB":
            bandit.update(item, ctx, reward)
        clicks += reward
        total_regret += max(click_prob(i, ctx) for i in range(5)) - p
        regret.append(total_regret)
    return clicks / T, np.array(regret)


plt.figure(figsize=(7.5, 3.2))
for name, color in [("random", "#B0413E"), ("LinUCB", "#10263D")]:
    ctr, regret = simulate(name)
    print(f"{name:<7} click-through rate {ctr:.1%} · cumulative regret {regret[-1]:.0f}")
    plt.plot(regret, label=name, color=color)
plt.xlabel("recommendations"); plt.ylabel("cumulative regret"); plt.legend()
plt.title("LinUCB learns which item suits which context")
plt.tight_layout(); plt.show()`, out: `random  click-through rate 50.0% · cumulative regret 881
LinUCB  click-through rate 72.7% · cumulative regret 183`},
    { type:'figure', src:'assets/lessons/rl/charts/rl-w8-l3-0.webp', alt:'Chart: LinUCB learns which item suits which context', caption:'What you should see when you run the code above.' },
  { type:'text', body:`<h3>Offline RL: Learning from Logged Data</h3><p>LinUCB was introduced for Yahoo! front-page news (Li et al., 2010); YouTube's 2019 RL recommender used a REINFORCE policy with off-policy correction. In many business settings, running random exploration in production is unacceptable (bad recommendations hurt user experience, unsafe medical treatments harm patients). <strong>Offline RL</strong> (also called batch RL) trains a policy purely from historical logged data D = {(s,a,r,s')} without any environment interaction. Algorithms: CQL (Conservative Q-Learning), IQL (Implicit Q-Learning), Decision Transformer. The key challenge: avoiding overestimation of actions not in the dataset (distributional shift).</p>` },
    { type:'exercise', title:`Evaluate a New Policy Offline (IPS)`, body:`You have logs from a uniformly random recommender (5 items, so each was shown with probability 0.2). Estimate the click-through rate a new policy WOULD have had, using inverse propensity scoring: average of reward × 1[new policy picks the logged item] / 0.2. Compare with the true CTR from simulating the new policy online.`, hint:`Start from the lesson's code above — the solution reuses the same building blocks. Compare your printed results with the solution's.`, solution:`import numpy as np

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
print(f"IPS estimate from logs: {ips:.3f} · true online CTR: {online:.3f} · logging policy CTR: {np.mean([r for *_, r in logs]):.3f}")` },
    { type:'mistakes', lang:`python`, items:[{ title:`Evaluating a new policy on its own logs`, wrong:`average reward of logged actions`, right:`inverse propensity scoring (or a real A/B test)`, why:`Logs reflect the old policy's choices.` }, { title:`Optimising clicks only`, wrong:`reward = click`, right:`include long-term signals (retention, satisfaction)`, why:`Clickbait wins short-term metrics.` }] },
    { type:'resources', items:[{ title:`A Contextual-Bandit Approach to News Article Recommendation (LinUCB)`, url:`https://arxiv.org/abs/1003.0146`, kind:`Paper` }, { title:`Top-K Off-Policy Correction for a REINFORCE Recommender System`, url:`https://arxiv.org/abs/1812.02353`, kind:`Paper` }] }
  ]};

L['rl-w8-l4'] = {
  colab: 'assets/notebooks/rl/week-8.ipynb', duration_mins: 20, sections: [
  { type:'text', body:`<h2>Debugging & Evaluating RL Agents</h2><p>RL is notoriously hard to debug: unlike supervised learning (loss → accuracy → done), RL training can silently learn the wrong thing. The reward may increase while the policy does something completely unintended. Systematic evaluation and monitoring are essential.</p><h3>The RL Debugging Checklist</h3><ol><li><strong>Verify the environment:</strong> Step through manually. Confirm reward ranges, observation ranges, terminal conditions. Check for bugs in wrappers.</li><li><strong>Confirm reward signal:</strong> Run with a random policy and plot rewards. Is the baseline reward what you expect? Can a human expert get much higher?</li><li><strong>Check learning signal exists:</strong> If the agent can never find reward with random actions, exploration will fail. Consider reward shaping or curriculum learning.</li><li><strong>Monitor value estimates:</strong> Plot V(s_0) over training. Should increase monotonically. Wild oscillations → instability.</li><li><strong>Watch the policy:</strong> Render episodes visually at regular intervals. Does the behaviour look sensible even when rewards are average?</li></ol>` },
  { type:'code', lang:'python', src:`import numpy as np
import matplotlib.pyplot as plt
from collections import deque

class RLTrainingMonitor:
    """Track and plot RL training metrics."""
    def __init__(self, window=100):
        self.episode_returns = []
        self.episode_lengths = []
        self.td_losses = []
        self.v_estimates = []
        self.window = window

    def log_episode(self, total_reward, length):
        self.episode_returns.append(total_reward)
        self.episode_lengths.append(length)

    def log_step(self, td_loss, v_estimate=None):
        self.td_losses.append(td_loss)
        if v_estimate is not None:
            self.v_estimates.append(v_estimate)

    def summary(self, last_n=100):
        recent = self.episode_returns[-last_n:]
        print(f"Recent {last_n} episodes:")
        print(f"  Mean return:   {np.mean(recent):.2f} ± {np.std(recent):.2f}")
        print(f"  Max return:    {np.max(recent):.2f}")
        print(f"  Mean TD loss:  {np.mean(self.td_losses[-1000:]):.4f}")
        if self.v_estimates:
            print(f"  Mean V(s_0):   {np.mean(self.v_estimates[-1000:]):.3f}")

    def plot(self):
        fig, axes = plt.subplots(2, 2, figsize=(12, 8))
        # Rolling mean return
        roll = [np.mean(self.episode_returns[max(0,i-self.window):i+1])
                for i in range(len(self.episode_returns))]
        axes[0,0].plot(roll); axes[0,0].set_title('Episode Return (rolling mean)')
        axes[0,1].plot(self.episode_lengths); axes[0,1].set_title('Episode Length')
        axes[1,0].plot(self.td_losses[::100]); axes[1,0].set_title('TD Loss')
        if self.v_estimates:
            axes[1,1].plot(self.v_estimates[::100]); axes[1,1].set_title('V(s_0) Estimate')
        plt.tight_layout(); plt.show()

# Red flags: an early plateau (too little exploration) · a TD loss that keeps growing (learning rate too high)
# · V(s₀) rising then crashing (policy collapse) · huge spread between seeds (report several)`},
  { type:'code', lang:'python', src:`# Use it: Q-learning on FrozenLake with 5 seeds — and see why one seed is never enough
import gymnasium as gym


def q_learning_run(seed, episodes=3_000, alpha=0.1, gamma=0.99):
    env, rng, mon = gym.make("FrozenLake-v1"), np.random.default_rng(seed), RLTrainingMonitor()
    Q = np.zeros((16, 4))
    for ep in range(episodes):
        eps = max(0.05, 1 - ep / 2_000)
        s, _ = env.reset(seed=seed * 100_000 + ep)
        total, t = 0.0, 0
        while True:
            a = int(rng.integers(4)) if rng.random() < eps else int(rng.choice(np.flatnonzero(Q[s] == Q[s].max())))
            s2, r, term, trunc, _ = env.step(a)
            td = r + gamma * (0 if term else Q[s2].max()) - Q[s, a]
            Q[s, a] += alpha * td
            mon.log_step(td ** 2, v_estimate=Q[0].max())
            s, total, t = s2, total + r, t + 1
            if term or trunc:
                break
        mon.log_episode(total, t)
    return mon


monitors = [q_learning_run(seed) for seed in range(5)]
finals = [np.mean(m.episode_returns[-500:]) for m in monitors]
print("success rate, last 500 episodes, per seed:", [f"{f:.0%}" for f in finals])
print(f"mean ± std over seeds: {np.mean(finals):.0%} ± {np.std(finals):.0%}  (the optimal policy succeeds ≈ 74% — still learning)")
monitors[0].summary(last_n=500)
monitors[0].plot()`, out: `success rate, last 500 episodes, per seed: ['51%', '50%', '53%', '51%', '51%']
mean ± std over seeds: 51% ± 1%  (the optimal policy succeeds ≈ 74% — still learning)
Recent 500 episodes:
  Mean return:   0.51 ± 0.50
  Max return:    1.00
  Mean TD loss:  0.0054
  Mean V(s_0):   0.520` },
    { type:'figure', src:'assets/lessons/rl/charts/rl-w8-l4-1.webp', alt:'Chart: Episode Return (rolling mean) / Episode Length / TD Loss / V(s_0) Estimate', caption:'What you should see when you run the code above.' },
    { type:'tip', body:`Always run multiple seeds (at least 5) for RL experiments — single-seed results are unreliable due to high variance. Report mean ± std over seeds. Use deterministic evaluation (ε=0) separate from training. Reference thresholds: CartPole-v1 is considered solved at an average of 475 (it was 195 for the old v0), LunarLander at 200; on MuJoCo HalfCheetah, SAC typically reaches well over 10,000.` },
    { type:'exercise', title:`Report Results Like a Researcher`, body:`Ten seeds of an algorithm scored the returns below. Report the mean, the median, the interquartile mean (IQM — the mean of the middle 50%), and a 95% bootstrap confidence interval for the mean. Why do RL papers increasingly report IQM with intervals?`, hint:`Start from the lesson's code above — the solution reuses the same building blocks. Compare your printed results with the solution's.`, solution:`import numpy as np

scores = np.array([500, 487, 500, 132, 500, 455, 41, 500, 498, 476])
rng = np.random.default_rng(0)
q1, q3 = np.percentile(scores, [25, 75])
iqm = scores[(scores >= q1) & (scores <= q3)].mean()
boot = [rng.choice(scores, len(scores)).mean() for _ in range(10_000)]
lo, hi = np.percentile(boot, [2.5, 97.5])
print(f"mean {scores.mean():.1f} · median {np.median(scores):.1f} · IQM {iqm:.1f} · 95% CI for the mean [{lo:.1f}, {hi:.1f}]")
print("Two bad seeds pull the mean down a lot; IQM is robust, and the interval shows how uncertain 10 seeds are.")` },
    { type:'mistakes', lang:`python`, items:[{ title:`One seed`, wrong:`train once, report the score`, right:`≥ 5 seeds, mean ± CI (or IQM)`, why:`RL results vary wildly between seeds.` }, { title:`Evaluating with exploration on`, wrong:`report training returns with ε = 0.1`, right:`separate deterministic evaluation`, why:`Exploration noise hides the policy's skill.` }] },
    { type:'resources', items:[{ title:`Deep Reinforcement Learning that Matters`, url:`https://arxiv.org/abs/1709.06560`, kind:`Paper` }, { title:`Deep RL at the Edge of the Statistical Precipice (rliable)`, url:`https://arxiv.org/abs/2108.13264`, kind:`Paper` }] }
  ]};

L['rl-w8-l5'] = {
  colab: 'assets/notebooks/rl/week-8.ipynb', duration_mins: 25, sections: [
  { type:'text', body:`<h2>Capstone: Training a PPO Agent</h2><p>In this capstone, you'll train a PPO agent on a non-trivial Gymnasium environment, evaluate it systematically, and experiment with key hyperparameters. You'll implement the full PPO loop, log training metrics, and produce a learning curve.</p><h3>Project Options</h3><ol><li><strong>LunarLander-v3:</strong> Land a spacecraft. Dense reward, discrete actions. PPO usually needs around 1 million steps to average 200+.</li><li><strong>BipedalWalker-v3:</strong> Teach a 2D robot to walk. Continuous actions. Solvable in ~2M steps. Classic PPO benchmark.</li><li><strong>CartPole-v1:</strong> Balance a pole. The reference implementation below solves it in under 100K steps; then make it harder (randomised physics from lesson 2, observation noise).</li><li><strong>Custom Environment:</strong> Design a custom Gymnasium env (inventory management, scheduling, game) and train PPO on it.</li></ol>` },
  { type:'code', lang:'python', src:`# PPO from scratch — the complete, working loop (CartPole; change ENV_NAME for LunarLander-v3 and train ~1M steps)
import time
import gymnasium as gym
import matplotlib.pyplot as plt
import numpy as np
import torch
import torch.nn as nn
from torch.distributions import Categorical

ENV_NAME, TOTAL_STEPS = "CartPole-v1", 100_000
N_STEPS, N_EPOCHS, BATCH = 2048, 10, 64           # rollout length, passes over it, mini-batch size
GAMMA, LAM, CLIP, LR, VF_COEF, MAX_GRAD = 0.99, 0.95, 0.2, 3e-4, 0.5, 0.5
torch.manual_seed(0); np.random.seed(0)


class ActorCritic(nn.Module):
    def __init__(self, obs_dim, n_actions):
        super().__init__()
        self.pi = nn.Sequential(nn.Linear(obs_dim, 64), nn.Tanh(), nn.Linear(64, 64), nn.Tanh(), nn.Linear(64, n_actions))
        self.v = nn.Sequential(nn.Linear(obs_dim, 64), nn.Tanh(), nn.Linear(64, 64), nn.Tanh(), nn.Linear(64, 1))


env = gym.make(ENV_NAME)
model = ActorCritic(env.observation_space.shape[0], env.action_space.n)
optimizer = torch.optim.Adam(model.parameters(), lr=LR, eps=1e-5)
obs, _ = env.reset(seed=0)
episode_return, finished, curve, step, t0 = 0.0, [], [], 0, time.time()

while step < TOTAL_STEPS:
    # ── 1. collect a rollout with the CURRENT policy ──
    S, A, LOGP, R, V, DONE = [], [], [], [], [], []
    for _ in range(N_STEPS):
        x = torch.as_tensor(obs)
        with torch.no_grad():
            dist = Categorical(logits=model.pi(x)); action = dist.sample(); value = model.v(x).item()
        next_obs, reward, terminated, truncated, _ = env.step(int(action))
        episode_return += reward                               # what the agent actually scored
        if truncated and not terminated:                       # time limit: the future still has value,
            with torch.no_grad():                              # so bootstrap it into the training reward
                reward += GAMMA * model.v(torch.as_tensor(next_obs)).item()
        S.append(obs); A.append(int(action)); LOGP.append(dist.log_prob(action).item())
        R.append(reward); V.append(value); DONE.append(float(terminated or truncated))
        obs, step = next_obs, step + 1
        if terminated or truncated:
            finished.append(episode_return); episode_return = 0.0
            obs, _ = env.reset()

    # ── 2. GAE advantages and returns ──
    with torch.no_grad():
        last_value = model.v(torch.as_tensor(obs)).item()
    adv, gae = np.zeros(N_STEPS, dtype=np.float32), 0.0
    for t in reversed(range(N_STEPS)):
        next_value = last_value if t == N_STEPS - 1 else V[t + 1]
        delta = R[t] + GAMMA * next_value * (1 - DONE[t]) - V[t]
        gae = delta + GAMMA * LAM * (1 - DONE[t]) * gae
        adv[t] = gae
    returns = adv + np.array(V, dtype=np.float32)

    # ── 3. several epochs of clipped-objective updates on this rollout ──
    S_t, A_t = torch.as_tensor(np.array(S)), torch.as_tensor(A)
    LOGP_t, ADV_t, RET_t = torch.as_tensor(LOGP), torch.as_tensor(adv), torch.as_tensor(returns)
    for _ in range(N_EPOCHS):
        for idx in torch.randperm(N_STEPS).split(BATCH):
            dist = Categorical(logits=model.pi(S_t[idx]))
            ratio = (dist.log_prob(A_t[idx]) - LOGP_t[idx]).exp()
            a = (ADV_t[idx] - ADV_t[idx].mean()) / (ADV_t[idx].std() + 1e-8)
            policy_loss = -torch.min(ratio * a, ratio.clamp(1 - CLIP, 1 + CLIP) * a).mean()
            value_loss = ((model.v(S_t[idx]).squeeze(1) - RET_t[idx]) ** 2).mean()
            loss = policy_loss + VF_COEF * value_loss
            optimizer.zero_grad(); loss.backward()
            nn.utils.clip_grad_norm_(model.parameters(), MAX_GRAD); optimizer.step()

    curve.append((step, np.mean(finished[-20:])))
    if len(curve) % 8 == 0:
        print(f"step {step:>7,} | episodes {len(finished):>4} | mean return (last 20) {curve[-1][1]:6.1f}")

x, y = zip(*curve)
plt.figure(figsize=(7.5, 3.2))
plt.plot(x, y, color="#10263D"); plt.axhline(475, ls="--", color="#2E7A72", label="solved (475)")
plt.xlabel("environment steps"); plt.ylabel("mean return (last 20 episodes)"); plt.legend()
plt.title("PPO from scratch on CartPole-v1")
plt.tight_layout(); plt.show()`, out: `step  16,384 | episodes  323 | mean return (last 20)  205.2
step  32,768 | episodes  363 | mean return (last 20)  419.8
step  49,152 | episodes  396 | mean return (last 20)  500.0
step  65,536 | episodes  429 | mean return (last 20)  500.0
step  81,920 | episodes  461 | mean return (last 20)  500.0
step  98,304 | episodes  494 | mean return (last 20)  500.0` },
    { type:'figure', src:'assets/lessons/rl/charts/rl-w8-l5-0.webp', alt:'Chart: PPO from scratch on CartPole-v1', caption:'What you should see when you run the code above.' },
  { type:'exercise', title:`Hyperparameter Sensitivity Analysis`, body:`How sensitive is PPO to its clip range? Train Stable-Baselines3's PPO on CartPole-v1 with <code>clip_range</code> 0.05, 0.2 and 0.5, using 3 seeds each and 20,000 steps per run. Report the mean ± std of the deterministic evaluation return per setting. Then explain why you need several seeds before drawing any conclusion.`, hint:`Loop over settings and seeds; <code>PPO("MlpPolicy", env, clip_range=c, seed=s, device="cpu").learn(20_000)</code>, then <code>evaluate_policy</code> on a seeded evaluation environment. Keep every other hyperparameter at its default.`, solution:`import gymnasium as gym
import numpy as np
from stable_baselines3 import PPO
from stable_baselines3.common.evaluation import evaluate_policy

results = {}
for clip in (0.05, 0.2, 0.5):
    scores = []
    for seed in range(3):
        model = PPO("MlpPolicy", gym.make("CartPole-v1"), clip_range=clip, seed=seed, device="cpu", verbose=0)
        model.learn(total_timesteps=20_000)
        eval_env = gym.make("CartPole-v1"); eval_env.reset(seed=1_000 + seed)
        mean, _ = evaluate_policy(model, eval_env, n_eval_episodes=10, deterministic=True)
        scores.append(mean)
    results[clip] = scores
    print(f"clip_range {clip:<4}: {np.mean(scores):6.1f} ± {np.std(scores):5.1f}   per seed {[round(s) for s in scores]}")
print("Seeds can differ by hundreds on the same setting — one run per setting would be noise, not evidence.")` },
    { type:'mistakes', lang:`python`, items:[{ title:`Updating a different network than the one acting`, wrong:`agent = PPOAgent(...) inside the loop`, right:`one model collects data and is updated`, why:`The policy never improves otherwise.` }, { title:`Treating time limits as failures`, wrong:`done = terminated or truncated, V_next = 0`, right:`bootstrap V(s') when truncated`, why:`CartPole's 500-step cut-off is not a crash.` }] },
    { type:'resources', items:[{ title:`Stable-Baselines3 PPO`, url:`https://stable-baselines3.readthedocs.io/en/master/modules/ppo.html`, kind:`Docs` }, { title:`CleanRL PPO implementation`, url:`https://docs.cleanrl.dev/rl-algorithms/ppo/`, kind:`Code` }] }
  ]};

L['rl-w8-quiz'] = { duration_mins: 10, sections: [
  { type:'text', body:`<h2>Module 8 Quiz</h2><p>Test your understanding of AlphaZero, RL for robotics, recommendation systems, debugging RL agents, and PPO implementation.</p>` }
]};

Object.assign(window.DSA_LESSON_CONTENT || (window.DSA_LESSON_CONTENT = {}), L);
})();
