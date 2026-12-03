"""Teaching diagrams for the Reinforcement Learning portal course → assets/lessons/rl/diagrams/*.svg

    python tools/diagrams/rl_course.py

Same palette and helpers as the other course diagram scripts.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from python_course import (GOLD, GOLD_BG, MUTED, NAVY, NAVY_BG, RED, TEAL, TEAL_BG,  # noqa: E402
                           box, heading, line, path, svg, t)
from dl_course import circle, lines  # noqa: E402
from cv_course import rect  # noqa: E402
from genai_course import RED_BG, flow  # noqa: E402
from mlops_course import card  # noqa: E402

OUT = Path(__file__).resolve().parents[2] / "assets" / "lessons" / "rl" / "diagrams"


def node(x, y, label, r=22, fill=NAVY_BG, stroke=NAVY, size=12):
    return circle(x, y, r, fill, stroke) + t(x, y + size * 0.35, label, size, NAVY, 800)


def dot(x, y, r=7, fill=NAVY):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}"/>'


def agent_env():
    W, H = 760, 300
    b = heading(W, "The agent–environment loop", "every RL algorithm lives inside this cycle")
    b += card(80, 100, 200, 110, "Agent", "policy π(a|s)\nlearns from\n(s, a, r, s')", GOLD_BG, GOLD)
    b += card(480, 100, 200, 110, "Environment", "dynamics P(s'|s,a)\nreward R(s,a)", TEAL_BG, TEAL)
    b += path("M282,130 C380,90 380,90 478,130", NAVY, 2, True) + t(380, 92, "action aₜ", 13, NAVY, 800)
    b += path("M478,180 C380,230 380,230 282,180", NAVY, 2, True) + t(380, 238, "state sₜ₊₁, reward rₜ₊₁", 13, NAVY, 800)
    b += t(380, 280, "goal: maximise the return G = r₁ + γr₂ + γ²r₃ + …, not the next reward", 12, MUTED)
    return svg(W, H, b, "The agent takes an action; the environment returns the next state and a reward")


def mdp():
    W, H = 760, 300
    b = heading(W, "A Markov decision process", "states, actions, transition probabilities, rewards")
    b += node(120, 170, "s₀") + node(380, 170, "s₁") + node(640, 170, "goal", 28, GOLD_BG, GOLD, 11)
    b += path("M144,160 Q250,110 356,160", NAVY, 1.8, True) + t(250, 118, "right · p = 0.9", 11.5, NAVY, 700)
    b += path("M404,160 Q510,110 614,160", NAVY, 1.8, True) + t(510, 118, "right · p = 0.9 · r = +1", 11.5, NAVY, 700)
    b += path("M356,186 Q250,236 144,186", MUTED, 1.4, True) + t(250, 236, "slip · p = 0.1", 11, MUTED, 600)
    b += path("M100,190 C70,250 170,250 140,190", MUTED, 1.4, True) + t(120, 266, "stay", 11, MUTED, 600)
    b += t(380, 288, "Markov property: what happens next depends only on (s, a) — not on how you got here", 11.5, MUTED)
    return svg(W, H, b, "A three-state MDP with move and slip transition probabilities and a reward on reaching the goal")


def backup():
    W, H = 760, 320
    b = heading(W, "Backup diagrams", "how one value is computed from the values that follow it")
    # V^π
    b += circle(190, 92, 14, "white", NAVY) + t(190, 74, "V^π(s)", 12, NAVY, 800)
    for i, x in enumerate((130, 250)):
        b += line(190, 106, x, 158, NAVY, 1.4, False) + dot(x, 164)
        for j, x2 in enumerate((x - 30, x + 30)):
            b += line(x, 170, x2, 222, MUTED, 1.2, False) + circle(x2, 234, 11, "white", NAVY)
    b += t(190, 270, "average over π(a|s), then over P(s'|s,a)", 11, MUTED) + t(190, 290, "Bellman expectation equation", 12, NAVY, 800)
    # Q*
    b += circle(570, 92, 14, "white", NAVY) + t(570, 74, "V*(s)", 12, NAVY, 800)
    b += path("M520,140 Q570,120 620,140", GOLD, 2, False) + t(650, 136, "max", 12, GOLD, 800)
    for x in (510, 630):
        b += line(570, 106, x, 158, NAVY, 1.4, False) + dot(x, 164)
        for x2 in (x - 30, x + 30):
            b += line(x, 170, x2, 222, MUTED, 1.2, False) + circle(x2, 234, 11, "white", NAVY)
    b += t(570, 270, "MAX over actions, average over next states", 11, MUTED) + t(570, 290, "Bellman optimality equation", 12, NAVY, 800)
    b += t(380, 312, "open circles = states · filled dots = actions", 10.5, MUTED)
    return svg(W, H, b, "Backup diagrams for the Bellman expectation and optimality equations")


def gym_api():
    W, H = 760, 290
    b = heading(W, "The Gymnasium API in two calls", "the same interface for every environment")
    b += card(30, 84, 300, 150, "env.reset(seed=…)", "→ obs, info\n\nstart an episode;\nseed it for repeatable runs", NAVY_BG, NAVY, 11.5)
    b += card(370, 84, 360, 150, "env.step(action)", "→ obs, reward, terminated, truncated, info\n\nterminated: the task ended (goal, crash)\ntruncated: a time limit cut it short", GOLD_BG, GOLD, 11.5)
    b += t(380, 266, "don't treat truncated as terminal when bootstrapping — the future still had value", 11.5, RED, 700)
    return svg(W, H, b, "Gymnasium reset and step calls and the terminated versus truncated flags")


def policy_iteration():
    W, H = 760, 260
    b = heading(W, "Policy iteration", "evaluate, improve, repeat — until the policy stops changing")
    b += flow([("π₀", "random policy"), ("Evaluate", "solve for V^π\n(many sweeps)"), ("Improve", "π ← greedy(V^π)"), ("Stable?", "no → evaluate\nyes → π*")], 96, 50, 150, 30, 86, hi=(3,))
    b += path("M555,184 C555,230 245,230 245,184", TEAL, 1.6, True) + t(400, 244, "each loop gives a strictly better policy — few loops needed", 11.5, TEAL, 700)
    return svg(W, H, b, "Policy iteration alternates policy evaluation and greedy improvement until the policy is stable")


def gpi():
    W, H = 760, 300
    b = heading(W, "Generalised policy iteration", "two processes pull toward each other and meet at the optimum")
    b += line(140, 240, 620, 120, NAVY, 2, False) + t(640, 116, "V = V^π", 12.5, NAVY, 800, "start")
    b += line(140, 120, 620, 240, GOLD, 2, False) + t(640, 248, "π = greedy(V)", 12.5, GOLD, 800, "start")
    pts = [(160, 230), (230, 140), (300, 200), (340, 165), (365, 186), (375, 178)]
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
        b += line(x1, y1, x2, y2, TEAL, 1.6, True)
    b += dot(380, 180, 8, GOLD) + t(380, 210, "π*, V*", 13, NAVY, 800)
    b += t(380, 288, "policy iteration, value iteration, Q-learning, actor-critic — all are GPI", 11.5, MUTED)
    return svg(W, H, b, "Generalised policy iteration: evaluation and improvement alternate and converge to the optimal policy and value")


def mc_control():
    W, H = 760, 260
    b = heading(W, "Monte Carlo control", "play whole episodes, average the returns, act ε-greedily")
    b += flow([("Play", "an episode with\nε-greedy π"), ("Returns", "G after each\n(s, a)"), ("Average", "Q(s,a) ← mean of\nits returns"), ("Improve", "π ← ε-greedy(Q)")], 96, 50, 150, 30, 86, hi=(2,))
    b += t(380, 228, "no model, no bootstrapping — but you must wait for the episode to end", 11.5, MUTED)
    return svg(W, H, b, "Monte Carlo control loop: play an episode, compute returns, average into Q, act epsilon-greedily")


def dp_mc_td():
    W, H = 760, 330
    b = heading(W, "DP vs Monte Carlo vs TD", "what each method looks at to update one state")
    cols = [("DP", "all next states,\none step deep", "needs the model"), ("Monte Carlo", "one sampled path,\nto the end", "no model; waits"), ("TD(0)", "one sampled step,\nthen V(s')", "no model; online")]
    for i, (n, how, note) in enumerate(cols):
        x = 130 + i * 250
        b += circle(x, 92, 12, "white", NAVY)
        if i == 0:
            for dx in (-50, 0, 50):
                b += line(x, 104, x + dx, 150, NAVY, 1.3, False) + circle(x + dx, 160, 10, TEAL_BG, TEAL)
        elif i == 1:
            y = 104
            for k in range(3):
                b += line(x, y, x, y + 28, NAVY, 1.3, False) + circle(x, y + 38, 9, "white", NAVY)
                y += 38
            b += rect(x - 12, y - 2, 24, 14, NAVY, NAVY, 1, rx=2)
        else:
            b += line(x, 104, x, 150, NAVY, 1.3, False) + circle(x, 160, 10, TEAL_BG, TEAL)
        b += t(x, 270, n, 14, NAVY, 800) + lines(x, 290, how, 11, MUTED, 500, 14)
        b += t(x, 70, note, 11, GOLD if i else NAVY, 700)
    return svg(W, H, b, "Backups of dynamic programming, Monte Carlo and temporal-difference learning compared")


def cliff():
    W, H = 760, 300
    b = heading(W, "CliffWalking: two answers to the same problem", "Q-learning learns the edge; SARSA learns to stay away while exploring")
    x0, y0, c = 80, 80, 50
    for r in range(4):
        for col in range(12):
            fill = RED_BG if r == 3 and 0 < col < 11 else "white"
            b += rect(x0 + col * c, y0 + r * 40, c, 40, "#C9CED4", fill, 1)
    b += t(x0 + 25, y0 + 147, "S", 14, NAVY, 800) + t(x0 + 11 * c + 25, y0 + 147, "G", 14, NAVY, 800)
    b += t(x0 + 6 * c, y0 + 147, "the cliff: −100 and back to start", 12, RED, 700)
    b += path(f"M{x0 + 25},{y0 + 132} L{x0 + 25},{y0 + 100} L{x0 + 11 * c + 25},{y0 + 100} L{x0 + 11 * c + 25},{y0 + 132}", NAVY, 2.4, True)
    b += path(f"M{x0 + 25},{y0 + 132} L{x0 + 25},{y0 + 20} L{x0 + 11 * c + 25},{y0 + 20} L{x0 + 11 * c + 25},{y0 + 132}", TEAL, 2.4, True)
    b += t(x0 + 6 * c, y0 + 94, "Q-learning: shortest (13 steps) — falls in during ε-exploration", 11, NAVY, 700)
    b += t(x0 + 6 * c, y0 - 4, "SARSA: safer path (17 steps) — better return while exploring", 11, TEAL, 700)
    return svg(W, H, b, "CliffWalking grid with the optimal edge path learned by Q-learning and the safer path learned by SARSA")


def function_approx():
    W, H = 760, 290
    b = heading(W, "From tables to function approximation", "a network generalises to states it has never seen")
    b += card(40, 86, 280, 150, "Tabular Q", "one cell per (s, a)\nexact, but no sharing\nimpossible for pixels\nor continuous states")
    b += line(322, 160, 418, 160) + t(370, 150, "replace", 11, MUTED, 700)
    b += card(420, 86, 300, 150, "Q(s, a; θ)", "a network maps s → Q for every a\nsimilar states → similar values\nupdated by semi-gradient TD", GOLD_BG, GOLD)
    b += t(380, 270, "deadly triad: approximation + bootstrapping + off-policy can diverge — DQN's tricks tame it", 11.5, RED, 700)
    return svg(W, H, b, "Tabular Q-values replaced by a neural network that generalises across states")


def dqn_arch():
    W, H = 760, 280
    b = heading(W, "The Atari DQN network (Nature, 2015)", "pixels in, one Q-value per action out")
    b += flow([("Input", "4 stacked\n84×84 frames"), ("Conv 1", "32 × 8×8\nstride 4"), ("Conv 2", "64 × 4×4\nstride 2"), ("Conv 3", "64 × 3×3\nstride 1"), ("Dense", "512 units"), ("Output", "Q(s, a) for\n18 actions")],
              90, 22, 108, 13, 86, hi=(5,))
    b += t(380, 224, "frame stacking gives the network motion; the same network and hyperparameters were used for 49 games", 11, MUTED)
    return svg(W, H, b, "DQN architecture: stacked frames, three convolutional layers, a dense layer and one output per action")


def replay_target():
    W, H = 760, 300
    b = heading(W, "Experience replay + a target network", "the two tricks that made deep Q-learning stable")
    b += card(30, 90, 170, 110, "Environment", "(s, a, r, s', done)", TEAL_BG, TEAL)
    b += card(250, 90, 200, 110, "Replay buffer", "last 100k–1M steps\nrandom minibatches\n→ uncorrelated", NAVY_BG, NAVY)
    b += card(500, 70, 230, 80, "Online net Q(·; θ)", "updated every step", GOLD_BG, GOLD, 11)
    b += card(500, 170, 230, 80, "Target net Q(·; θ⁻)", "copied every C steps", NAVY_BG, NAVY, 11)
    b += line(202, 145, 248, 145) + line(452, 128, 498, 110) + line(452, 162, 498, 205)
    b += path("M615,150 L615,168", MUTED, 1.4, True) + t(668, 163, "copy", 10, MUTED, 700)
    b += t(380, 286, "y = r + γ · max Q(s', a'; θ⁻) — a target that doesn't move with every update", 12, NAVY, 700)
    return svg(W, H, b, "Transitions go into a replay buffer; minibatches train the online network against a slowly updated target network")


def dueling():
    W, H = 760, 280
    b = heading(W, "Dueling network head", "Q = V(s) + A(s, a) − mean A")
    b += card(30, 100, 160, 90, "Features", "shared layers", NAVY_BG, NAVY, 11)
    b += card(260, 70, 200, 70, "Value stream", "V(s): one number", TEAL_BG, TEAL, 11)
    b += card(260, 160, 200, 70, "Advantage stream", "A(s, a) per action", GOLD_BG, GOLD, 11)
    b += card(530, 100, 200, 90, "Combine", "Q(s, a) = V + A − mean(A)", NAVY_BG, NAVY, 11)
    b += line(192, 130, 258, 105) + line(192, 160, 258, 195) + line(462, 105, 528, 130) + line(462, 195, 528, 160)
    b += t(380, 262, "learns how good a state is even when the action barely matters", 11.5, MUTED)
    return svg(W, H, b, "Dueling DQN: shared features split into value and advantage streams that combine into Q-values")


def actor_critic():
    W, H = 760, 290
    b = heading(W, "Actor–critic", "the critic's TD error tells the actor how much better than expected an action was")
    b += card(40, 90, 200, 110, "Actor π(a|s; θ)", "chooses actions\n↑ log π(a|s) · δ", GOLD_BG, GOLD)
    b += card(520, 90, 200, 110, "Critic V(s; w)", "estimates value\nlearns by TD", TEAL_BG, TEAL)
    b += card(280, 90, 200, 110, "δ = r + γV(s') − V(s)", "the advantage\nestimate", NAVY_BG, NAVY, 11, 12.5)
    b += line(518, 145, 482, 145) + line(278, 145, 242, 145)
    b += t(380, 236, "A2C: synchronous batches from several envs · A3C: asynchronous workers · PPO adds a clipped update", 11, MUTED)
    return svg(W, H, b, "Actor-critic: the critic estimates values and its TD error weights the actor's policy-gradient update")


def ppo_clip():
    W, H = 760, 300
    b = heading(W, "PPO's clipped objective", "the gain stops once the probability ratio leaves [1 − ε, 1 + ε]")
    for i, (title, sign) in enumerate([("advantage A > 0", 1), ("advantage A < 0", -1)]):
        x0, y0, w, h = 80 + i * 360, 90, 260, 160
        b += line(x0, y0 + h / 2, x0 + w, y0 + h / 2, "#C9CED4", 1, False) + line(x0, y0, x0, y0 + h, "#C9CED4", 1, False)
        b += line(x0 + w * 0.4, y0, x0 + w * 0.4, y0 + h, "#C9CED4", 1, False) + line(x0 + w * 0.6, y0, x0 + w * 0.6, y0 + h, "#C9CED4", 1, False)
        if sign > 0:
            d = f"M{x0},{y0 + h * 0.8} L{x0 + w * 0.6},{y0 + h * 0.3} L{x0 + w},{y0 + h * 0.3}"
        else:
            d = f"M{x0},{y0 + h * 0.7} L{x0 + w * 0.4},{y0 + h * 0.7} L{x0 + w},{y0 + h * 0.95}"
        b += path(d, GOLD, 2.6, False)
        b += t(x0 + w / 2, y0 - 8, title, 12.5, NAVY, 800) + t(x0 + w * 0.4, y0 + h + 16, "1−ε", 10.5, MUTED) + t(x0 + w * 0.6, y0 + h + 16, "1+ε", 10.5, MUTED)
        b += t(x0 + w + 6, y0 + h / 2 + 4, "ratio", 10.5, MUTED, 600, "start")
    b += t(380, 292, "flat = no gradient: the update cannot push the new policy far from the one that collected the data", 11, MUTED)
    return svg(W, H, b, "PPO clipped surrogate objective as a function of the probability ratio for positive and negative advantages")


def trust_region():
    W, H = 760, 280
    b = heading(W, "TRPO's trust region", "maximise the improvement, but stay inside a KL ball around the old policy")
    b += f'<ellipse cx="300" cy="170" rx="150" ry="80" fill="{TEAL_BG}" stroke="{TEAL}" stroke-width="1.6"/>'
    b += dot(300, 170, 7) + t(300, 196, "π_old", 12, NAVY, 800)
    b += line(306, 166, 420, 120, GOLD, 2.4, True) + t(430, 116, "natural-gradient step (KL = δ)", 12, NAVY, 700, "start")
    b += line(306, 172, 520, 200, RED, 1.8, True) + t(530, 206, "plain step: may leave the region", 12, RED, 700, "start")
    b += t(380, 270, "PPO approximates this constraint with clipping — first-order only, far simpler", 11.5, MUTED)
    return svg(W, H, b, "A trust region around the old policy; the natural-gradient step stays on its boundary while a plain step may leave it")


def sac():
    W, H = 760, 290
    b = heading(W, "Soft Actor-Critic", "maximise reward AND entropy, learn off-policy from a replay buffer")
    b += card(30, 90, 170, 110, "Replay buffer", "off-policy:\nreuse old data", NAVY_BG, NAVY)
    b += card(250, 70, 220, 80, "Twin critics Q₁, Q₂", "use min(Q₁, Q₂)", TEAL_BG, TEAL, 11)
    b += card(250, 170, 220, 80, "Gaussian actor", "tanh-squashed actions", GOLD_BG, GOLD, 11)
    b += card(530, 110, 200, 90, "Temperature α", "auto-tuned to a\ntarget entropy", NAVY_BG, NAVY, 11)
    b += line(202, 130, 248, 110) + line(202, 160, 248, 205) + line(472, 205, 528, 170)
    b += t(380, 278, "objective: E[ Σ r + α · H(π(·|s)) ] — exploration is built into the goal", 12, NAVY, 700)
    return svg(W, H, b, "SAC components: replay buffer, twin critics, a Gaussian actor and an automatically tuned entropy temperature")


def ctde():
    W, H = 760, 300
    b = heading(W, "Centralised training, decentralised execution", "a critic that sees everything — actors that see only their own view")
    b += card(260, 76, 240, 70, "Centralised critic", "all observations + actions", GOLD_BG, GOLD, 11)
    for i in range(3):
        x = 70 + i * 230
        b += card(x, 176, 160, 76, f"Agent {i + 1} actor", "local obs → action", NAVY_BG, NAVY, 11)
        b += line(x + 80, 174, 380, 148, MUTED, 1.2, True)
    b += t(380, 284, "training: the critic stabilises learning · deployment: only the actors run, no communication needed", 11, MUTED)
    return svg(W, H, b, "Centralised training with a shared critic and decentralised execution with local actors")


def hrl():
    W, H = 760, 280
    b = heading(W, "Hierarchical RL", "a manager sets subgoals at a slow timescale; a worker reaches them")
    b += card(270, 76, 220, 76, "Manager", "every c steps: subgoal g", GOLD_BG, GOLD, 11)
    b += card(270, 182, 220, 76, "Worker", "every step: action a", NAVY_BG, NAVY, 11)
    b += line(380, 154, 380, 180) + t(400, 172, "g", 12, NAVY, 800, "start")
    b += t(600, 120, "rewarded by the task", 11, GOLD, 700) + t(610, 222, "rewarded for getting closer to g", 11, NAVY, 700)
    return svg(W, H, b, "Hierarchical RL with a manager choosing subgoals and a worker choosing primitive actions")


def rlhf():
    W, H = 760, 300
    b = heading(W, "RLHF — and the DPO shortcut", "learning what people prefer, then optimising for it")
    b += flow([("SFT", "fine-tune on good\nexample answers"), ("Preferences", "humans pick the\nbetter of two"), ("Reward model", "Bradley–Terry:\nchosen > rejected"), ("RL (PPO)", "maximise reward\n− β·KL to SFT")],
              90, 40, 150, 34, 96, hi=(2,))
    b += path("M265,190 C265,250 585,250 585,190", TEAL, 1.6, True) + t(425, 262, "DPO: train the policy directly on the preference pairs — no reward model, no RL loop", 11.5, TEAL, 700)
    return svg(W, H, b, "RLHF pipeline from supervised fine-tuning to preferences, reward model and PPO, with DPO as a shortcut")


def mcts():
    W, H = 760, 280
    b = heading(W, "Monte Carlo Tree Search — four steps per simulation", "AlphaZero swaps the random rollout for a neural network's value")
    b += flow([("Select", "follow the best\nUCB child down"), ("Expand", "add a new\nchild node"), ("Evaluate", "random rollout\n(AlphaZero: v(s))"), ("Backup", "update N and W\nalong the path")], 92, 50, 150, 30, 86, hi=(2,))
    b += t(380, 226, "after many simulations, play the most-visited move", 12, NAVY, 700)
    return svg(W, H, b, "Monte Carlo Tree Search: selection, expansion, evaluation and backup")


def sim_to_real():
    W, H = 760, 280
    b = heading(W, "Sim-to-real with domain randomisation", "train on many slightly different worlds so the real one is just another")
    for i, (m, l) in enumerate([("mass ×0.8", "friction ×1.2"), ("mass ×1.1", "friction ×0.7"), ("mass ×1.3", "delay +20 ms")]):
        b += card(30 + i * 150, 86, 136, 100, f"sim #{i + 1}", f"{m}\n{l}", TEAL_BG, TEAL, 10.5)
    b += line(482, 136, 528, 136)
    b += card(530, 86, 200, 100, "Real robot", "one more variation\nthe policy has\nalready seen", GOLD_BG, GOLD, 11)
    b += t(380, 236, "also: privileged teacher → student distillation, then careful fine-tuning on hardware", 11.5, MUTED)
    return svg(W, H, b, "Policies trained on many randomised simulations transfer to a real robot")


DIAGRAMS = {
    "agent-env": agent_env, "mdp": mdp, "backup": backup, "gym-api": gym_api, "policy-iteration": policy_iteration,
    "gpi": gpi, "mc-control": mc_control, "dp-mc-td": dp_mc_td, "cliff": cliff, "function-approx": function_approx,
    "dqn-arch": dqn_arch, "replay-target": replay_target, "dueling": dueling, "actor-critic": actor_critic,
    "ppo-clip": ppo_clip, "trust-region": trust_region, "sac": sac, "ctde": ctde, "hrl": hrl, "rlhf": rlhf,
    "mcts": mcts, "sim-to-real": sim_to_real,
}

if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for name, fn in DIAGRAMS.items():
        (OUT / f"{name}.svg").write_text(fn(), encoding="utf-8")
    print(f"{len(DIAGRAMS)} diagrams -> {OUT}")
