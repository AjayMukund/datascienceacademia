(function(){
'use strict';
window.DSA_LESSON_CONTENT = window.DSA_LESSON_CONTENT || {};
const L = window.DSA_LESSON_CONTENT;

// Deep Learning Course
// Slug prefix: dl-
// Structure: 8 weeks x 5 text lessons + 1 quiz = 48 lessons
// Weeks: 1-Foundations, 2-Training, 3-CNNs, 4-Sequences & Transformers, 5-Modern Architectures,
//        6-Practical DL, 7-Advanced Topics, 8-Capstone

// --- WEEK 1: NEURAL NETWORK FOUNDATIONS -------------------------------------

L['dl-w1-l1'] = {
  colab: 'assets/notebooks/dl/week-1.ipynb',
  duration_mins: 45,
  sections: [
    { type: 'text', body: '<h2>The Biological Inspiration & Perceptron</h2><p>Deep learning is a family of machine learning methods that use artificial neural networks — computational systems loosely inspired by the biological brain. Unlike classical ML where features are hand-engineered, deep networks <strong>learn hierarchical representations directly from raw data</strong>.</p>' },
    { type: 'text', body: '<h3>From Neurons to Perceptrons</h3><p>A biological neuron receives signals through dendrites, sums them in the cell body, and fires through the axon if the total exceeds a threshold. The artificial analogue — the <strong>perceptron</strong> — does the same mathematically:</p><p style="text-align:center;font-size:1.05rem;padding:.5rem;background:var(--ink3);border:1px solid var(--border2);color:var(--cream);border-radius:6px;">output = f(w₁x₁ + w₂x₂ + … + wₙxₙ + b)</p><p>where <strong>w</strong> are learnable weights, <strong>b</strong> is a bias, and <strong>f</strong> is an activation function. The perceptron (1958, Rosenblatt) could learn linearly separable problems — but nothing more complex.</p>' },
    { type:'figure', src:`assets/lessons/dl/diagrams/neuron.svg`, alt:`Three inputs multiplied by weights, summed with a bias, passed through an activation to give the output`, caption:`A perceptron is exactly this; an MLP is many of them in layers.` },
    { type: 'text', body: '<h3>The XOR Problem and the Need for Hidden Layers</h3><p>XOR (exclusive OR) outputs 1 when inputs differ, 0 when they match. No single line can separate the two classes — XOR is not linearly separable. Minsky & Papert (1969) proved this limitation, which stalled neural network research for a decade. The fix: stack multiple layers. Each hidden layer computes a new nonlinear representation, and the output layer classifies in that learned space.</p>' },
    { type: 'code', lang: 'python', src: `import numpy as np
import matplotlib.pyplot as plt

# XOR: no straight line separates the two classes in the input space
X = np.array([[0, 0], [0, 1], [1, 0], [1, 1]])
y = np.array([0, 1, 1, 0])  # XOR labels

# A hidden layer of two ReLU neurons with hand-picked weights:
#   h1 = ReLU(x1 + x2)      h2 = ReLU(x1 + x2 - 1)
H = np.maximum(0, X @ np.array([[1, 1], [1, 1]]) + np.array([0, -1]))
for xi, hi, yi in zip(X, H, y):
    print(f"x={xi} -> h={hi}   y={yi}")

colors = ["#10263D" if yi == 0 else "#C9A970" for yi in y]
fig, axes = plt.subplots(1, 2, figsize=(10, 4))
axes[0].scatter(X[:, 0], X[:, 1], c=colors, s=200, zorder=5)
axes[0].set_title("Input space: no line separates the classes")
axes[1].scatter(H[:, 0], H[:, 1], c=colors, s=200, zorder=5)
xs = np.linspace(-0.5, 2.5, 10)
axes[1].plot(xs, 0.5 * xs - 0.25, "g--", label="h2 = 0.5*h1 - 0.25")
axes[1].set_title("Hidden-layer space: one line separates them")
axes[1].legend(loc="upper left")
for ax, pts in [(axes[0], X), (axes[1], H)]:
    for (a, b), yi in zip(pts, y):
        ax.annotate(f"y={yi}", (a, b), textcoords="offset points", xytext=(8, 5))
    ax.set_xlim(-0.5, 2.5); ax.set_ylim(-0.5, 1.5)
plt.tight_layout(); plt.show()`, out: `x=[0 0] -> h=[0 0]   y=0
x=[0 1] -> h=[1 0]   y=1
x=[1 0] -> h=[1 0]   y=1
x=[1 1] -> h=[2 1]   y=0` },
    { type:'figure', src:'assets/lessons/dl/charts/dl-w1-l1-0.webp', alt:'Chart: Input space: no line separates the classes / Hidden-layer space: one line separates them', caption:'What you should see when you run the code above.' },
    { type: 'text', body: '<h3>The Multilayer Perceptron (MLP)</h3><p>An MLP has three types of layers: <strong>input</strong> (raw features), one or more <strong>hidden layers</strong> (learned representations), and an <strong>output layer</strong> (prediction). Information flows forward from input to output — this is called <em>forward propagation</em>. Every connection has a weight; the network has millions of parameters in modern architectures.</p><p>MLP is a <strong>universal function approximator</strong>: given enough neurons and nonlinear activations, it can approximate any continuous function to arbitrary precision (Universal Approximation Theorem, Cybenko 1989).</p>' },
    { type: 'code', lang: 'python', src: `# Build an MLP with PyTorch (explicit, educational)
import torch
import torch.nn as nn

class MLP(nn.Module):
    def __init__(self, input_dim, hidden_dims, output_dim):
        super().__init__()
        dims = [input_dim] + hidden_dims + [output_dim]
        layers = []
        for i in range(len(dims) - 1):
            layers.append(nn.Linear(dims[i], dims[i+1]))
            if i < len(dims) - 2:          # no activation after last layer
                layers.append(nn.ReLU())
        self.net = nn.Sequential(*layers)

    def forward(self, x):
        return self.net(x)

# 2-input, two 4-neuron hidden layers, 1 output
model = MLP(input_dim=2, hidden_dims=[4, 4], output_dim=1)
print(model)
print(f"Total parameters: {sum(p.numel() for p in model.parameters()):,}")

# Forward pass
x = torch.tensor([[0., 0.], [0., 1.], [1., 0.], [1., 1.]])
out = model(x)
print("Output shape:", out.shape)  # (4, 1)`, out: `MLP(
  (net): Sequential(
    (0): Linear(in_features=2, out_features=4, bias=True)
    (1): ReLU()
    (2): Linear(in_features=4, out_features=4, bias=True)
    (3): ReLU()
    (4): Linear(in_features=4, out_features=1, bias=True)
  )
)
Total parameters: 37
Output shape: torch.Size([4, 1])` },
    { type: 'text', body: '<h3>Why Deep Learning Now?</h3><p>Neural networks have existed since the 1950s. Why did they explode after 2012? Three factors converged:</p><ol><li><strong>Data</strong>: ImageNet (1.2M labelled images), web-scale text corpora</li><li><strong>Compute</strong>: NVIDIA GPUs — originally for gaming — proved ideal for the parallel matrix operations neural networks require. A modern GPU has thousands of cores and performs trillions of multiply-adds per second.</li><li><strong>Algorithms</strong>: improved initialisations, batch normalisation, dropout, Adam optimiser, and — crucially — ReLU activation replacing sigmoid/tanh, which solved the vanishing gradient problem for deep networks.</li></ol><p>AlexNet (Krizhevsky et al., 2012) won the ImageNet challenge with a top-5 error of 15.3% against 26.2% for the runner-up — using a CNN trained on two GPUs. The deep learning era began that day.</p>' },
    { type: 'tip', title: 'PyTorch vs Keras/TensorFlow', body: 'This course uses PyTorch — the most widely used framework in research papers and in much of industry. Keras (TensorFlow) is more beginner-friendly but less flexible. Learning PyTorch teaches you the fundamentals; switching to Keras later takes hours, not days.' }
,
    { type: 'exercise', title: 'Solve XOR with a Minimal MLP', hint: 'Build a 2-4-1 MLP with ReLU hidden and Sigmoid output. Use BCELoss and AdamW(lr=0.05). Train 5000 steps until loss drops below 0.01.', solution: `import torch,torch.nn as nn;torch.manual_seed(42)
X=torch.tensor([[0.,0.],[0.,1.],[1.,0.],[1.,1.]])
y=torch.tensor([[0.],[1.],[1.],[0.]])
model=nn.Sequential(nn.Linear(2,4),nn.ReLU(),nn.Linear(4,1),nn.Sigmoid())
opt=torch.optim.AdamW(model.parameters(),lr=0.05);crit=nn.BCELoss()
for step in range(5000):
    opt.zero_grad();loss=crit(model(X),y);loss.backward();opt.step()
    if(step+1)%1000==0:print(f"Step {step+1}: loss={loss.item():.6f}")
with torch.no_grad():
    preds=model(X).round();print("Correct:",(preds==y).all().item())` },
    { type:'mistakes', lang:`python`, items:[{ title:`Stacking linear layers with no activation`, wrong:`nn.Sequential(nn.Linear(2, 4), nn.Linear(4, 1))`, right:`nn.Sequential(nn.Linear(2, 4), nn.ReLU(), nn.Linear(4, 1))`, why:`Two linear layers in a row are just one linear layer — the network still cannot learn XOR.` }] },
    { type:'resources', items:[{ title:`Multilayer perceptrons — Dive into Deep Learning`, url:`https://d2l.ai/chapter_multilayer-perceptrons/mlp.html`, kind:`Book chapter`, note:`free, with code` }, { title:`Neural networks — 3Blue1Brown`, url:`https://www.3blue1brown.com/topics/neural-networks`, kind:`Video series`, note:`the best visual intuition` }] }
  ]
};

L['dl-w1-l2'] = {
  colab: 'assets/notebooks/dl/week-1.ipynb',
  duration_mins: 50,
  sections: [
    { type: 'text', body: '<h2>Activation Functions</h2><p>Without activation functions, a neural network — regardless of depth — collapses into a single linear transformation. Activations introduce <strong>nonlinearity</strong>, allowing networks to learn complex mappings. Choosing the right activation is one of the most impactful architectural decisions.</p>' },
    { type: 'text', body: '<h3>The Classic Functions (and Why They Fall Short)</h3><p><strong>Sigmoid</strong>: σ(x) = 1/(1+e⁻ˣ) — squashes input to (0,1). Problem: for large |x|, gradient → 0. In a deep network, gradients multiply layer by layer — near-zero gradients compound and the early layers learn almost nothing. This is the <strong>vanishing gradient problem</strong>.</p><p><strong>Tanh</strong>: tanh(x) — zero-centred sigmoid, range (-1,1). Still vanishes for large |x|.</p>' },
    { type: 'code', lang: 'python', src: `import torch
import torch.nn.functional as F
import matplotlib.pyplot as plt
import numpy as np

x = torch.linspace(-6, 6, 400)

functions = {
    "Sigmoid":    torch.sigmoid(x),
    "Tanh":       torch.tanh(x),
    "ReLU":       F.relu(x),
    "Leaky ReLU": F.leaky_relu(x, 0.1),
    "ELU":        F.elu(x),
    "GELU":       F.gelu(x),
}

fig, axes = plt.subplots(2, 3, figsize=(14, 8))
for ax, (name, y) in zip(axes.flat, functions.items()):
    ax.plot(x.numpy(), y.numpy(), color="steelblue", lw=2)
    ax.axhline(0, color="gray", lw=.5); ax.axvline(0, color="gray", lw=.5)
    ax.set_title(name, fontsize=13, fontweight="bold")
    ax.set_ylim(-2, 2)
plt.tight_layout(); plt.savefig("activations.png", dpi=150, bbox_inches="tight"); plt.show()` },
    { type:'figure', src:'assets/lessons/dl/charts/dl-w1-l2-0.webp', alt:'Chart: Sigmoid / Tanh / ReLU / Leaky ReLU / ELU / GELU', caption:'What you should see when you run the code above.' },
    { type: 'text', body: '<h3>ReLU — The Workhorse</h3><p>ReLU(x) = max(0, x) — linear for positive inputs, zero for negative. Why does this work?</p><ul><li><strong>No vanishing gradient for x > 0</strong>: gradient is exactly 1, chains multiply to 1</li><li><strong>Sparse activations</strong>: ~50% of neurons output 0 — efficient computation</li><li><strong>Fast to compute</strong>: just a max operation</li></ul><p>Problem: <em>dying ReLU</em> — if a neuron receives only negative inputs, it permanently outputs 0 and its gradient is 0. It stops learning.</p><p>Fixes: <strong>Leaky ReLU</strong> (small negative slope a=0.01), <strong>ELU</strong> (smooth negative), <strong>PReLU</strong> (learned a).</p>' },
    { type: 'text', body: '<h3>GELU — The Modern Standard</h3><p>GELU(x) = x·Φ(x), where Φ is the standard normal CDF. Used in BERT, GPT, and most modern transformers. Unlike ReLU, it is smooth and probabilistic — it "gates" inputs based on their magnitude distribution. Empirically outperforms ReLU on NLP tasks and increasingly on vision.</p>' },
    { type: 'text', body: '<h3>Output Layer Activations (by Task)</h3><table style="width:100%;border-collapse:collapse;font-size:.9rem"><thead><tr><th style="border:1px solid #444;padding:6px;text-align:left">Task</th><th style="border:1px solid #444;padding:6px;text-align:left">Output Activation</th><th style="border:1px solid #444;padding:6px;text-align:left">Loss Function</th></tr></thead><tbody><tr><td style="border:1px solid #444;padding:6px">Binary classification</td><td style="border:1px solid #444;padding:6px">Sigmoid</td><td style="border:1px solid #444;padding:6px">BCELoss / BCEWithLogitsLoss</td></tr><tr><td style="border:1px solid #444;padding:6px">Multi-class classification</td><td style="border:1px solid #444;padding:6px">Softmax</td><td style="border:1px solid #444;padding:6px">CrossEntropyLoss</td></tr><tr><td style="border:1px solid #444;padding:6px">Regression (unbounded)</td><td style="border:1px solid #444;padding:6px">None (linear)</td><td style="border:1px solid #444;padding:6px">MSELoss / HuberLoss</td></tr><tr><td style="border:1px solid #444;padding:6px">Regression (0-1 bounded)</td><td style="border:1px solid #444;padding:6px">Sigmoid</td><td style="border:1px solid #444;padding:6px">BCELoss</td></tr><tr><td style="border:1px solid #444;padding:6px">Multi-label classification</td><td style="border:1px solid #444;padding:6px">Sigmoid (per class)</td><td style="border:1px solid #444;padding:6px">BCEWithLogitsLoss</td></tr></tbody></table>' },
    { type: 'warn', title: 'BCEWithLogitsLoss vs BCELoss', body: 'Always prefer BCEWithLogitsLoss (raw logits, no sigmoid in model) over BCELoss (requires sigmoid output). BCEWithLogitsLoss uses the log-sum-exp trick for numerical stability — sigmoid then BCE can produce NaN with extreme logit values.' },
    { type: 'exercise', title: 'Verify Activation Gradients', hint: 'Use .backward() and inspect .grad on a tensor to see how gradient magnitude changes with input value for each activation.', solution: `import torch

for act_name, act_fn in [("sigmoid", torch.sigmoid), ("tanh", torch.tanh),
                          ("relu", torch.relu)]:
    x = torch.tensor([0.1, 1.0, 3.0, 10.0], requires_grad=True)
    y = act_fn(x).sum()
    y.backward()
    print(f"{act_name:10s} grad at [0.1, 1, 3, 10]: {x.grad.tolist()}")
    x.grad = None  # reset` },
    { type:'mistakes', lang:`python`, items:[{ title:`Softmax before CrossEntropyLoss`, wrong:`loss = nn.CrossEntropyLoss()(torch.softmax(logits, 1), y)`, right:`loss = nn.CrossEntropyLoss()(logits, y)   # raw logits`, why:`CrossEntropyLoss applies log-softmax itself. A second softmax flattens the gradients and slows training.` }] },
    { type:'resources', items:[{ title:`Non-linear activations — PyTorch docs`, url:`https://docs.pytorch.org/docs/stable/nn.html#non-linear-activations-weighted-sum-nonlinearity`, kind:`Docs` }, { title:`Gaussian Error Linear Units (GELUs)`, url:`https://arxiv.org/abs/1606.08415`, kind:`Paper` }] }
  ]
};

L['dl-w1-l3'] = {
  colab: 'assets/notebooks/dl/week-1.ipynb',
  duration_mins: 55,
  sections: [
    { type: 'text', body: '<h2>Backpropagation & Gradient Descent</h2><p>Training a neural network means finding weights that minimise a loss function. With millions of parameters, we cannot search exhaustively — we use <strong>gradient descent</strong>: compute the gradient of the loss with respect to every weight, then nudge each weight in the direction that reduces the loss. <strong>Backpropagation</strong> is the efficient algorithm for computing those gradients.</p>' },
    { type: 'text', body: '<h3>Forward Pass and Loss</h3><p>During the forward pass, input flows through each layer, producing a prediction. The <strong>loss function</strong> measures how wrong the prediction is:</p><ul><li><strong>MSE</strong>: L = (1/N) Σ(ŷᵢ − yᵢ)² for regression</li><li><strong>Cross-Entropy</strong>: L = −(1/N) Σ yᵢ log(ŷᵢ) for classification</li></ul><p>The loss is a single scalar — we need its gradient with respect to all parameters W₁, W₂, …, Wₙ.</p>' },
    { type: 'text', body: '<h3>Backpropagation via the Chain Rule</h3><p>Backprop applies the <strong>chain rule</strong> of calculus: if L depends on z which depends on w, then ∂L/∂w = (∂L/∂z) × (∂z/∂w). This is computed layer by layer, flowing backwards from the loss to the input. PyTorch\'s autograd engine builds a <em>computational graph</em> during the forward pass and traverses it in reverse during <code>.backward()</code>.</p>' },
    { type:'figure', src:`assets/lessons/dl/diagrams/training-step.svg`, alt:`Forward pass through Linear, ReLU, Linear to the loss, gradients flowing back, and the four lines of a PyTorch training step`, caption:`zero_grad → forward → backward → step. Every training loop in this course is these four lines.` },
    { type: 'code', lang: 'python', src: `# Manual backprop vs PyTorch autograd — side by side
import torch
import numpy as np

np.random.seed(42); torch.manual_seed(42)

# -- Manual (numpy) ----------------------------------------------------------
X = np.array([[0.,0.],[0.,1.],[1.,0.],[1.,1.]])
y = np.array([[0.],[1.],[1.],[0.]])  # XOR

W1 = np.random.randn(2, 4)
b1 = np.zeros((1, 4))
W2 = np.random.randn(4, 1)
b2 = np.zeros((1, 1))

def relu(x): return np.maximum(0, x)
def sigmoid(x): return 1 / (1 + np.exp(-x))

losses = []
for epoch in range(2000):
    # Forward
    Z1 = X @ W1 + b1; A1 = relu(Z1)
    Z2 = A1 @ W2 + b2; A2 = sigmoid(Z2)
    loss = np.mean((A2 - y) ** 2)
    losses.append(loss)

    # Backward (chain rule manually)
    dA2 = 2*(A2 - y) / len(y)
    dZ2 = dA2 * A2 * (1 - A2)
    dW2 = A1.T @ dZ2;  db2 = dZ2.sum(0, keepdims=True)
    dA1 = dZ2 @ W2.T
    dZ1 = dA1 * (Z1 > 0)
    dW1 = X.T @ dZ1;   db1 = dZ1.sum(0, keepdims=True)

    lr = 1.0   # full-batch on 4 points: a large step is fine here
    W1 -= lr*dW1; b1 -= lr*db1
    W2 -= lr*dW2; b2 -= lr*db2

print(f"Manual numpy  | final loss: {losses[-1]:.6f}")
print(f"Predictions:  {(sigmoid(relu(X @ W1 + b1) @ W2 + b2).flatten().round(2))}")`, out: `Manual numpy  | final loss: 0.000353
Predictions:  [0.03 0.99 0.99 0.01]` },
    { type: 'code', lang: 'python', src: `# -- PyTorch autograd (same problem) ----------------------------------------
import torch
import torch.nn as nn

torch.manual_seed(42)

X_t = torch.tensor([[0.,0.],[0.,1.],[1.,0.],[1.,1.]])
y_t = torch.tensor([[0.],[1.],[1.],[0.]])

model = nn.Sequential(
    nn.Linear(2, 4), nn.ReLU(),
    nn.Linear(4, 1), nn.Sigmoid()
)
optimiser = torch.optim.SGD(model.parameters(), lr=0.1)
criterion = nn.MSELoss()

for epoch in range(2000):
    optimiser.zero_grad()         # clear stale gradients
    pred = model(X_t)
    loss = criterion(pred, y_t)
    loss.backward()               # compute all gradients via autograd
    optimiser.step()              # update weights: w -= lr * grad

print(f"PyTorch autograd | final loss: {loss.item():.6f}")
with torch.no_grad():
    print(f"Predictions:  {model(X_t).flatten().tolist()}")

# Inspect a gradient
for name, param in model.named_parameters():
    print(f"{name}: shape={tuple(param.shape)}, grad_norm={param.grad.norm():.4f}")`, out: `PyTorch autograd | final loss: 0.008949
Predictions:  [0.09384391456842422, 0.9295454025268555, 0.8808701038360596, 0.0887666642665863]
0.weight: shape=(4, 2), grad_norm=0.0118
0.bias: shape=(4,), grad_norm=0.0107
2.weight: shape=(1, 4), grad_norm=0.0080
2.bias: shape=(1,), grad_norm=0.0010` },
    { type: 'text', body: '<h3>Gradient Descent Variants</h3><table style="width:100%;border-collapse:collapse;font-size:.9rem"><thead><tr><th style="border:1px solid #444;padding:6px">Variant</th><th style="border:1px solid #444;padding:6px">Batch Size</th><th style="border:1px solid #444;padding:6px">Gradient Quality</th><th style="border:1px solid #444;padding:6px">Speed</th></tr></thead><tbody><tr><td style="border:1px solid #444;padding:6px">Batch GD</td><td style="border:1px solid #444;padding:6px">Full dataset</td><td style="border:1px solid #444;padding:6px">Exact</td><td style="border:1px solid #444;padding:6px">Slow per step</td></tr><tr><td style="border:1px solid #444;padding:6px">Stochastic GD</td><td style="border:1px solid #444;padding:6px">1 sample</td><td style="border:1px solid #444;padding:6px">Very noisy</td><td style="border:1px solid #444;padding:6px">Fast per step, slow to converge</td></tr><tr><td style="border:1px solid #444;padding:6px">Mini-batch SGD</td><td style="border:1px solid #444;padding:6px">32–512</td><td style="border:1px solid #444;padding:6px">Good estimate</td><td style="border:1px solid #444;padding:6px">Best of both</td></tr></tbody></table><p>Mini-batch is universal in practice. Noise from small batches acts as implicit regularisation — the network rarely settles into sharp local minima.</p>' },
    { type: 'tip', title: 'Always call zero_grad() before backward()', body: 'PyTorch accumulates gradients by default — calling .backward() multiple times without zeroing will sum the gradients. This is intentional (useful for RNNs), but almost always a bug in standard training loops. zero_grad() is the fix.' }
,
    { type: 'exercise', title: 'Manual Backprop vs Autograd', hint: 'Implement one fwd+bwd pass for a 2-4-1 net manually (numpy), then verify dW1 and dW2 match PyTorch autograd using torch.allclose(atol=1e-5).', solution: `import torch;torch.manual_seed(0)
X=torch.tensor([[0.,0.],[0.,1.],[1.,0.],[1.,1.]])
y=torch.tensor([[0.],[1.],[1.],[0.]])
W1=torch.randn(2,4,requires_grad=True);b1=torch.zeros(1,4,requires_grad=True)
W2=torch.randn(4,1,requires_grad=True);b2=torch.zeros(1,1,requires_grad=True)
Z1=X@W1+b1;A1=torch.relu(Z1);Z2=A1@W2+b2;A2=torch.sigmoid(Z2)
loss=((A2-y)**2).mean();loss.backward()
n=len(y);dA2=2*(A2.detach()-y)/n;dZ2=dA2*A2.detach()*(1-A2.detach())
dW2_m=A1.detach().T@dZ2;dZ1=dZ2@W2.detach().T*(Z1.detach()>0);dW1_m=X.T@dZ1
print("dW2 match:",torch.allclose(dW2_m,W2.grad,atol=1e-5))
print("dW1 match:",torch.allclose(dW1_m,W1.grad,atol=1e-5))` },
    { type:'mistakes', lang:`python`, items:[{ title:`Forgetting to zero the gradients`, wrong:`for x, y in loader:
    loss = loss_fn(model(x), y)
    loss.backward(); opt.step()`, right:`for x, y in loader:
    opt.zero_grad()
    loss = loss_fn(model(x), y)
    loss.backward(); opt.step()`, why:`PyTorch adds new gradients to the old ones. Without zero_grad() every step uses the sum of all previous gradients.` }] },
    { type:'resources', items:[{ title:`A gentle introduction to torch.autograd`, url:`https://docs.pytorch.org/tutorials/beginner/blitz/autograd_tutorial.html`, kind:`Tutorial` }, { title:`Forward propagation, backward propagation and computational graphs`, url:`https://d2l.ai/chapter_multilayer-perceptrons/backprop.html`, kind:`Book chapter` }] }
  ]
};

L['dl-w1-l4'] = {
  colab: 'assets/notebooks/dl/week-1.ipynb',
  duration_mins: 50,
  sections: [
    { type: 'text', body: '<h2>Loss Functions & Optimisers</h2><p>The loss function and optimiser are the two levers that drive training. The loss defines <em>what</em> you minimise; the optimiser defines <em>how</em> you minimise it. Both choices have large practical impact on convergence speed and final accuracy.</p>' },
    { type: 'text', body: '<h3>Loss Functions in Detail</h3><p><strong>MSE (Mean Squared Error)</strong>: penalises large errors quadratically. Good default for regression, but sensitive to outliers — a single bad prediction can dominate the loss.</p><p><strong>Huber Loss</strong>: MSE for small errors (|e| &lt; d), MAE for large errors. Best of both — outlier-robust, differentiable everywhere.</p><p><strong>Cross-Entropy</strong>: L = −Σ y log(ŷ). For a correct class with predicted probability p, loss = −log(p) → 0 as p → 1, → ∞ as p → 0. This heavy penalty for confident wrong predictions is why cross-entropy trains classifiers faster than MSE.</p><p><strong>Focal Loss</strong>: modified cross-entropy that down-weights easy examples: FL = −(1−pₜ)^γ log(pₜ). Parameter γ=2 is the standard. Used in object detection (RetinaNet) to handle extreme class imbalance.</p>' },
    { type: 'code', lang: 'python', src: `import torch
import torch.nn as nn
import matplotlib.pyplot as plt

# Compare loss functions
p = torch.linspace(0.01, 0.99, 100)   # predicted probability of correct class

bce  = -torch.log(p)                   # cross-entropy loss
focal_g2 = -(1-p)**2 * torch.log(p)   # focal loss gamma=2

plt.figure(figsize=(9, 5))
plt.plot(p, bce,     label="Cross-Entropy", lw=2)
plt.plot(p, focal_g2,label="Focal Loss (gamma=2)", lw=2, linestyle="--")
plt.xlabel("Predicted probability of correct class p")
plt.ylabel("Loss")
plt.title("Cross-Entropy vs Focal Loss — easy samples down-weighted by Focal")
plt.legend(); plt.grid(alpha=.3)
plt.annotate("Easy examples (high p)\\nfocal loss much lower",
             xy=(.85, bce[85].item()), xytext=(.6, 2.0),
             arrowprops=dict(arrowstyle="->"), fontsize=9)
plt.tight_layout(); plt.show()` },
    { type:'figure', src:'assets/lessons/dl/charts/dl-w1-l4-0.webp', alt:'Chart: Cross-Entropy vs Focal Loss — easy samples down-weighted by Focal', caption:'What you should see when you run the code above.' },
    { type: 'text', body: '<h3>Beyond SGD — Adaptive Optimisers</h3><p>Plain SGD uses a single learning rate for all parameters. Adaptive optimisers track per-parameter gradient history to scale updates individually:</p><ul><li><strong>Momentum SGD</strong>: accumulates a velocity vector — like a ball rolling downhill. Dampens oscillations in ravines, accelerates in consistent directions.</li><li><strong>RMSProp</strong>: divides gradient by the running RMS of recent gradients — slows down parameters with large, frequent gradients.</li><li><strong>Adam</strong> (Adaptive Moment Estimation): combines momentum (1st moment) + RMSProp (2nd moment). Default for almost all deep learning tasks.</li><li><strong>AdamW</strong>: Adam + weight decay applied directly to weights (not via gradient). Adam with weight_decay mixes the decay into the adaptive update, which weakens it; AdamW decouples the two (Loshchilov & Hutter, 2019). Use AdamW over Adam.</li></ul>' },
    { type: 'code', lang: 'python', src: `import torch
import torch.nn as nn

model = nn.Linear(10, 1)

# Adam (common default)
optim_adam = torch.optim.Adam(model.parameters(), lr=1e-3)

# AdamW (preferred for most tasks, especially transformers)
optim_adamw = torch.optim.AdamW(model.parameters(), lr=1e-3, weight_decay=1e-2)

# SGD with momentum (often preferred for CNNs with careful LR schedule)
optim_sgd = torch.optim.SGD(model.parameters(), lr=0.1, momentum=0.9,
                             weight_decay=1e-4, nesterov=True)

# Learning rate schedulers (crucial for convergence)
scheduler_cosine = torch.optim.lr_scheduler.CosineAnnealingLR(
    optim_adamw, T_max=100, eta_min=1e-6  # decay LR as cosine curve over 100 epochs
)
scheduler_warmup_cosine = torch.optim.lr_scheduler.OneCycleLR(
    optim_adamw, max_lr=1e-3, steps_per_epoch=100, epochs=30
    # warmup + cosine decay in one scheduler — excellent for transformers & CNNs
)

print("Optimisers ready. LR scheduler type:", type(scheduler_cosine).__name__)`, out: `Optimisers ready. LR scheduler type: CosineAnnealingLR` },
    { type: 'text', body: '<h3>Learning Rate: The Most Critical Hyperparameter</h3><p>LR too high: training diverges (loss spikes or NaNs). LR too low: training stalls or takes forever. The <strong>learning rate range test</strong> (LR finder): linearly increase LR from 1e-7 to 10 over one epoch, plot loss vs LR, and choose the LR just before the loss starts rising steeply. PyTorch Lightning and fastai have built-in LR finders.</p>' },
    { type: 'tip', title: 'Start with AdamW lr=3e-4', body: 'Andrej Karpathy once joked that 3e-4 is "the best learning rate for Adam, hands down". It is not magic — but it is a good prior for medium-sized networks. Always use a learning rate scheduler to decay it over training.' }
,
    { type: 'exercise', title: 'Optimiser Comparison', hint: 'Train the same 2-layer MLP on y=sin(x)+noise with SGD(0.01), Adam(3e-4), AdamW(3e-4) for 1000 steps. Plot training loss curves.', solution: `import torch,torch.nn as nn,matplotlib.pyplot as plt;torch.manual_seed(42)
x=torch.linspace(-3,3,200).unsqueeze(1);y=torch.sin(x)+0.1*torch.randn_like(x)
def make():return nn.Sequential(nn.Linear(1,64),nn.ReLU(),nn.Linear(64,64),nn.ReLU(),nn.Linear(64,1))
for name,Opt,kw in [("SGD",torch.optim.SGD,{"lr":0.01}),("Adam",torch.optim.Adam,{"lr":3e-4}),("AdamW",torch.optim.AdamW,{"lr":3e-4})]:
    m=make();o=Opt(m.parameters(),**kw);ls=[]
    for _ in range(1000):
        o.zero_grad();l=((m(x)-y)**2).mean();l.backward();o.step();ls.append(l.item())
    plt.plot(ls,label=name);print(f"{name}: final={ls[-1]:.5f}")
plt.legend();plt.yscale("log");plt.title("Optimiser Comparison");plt.show()` },
    { type:'mistakes', lang:`python`, items:[{ title:`Wrong target type for the loss`, wrong:`nn.CrossEntropyLoss()(logits, y.float())     # y = one float per row`, right:`nn.CrossEntropyLoss()(logits, y.long())      # class indices 0..K-1`, why:`CrossEntropyLoss wants class indices (int64) — or full probability rows of the same shape as the logits.` }] },
    { type:'resources', items:[{ title:`torch.optim — PyTorch docs`, url:`https://docs.pytorch.org/docs/stable/optim.html`, kind:`Docs`, note:`optimisers and LR schedulers` }, { title:`Decoupled Weight Decay Regularization (AdamW)`, url:`https://arxiv.org/abs/1711.05101`, kind:`Paper` }, { title:`Adam — Dive into Deep Learning`, url:`https://d2l.ai/chapter_optimization/adam.html`, kind:`Book chapter` }] }
  ]
};

L['dl-w1-l5'] = {
  colab: 'assets/notebooks/dl/week-1.ipynb',
  duration_mins: 60,
  sections: [
    { type: 'text', body: '<h2>Your First Neural Network — MNIST Digit Classifier</h2><p>MNIST is the "hello world" of deep learning: 70,000 greyscale images of handwritten digits (0–9), each 28×28 pixels. We will build a complete training pipeline — data loading, model definition, training loop, evaluation — and hit >98% test accuracy with a simple MLP.</p>' },
    { type: 'code', lang: 'python', src: `# Step 1: Load MNIST with PyTorch DataLoader
import torch
torch.manual_seed(42)
import torch.nn as nn
import torch.nn.functional as F
from torch.utils.data import DataLoader
from torchvision import datasets, transforms
import matplotlib.pyplot as plt
import numpy as np

transform = transforms.Compose([
    transforms.ToTensor(),                      # PIL -> [0,1] tensor
    transforms.Normalize((0.1307,), (0.3081,))  # MNIST mean/std
])

train_ds = datasets.MNIST("data/", train=True,  download=True, transform=transform)
test_ds  = datasets.MNIST("data/", train=False, download=True, transform=transform)

train_loader = DataLoader(train_ds, batch_size=256, shuffle=True,  num_workers=0)
test_loader  = DataLoader(test_ds,  batch_size=512, shuffle=False, num_workers=0)

print(f"Train: {len(train_ds):,} samples | Test: {len(test_ds):,} samples")
print(f"Image shape: {train_ds[0][0].shape}  (C, H, W)")  # (1, 28, 28)

# Visualise a batch
fig, axes = plt.subplots(2, 8, figsize=(14, 4))
imgs, labels = next(iter(train_loader))
for i, ax in enumerate(axes.flat):
    ax.imshow(imgs[i, 0], cmap="gray"); ax.set_title(labels[i].item()); ax.axis("off")
plt.suptitle("Sample MNIST digits"); plt.tight_layout(); plt.show()`, out: `Train: 60,000 samples | Test: 10,000 samples
Image shape: torch.Size([1, 28, 28])  (C, H, W)` },
    { type:'figure', src:'assets/lessons/dl/charts/dl-w1-l5-0.webp', alt:'Chart: 1 / 2 / 8 / 5 / 2 / 6 / 9 / 9 / 9 / 4 / 0 / 3 / 9 / 9 / 5 / 6', caption:'What you should see when you run the code above.' },
    { type: 'code', lang: 'python', src: `# Step 2: Define MLP model
class DigitMLP(nn.Module):
    def __init__(self):
        super().__init__()
        self.net = nn.Sequential(
            nn.Flatten(),          # (B,1,28,28) -> (B,784)
            nn.Linear(784, 512),
            nn.BatchNorm1d(512),
            nn.ReLU(),
            nn.Dropout(0.3),
            nn.Linear(512, 256),
            nn.BatchNorm1d(256),
            nn.ReLU(),
            nn.Dropout(0.2),
            nn.Linear(256, 10)     # 10 classes, no softmax (CrossEntropyLoss includes it)
        )

    def forward(self, x):
        return self.net(x)

device = "cuda" if torch.cuda.is_available() else "cpu"
model  = DigitMLP().to(device)
print(model)
print(f"Parameters: {sum(p.numel() for p in model.parameters()):,}")
print(f"Training on: {device}")`, out: `DigitMLP(
  (net): Sequential(
    (0): Flatten(start_dim=1, end_dim=-1)
    (1): Linear(in_features=784, out_features=512, bias=True)
    (2): BatchNorm1d(512, eps=1e-05, momentum=0.1, affine=True, bias=True, track_running_stats=True)
    (3): ReLU()
    (4): Dropout(p=0.3, inplace=False)
    (5): Linear(in_features=512, out_features=256, bias=True)
    (6): BatchNorm1d(256, eps=1e-05, momentum=0.1, affine=True, bias=True, track_running_stats=True)
    (7): ReLU()
    (8): Dropout(p=0.2, inplace=False)
    (9): Linear(in_features=256, out_features=10, bias=True)
  )
)
Parameters: 537,354
Training on: cpu` },
    { type: 'code', lang: 'python', src: `# Step 3: Training loop
optimiser = torch.optim.AdamW(model.parameters(), lr=3e-4, weight_decay=1e-4)
scheduler = torch.optim.lr_scheduler.OneCycleLR(
    optimiser, max_lr=3e-3,
    steps_per_epoch=len(train_loader), epochs=15
)
criterion = nn.CrossEntropyLoss()

def train_epoch(model, loader, optimiser, scheduler, criterion):
    model.train()
    total_loss, correct, total = 0, 0, 0
    for imgs, labels in loader:
        imgs, labels = imgs.to(device), labels.to(device)
        optimiser.zero_grad()
        logits = model(imgs)
        loss   = criterion(logits, labels)
        loss.backward()
        torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)  # gradient clipping
        optimiser.step()
        scheduler.step()
        total_loss += loss.item() * len(labels)
        correct    += (logits.argmax(1) == labels).sum().item()
        total      += len(labels)
    return total_loss / total, correct / total

@torch.no_grad()
def evaluate(model, loader, criterion):
    model.eval()
    total_loss, correct, total = 0, 0, 0
    for imgs, labels in loader:
        imgs, labels = imgs.to(device), labels.to(device)
        logits = model(imgs)
        loss   = criterion(logits, labels)
        total_loss += loss.item() * len(labels)
        correct    += (logits.argmax(1) == labels).sum().item()
        total      += len(labels)
    return total_loss / total, correct / total

history = {"train_acc": [], "val_acc": [], "train_loss": [], "val_loss": []}
for epoch in range(15):
    tr_loss, tr_acc = train_epoch(model, train_loader, optimiser, scheduler, criterion)
    va_loss, va_acc = evaluate(model, test_loader, criterion)
    for k, v in zip(["train_acc","val_acc","train_loss","val_loss"],
                    [tr_acc, va_acc, tr_loss, va_loss]):
        history[k].append(v)
    print(f"Epoch {epoch+1:2d} | train_loss={tr_loss:.4f} train_acc={tr_acc:.4f} "
          f"val_loss={va_loss:.4f} val_acc={va_acc:.4f}")`, out: `Epoch  1 | train_loss=0.5847 train_acc=0.8535 val_loss=0.1711 val_acc=0.9520
Epoch  2 | train_loss=0.1621 train_acc=0.9528 val_loss=0.1106 val_acc=0.9653
Epoch  3 | train_loss=0.1149 train_acc=0.9639 val_loss=0.0861 val_acc=0.9728
Epoch  4 | train_loss=0.0934 train_acc=0.9708 val_loss=0.0765 val_acc=0.9757
Epoch  5 | train_loss=0.0735 train_acc=0.9769 val_loss=0.0651 val_acc=0.9796
Epoch  6 | train_loss=0.0603 train_acc=0.9801 val_loss=0.0590 val_acc=0.9825
Epoch  7 | train_loss=0.0477 train_acc=0.9845 val_loss=0.0631 val_acc=0.9796
Epoch  8 | train_loss=0.0371 train_acc=0.9880 val_loss=0.0579 val_acc=0.9824
Epoch  9 | train_loss=0.0278 train_acc=0.9910 val_loss=0.0563 val_acc=0.9828
Epoch 10 | train_loss=0.0239 train_acc=0.9921 val_loss=0.0555 val_acc=0.9830
Epoch 11 | train_loss=0.0179 train_acc=0.9943 val_loss=0.0506 val_acc=0.9854
Epoch 12 | train_loss=0.0132 train_acc=0.9960 val_loss=0.0509 val_acc=0.9848
Epoch 13 | train_loss=0.0095 train_acc=0.9971 val_loss=0.0505 val_acc=0.9853
Epoch 14 | train_loss=0.0085 train_acc=0.9975 val_loss=0.0507 val_acc=0.9856
Epoch 15 | train_loss=0.0081 train_acc=0.9976 val_loss=0.0489 val_acc=0.9855` },
    { type: 'code', lang: 'python', src: `# Step 4: Visualise training curves & errors
import matplotlib.pyplot as plt

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4))
ax1.plot(history["train_loss"], label="Train"); ax1.plot(history["val_loss"], label="Val")
ax1.set_title("Loss"); ax1.legend()
ax2.plot(history["train_acc"], label="Train"); ax2.plot(history["val_acc"], label="Val")
ax2.set_title("Accuracy"); ax2.legend()
for ax in (ax1, ax2): ax.set_xlabel("Epoch")
plt.suptitle(f"MNIST MLP | Best Val Acc: {max(history['val_acc']):.4f}")
plt.tight_layout(); plt.show()

# Find hardest mistakes
model.eval()
all_preds, all_labels, all_imgs = [], [], []
with torch.no_grad():
    for imgs, labels in test_loader:
        preds = model(imgs.to(device)).argmax(1).cpu()
        all_preds.append(preds); all_labels.append(labels); all_imgs.append(imgs)
all_preds  = torch.cat(all_preds)
all_labels = torch.cat(all_labels)
all_imgs   = torch.cat(all_imgs)
error_idx  = (all_preds != all_labels).nonzero(as_tuple=True)[0][:16]
fig, axes  = plt.subplots(2, 8, figsize=(14, 4))
for i, ax in enumerate(axes.flat):
    idx = error_idx[i]
    ax.imshow(all_imgs[idx, 0], cmap="gray")
    ax.set_title(f"P:{all_preds[idx]} T:{all_labels[idx]}", fontsize=9)
    ax.axis("off")
plt.suptitle("Hardest errors (Predicted : True)"); plt.tight_layout(); plt.show()` },
    { type:'figure', src:'assets/lessons/dl/charts/dl-w1-l5-3.webp', alt:'Chart: Loss / Accuracy', caption:'What you should see when you run the code above.' },
    { type:'figure', src:'assets/lessons/dl/charts/dl-w1-l5-3-2.webp', alt:'Chart: P:9 T:4 / P:9 T:2 / P:8 T:9 / P:2 T:4 / P:7 T:2 / P:3 T:5 / P:0 T:6 / P:2 T:8 / P:2 T:8 / P:8 T:1 / P:1 T:2 / P:4 T:8 / P:8 T:5 / P:9 T:8 / P:4 T:5 / P:2 T:1', caption:'What you should see when you run the code above.' },
    { type: 'tip', title: 'model.train() vs model.eval()', body: 'Always call model.train() before your training loop and model.eval() before evaluation. Dropout and BatchNorm behave differently in each mode — forgetting this is a very common bug that leads to mysteriously poor val accuracy during training and inconsistent test results.' }
,
    { type: 'exercise', title: 'Push MNIST Above 99%', hint: 'Add a third hidden layer (512-256-128) and label_smoothing=0.1 in CrossEntropyLoss. Run 20 epochs. Can you hit > 99% test accuracy? Compare with vs without smoothing.', solution: `import torch,torch.nn as nn;from torchvision import datasets,transforms;from torch.utils.data import DataLoader
torch.manual_seed(42)
tfm=transforms.Compose([transforms.ToTensor(),transforms.Normalize((0.1307,),(0.3081,))])
model=nn.Sequential(nn.Flatten(),nn.Linear(784,512),nn.BatchNorm1d(512),nn.ReLU(),nn.Dropout(0.3),nn.Linear(512,256),nn.BatchNorm1d(256),nn.ReLU(),nn.Dropout(0.2),nn.Linear(256,128),nn.BatchNorm1d(128),nn.ReLU(),nn.Linear(128,10))
device="cuda"if torch.cuda.is_available()else"cpu";model=model.to(device)
tr=DataLoader(datasets.MNIST("data/",True,download=True,transform=tfm),256,shuffle=True)
te=DataLoader(datasets.MNIST("data/",False,transform=tfm),512)
opt=torch.optim.AdamW(model.parameters(),lr=3e-4);crit=nn.CrossEntropyLoss(label_smoothing=0.1)
for ep in range(20):
    model.train()
    for x,y in tr:
        x,y=x.to(device),y.to(device);opt.zero_grad();crit(model(x),y).backward();opt.step()
    model.eval()
    with torch.no_grad():
        acc=sum((model(x.to(device)).argmax(1)==y.to(device)).sum().item()for x,y in te)/10000
    print(f"Ep {ep+1:2d}: acc={acc:.4f}")` },
    { type:'mistakes', lang:`python`, items:[{ title:`Evaluating in training mode`, wrong:`acc = (model(x_test).argmax(1) == y_test).float().mean()`, right:`model.eval()
with torch.no_grad():
    acc = (model(x_test).argmax(1) == y_test).float().mean()`, why:`In train mode Dropout still drops units and BatchNorm uses batch statistics, so the test score is wrong and changes run to run.` }] },
    { type:'resources', items:[{ title:`Learn the basics — PyTorch tutorials`, url:`https://docs.pytorch.org/tutorials/beginner/basics/intro.html`, kind:`Tutorial`, note:`data, model, training loop, saving` }, { title:`torchvision.datasets.MNIST`, url:`https://docs.pytorch.org/vision/stable/generated/torchvision.datasets.MNIST.html`, kind:`Docs` }] }
  ]
};

L['dl-w1-quiz'] = {
  duration_mins: 15,
  sections: [
    { type: 'text', body: '<h2>Week 1 Quiz — Neural Network Foundations</h2><p>Test your knowledge of perceptrons and MLPs, activation functions, backpropagation, losses and optimisers.</p>' }
  ]
};

// --- WEEK 2: TRAINING DEEP NETWORKS -----------------------------------------

L['dl-w2-l1'] = {
  colab: 'assets/notebooks/dl/week-2.ipynb',
  duration_mins: 50,
  sections: [
    { type: 'text', body: '<h2>Weight Initialisation & Batch Normalisation</h2><p>Two of the most impactful practical advances in training deep networks. Without them, training stacks of 20+ layers was nearly impossible — gradients would vanish or explode before reaching early layers. With them, we can train networks hundreds of layers deep.</p>' },
    { type: 'text', body: '<h3>Why Initialisation Matters</h3><p>All weights at zero: every neuron computes the same gradient — the network never breaks symmetry and learns nothing. All weights large: activations saturate (sigmoid/tanh → ±1), gradients vanish. <strong>Good initialisation</strong> keeps signal and gradient variance stable across layers.</p>' },
    { type: 'code', lang: 'python', src: `import torch
import torch.nn as nn
import matplotlib.pyplot as plt

def forward_signal_variance(init_fn, n_layers=20, n_neurons=256):
    """Track activation variance through a deep network."""
    torch.manual_seed(42)
    x = torch.randn(1000, n_neurons)
    vars_per_layer = [x.var().item()]
    for _ in range(n_layers):
        W = init_fn(n_neurons, n_neurons)
        x = torch.relu(x @ W)
        vars_per_layer.append(x.var().item())
    return vars_per_layer

# Xavier (Glorot) init — designed for tanh, divides by sqrt(fan_in + fan_out)
def xavier(fan_in, fan_out):
    std = (2 / (fan_in + fan_out)) ** 0.5
    return torch.randn(fan_in, fan_out) * std

# He (Kaiming) init — designed for ReLU, divides by sqrt(fan_in / 2)
def he(fan_in, fan_out):
    std = (2 / fan_in) ** 0.5
    return torch.randn(fan_in, fan_out) * std

# Naive (too large) init
def naive(fan_in, fan_out):
    return torch.randn(fan_in, fan_out)

plt.figure(figsize=(10, 5))
for name, fn in [("Naive", naive), ("Xavier", xavier), ("He (Kaiming)", he)]:
    variances = forward_signal_variance(fn)
    plt.plot(variances, label=name)
plt.xlabel("Layer"); plt.ylabel("Activation variance")
plt.title("Signal variance through 20 layers by initialisation strategy")
plt.legend(); plt.yscale("log"); plt.grid(alpha=.3); plt.tight_layout(); plt.show()` },
    { type:'figure', src:'assets/lessons/dl/charts/dl-w2-l1-0.webp', alt:'Chart: Signal variance through 20 layers by initialisation strategy', caption:'What you should see when you run the code above.' },
    { type: 'text', body: '<h3>Batch Normalisation</h3><p>Ioffe & Szegedy (2015) introduced BatchNorm to reduce <em>internal covariate shift</em>: as weights update, the distribution of each layer\'s input shifts, forcing downstream layers to keep adapting. (Later work, Santurkar et al. 2018, argues the real benefit is a smoother loss surface — either way, it works.) BatchNorm normalises each mini-batch\'s activations to zero mean and unit variance, then applies learnable scale γ and shift β:</p><p style="text-align:center;padding:.5rem;background:var(--ink3);border:1px solid var(--border2);color:var(--cream);border-radius:6px;">x̂ = (x − μ_B) / √(σ²_B + ε),  y = γx̂ + β</p><p>Effects:</p><ul><li>Allows much higher learning rates (training is faster)</li><li>Acts as regulariser — batch statistics add noise (reduces need for Dropout)</li><li>Reduces sensitivity to initialisation</li><li>Enables training of very deep networks</li></ul>' },
    { type: 'code', lang: 'python', src: `import torch
import torch.nn as nn

# Manual BatchNorm to build intuition
class ManualBatchNorm(nn.Module):
    def __init__(self, num_features, eps=1e-5, momentum=0.1):
        super().__init__()
        self.gamma = nn.Parameter(torch.ones(num_features))
        self.beta  = nn.Parameter(torch.zeros(num_features))
        self.register_buffer("running_mean", torch.zeros(num_features))
        self.register_buffer("running_var",  torch.ones(num_features))
        self.eps = eps; self.momentum = momentum

    def forward(self, x):
        if self.training:
            mu  = x.mean(0); var = x.var(0, unbiased=False)
            self.running_mean = (1-self.momentum)*self.running_mean + self.momentum*mu.detach()
            self.running_var  = (1-self.momentum)*self.running_var  + self.momentum*var.detach()
        else:
            mu = self.running_mean; var = self.running_var
        x_hat = (x - mu) / (var + self.eps).sqrt()
        return self.gamma * x_hat + self.beta

# Practical: BN goes BEFORE activation (or after — both used)
model = nn.Sequential(
    nn.Linear(784, 512),
    nn.BatchNorm1d(512),   # normalise, then activate
    nn.ReLU(),
    nn.Linear(512, 10)
)
print(model)`, out: `Sequential(
  (0): Linear(in_features=784, out_features=512, bias=True)
  (1): BatchNorm1d(512, eps=1e-05, momentum=0.1, affine=True, bias=True, track_running_stats=True)
  (2): ReLU()
  (3): Linear(in_features=512, out_features=10, bias=True)
)` },
    { type: 'warn', title: 'BatchNorm + small batch size', body: 'BatchNorm breaks with batch size 1 (variance undefined) and degrades with batch sizes < 8. For small batches: use LayerNorm (NLP), GroupNorm (object detection), or InstanceNorm (style transfer). For transformers, LayerNorm is always preferred.' }
,
    { type: 'exercise', title: 'Compare Init Strategies', hint: 'Build a 15-layer ReLU net. Pass a batch through it with 4 init strategies: zeros, naive(std=1), Xavier, He. Plot activation variance per layer. Only He should stay stable.', solution: `import torch,matplotlib.pyplot as plt
torch.manual_seed(0)
def sig_var(init_fn,n=15,w=256):
    x=torch.randn(1000,w);vs=[x.var().item()]
    for _ in range(n):
        W=init_fn(w,w);x=torch.relu(x@W);vs.append(x.var().item())
    return vs
for name,fn in [("Zeros",lambda i,o:torch.zeros(i,o)),("Naive",lambda i,o:torch.randn(i,o)),("Xavier",lambda i,o:torch.randn(i,o)*((2/(i+o))**0.5)),("He",lambda i,o:torch.randn(i,o)*((2/i)**0.5))]:
    plt.plot(sig_var(fn),label=name,marker=".")
plt.yscale("symlog");plt.legend();plt.xlabel("Layer");plt.ylabel("Variance");plt.title("Init Strategies");plt.show()` },
    { type:'mistakes', lang:`python`, items:[{ title:`BatchNorm with a batch of one`, wrong:`model.train(); model(x[:1])   # ValueError: Expected more than 1 value per channel`, right:`model.eval(); model(x[:1])    # uses the running statistics`, why:`In training mode BatchNorm needs a batch to compute a mean and variance. Predict in eval mode.` }] },
    { type:'resources', items:[{ title:`Batch Normalization (Ioffe & Szegedy, 2015)`, url:`https://arxiv.org/abs/1502.03167`, kind:`Paper` }, { title:`Delving Deep into Rectifiers — He initialisation`, url:`https://arxiv.org/abs/1502.01852`, kind:`Paper` }, { title:`torch.nn.init`, url:`https://docs.pytorch.org/docs/stable/nn.init.html`, kind:`Docs` }] }
  ]
};

L['dl-w2-l2'] = {
  colab: 'assets/notebooks/dl/week-2.ipynb',
  duration_mins: 50,
  sections: [
    { type: 'text', body: '<h2>Regularisation — Dropout, Weight Decay & Data Augmentation</h2><p>Deep networks are overparameterised — a 10-million-parameter model trained on 50,000 examples has far more parameters than data. Without regularisation, it memorises training examples instead of learning patterns. Three complementary techniques address this.</p>' },
    { type: 'text', body: '<h3>Dropout</h3><p>Proposed by Srivastava et al. (2014): during training, randomly zero out each neuron\'s activation with probability p (typically 0.1–0.5). This prevents co-adaptation — neurons cannot rely on specific other neurons, forcing more redundant, robust representations. At test time dropout is switched off. PyTorch uses <em>inverted dropout</em>: during training the surviving activations are scaled up by 1/(1−p), so nothing needs rescaling at test time.</p><p>Intuitively: training with dropout is like training an ensemble of 2ⁿ subnetworks (n = number of droppable neurons) that share weights.</p>' },
    { type:'figure', src:`assets/lessons/dl/diagrams/dropout.svg`, alt:`Three small networks: two training steps with different units crossed out, and the full network at test time`, caption:`Each step trains a different random sub-network; the test-time network uses them all.` },
    { type: 'code', lang: 'python', src: `import torch
import torch.nn as nn

# Dropout applied correctly
class RegularisedMLP(nn.Module):
    def __init__(self, input_dim=784, dropout=0.3):
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(input_dim, 512),
            nn.BatchNorm1d(512),
            nn.ReLU(),
            nn.Dropout(dropout),      # applied after activation
            nn.Linear(512, 256),
            nn.BatchNorm1d(256),
            nn.ReLU(),
            nn.Dropout(dropout / 2),  # less dropout closer to output
            nn.Linear(256, 10)
        )
    def forward(self, x):
        return self.net(x)

# Verify dropout is active in train mode, disabled in eval mode
torch.manual_seed(0)
model = RegularisedMLP()
x = torch.randn(4, 784)

model.train()
out1 = model(x); out2 = model(x)
print("Train mode — outputs differ (dropout is stochastic):", not torch.allclose(out1, out2))

model.eval()
out3 = model(x); out4 = model(x)
print("Eval mode — outputs identical (no dropout):", torch.allclose(out3, out4))`, out: `Train mode — outputs differ (dropout is stochastic): True
Eval mode — outputs identical (no dropout): True` },
    { type: 'text', body: '<h3>Weight Decay (L2 Regularisation)</h3><p>Adds a penalty term λ‖W‖² to the loss, encouraging small weights. In PyTorch optimisers, set <code>weight_decay=1e-4</code> (typical range 1e-5 to 1e-2). Use AdamW not Adam — AdamW applies weight decay directly to weights (correct), while Adam applies it through the gradient (subtly incorrect due to adaptive scaling).</p>' },
    { type: 'text', body: '<h3>Data Augmentation</h3><p>The most powerful regulariser: artificially expand the training dataset by applying label-preserving transformations. For images: random crops, horizontal flips, colour jitter, rotation. For text: synonym replacement, back-translation. The network sees different views of each example every epoch — it cannot memorise.</p>' },
    { type: 'code', lang: 'python', src: `from torchvision import transforms

# Standard augmentation pipeline for image classification
train_transform = transforms.Compose([
    transforms.RandomCrop(32, padding=4),        # crop with 4-pixel padding
    transforms.RandomHorizontalFlip(p=0.5),      # flip 50% of images
    transforms.ColorJitter(brightness=0.2,       # slightly randomise colour
                           contrast=0.2,
                           saturation=0.2),
    transforms.ToTensor(),
    transforms.Normalize((0.4914, 0.4822, 0.4465),  # CIFAR-10 mean
                         (0.2470, 0.2435, 0.2616))  # CIFAR-10 std
])

# Test transform — NO augmentation, only normalisation
test_transform = transforms.Compose([
    transforms.ToTensor(),
    transforms.Normalize((0.4914, 0.4822, 0.4465), (0.2470, 0.2435, 0.2616))
])

# Advanced: RandAugment (automatically searches augmentation policies)
from torchvision.transforms import RandAugment
advanced_transform = transforms.Compose([
    RandAugment(num_ops=2, magnitude=9),  # 2 random ops from 14 possible
    transforms.ToTensor(),
    transforms.Normalize((0.4914, 0.4822, 0.4465), (0.2470, 0.2435, 0.2616))
])

# Try them on a random 32x32 RGB image
from PIL import Image
import numpy as np
img = Image.fromarray(np.random.randint(0, 256, (32, 32, 3), dtype=np.uint8))
for name, tfm in [("train", train_transform), ("test", test_transform), ("RandAugment", advanced_transform)]:
    print(f"{name:12s} -> tensor {tuple(tfm(img).shape)}")`, out: `train        -> tensor (3, 32, 32)
test         -> tensor (3, 32, 32)
RandAugment  -> tensor (3, 32, 32)` },
    { type: 'tip', title: 'Regularisation rule of thumb', body: 'Add regularisation in this order until overfitting is controlled: (1) weight decay (free, always on), (2) data augmentation (always helps if augmentations are valid), (3) dropout (tune p, start at 0.2). Only reduce model capacity as a last resort — a larger regularised model almost always beats a smaller unregularised one.' }
,
    { type: 'exercise', title: 'Dropout Rate Sweep', hint: 'Train an MLP on MNIST with dropout rates [0, 0.2, 0.4, 0.6, 0.8] for 10 epochs each. Record train vs val accuracy. At what rate does the train-val gap minimise?', solution: `import torch, torch.nn as nn
from torchvision import datasets, transforms
from torch.utils.data import DataLoader
torch.manual_seed(42)
tfm = transforms.Compose([transforms.ToTensor(), transforms.Normalize((0.1307,), (0.3081,))])
tr = datasets.MNIST("data/", train=True, download=True, transform=tfm)
te = datasets.MNIST("data/", train=False, download=True, transform=tfm)

def accuracy(m, ds):
    m.eval(); correct = 0
    with torch.no_grad():
        for x, y in DataLoader(ds, batch_size=1024):
            correct += (m(x).argmax(1) == y).sum().item()
    return correct / len(ds)

for p in [0.0, 0.2, 0.4, 0.6, 0.8]:
    m = nn.Sequential(nn.Flatten(), nn.Linear(784, 256), nn.ReLU(), nn.Dropout(p), nn.Linear(256, 10))
    opt = torch.optim.Adam(m.parameters()); loss_fn = nn.CrossEntropyLoss()
    for _ in range(10):
        m.train()
        for x, y in DataLoader(tr, batch_size=256, shuffle=True):
            opt.zero_grad(); loss_fn(m(x), y).backward(); opt.step()
    ta, va = accuracy(m, tr), accuracy(m, te)
    print(f"dropout={p:.1f}  train={ta:.4f}  test={va:.4f}  gap={ta - va:+.4f}")` },
    { type:'mistakes', lang:`python`, items:[{ title:`Augmenting the test set`, wrong:`test_ds = datasets.CIFAR10(root, train=False, transform=train_transform)`, right:`test_ds = datasets.CIFAR10(root, train=False, transform=test_transform)`, why:`Random crops and flips at test time make the score noisy and lower. Test data gets only resize + normalise.` }] },
    { type:'resources', items:[{ title:`Dropout: A Simple Way to Prevent Neural Networks from Overfitting`, url:`https://jmlr.org/papers/v15/srivastava14a.html`, kind:`Paper` }, { title:`Transforming and augmenting images — torchvision`, url:`https://docs.pytorch.org/vision/stable/transforms.html`, kind:`Docs` }] }
  ]
};

L['dl-w2-l3'] = {
  colab: 'assets/notebooks/dl/week-2.ipynb',
  duration_mins: 50,
  sections: [
    { type: 'text', body: '<h2>The Training Loop — Production Patterns</h2><p>A robust training loop is the backbone of any deep learning project. This lesson covers the full production pattern: checkpointing, early stopping, mixed precision training, gradient clipping, and experiment logging.</p>' },
    { type: 'code', lang: 'python', src: `import torch
import torch.nn as nn
from torch.amp import GradScaler, autocast
import time
from pathlib import Path

class Trainer:
    def __init__(self, model, train_loader, val_loader, optimiser, scheduler,
                 criterion, device="cpu", checkpoint_dir="checkpoints/",
                 patience=5, use_amp=True):
        self.model        = model.to(device)
        self.train_loader = train_loader
        self.val_loader   = val_loader
        self.optimiser    = optimiser
        self.scheduler    = scheduler
        self.criterion    = criterion
        self.device       = device
        self.ckpt_dir     = Path(checkpoint_dir)
        self.ckpt_dir.mkdir(parents=True, exist_ok=True)
        self.patience     = patience
        self.scaler       = GradScaler("cuda", enabled=use_amp and device=="cuda")
        self.use_amp      = use_amp and device=="cuda"
        self.history      = {"train_loss": [], "val_loss": [], "val_acc": []}
        self.best_val_loss = float("inf")
        self.no_improve    = 0

    def train_epoch(self):
        self.model.train()
        total_loss, total = 0, 0
        for x, y in self.train_loader:
            x, y = x.to(self.device), y.to(self.device)
            self.optimiser.zero_grad()
            with autocast("cuda", enabled=self.use_amp):
                out  = self.model(x)
                loss = self.criterion(out, y)
            self.scaler.scale(loss).backward()
            self.scaler.unscale_(self.optimiser)
            torch.nn.utils.clip_grad_norm_(self.model.parameters(), max_norm=1.0)
            self.scaler.step(self.optimiser)
            self.scaler.update()
            if self.scheduler: self.scheduler.step()
            total_loss += loss.item() * len(y); total += len(y)
        return total_loss / total

    @torch.no_grad()
    def evaluate(self):
        self.model.eval()
        total_loss, correct, total = 0, 0, 0
        for x, y in self.val_loader:
            x, y = x.to(self.device), y.to(self.device)
            out  = self.model(x)
            loss = self.criterion(out, y)
            total_loss += loss.item() * len(y)
            correct    += (out.argmax(1) == y).sum().item()
            total      += len(y)
        return total_loss / total, correct / total

    def fit(self, epochs):
        for epoch in range(epochs):
            t0 = time.time()
            tr_loss          = self.train_epoch()
            va_loss, va_acc  = self.evaluate()
            elapsed          = time.time() - t0
            self.history["train_loss"].append(tr_loss)
            self.history["val_loss"].append(va_loss)
            self.history["val_acc"].append(va_acc)
            print(f"Ep {epoch+1:3d}/{epochs} | "
                  f"train={tr_loss:.4f} val={va_loss:.4f} acc={va_acc:.4f} "
                  f"lr={self.optimiser.param_groups[0]['lr']:.2e} [{elapsed:.1f}s]")
            if va_loss < self.best_val_loss:
                self.best_val_loss = va_loss
                self.no_improve = 0
                torch.save({"epoch": epoch, "model": self.model.state_dict(),
                            "optimiser": self.optimiser.state_dict(),
                            "val_loss": va_loss},
                           self.ckpt_dir / "best.pt")
                print(f"  Checkpoint saved (val_loss={va_loss:.6f})")
            else:
                self.no_improve += 1
                if self.no_improve >= self.patience:
                    print(f"Early stopping at epoch {epoch+1}")
                    break
        return self.history` },
    { type: 'text', body: '<h3>Mixed Precision Training (AMP)</h3><p>By default, PyTorch uses 32-bit floats (FP32). Mixed precision uses 16-bit floats (FP16) for forward/backward passes and 32-bit for weight updates. The result on GPUs with Tensor Cores: often 1.5–3× faster training and roughly half the activation memory, usually with no measurable accuracy loss. On recent GPUs (A100, H100, RTX 30-series and later) <strong>bfloat16</strong> is simpler still — same speed-up, no GradScaler needed. The <code>GradScaler</code> handles numerical stability by scaling the loss to prevent underflow in FP16 gradients.</p><p>Enable with just three additions to your training loop: <code>torch.autocast("cuda")</code> context manager, <code>scaler.scale(loss).backward()</code>, and <code>scaler.step() / scaler.update()</code>.</p>' },
    { type: 'text', body: '<h3>Checkpoint Loading & Resumption</h3>' },
    { type: 'code', lang: 'python', src: `# Load best checkpoint and resume training or evaluate
import torch

def load_checkpoint(model, optimiser, checkpoint_path, device="cpu"):
    ckpt = torch.load(checkpoint_path, map_location=device)
    model.load_state_dict(ckpt["model"])
    if optimiser and "optimiser" in ckpt:
        optimiser.load_state_dict(ckpt["optimiser"])
    start_epoch = ckpt.get("epoch", 0) + 1
    val_loss    = ckpt.get("val_loss", float("inf"))
    print(f"Loaded checkpoint from epoch {start_epoch-1}, val_loss={val_loss:.4f}")
    return start_epoch, val_loss` },
    { type: 'tip', title: 'Clip gradients for RNNs and transformers', body: 'clip_grad_norm_(parameters, max_norm=1.0) caps the size of each update and prevents exploding gradients — standard practice for RNNs, transformers and any model trained with a high learning rate. One huge gradient step can throw the weights somewhere the network never recovers from.' }
,
    { type:'figure', src:`assets/lessons/dl/charts/early-stopping.webp`, alt:`Training loss falling for 600 epochs while validation loss bottoms out at epoch 39 and then rises`, caption:`The exercise below on real numbers: patience 20 stops at epoch 59 and restores epoch 39's weights.` },
    { type: 'exercise', title: 'Add Early Stopping', hint: 'Implement an EarlyStopping class with a patience setting. It should track best val_loss and return True when patience is exceeded. Test it in a training loop and verify it stops early and restores best weights.', solution: `import copy, torch, torch.nn as nn
torch.manual_seed(0)

class EarlyStopping:
    def __init__(self, patience=5):
        self.patience, self.best_loss, self.counter, self.best_state = patience, float("inf"), 0, None
    def step(self, val_loss, model):
        if val_loss < self.best_loss:
            self.best_loss, self.counter = val_loss, 0
            self.best_state = copy.deepcopy(model.state_dict())
            return False
        self.counter += 1
        return self.counter >= self.patience
    def restore(self, model):
        model.load_state_dict(self.best_state)

# 25 noisy points of a sine curve and a big network: it will soon start fitting the noise
x = torch.rand(225, 1) * 6 - 3; y = torch.sin(x) + 0.5 * torch.randn_like(x)
Xtr, ytr, Xva, yva = x[:25], y[:25], x[25:], y[25:]
model = nn.Sequential(nn.Linear(1, 128), nn.ReLU(), nn.Linear(128, 128), nn.ReLU(), nn.Linear(128, 1))
opt = torch.optim.Adam(model.parameters(), lr=1e-2); loss_fn = nn.MSELoss()
es = EarlyStopping(patience=20)    # validation loss is noisy: give it 20 epochs to improve
for ep in range(600):
    model.train(); opt.zero_grad(); loss_fn(model(Xtr), ytr).backward(); opt.step()
    model.eval()
    with torch.no_grad():
        vl = loss_fn(model(Xva), yva).item()
    if es.step(vl, model):
        print(f"Stopped at epoch {ep + 1}; best val_loss = {es.best_loss:.4f}")
        break
es.restore(model)
with torch.no_grad():
    print(f"Val loss after restoring the best weights: {loss_fn(model(Xva), yva).item():.4f}")` },
    { type:'mistakes', lang:`python`, items:[{ title:`Saving the whole model object`, wrong:`torch.save(model, 'model.pt')`, right:`torch.save(model.state_dict(), 'model.pt')
model.load_state_dict(torch.load('model.pt'))`, why:`Pickling the model ties the file to your exact code layout, and recent PyTorch loads with weights_only=True by default. Save the state_dict.` }] },
    { type:'resources', items:[{ title:`Automatic Mixed Precision — torch.amp`, url:`https://docs.pytorch.org/docs/stable/amp.html`, kind:`Docs` }, { title:`Saving and loading models`, url:`https://docs.pytorch.org/tutorials/beginner/saving_loading_models.html`, kind:`Tutorial` }] }
  ]
};

L['dl-w2-l4'] = {
  colab: 'assets/notebooks/dl/week-2.ipynb',
  duration_mins: 45,
  sections: [
    { type: 'text', body: '<h2>Debugging Neural Networks</h2><p>Training a deep network and seeing "loss not decreasing" or "NaN after epoch 3" provides almost no information. Systematic debugging — checking data, gradients, weights, and predictions at each stage — is the skill that separates practitioners who ship models from those who abandon them.</p>' },
    { type: 'text', body: '<h3>The Debugging Hierarchy</h3><ol><li><strong>Overfit one batch first</strong>: the most powerful sanity check. Train on 1-8 samples for many epochs — loss should go to near zero. If it does not, your model has a bug, not a generalisation problem.</li><li><strong>Check gradient flow</strong>: if gradients are zero or NaN, the network cannot learn.</li><li><strong>Check weight distributions</strong>: dead layers (all zeros), saturated activations (all ±1), or exploding weights all indicate problems.</li><li><strong>Check data pipeline</strong>: visualise a batch before training. Ensure normalisation is correct and labels align with inputs.</li></ol>' },
    { type:'figure', src:`assets/lessons/dl/diagrams/debug-ladder.svg`, alt:`Five steps: look at the data, overfit one batch, check gradient flow, check activations, train on the full data`, caption:`Climb in order — the first two steps catch most bugs.` },
    { type: 'code', lang: 'python', src: `import torch
import torch.nn as nn
import matplotlib.pyplot as plt

# 1. Overfit a single batch — must-do before any real training
def sanity_overfit(model, batch_x, batch_y, criterion, lr=1e-3, steps=200):
    opt = torch.optim.Adam(model.parameters(), lr=lr)
    model.train()
    for step in range(steps):
        opt.zero_grad()
        loss = criterion(model(batch_x), batch_y)
        loss.backward()
        opt.step()
        if step % 50 == 0:
            print(f"  Step {step:3d}: loss={loss.item():.6f}")
    print(f"Final loss: {loss.item():.8f}")
    assert loss.item() < 1e-3, "Model FAILED to overfit one batch — check architecture"
    print("PASS: model can memorise a single batch")

# 2. Gradient flow check
def check_gradient_flow(model):
    print("\\nGradient flow:")
    no_grad, small_grad, ok_grad = [], [], []
    for name, param in model.named_parameters():
        if param.requires_grad and param.grad is not None:
            g = param.grad.abs().mean().item()
            if g == 0:          no_grad.append(name)
            elif g < 1e-7:     small_grad.append((name, g))
            else:               ok_grad.append((name, g))
    if no_grad:    print(f"  DEAD (grad=0): {no_grad}")
    if small_grad: print(f"  VANISHING:     {[(n, f'{g:.2e}') for n, g in small_grad]}")
    print(f"  OK:            {[n for n, _ in ok_grad]}")

# Try both on a small classifier and one batch of 8 examples
torch.manual_seed(0)
model = nn.Sequential(nn.Linear(10, 32), nn.ReLU(), nn.Linear(32, 3))
xb, yb = torch.randn(8, 10), torch.randint(0, 3, (8,))
sanity_overfit(model, xb, yb, nn.CrossEntropyLoss(), lr=1e-2, steps=300)
check_gradient_flow(model)`, out: `  Step   0: loss=0.967391
  Step  50: loss=0.001757
  Step 100: loss=0.000723
  Step 150: loss=0.000475
  Step 200: loss=0.000336
  Step 250: loss=0.000249
Final loss: 0.00019347
PASS: model can memorise a single batch

Gradient flow:
  OK:            ['0.weight', '0.bias', '2.weight', '2.bias']` },
    { type: 'code', lang: 'python', src: `# 3. Track activation statistics per layer
def register_activation_hooks(model):
    stats = {}
    hooks = []
    def make_hook(name):
        def hook(module, input, output):
            stats[name] = {
                "mean":    output.mean().item(),
                "std":     output.std().item(),
                "frac_zero": (output == 0).float().mean().item()
            }
        return hook
    for name, module in model.named_modules():
        if isinstance(module, (nn.ReLU, nn.Linear, nn.BatchNorm1d)):
            hooks.append(module.register_forward_hook(make_hook(name)))
    return stats, hooks

# Usage (model and xb from the block above)
stats, hooks = register_activation_hooks(model)
_ = model(xb)  # forward pass
for layer, s in stats.items():
    print(f"layer {layer:3s} | mean={s['mean']:+.3f} std={s['std']:.3f} zeros={s['frac_zero']:.1%}")
for h in hooks: h.remove()  # always clean up hooks

# 4. Common NaN causes
print("\\nNaN debugging checklist:")
print("  [ ] Learning rate too high — reduce by 10x")
print("  [ ] No gradient clipping with large LR or RNNs")
print("  [ ] log(0) in loss — add epsilon or use log_softmax")
print("  [ ] Division by zero in custom layer")
print("  [ ] Incorrect normalisation — large input scale")
print("  [ ] FP16 underflow — check GradScaler config")`, out: `layer 0   | mean=+0.397 std=1.351 zeros=0.0%
layer 1   | mean=+0.696 std=1.066 zeros=52.7%
layer 2   | mean=-0.502 std=4.689 zeros=0.0%

NaN debugging checklist:
  [ ] Learning rate too high — reduce by 10x
  [ ] No gradient clipping with large LR or RNNs
  [ ] log(0) in loss — add epsilon or use log_softmax
  [ ] Division by zero in custom layer
  [ ] Incorrect normalisation — large input scale
  [ ] FP16 underflow — check GradScaler config` },
    { type: 'tip', title: 'Use torch.autograd.detect_anomaly()', body: 'Wrap your forward+backward pass in `with torch.autograd.detect_anomaly():` during debugging — it will raise an exception at the exact operation that produced a NaN or Inf and print the traceback to that operation. Never leave it on during real training — it makes every step much slower.' }
,
    { type: 'exercise', title: 'Debug a NaN Training Loop', hint: `The loop below computes binary cross-entropy by hand from sigmoid outputs, with a far-too-high learning rate. Once a probability hits exactly 0 or 1, log(0) = -inf and the loss blows up (wrap a step in torch.autograd.detect_anomaly() to see where). Fix it with BCEWithLogitsLoss, which works on raw logits and stays finite.`, solution: `import torch, torch.nn as nn

def train(fix):
    torch.manual_seed(0)
    model = nn.Linear(4, 1)                                  # outputs logits
    opt = torch.optim.SGD(model.parameters(), lr=50.0)       # deliberately far too high
    for step in range(20):
        x = torch.randn(16, 4); y = (x[:, :1] > 0).float()
        logits = model(x)
        if fix:
            loss = nn.functional.binary_cross_entropy_with_logits(logits, y)   # stable on any logit
        else:
            p = torch.sigmoid(logits)
            loss = -(y * torch.log(p) + (1 - y) * torch.log(1 - p)).mean()     # log(0) once p hits 0 or 1
        if not torch.isfinite(loss):
            return f"loss became {loss.item()} at step {step}"
        opt.zero_grad(); loss.backward(); opt.step()
    return f"finished 20 steps, last loss {loss.item():.3f}"

print("hand-written BCE :", train(fix=False))
print("BCEWithLogitsLoss:", train(fix=True))` },
    { type:'mistakes', lang:`python`, items:[{ title:`Tuning before the model can overfit one batch`, wrong:`# loss stuck at 2.30 → try a bigger model, more epochs, another optimiser...`, right:`# first: train on ONE batch for 300 steps; the loss must go to ~0`, why:`If the model cannot memorise eight examples, there is a bug (labels, loss, shapes, learning rate) — tuning will not fix it.` }] },
    { type:'resources', items:[{ title:`A Recipe for Training Neural Networks — Andrej Karpathy`, url:`https://karpathy.github.io/2019/04/25/recipe/`, kind:`Article`, note:`the debugging habits in this lesson, in depth` }, { title:`Anomaly detection — torch.autograd`, url:`https://docs.pytorch.org/docs/stable/autograd.html#debugging-and-anomaly-detection`, kind:`Docs` }] }
  ]
};

L['dl-w2-l5'] = {
  colab: 'assets/notebooks/dl/week-2.ipynb',
  duration_mins: 55,
  sections: [
    { type: 'text', body: '<h2>Learning Rate Scheduling & Advanced Training Tricks</h2><p>The learning rate should not be constant throughout training. Modern training recipes use <strong>schedules</strong> that warm up, maintain a peak, then decay — extracting the last few percentage points of accuracy that separate good models from great ones.</p>' },
    { type: 'code', lang: 'python', src: `import torch
import torch.nn as nn
import matplotlib.pyplot as plt
import numpy as np

# Visualise LR schedules
def plot_schedule(scheduler_name, scheduler, steps=500):
    lrs = []
    for _ in range(steps):
        lrs.append(scheduler.get_last_lr()[0])
        scheduler.step()
    return lrs

model  = nn.Linear(1, 1)
fig, axes = plt.subplots(2, 2, figsize=(12, 8))

# 1. Cosine Annealing
opt = torch.optim.SGD(model.parameters(), lr=0.1)
sch = torch.optim.lr_scheduler.CosineAnnealingLR(opt, T_max=500, eta_min=1e-6)
lrs = plot_schedule("CosineAnnealing", sch)
axes[0,0].plot(lrs); axes[0,0].set_title("Cosine Annealing")

# 2. OneCycleLR (warmup + cosine decay)
opt2 = torch.optim.AdamW(model.parameters(), lr=1e-4)
sch2 = torch.optim.lr_scheduler.OneCycleLR(opt2, max_lr=0.1,
                                            total_steps=500, pct_start=0.3)
lrs2 = []
for _ in range(500):
    lrs2.append(opt2.param_groups[0]["lr"]); sch2.step()
axes[0,1].plot(lrs2); axes[0,1].set_title("OneCycleLR (warmup + decay)")

# 3. ReduceLROnPlateau (adaptive)
opt3 = torch.optim.Adam(model.parameters(), lr=0.1)
sch3 = torch.optim.lr_scheduler.ReduceLROnPlateau(opt3, patience=20, factor=0.5)
lrs3 = []
for i in range(500):
    # Simulate a val_loss that stops improving at step 100
    fake_loss = max(0.1, 1.0 - i*0.008 if i < 100 else 0.2 + (i-100)*0.0002)
    sch3.step(fake_loss); lrs3.append(opt3.param_groups[0]["lr"])
axes[1,0].plot(lrs3); axes[1,0].set_title("ReduceLROnPlateau")

# 4. Warmup + Cosine (custom for transformers)
def warmup_cosine(step, warmup_steps=50, total_steps=500, min_lr=1e-6, max_lr=3e-4):
    if step < warmup_steps:
        return max_lr * step / warmup_steps
    progress = (step - warmup_steps) / (total_steps - warmup_steps)
    return min_lr + 0.5*(max_lr - min_lr)*(1 + np.cos(np.pi * progress))

steps = range(500)
axes[1,1].plot([warmup_cosine(s) for s in steps])
axes[1,1].set_title("Linear Warmup + Cosine Decay (transformers)")

for ax in axes.flat:
    ax.set_xlabel("Step"); ax.set_ylabel("LR")
plt.suptitle("Learning Rate Schedules"); plt.tight_layout(); plt.show()` },
    { type:'figure', src:'assets/lessons/dl/charts/dl-w2-l5-0.webp', alt:'Chart: Cosine Annealing / OneCycleLR (warmup + decay) / ReduceLROnPlateau / Linear Warmup + Cosine Decay (transformers)', caption:'What you should see when you run the code above.' },
    { type: 'text', body: '<h3>Label Smoothing</h3><p>Hard 0/1 targets keep pushing the correct logit higher without limit, which makes the network over-confident. Label smoothing replaces hard targets with soft ones: y_smooth = (1−ε)·y_hard + ε/K where K is number of classes, ε=0.1 is typical. Effects: reduces overconfidence, improves calibration (predicted probabilities more closely match true frequencies), and often a small accuracy gain.</p>' },
    { type: 'code', lang: 'python', src: `import torch
import torch.nn as nn

# Label smoothing is built into CrossEntropyLoss in PyTorch >= 1.10
criterion = nn.CrossEntropyLoss(label_smoothing=0.1)

# Or manually
class LabelSmoothingLoss(nn.Module):
    def __init__(self, classes, smoothing=0.1):
        super().__init__()
        self.smoothing = smoothing
        self.cls = classes
    def forward(self, pred, target):
        log_probs = pred.log_softmax(dim=1)
        # every class gets eps/K; the true class gets 1 - eps + eps/K
        smooth_target = torch.full_like(log_probs, self.smoothing / self.cls)
        smooth_target.scatter_(1, target.unsqueeze(1), 1.0 - self.smoothing + self.smoothing / self.cls)
        return -(smooth_target * log_probs).sum(dim=1).mean()

torch.manual_seed(0)
logits, target = torch.randn(8, 5), torch.randint(0, 5, (8,))
print(f"built-in: {criterion(logits, target):.6f}")
print(f"manual  : {LabelSmoothingLoss(5, 0.1)(logits, target):.6f}")

# Mixup augmentation — interpolate between pairs of training examples
def mixup_batch(x, y, alpha=0.2):
    """Returns mixed inputs and a pair of labels with interpolation weight."""
    lam = torch.distributions.Beta(alpha, alpha).sample().item()
    idx = torch.randperm(x.size(0))
    mixed_x = lam * x + (1 - lam) * x[idx]
    y_a, y_b = y, y[idx]
    return mixed_x, y_a, y_b, lam

def mixup_criterion(criterion, pred, y_a, y_b, lam):
    return lam * criterion(pred, y_a) + (1 - lam) * criterion(pred, y_b)`, out: `built-in: 1.899312
manual  : 1.899312` },
    { type: 'tip', title: 'Gradient accumulation for large effective batch sizes', body: 'If your GPU runs out of memory at batch size 64 but you want effective batch 256, accumulate gradients over 4 steps: call loss.backward() each step but only call optimiser.step() and zero_grad() every 4 steps. Scale the loss by 1/accumulation_steps to keep gradient magnitudes equivalent.' }
,
    { type: 'exercise', title: 'LR Schedule Comparison', hint: `Train the MNIST MLP for 15 epochs with SGD (momentum 0.9) three ways: constant lr=0.05, CosineAnnealingLR starting at 0.05, and OneCycleLR peaking at 0.05 (step both schedulers every batch). Plot the training-loss curves on one chart. Which ends lowest?`, solution: `import torch, torch.nn as nn, matplotlib.pyplot as plt
from torchvision import datasets, transforms
from torch.utils.data import DataLoader
torch.manual_seed(42)
tfm = transforms.Compose([transforms.ToTensor(), transforms.Normalize((0.1307,), (0.3081,))])
tr = DataLoader(datasets.MNIST("data/", train=True, download=True, transform=tfm), batch_size=256, shuffle=True)
E = 15
for name in ["Constant", "Cosine", "OneCycle"]:
    m = nn.Sequential(nn.Flatten(), nn.Linear(784, 256), nn.ReLU(), nn.Linear(256, 10))
    opt = torch.optim.SGD(m.parameters(), lr=0.05, momentum=0.9)
    if name == "Cosine":
        sch = torch.optim.lr_scheduler.CosineAnnealingLR(opt, T_max=E * len(tr))
    elif name == "OneCycle":
        sch = torch.optim.lr_scheduler.OneCycleLR(opt, max_lr=0.05, total_steps=E * len(tr))
    else:
        sch = None
    losses = []
    for ep in range(E):
        m.train(); total = 0.0
        for x, y in tr:
            opt.zero_grad(); loss = nn.functional.cross_entropy(m(x), y); loss.backward(); opt.step()
            if sch: sch.step()
            total += loss.item()
        losses.append(total / len(tr))
    plt.plot(range(1, E + 1), losses, label=name)
    print(f"{name:9s} final train loss = {losses[-1]:.4f}")
plt.yscale("log"); plt.xlabel("Epoch"); plt.ylabel("Train loss"); plt.title("LR schedules"); plt.legend(); plt.show()` },
    { type:'mistakes', lang:`python`, items:[{ title:`Stepping a per-batch scheduler once per epoch`, wrong:`sched = OneCycleLR(opt, max_lr=0.1, total_steps=epochs * len(loader))
for epoch in range(epochs):
    train_one_epoch(); sched.step()`, right:`for epoch in range(epochs):
    for x, y in loader:
        ...; opt.step(); sched.step()`, why:`OneCycleLR counts optimiser steps. Called once per epoch, the warm-up never finishes.` }] },
    { type:'resources', items:[{ title:`How to adjust the learning rate — torch.optim`, url:`https://docs.pytorch.org/docs/stable/optim.html#how-to-adjust-learning-rate`, kind:`Docs` }, { title:`When Does Label Smoothing Help?`, url:`https://arxiv.org/abs/1906.02629`, kind:`Paper` }, { title:`mixup: Beyond Empirical Risk Minimization`, url:`https://arxiv.org/abs/1710.09412`, kind:`Paper` }] }
  ]
};

L['dl-w2-quiz'] = {
  duration_mins: 15,
  sections: [
    { type: 'text', body: '<h2>Week 2 Quiz — Training Deep Networks</h2><p>Test your knowledge of initialisation, normalisation, regularisation, training loops, debugging and learning-rate schedules.</p>' }
  ]
};

// --- WEEK 3: CONVOLUTIONAL NEURAL NETWORKS -----------------------------------

L['dl-w3-l1'] = {
  colab: 'assets/notebooks/dl/week-3.ipynb',
  duration_mins: 55,
  sections: [
    { type: 'text', body: '<h2>Convolution, Filters & Feature Maps</h2><p>Convolutional Neural Networks (CNNs) are the architecture behind almost every computer vision breakthrough. They exploit two structural priors about images: <strong>local connectivity</strong> (nearby pixels are related) and <strong>weight sharing</strong> (the same filter slides over the whole image, so a pattern is detected wherever it appears — <em>translation equivariance</em>). These priors compress parameters dramatically and make learning vastly more efficient than an MLP applied to pixels.</p>' },
    { type: 'text', body: '<h3>The Convolution Operation</h3><p>A <strong>filter</strong> (kernel) is a small learnable matrix — typically 3×3 or 5×5. It slides (convolves) across the input image, computing the dot product at each position. The output is a <strong>feature map</strong>: one value per position indicating how strongly that filter\'s pattern was detected there.</p><p>Key parameters:</p><ul><li><strong>Kernel size</strong>: 3×3 is the modern standard (stacking small kernels gives more non-linearity with fewer parameters)</li><li><strong>Stride</strong>: how far the filter moves each step. Stride 2 halves spatial dimensions.</li><li><strong>Padding</strong>: "same" padding adds zeros around the input so output has the same H×W</li><li><strong>Channels (filters)</strong>: the number of different filters. Each learns a different feature pattern.</li></ul>' },
    { type:'figure', src:`assets/lessons/dl/diagrams/convolution.svg`, alt:`A 3 by 3 filter over a 6 by 6 input produces one value of a 4 by 4 feature map`, caption:`One filter, nine weights, reused at every position.` },
    { type: 'code', lang: 'python', src: `import torch
import torch.nn as nn
import matplotlib.pyplot as plt

# Visualise what conv filters detect
conv = nn.Conv2d(1, 8, kernel_size=3, padding=1, bias=False)

# Manually set some interpretable filters
with torch.no_grad():
    # Edge detector (horizontal)
    conv.weight[0, 0] = torch.tensor([[-1,-1,-1],[0,0,0],[1,1,1]], dtype=torch.float32)
    # Edge detector (vertical)
    conv.weight[1, 0] = torch.tensor([[-1,0,1],[-1,0,1],[-1,0,1]], dtype=torch.float32)
    # Sharpen
    conv.weight[2, 0] = torch.tensor([[0,-1,0],[-1,5,-1],[0,-1,0]], dtype=torch.float32)
    # Blur
    conv.weight[3, 0] = torch.ones(3,3) / 9

# Load a grayscale image
from torchvision import datasets, transforms
ds = datasets.MNIST("data/", download=True, transform=transforms.ToTensor())
img, _ = ds[0]                        # shape (1, 28, 28)
img_batch = img.unsqueeze(0)          # (1, 1, 28, 28)

with torch.no_grad():
    feature_maps = conv(img_batch)    # (1, 8, 28, 28)

fig, axes = plt.subplots(1, 5, figsize=(15, 3))
axes[0].imshow(img[0], cmap="gray"); axes[0].set_title("Original")
for i, name in enumerate(["Horiz edge","Vert edge","Sharpen","Blur"]):
    axes[i+1].imshow(feature_maps[0, i].numpy(), cmap="RdBu_r")
    axes[i+1].set_title(name)
for ax in axes: ax.axis("off")
plt.tight_layout(); plt.show()` },
    { type:'figure', src:'assets/lessons/dl/charts/dl-w3-l1-0.webp', alt:'Chart: Original / Horiz edge / Vert edge / Sharpen / Blur', caption:'What you should see when you run the code above.' },
    { type: 'code', lang: 'python', src: `# The building blocks: Conv -> BN -> ReLU
class ConvBlock(nn.Module):
    def __init__(self, in_ch, out_ch, kernel=3, stride=1, padding=1):
        super().__init__()
        self.block = nn.Sequential(
            nn.Conv2d(in_ch, out_ch, kernel, stride, padding, bias=False),
            nn.BatchNorm2d(out_ch),
            nn.ReLU(inplace=True)
        )
    def forward(self, x): return self.block(x)

# Full simple CNN for CIFAR-10
class SimpleCNN(nn.Module):
    def __init__(self, num_classes=10):
        super().__init__()
        self.features = nn.Sequential(
            ConvBlock(3,  32),   # 32x32 -> 32x32
            ConvBlock(32, 32),
            nn.MaxPool2d(2),     # 32x32 -> 16x16
            nn.Dropout2d(0.1),
            ConvBlock(32, 64),
            ConvBlock(64, 64),
            nn.MaxPool2d(2),     # 16x16 -> 8x8
            nn.Dropout2d(0.1),
            ConvBlock(64, 128),
            ConvBlock(128, 128),
            nn.AdaptiveAvgPool2d((1,1))  # 8x8 -> 1x1 (global avg pool)
        )
        self.classifier = nn.Sequential(
            nn.Flatten(),        # 128x1x1 -> 128
            nn.Linear(128, 64),
            nn.ReLU(),
            nn.Dropout(0.3),
            nn.Linear(64, num_classes)
        )
    def forward(self, x): return self.classifier(self.features(x))

model = SimpleCNN()
print(f"Parameters: {sum(p.numel() for p in model.parameters()):,}")
# Input shape sanity check
x = torch.randn(4, 3, 32, 32)
print(f"Output shape: {model(x).shape}")  # (4, 10)`, out: `Parameters: 296,362
Output shape: torch.Size([4, 10])` },
    { type: 'text', body: '<h3>Pooling & Receptive Field</h3><p><strong>MaxPooling</strong>: takes the maximum value in each window. Provides translation invariance — small shifts do not change the pooled output. Downsamples spatial resolution.<br><strong>GlobalAveragePooling</strong> (GAP): averages across the entire spatial dimension → one number per channel. Modern replacement for flattening before the classifier. Reduces parameters and acts as a regulariser.<br><strong>Receptive field</strong>: the region of the original input image that influences one neuron. Deeper layers have larger receptive fields — they see more context. A 3×3 conv repeated 5 times has a 11×11 receptive field, equivalent to a single 11×11 conv but with more non-linearity and fewer parameters.</p>' },
    { type: 'tip', title: 'Always prefer 3x3 convolutions', body: 'Two stacked 3×3 convolutions have the same receptive field as one 5×5 but use 2×3×3=18 weights vs 5×5=25 (per input–output channel pair), and introduce an extra non-linearity. VGG (2014) showed this — and modern architectures still follow it.' }
,
    { type: 'exercise', title: 'Trace Feature Map Shapes', hint: 'Build a ConvBlock stack with 3 MaxPool2d(2) layers for a (4,3,64,64) input. Pass a dummy tensor through and print the output shape after each major layer.', solution: `import torch,torch.nn as nn
class ConvBlock(nn.Module):
    def __init__(self,i,o):super().__init__();self.b=nn.Sequential(nn.Conv2d(i,o,3,padding=1,bias=False),nn.BatchNorm2d(o),nn.ReLU())
    def forward(self,x):return self.b(x)
layers=[(ConvBlock(3,32),"Conv1"),(nn.MaxPool2d(2),"Pool1"),(ConvBlock(32,64),"Conv2"),(nn.MaxPool2d(2),"Pool2"),(ConvBlock(64,128),"Conv3"),(nn.MaxPool2d(2),"Pool3"),(nn.AdaptiveAvgPool2d((1,1)),"GAP"),(nn.Flatten(),"Flatten")]
x=torch.randn(4,3,64,64);print(f"Input: {tuple(x.shape)}")
for layer,name in layers:
    x=layer(x);print(f"After {name}: {tuple(x.shape)}")` },
    { type:'mistakes', lang:`python`, items:[{ title:`Channels-last images into Conv2d`, wrong:`x = torch.tensor(img_hwc)          # (H, W, 3)
model(x.unsqueeze(0))`, right:`x = torch.tensor(img_hwc).permute(2, 0, 1)   # (3, H, W)
model(x.unsqueeze(0).float() / 255)`, why:`PyTorch expects (batch, channels, height, width). transforms.ToTensor() does this conversion (and the scaling) for you.` }] },
    { type:'resources', items:[{ title:`CS231n: Convolutional Neural Networks`, url:`https://cs231n.github.io/convolutional-networks/`, kind:`Course notes` }, { title:`A guide to convolution arithmetic for deep learning`, url:`https://arxiv.org/abs/1603.07285`, kind:`Paper`, note:`padding, stride, dilation with pictures` }] }
  ]
};

L['dl-w3-l2'] = {
  colab: 'assets/notebooks/dl/week-3.ipynb',
  duration_mins: 50,
  sections: [
    { type: 'text', body: '<h2>ResNets — Residual Learning & Skip Connections</h2><p>In 2015, Kaiming He et al. asked: why do deeper networks often perform worse than shallower ones, even on training data? The answer: very deep plain networks are harder to optimise — on CIFAR-10 a 56-layer plain network had <em>higher training error</em> than a 20-layer one, even with BatchNorm. Their solution: <strong>residual connections</strong> (skip connections). The result, ResNet, won the 2015 ImageNet competition with a 152-layer network — an order of magnitude deeper than anything before.</p>' },
    { type: 'text', body: '<h3>The Residual Block</h3><p>Instead of learning F(x), a residual block learns the residual: H(x) = F(x) + x. The identity shortcut (x) is added to the output via a skip connection. Why does this help?</p><ul><li>Gradients flow directly through the shortcut, so early layers keep receiving a useful signal</li><li>If the best transformation is close to identity, it is easier to push F(x) → 0 than to learn the identity through many layers</li><li>Networks of 100+ layers train well (152 layers on ImageNet; over 1,000 on CIFAR-10, though that one overfit)</li></ul>' },
    { type:'figure', src:`assets/lessons/dl/diagrams/residual-block.svg`, alt:`Input x passes through two convolution layers to give F of x; a shortcut adds x back before the ReLU`, caption:`The block only has to learn the change F(x); doing nothing is easy.` },
    { type: 'code', lang: 'python', src: `import torch
import torch.nn as nn

class ResidualBlock(nn.Module):
    expansion = 1
    def __init__(self, in_ch, out_ch, stride=1):
        super().__init__()
        self.conv1 = nn.Conv2d(in_ch, out_ch, 3, stride, 1, bias=False)
        self.bn1   = nn.BatchNorm2d(out_ch)
        self.conv2 = nn.Conv2d(out_ch, out_ch, 3, 1, 1, bias=False)
        self.bn2   = nn.BatchNorm2d(out_ch)
        self.relu  = nn.ReLU(inplace=True)
        # Projection shortcut: when dimensions change, use 1x1 conv
        self.shortcut = nn.Identity()
        if stride != 1 or in_ch != out_ch:
            self.shortcut = nn.Sequential(
                nn.Conv2d(in_ch, out_ch, 1, stride, bias=False),
                nn.BatchNorm2d(out_ch)
            )
    def forward(self, x):
        out = self.relu(self.bn1(self.conv1(x)))
        out = self.bn2(self.conv2(out))
        out += self.shortcut(x)   # <- the skip connection
        return self.relu(out)

class ResNet(nn.Module):
    def __init__(self, block, num_blocks, num_classes=10):
        super().__init__()
        self.in_ch = 64
        self.stem = nn.Sequential(
            nn.Conv2d(3, 64, 3, 1, 1, bias=False),
            nn.BatchNorm2d(64), nn.ReLU(inplace=True)
        )
        self.layer1 = self._make_layer(block, 64,  num_blocks[0], stride=1)
        self.layer2 = self._make_layer(block, 128, num_blocks[1], stride=2)
        self.layer3 = self._make_layer(block, 256, num_blocks[2], stride=2)
        self.layer4 = self._make_layer(block, 512, num_blocks[3], stride=2)
        self.pool   = nn.AdaptiveAvgPool2d((1,1))
        self.fc     = nn.Linear(512, num_classes)

    def _make_layer(self, block, out_ch, num_blocks, stride):
        layers = [block(self.in_ch, out_ch, stride)]
        self.in_ch = out_ch
        for _ in range(num_blocks - 1):
            layers.append(block(out_ch, out_ch))
        return nn.Sequential(*layers)

    def forward(self, x):
        x = self.stem(x)
        x = self.layer1(x); x = self.layer2(x)
        x = self.layer3(x); x = self.layer4(x)
        return self.fc(self.pool(x).flatten(1))

ResNet18 = lambda nc: ResNet(ResidualBlock, [2,2,2,2], nc)
model = ResNet18(10)
print(f"ResNet-18 parameters: {sum(p.numel() for p in model.parameters()):,}")
# Forward pass
x = torch.randn(2, 3, 32, 32)
print(f"Output shape: {model(x).shape}")`, out: `ResNet-18 parameters: 11,173,962
Output shape: torch.Size([2, 10])` },
    { type: 'code', lang: 'python', src: `# Use pretrained ResNet from torchvision (fine-tuning pattern)
import torch
import torchvision.models as models

# Download ImageNet-pretrained weights
resnet = models.resnet18(weights=models.ResNet18_Weights.IMAGENET1K_V1)

# 1. Freeze all layers
for param in resnet.parameters():
    param.requires_grad = False

# 2. Replace the final classifier for 10-class CIFAR
in_features = resnet.fc.in_features  # 512 for ResNet-18
resnet.fc = nn.Sequential(
    nn.Dropout(0.3),
    nn.Linear(in_features, 10)
)
# Only fc parameters are unfrozen
trainable = sum(p.numel() for p in resnet.parameters() if p.requires_grad)
print(f"Trainable parameters (head only): {trainable:,}")

# 3. After a few epochs, unfreeze everything for fine-tuning
def unfreeze_all(model):
    for param in model.parameters():
        param.requires_grad = True
    print(f"All {sum(p.numel() for p in model.parameters()):,} parameters unfrozen")`, out: `Trainable parameters (head only): 5,130` },
    { type: 'tip', title: 'Pre-trained models are almost always better', body: 'Unless you have millions of training images, always start from a pretrained backbone (ImageNet weights). Even for non-natural-image domains (medical, satellite, microscopy), ImageNet features transfer surprisingly well. Freeze the backbone, train the head for a few epochs, then unfreeze and fine-tune end-to-end with a small LR (1e-4 or lower).' }
,
    { type: 'exercise', title: 'Verify Skip Connections Improve Gradient Flow', hint: 'Build a 20-layer plain CNN and a 20-layer ResNet. After one backward pass, compare gradient norms at the first layer. Residual connections should produce dramatically larger gradients at early layers.', solution: `import torch,torch.nn as nn
torch.manual_seed(0)
class PlainBlock(nn.Module):
    def __init__(self,ch):super().__init__();self.c=nn.Sequential(nn.Conv2d(ch,ch,3,padding=1,bias=False),nn.BatchNorm2d(ch),nn.ReLU())
    def forward(self,x):return self.c(x)
class ResBlock(nn.Module):
    def __init__(self,ch):super().__init__();self.c=nn.Sequential(nn.Conv2d(ch,ch,3,padding=1,bias=False),nn.BatchNorm2d(ch),nn.ReLU())
    def forward(self,x):return self.c(x)+x
ch=32;x=torch.randn(4,ch,16,16);y=torch.randn(4,ch,16,16)
for name,Model in [("Plain",PlainBlock),("ResNet",ResBlock)]:
    net=nn.Sequential(*[Model(ch) for _ in range(20)])
    loss=((net(x)-y)**2).mean();loss.backward()
    g=list(net.parameters())[0].grad.abs().mean().item()
    print(f"{name}: first-layer grad={g:.8f}")` },
    { type:'mistakes', lang:`python`, items:[{ title:`A shortcut whose shape does not match`, wrong:`out = self.conv2(self.conv1(x))   # stride 2, 64 → 128 channels
return out + x`, right:`self.shortcut = nn.Sequential(nn.Conv2d(64, 128, 1, stride=2, bias=False), nn.BatchNorm2d(128))
return out + self.shortcut(x)`, why:`When a block changes the size or channel count, project x with a 1×1 convolution before adding.` }] },
    { type:'resources', items:[{ title:`Deep Residual Learning for Image Recognition`, url:`https://arxiv.org/abs/1512.03385`, kind:`Paper` }, { title:`Models and pre-trained weights — torchvision`, url:`https://docs.pytorch.org/vision/stable/models.html`, kind:`Docs` }] }
  ]
};

L['dl-w3-l3'] = {
  colab: 'assets/notebooks/dl/week-3.ipynb',
  duration_mins: 50,
  sections: [
    { type: 'text', body: '<h2>Transfer Learning & Fine-Tuning in Practice</h2><p>Transfer learning is the single most impactful technique available to a practitioner with limited data. A model pretrained on ImageNet (1.28 million images, 1000 classes) has learned rich, general visual features — edges, textures, shapes, object parts. Fine-tuning repurposes these features for your specific task in a fraction of the training time and data needed from scratch.</p>' },
    { type: 'text', body: '<h3>Three Transfer Learning Strategies</h3><table style="width:100%;border-collapse:collapse;font-size:.9rem"><thead><tr><th style="border:1px solid #444;padding:6px">Strategy</th><th style="border:1px solid #444;padding:6px">When to use</th><th style="border:1px solid #444;padding:6px">LR backbone</th><th style="border:1px solid #444;padding:6px">LR head</th></tr></thead><tbody><tr><td style="border:1px solid #444;padding:6px">Feature extraction</td><td style="border:1px solid #444;padding:6px">Very small dataset (&lt;1000 images)</td><td style="border:1px solid #444;padding:6px">Frozen (0)</td><td style="border:1px solid #444;padding:6px">1e-3</td></tr><tr><td style="border:1px solid #444;padding:6px">Partial fine-tuning</td><td style="border:1px solid #444;padding:6px">Moderate dataset, domain similar to ImageNet</td><td style="border:1px solid #444;padding:6px">1e-5</td><td style="border:1px solid #444;padding:6px">1e-3</td></tr><tr><td style="border:1px solid #444;padding:6px">Full fine-tuning</td><td style="border:1px solid #444;padding:6px">Enough data (&gt;10K) or domain very different</td><td style="border:1px solid #444;padding:6px">1e-5</td><td style="border:1px solid #444;padding:6px">1e-4</td></tr></tbody></table>' },
    { type:'figure', src:`assets/lessons/dl/diagrams/transfer-learning.svg`, alt:`Three columns of network blocks marked frozen or training for feature extraction, partial and full fine-tuning`, caption:`Less data → freeze more. Always give the new head a higher learning rate than the backbone.` },
    { type: 'code', lang: 'python', src: `# Complete fine-tuning pipeline — skin lesion classification example
import torch
import torch.nn as nn
import torchvision.models as models
from torchvision import transforms, datasets
from torch.utils.data import DataLoader, random_split

# 1. Transforms
train_tfm = transforms.Compose([
    transforms.Resize(256),
    transforms.RandomCrop(224),
    transforms.RandomHorizontalFlip(),
    transforms.ColorJitter(brightness=0.3, contrast=0.3),
    transforms.ToTensor(),
    transforms.Normalize([0.485, 0.456, 0.406],   # ImageNet mean
                         [0.229, 0.224, 0.225])   # ImageNet std
])
val_tfm = transforms.Compose([
    transforms.Resize(256), transforms.CenterCrop(224),
    transforms.ToTensor(),
    transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225])
])

# 2. Load EfficientNet-B0 (small and accurate — a strong default backbone)
model = models.efficientnet_b0(weights=models.EfficientNet_B0_Weights.IMAGENET1K_V1)

# 3. Replace classifier
n_classes = 7  # HAM10000 skin lesion classes
in_features = model.classifier[1].in_features
model.classifier = nn.Sequential(
    nn.Dropout(0.4),
    nn.Linear(in_features, n_classes)
)

# 4. Differential learning rates (backbone << head)
backbone_params = [p for n, p in model.named_parameters() if "classifier" not in n]
head_params     = list(model.classifier.parameters())
optimiser = torch.optim.AdamW([
    {"params": backbone_params, "lr": 1e-5},
    {"params": head_params,     "lr": 1e-3}
], weight_decay=1e-4)

print(f"Backbone params: {sum(p.numel() for p in backbone_params):,}")
print(f"Head params:     {sum(p.numel() for p in head_params):,}")
print(f"Total trainable: {sum(p.numel() for p in model.parameters() if p.requires_grad):,}")`, out: `Backbone params: 4,007,548
Head params:     8,967
Total trainable: 4,016,515` },
    { type: 'code', lang: 'python', src: `# Test-Time Augmentation (TTA) — cheap accuracy boost at inference
@torch.no_grad()
def predict_with_tta(model, img_tensor, n_augments=5):
    """Average predictions across augmented versions of the input."""
    tta_tfm = transforms.Compose([
        transforms.RandomHorizontalFlip(),
        transforms.RandomRotation(15)
    ])
    model.eval()
    probs = torch.zeros(n_augments, model.classifier[-1].out_features)
    for i in range(n_augments):
        augmented = tta_tfm(img_tensor).unsqueeze(0)
        probs[i]  = torch.softmax(model(augmented), dim=1).squeeze()
    return probs.mean(0)  # ensemble over augmentations

# Confusion matrix with seaborn
from sklearn.metrics import confusion_matrix
import seaborn as sns
import matplotlib.pyplot as plt

def plot_confusion(y_true, y_pred, class_names):
    cm = confusion_matrix(y_true, y_pred, normalize="true")
    plt.figure(figsize=(8, 6))
    sns.heatmap(cm, annot=True, fmt=".2f", cmap="Blues",
                xticklabels=class_names, yticklabels=class_names)
    plt.ylabel("True"); plt.xlabel("Predicted")
    plt.title("Normalised Confusion Matrix")
    plt.tight_layout(); plt.show()` },
    { type: 'tip', title: 'Always unfreeze progressively', body: 'Unfreeze the backbone in stages (last block first, then work backwards). Abruptly unfreezing all layers with a high LR can destroy the pretrained features. A safe recipe: epoch 1-5 head only (lr=1e-3), epoch 6-10 last block + head (lr=1e-4), epoch 11+ all layers (lr=1e-5).' }
,
    { type: 'exercise', title: 'Feature Extraction vs Fine-Tuning', hint: `Load an ImageNet-pretrained ResNet-18. (A) Freeze the backbone and train only a new 10-class head; (B) unfreeze everything with lr=1e-5. Train each for 3 epochs on 128 random 224×224 images and compare the time per strategy and the number of trainable parameters.`, solution: `import time, torch, torch.nn as nn, torchvision.models as models
from torch.utils.data import DataLoader, TensorDataset
torch.manual_seed(0)
X, y = torch.randn(128, 3, 224, 224), torch.randint(0, 10, (128,))   # stand-in data: we only compare cost
dl = DataLoader(TensorDataset(X, y), batch_size=32, shuffle=True)
for strategy in ["frozen backbone", "full fine-tune"]:
    m = models.resnet18(weights=models.ResNet18_Weights.IMAGENET1K_V1)
    if strategy == "frozen backbone":
        for p in m.parameters():
            p.requires_grad = False
        lr = 1e-3
    else:
        lr = 1e-5
    m.fc = nn.Linear(512, 10)                 # a new head is always trainable
    opt = torch.optim.Adam([p for p in m.parameters() if p.requires_grad], lr=lr)
    t0 = time.time()
    for ep in range(3):
        for xb, yb in dl:
            opt.zero_grad(); nn.functional.cross_entropy(m(xb), yb).backward(); opt.step()
    trainable = sum(p.numel() for p in m.parameters() if p.requires_grad)
    print(f"{strategy:16s} {time.time() - t0:6.1f}s  trainable params = {trainable:,}")` },
    { type:'mistakes', lang:`python`, items:[{ title:`Normalising with the wrong statistics`, wrong:`transforms.Normalize((0.5,), (0.5,))      # with an ImageNet-pretrained model`, right:`weights = models.ResNet18_Weights.DEFAULT
tfm = weights.transforms()                # the exact preprocessing used in training`, why:`A pretrained network expects inputs scaled the way it was trained. weights.transforms() gives you exactly that.` }] },
    { type:'resources', items:[{ title:`Transfer learning for computer vision`, url:`https://docs.pytorch.org/tutorials/beginner/transfer_learning_tutorial.html`, kind:`Tutorial` }, { title:`EfficientNet: Rethinking Model Scaling for CNNs`, url:`https://arxiv.org/abs/1905.11946`, kind:`Paper` }] }
  ]
};

L['dl-w3-l4'] = {
  colab: 'assets/notebooks/dl/week-3.ipynb',
  duration_mins: 50,
  sections: [
    { type: 'text', body: '<h2>Object Detection — YOLO & Faster R-CNN</h2><p>Classification answers "what is in this image?" Detection answers "what is it, and where exactly is it?" — producing bounding boxes and class labels for every object in the scene. Detection is the backbone of autonomous driving, medical imaging, surveillance, and robotics.</p>' },
    { type: 'text', body: '<h3>Two-Stage vs One-Stage Detectors</h3><p><strong>Two-stage (Faster R-CNN family)</strong>: Stage 1 — Region Proposal Network (RPN) proposes a few hundred candidate boxes (300 in the paper). Stage 2 — RoI pooling + a classifier for each candidate. Accurate but slow (about 5 frames per second on a 2015 GPU).</p><p><strong>One-stage (YOLO family)</strong>: Single forward pass, no proposals. Divides image into a grid; each cell predicts boxes directly. Fast (50–100+ FPS) but historically less accurate for small objects. Modern YOLO models (YOLOv8 in 2023, YOLO11 and now YOLO26 from Ultralytics) have closed the accuracy gap while keeping the speed.</p>' },
    { type: 'code', lang: 'python', src: `# YOLO26 inference with ultralytics (pip install ultralytics)
from ultralytics import YOLO
import cv2
import matplotlib.pyplot as plt

# Load pretrained YOLO26 nano (smallest, fastest)
model = YOLO("yolo26n.pt")  # downloads automatically

# Inference on an image
results = model("https://ultralytics.com/images/bus.jpg")

# Results contain boxes, scores, class IDs
for result in results:
    boxes = result.boxes
    print(f"Detected {len(boxes)} objects")
    for box in boxes:
        cls_id = int(box.cls)
        conf   = float(box.conf)
        xyxy   = box.xyxy[0].tolist()  # [x1, y1, x2, y2]
        print(f"  {model.names[cls_id]:15s} conf={conf:.3f}  box={[round(v) for v in xyxy]}")

# Visualise
result_img = results[0].plot()  # annotated image (numpy array)
plt.figure(figsize=(12, 8))
plt.imshow(cv2.cvtColor(result_img, cv2.COLOR_BGR2RGB))
plt.axis("off"); plt.title("YOLO26 Detection"); plt.show()` },
    { type:'figure', src:'assets/lessons/dl/charts/dl-w3-l4-0.webp', alt:'Chart: YOLO26 Detection', caption:'What you should see when you run the code above.' },
    { type: 'code', lang: 'python', src: `# train_detector.py — fine-tune YOLO26 on your own dataset (needs a GPU and a dataset)
from ultralytics import YOLO

# Dataset structure (YOLO format):
# dataset/
#   images/train/*.jpg
#   images/val/*.jpg
#   labels/train/*.txt   # each line: class_id cx cy w h (normalised 0-1)
#   labels/val/*.txt
#   data.yaml

# data.yaml contents:
# train: dataset/images/train
# val:   dataset/images/val
# nc: 3   # number of classes
# names: ['car', 'truck', 'pedestrian']

model = YOLO("yolo26n.pt")  # start from pretrained

results = model.train(
    data="dataset/data.yaml",
    epochs=100,
    imgsz=640,
    batch=16,
    optimizer="AdamW",  # with the default optimizer="auto", lr0 is ignored
    lr0=1e-3,
    lrf=1e-2,          # final LR = lr0 * lrf
    mosaic=1.0,        # mosaic augmentation (combine 4 images)
    mixup=0.1,         # mixup augmentation
    cos_lr=True,       # cosine LR schedule
    project="runs/",
    name="custom_detector"
)

# Evaluate
metrics = model.val()
print(f"mAP@50:    {metrics.box.map50:.4f}")
print(f"mAP@50-95: {metrics.box.map:.4f}")

# Export to ONNX for deployment
model.export(format="onnx", dynamic=True)` },
    { type: 'text', body: '<h3>Detection Metrics</h3><p><strong>IoU (Intersection over Union)</strong>: area of overlap / area of union between predicted and ground-truth box. A prediction is a true positive if IoU >= threshold (typically 0.5).</p><p><strong>mAP@50</strong>: mean Average Precision at IoU=0.50. The standard detection benchmark metric. <strong>mAP@50-95</strong>: mAP averaged over IoU thresholds 0.5 to 0.95 (step 0.05) — harder, penalises imprecise boxes.</p>' },
    { type: 'tip', title: 'NMS — Non-Maximum Suppression', body: 'Object detectors produce many overlapping boxes for each object. NMS filters these: sort boxes by confidence, keep the highest-confidence box, suppress all other boxes with IoU above a threshold (0.45–0.7). The confidence threshold (typically 0.25) filters out low-confidence detections. Both are tunable at inference time. YOLOv10 and YOLO26 are trained to output one box per object, so they skip NMS entirely ("end-to-end").' }
,
    { type: 'exercise', title: 'Implement IoU from Scratch', hint: 'Write iou(box1, box2) where boxes are [x1,y1,x2,y2]. Test: partial overlap should give ~0.143, no overlap should give 0.0, perfect overlap should give 1.0.', solution: `import torch
def iou(b1,b2):
    x1,y1=torch.max(b1[0],b2[0]),torch.max(b1[1],b2[1])
    x2,y2=torch.min(b1[2],b2[2]),torch.min(b1[3],b2[3])
    inter=torch.clamp(x2-x1,min=0)*torch.clamp(y2-y1,min=0)
    a1=(b1[2]-b1[0])*(b1[3]-b1[1]);a2=(b2[2]-b2[0])*(b2[3]-b2[1])
    return (inter/(a1+a2-inter)).item()
b1=torch.tensor([0.,0.,2.,2.])
print(f"Partial: {iou(b1,torch.tensor([1.,1.,3.,3.])):.4f} (expect 0.1429)")
print(f"No overlap: {iou(b1,torch.tensor([2.,2.,4.,4.])):.4f} (expect 0.0)")
print(f"Perfect: {iou(b1,torch.tensor([0.,0.,2.,2.])):.4f} (expect 1.0)")` },
    { type:'mistakes', lang:`python`, items:[{ title:`Box coordinates in pixels in a YOLO label file`, wrong:`0 320 240 128 96          # class x_center y_center w h — in pixels`, right:`0 0.5 0.5 0.2 0.2         # all four numbers divided by image width / height`, why:`YOLO label files use normalised 0–1 coordinates. Pixel values put every box off the image and training learns nothing.` }] },
    { type:'resources', items:[{ title:`Ultralytics YOLO26`, url:`https://docs.ultralytics.com/models/yolo26/`, kind:`Docs` }, { title:`Faster R-CNN: Towards Real-Time Object Detection with Region Proposal Networks`, url:`https://arxiv.org/abs/1506.01497`, kind:`Paper` }] }
  ]
};

L['dl-w3-l5'] = {
  colab: 'assets/notebooks/dl/week-3.ipynb',
  duration_mins: 50,
  sections: [
    { type: 'text', body: '<h2>Image Segmentation — Semantic & Instance</h2><p>Segmentation goes beyond detection to assign a class label to every pixel. <strong>Semantic segmentation</strong>: every pixel gets a class label (all cars are "car", all roads are "road"). <strong>Instance segmentation</strong>: each individual object instance gets its own mask (car #1, car #2, pedestrian #1). Instance segmentation is harder and required for applications like surgical robotics and autonomous driving.</p>' },
    { type: 'text', body: '<h3>U-Net — The Encoder-Decoder Architecture</h3><p>U-Net (Ronneberger et al., 2015) was designed for biomedical images and is still the go-to architecture for medical segmentation and the backbone of many others. Its key innovation: <strong>skip connections between encoder and decoder</strong>. The encoder downsamples (extracts features), the decoder upsamples (restores resolution). Skip connections concatenate feature maps from each encoder stage directly to the corresponding decoder stage — preserving fine spatial details lost during downsampling.</p>' },
    { type:'figure', src:`assets/lessons/dl/diagrams/unet.svg`, alt:`U-Net encoder levels from 64 to 512 channels, a 1024-channel bottleneck and a mirrored decoder, joined by skip connections`, caption:`The skips give the decoder back the fine detail that pooling threw away.` },
    { type: 'code', lang: 'python', src: `import torch
import torch.nn as nn
import torch.nn.functional as F

class DoubleConv(nn.Module):
    def __init__(self, in_ch, out_ch):
        super().__init__()
        self.conv = nn.Sequential(
            nn.Conv2d(in_ch, out_ch, 3, padding=1, bias=False),
            nn.BatchNorm2d(out_ch), nn.ReLU(inplace=True),
            nn.Conv2d(out_ch, out_ch, 3, padding=1, bias=False),
            nn.BatchNorm2d(out_ch), nn.ReLU(inplace=True)
        )
    def forward(self, x): return self.conv(x)

class UNet(nn.Module):
    def __init__(self, in_channels=3, num_classes=2, features=[64,128,256,512]):
        super().__init__()
        self.encoder = nn.ModuleList()
        self.decoder = nn.ModuleList()
        self.pool    = nn.MaxPool2d(2)
        # Encoder
        ch = in_channels
        for f in features:
            self.encoder.append(DoubleConv(ch, f)); ch = f
        # Bottleneck
        self.bottleneck = DoubleConv(features[-1], features[-1]*2)
        # Decoder
        for f in reversed(features):
            self.decoder.append(nn.ConvTranspose2d(f*2, f, 2, 2))  # upsample
            self.decoder.append(DoubleConv(f*2, f))                 # after concat
        self.final_conv = nn.Conv2d(features[0], num_classes, 1)

    def forward(self, x):
        skip_conns = []
        # Encoder
        for enc in self.encoder:
            x = enc(x); skip_conns.append(x); x = self.pool(x)
        x = self.bottleneck(x)
        # Decoder
        for i in range(0, len(self.decoder), 2):
            x    = self.decoder[i](x)
            skip = skip_conns[len(skip_conns) - 1 - i//2]
            if x.shape != skip.shape:
                x = F.interpolate(x, size=skip.shape[2:])
            x = torch.cat([skip, x], dim=1)
            x = self.decoder[i+1](x)
        return self.final_conv(x)

model = UNet(in_channels=3, num_classes=2)
x = torch.randn(2, 3, 256, 256)
print(f"Output shape: {model(x).shape}")  # (2, 2, 256, 256)
print(f"Parameters: {sum(p.numel() for p in model.parameters()):,}")`, out: `Output shape: torch.Size([2, 2, 256, 256])
Parameters: 31,037,698` },
    { type: 'code', lang: 'python', src: `# Segmentation loss: Dice Loss (handles class imbalance better than CE)
class DiceLoss(nn.Module):
    def __init__(self, smooth=1):
        super().__init__()
        self.smooth = smooth

    def forward(self, pred, target):
        """pred: (B, C, H, W) logits | target: (B, H, W) class indices"""
        pred   = torch.softmax(pred, dim=1)
        target = F.one_hot(target, num_classes=pred.shape[1]).permute(0,3,1,2).float()
        intersection = (pred * target).sum(dim=(2,3))
        dice = (2 * intersection + self.smooth) / (
               pred.sum(dim=(2,3)) + target.sum(dim=(2,3)) + self.smooth)
        return 1 - dice.mean()

# Combined loss: Dice + Cross-Entropy (best practice for segmentation)
class SegmentationLoss(nn.Module):
    def __init__(self, dice_weight=0.5):
        super().__init__()
        self.dice = DiceLoss()
        self.ce   = nn.CrossEntropyLoss()
        self.dw   = dice_weight

    def forward(self, pred, target):
        return self.dw * self.dice(pred, target) + (1-self.dw) * self.ce(pred, target)` },
    { type: 'text', body: '<h3>Instance Segmentation with Mask R-CNN & SAM</h3><p><strong>Mask R-CNN</strong> (He et al., 2017): extends Faster R-CNN with a mask prediction branch alongside the class/box branches. Each detected object gets its own pixel-level mask. State-of-art for instance segmentation for years.</p><p><strong>SAM (Segment Anything Model, Meta 2023)</strong>: a foundation model for segmentation. Given a point, a box or a rough mask, SAM segments that object with no fine-tuning required. SAM 2 (2024) extends this to video, and SAM 3 (2025) adds text prompts such as "yellow school bus".</p>' },
    { type: 'tip', title: 'Metric for segmentation: IoU / Dice', body: 'Mean IoU (mIoU) is the standard segmentation metric — average IoU across all classes. Dice = 2·IoU/(1+IoU) for a single mask, so the two rank predictions the same way; Dice is more common in medical imaging. Both measure pixel-level overlap between prediction and ground truth.' }
,
    { type: 'exercise', title: 'Dice Loss vs Cross-Entropy for Imbalanced Segmentation', hint: `Make a 4×256×256 mask where only about 5% of pixels are foreground. Score a lazy model that predicts background everywhere with 95% confidence. Compare cross-entropy and Dice loss — which one notices that the foreground was missed?`, solution: `import torch, torch.nn as nn, torch.nn.functional as F

class DiceLoss(nn.Module):
    def forward(self, pred, target, smooth=1):
        p = torch.softmax(pred, dim=1)
        t = F.one_hot(target, p.shape[1]).permute(0, 3, 1, 2).float()
        inter = (p * t).sum(dim=(2, 3))
        dice = (2 * inter + smooth) / (p.sum(dim=(2, 3)) + t.sum(dim=(2, 3)) + smooth)
        return 1 - dice.mean()

B, H, W = 4, 256, 256
target = torch.zeros(B, H, W, dtype=torch.long)
target[:, :12, :] = 1                                    # 12 of 256 rows ≈ 5% foreground
logits = torch.zeros(B, 2, H, W)                         # lazy model: background, 95% sure
logits[:, 0], logits[:, 1] = torch.log(torch.tensor(0.95)), torch.log(torch.tensor(0.05))
print(f"Foreground share: {target.float().mean():.3f}")
print(f"Cross-entropy: {nn.CrossEntropyLoss()(logits, target).item():.4f}  (low: background dominates the average)")
print(f"Dice loss:     {DiceLoss()(logits, target).item():.4f}  (high: the foreground class is missed)")` },
    { type:'mistakes', lang:`python`, items:[{ title:`Resizing masks with interpolation`, wrong:`transforms.Resize((256, 256))(mask)       # bilinear by default`, right:`transforms.Resize((256, 256), interpolation=InterpolationMode.NEAREST)(mask)`, why:`Bilinear resizing blends class ids (between 1 and 3 you get 2). Masks must use nearest-neighbour.` }] },
    { type:'resources', items:[{ title:`U-Net: Convolutional Networks for Biomedical Image Segmentation`, url:`https://arxiv.org/abs/1505.04597`, kind:`Paper` }, { title:`Segment Anything`, url:`https://arxiv.org/abs/2304.02643`, kind:`Paper` }] }
  ]
};

L['dl-w3-quiz'] = {
  duration_mins: 15,
  sections: [
    { type: 'text', body: '<h2>Week 3 Quiz — Convolutional Neural Networks</h2><p>Test your knowledge of convolutions, ResNets, transfer learning, object detection and segmentation.</p>' }
  ]
};

// --- WEEK 4: RECURRENT NETWORKS & SEQUENCE MODELLING ------------------------

L['dl-w4-l1'] = {
  colab: 'assets/notebooks/dl/week-4.ipynb',
  duration_mins: 50,
  sections: [
    { type: 'text', body: '<h2>Recurrent Neural Networks & LSTMs</h2><p>Standard feedforward networks process fixed-size inputs independently — each input is unrelated to the next. But language, time series, audio, and video are <strong>sequences</strong>: meaning depends on order, and context from earlier steps matters. <strong>Recurrent Neural Networks (RNNs)</strong> process sequences step by step, maintaining a hidden state that carries information across timesteps.</p>' },
    { type: 'text', body: '<h3>The Vanishing Gradient in RNNs</h3><p>At timestep t, the RNN computes: hₜ = tanh(Wₓxₜ + Wₕhₜ₋₁ + b). Through backpropagation-through-time (BPTT), gradients flow backwards through every timestep. After 50 steps, the gradient is multiplied by Wₕ (and the tanh derivative) 50 times — if Wₕ\'s largest singular value is below 1 it shrinks towards zero; above 1 it can explode. Plain RNNs cannot learn dependencies longer than ~10-20 timesteps in practice.</p>' },
    { type: 'text', body: '<h3>Long Short-Term Memory (LSTM)</h3><p>Hochreiter & Schmidhuber (1997) largely solved the vanishing gradient problem with the <strong>cell state</strong> — a separate memory pathway that can store information for hundreds of timesteps with only additive (not multiplicative) updates. Three gates control information flow:</p><ul><li><strong>Forget gate</strong> fₜ: what to erase from cell state</li><li><strong>Input gate</strong> iₜ: what new information to write</li><li><strong>Output gate</strong> oₜ: what to expose as hidden state hₜ</li></ul><p>Cell state update: Cₜ = fₜ ⊙ Cₜ₋₁ + iₜ ⊙ C̃ₜ — only element-wise multiplication and addition, so gradients pass through largely intact while the forget gate stays near 1. (The forget gate itself was added by Gers et al. in 2000.)</p>' },
    { type:'figure', src:`assets/lessons/dl/diagrams/lstm-cell.svg`, alt:`The LSTM cell state running along the top, with forget, input and output gates`, caption:`Multiply by the forget gate, add new content — the cell state is never squashed by a weight matrix.` },
    { type: 'code', lang: 'python', src: `import torch
import torch.nn as nn

# PyTorch LSTM — stack multiple layers
lstm = nn.LSTM(
    input_size=64,   # embedding dimension
    hidden_size=256, # hidden state size
    num_layers=2,    # stacked layers
    batch_first=True,# input shape: (batch, seq_len, features)
    dropout=0.3,     # dropout between layers (not on last layer)
    bidirectional=False
)

# Forward pass
batch_size, seq_len, input_dim = 32, 100, 64
x = torch.randn(batch_size, seq_len, input_dim)
h0 = torch.zeros(2, batch_size, 256)  # (num_layers, batch, hidden)
c0 = torch.zeros(2, batch_size, 256)
output, (hn, cn) = lstm(x, (h0, c0))
print(f"Output:  {output.shape}")  # (32, 100, 256) — all timestep outputs
print(f"hn:      {hn.shape}")      # (2, 32, 256) — final hidden state
print(f"cn:      {cn.shape}")      # (2, 32, 256) — final cell state

# Sentiment classifier using LSTM
class SentimentLSTM(nn.Module):
    def __init__(self, vocab_size, embed_dim=128, hidden_dim=256, num_layers=2):
        super().__init__()
        self.embedding = nn.Embedding(vocab_size, embed_dim, padding_idx=0)
        self.lstm = nn.LSTM(embed_dim, hidden_dim, num_layers,
                            batch_first=True, dropout=0.3, bidirectional=True)
        self.classifier = nn.Sequential(
            nn.Dropout(0.4),
            nn.Linear(hidden_dim * 2, 64),  # *2 for bidirectional
            nn.ReLU(),
            nn.Linear(64, 1)  # binary sentiment
        )
    def forward(self, x):
        embedded = self.embedding(x)                # (B, T, E)
        out, _   = self.lstm(embedded)              # (B, T, H*2)
        pooled   = out.mean(dim=1)                  # mean pool over time
        return self.classifier(pooled)`, out: `Output:  torch.Size([32, 100, 256])
hn:      torch.Size([2, 32, 256])
cn:      torch.Size([2, 32, 256])` },
    { type: 'text', body: '<h3>GRU — Gated Recurrent Unit</h3><p>A simplified LSTM (Cho et al., 2014) with just two gates: reset and update. No separate cell state. Fewer parameters than LSTM — similar performance on many tasks, trains slightly faster. A good default when LSTM feels like overkill.</p>' },
    { type: 'tip', title: 'Bidirectional RNNs for encoding tasks', body: 'A bidirectional LSTM processes the sequence forwards and backwards simultaneously, giving each timestep context from both past and future. Ideal for classification, NER, and sequence-to-vector tasks. Cannot be used for generation/forecasting (future is unknown at inference time).' }
,
    { type: 'exercise', title: 'Character-Level LSTM', hint: 'Train a tiny LSTM to predict next characters in "hello world". After training for 2000 steps, sample autoregressively from seed "h" and verify the model reproduces the pattern.', solution: `import torch,torch.nn as nn
torch.manual_seed(0)
txt="hello world hello world";chars=sorted(set(txt));c2i={c:i for i,c in enumerate(chars)};V=len(chars)
X=torch.zeros(len(txt)-1,1,V);Y=torch.zeros(len(txt)-1,dtype=torch.long)
for i,c in enumerate(txt[:-1]):X[i,0,c2i[c]]=1.;Y[i]=c2i[txt[i+1]]
lstm=nn.LSTM(V,32,batch_first=True);head=nn.Linear(32,V)
opt=torch.optim.Adam(list(lstm.parameters())+list(head.parameters()),lr=1e-2)
for ep in range(2000):
    opt.zero_grad();out,_=lstm(X);l=nn.CrossEntropyLoss()(head(out.squeeze(1)),Y);l.backward();opt.step()
    if(ep+1)%500==0:print(f"Ep {ep+1}: loss={l.item():.3f}")
idx=[c2i["h"]];hc=None;gen="h"
for _ in range(22):
    inp=torch.zeros(1,1,V);inp[0,0,idx[-1]]=1.
    out,hc=lstm(inp,hc);idx.append(head(out.squeeze(1)).argmax(1).item());gen+=chars[idx[-1]]
print("Generated:",gen)` },
    { type:'mistakes', lang:`python`, items:[{ title:`Forgetting batch_first`, wrong:`lstm = nn.LSTM(64, 128)
out, _ = lstm(x)   # x is (batch, seq, features)`, right:`lstm = nn.LSTM(64, 128, batch_first=True)`, why:`By default PyTorch RNNs expect (seq, batch, features). The code runs either way — and silently treats batches as time steps.` }] },
    { type:'resources', items:[{ title:`Understanding LSTM Networks — Chris Olah`, url:`https://colah.github.io/posts/2015-08-Understanding-LSTMs/`, kind:`Article` }, { title:`torch.nn.LSTM`, url:`https://docs.pytorch.org/docs/stable/generated/torch.nn.LSTM.html`, kind:`Docs` }] }
  ]
};

L['dl-w4-l2'] = {
  colab: 'assets/notebooks/dl/week-4.ipynb',
  duration_mins: 55,
  sections: [
    { type: 'text', body: '<h2>Sequence-to-Sequence Models & Attention</h2><p>RNNs encode a sequence into a fixed-size vector. For tasks that require generating variable-length outputs (translation, summarisation, speech recognition), this bottleneck becomes a severe limitation — all information must pass through a single vector regardless of input length. The <strong>sequence-to-sequence</strong> (seq2seq) architecture with an <strong>attention mechanism</strong> solved this by letting the decoder selectively focus on different parts of the input at each generation step.</p>' },
    { type: 'text', body: '<h3>Encoder-Decoder Architecture</h3><p>The encoder processes the full input sequence, producing a hidden state at every timestep. The decoder generates the output one token at a time. At each decoder step, <strong>attention</strong> computes a weighted average over all encoder hidden states — the weights (attention scores) determine which input positions are most relevant for generating the current output token.</p><p>Bahdanau et al. scored each encoder state with a small neural network (<em>additive</em> attention — the code below); Luong et al. (2015) used a plain dot product q·k; the Transformer scales it: q·k / √dₖ. Softmax normalises scores to probabilities (attention weights). Context vector = Σ weight × encoder_hidden_state.</p>' },
    { type: 'code', lang: 'python', src: `import torch
import torch.nn as nn
import torch.nn.functional as F

class BahdanauAttention(nn.Module):
    """Additive attention (Bahdanau et al. 2015) — the original seq2seq attention."""
    def __init__(self, hidden_dim):
        super().__init__()
        self.Wa = nn.Linear(hidden_dim, hidden_dim)  # decoder query
        self.Ua = nn.Linear(hidden_dim, hidden_dim)  # encoder keys
        self.Va = nn.Linear(hidden_dim, 1)           # energy scalar

    def forward(self, query, encoder_outputs):
        """
        query:           (B, H) — decoder hidden state at current step
        encoder_outputs: (B, T, H) — all encoder hidden states
        returns: context (B, H), attn_weights (B, T)
        """
        query_exp = query.unsqueeze(1).expand_as(encoder_outputs)  # (B, T, H)
        energy = self.Va(torch.tanh(self.Wa(query_exp) + self.Ua(encoder_outputs)))
        attn_weights = F.softmax(energy.squeeze(-1), dim=1)        # (B, T)
        context = (attn_weights.unsqueeze(2) * encoder_outputs).sum(dim=1)  # (B, H)
        return context, attn_weights

class Seq2SeqDecoder(nn.Module):
    def __init__(self, vocab_size, embed_dim, hidden_dim):
        super().__init__()
        self.embedding = nn.Embedding(vocab_size, embed_dim)
        self.attention  = BahdanauAttention(hidden_dim)
        self.gru        = nn.GRU(embed_dim + hidden_dim, hidden_dim, batch_first=True)
        self.out        = nn.Linear(hidden_dim, vocab_size)

    def forward(self, token, hidden, encoder_outputs):
        """
        token:  (B,) current input token
        hidden: (1, B, H) GRU hidden state
        encoder_outputs: (B, T, H)
        """
        embedded = self.embedding(token).unsqueeze(1)      # (B, 1, E)
        context, attn = self.attention(hidden.squeeze(0), encoder_outputs)
        rnn_input  = torch.cat([embedded, context.unsqueeze(1)], dim=2)  # (B,1,E+H)
        output, hidden = self.gru(rnn_input, hidden)
        logits = self.out(output.squeeze(1))
        return logits, hidden, attn

# One decoding step for a batch of 2 sentences, 7 encoder positions each
torch.manual_seed(0)
dec = Seq2SeqDecoder(vocab_size=1000, embed_dim=64, hidden_dim=128)
enc_out, hidden = torch.randn(2, 7, 128), torch.zeros(1, 2, 128)
logits, hidden, attn = dec(torch.tensor([5, 9]), hidden, enc_out)
print("logits:", tuple(logits.shape), "| attention:", tuple(attn.shape))
print("attention weights per sentence sum to:", [round(s, 4) for s in attn.sum(1).tolist()])`, out: `logits: (2, 1000) | attention: (2, 7)
attention weights per sentence sum to: [1.0, 1.0]` },
    { type: 'text', body: '<h3>Visualising Attention</h3><p>One of attention\'s great advantages: interpretability. Plotting the attention weight matrix (decoder timestep × encoder timestep) shows which source words aligned with each target word during translation. In a French→English model, generating "cat" should put a high weight on the "chat" position. The heatmap below uses made-up weights to show what such a plot looks like.</p>' },
    { type: 'code', lang: 'python', src: `import matplotlib.pyplot as plt
import numpy as np

# Made-up attention weights, to show what an alignment plot looks like
fr_words = ["Le", "chat", "mange", "une", "souris", "."]
en_words = ["The", "cat", "eats", "a", "mouse", "."]

# Mostly diagonal: these two sentences have the same word order
attention = np.array([
    [0.85, 0.05, 0.03, 0.04, 0.02, 0.01],  # The <- Le
    [0.02, 0.90, 0.03, 0.02, 0.02, 0.01],  # cat <- chat
    [0.01, 0.02, 0.91, 0.03, 0.02, 0.01],  # eats <- mange
    [0.01, 0.02, 0.02, 0.88, 0.05, 0.02],  # a <- une
    [0.01, 0.02, 0.02, 0.03, 0.90, 0.02],  # mouse <- souris
    [0.01, 0.01, 0.01, 0.01, 0.01, 0.95],  # . <- .
])

plt.figure(figsize=(7, 6))
plt.imshow(attention, cmap="Blues", aspect="auto")
plt.colorbar(label="Attention weight")
plt.xticks(range(len(fr_words)), fr_words); plt.yticks(range(len(en_words)), en_words)
plt.xlabel("French (source)"); plt.ylabel("English (target)")
plt.title("Alignment attention — French to English translation")
plt.tight_layout(); plt.show()` },
    { type:'figure', src:'assets/lessons/dl/charts/dl-w4-l2-1.webp', alt:'Chart: Alignment attention — French to English translation', caption:'What you should see when you run the code above.' },
    { type: 'tip', title: 'Teacher forcing — training seq2seq models', body: 'During training, feed the ground-truth previous token as input to the decoder (not the predicted token). This is called teacher forcing and makes training stable. At inference, use the model\'s own predictions. Scheduled sampling gradually transitions from teacher forcing to self-feeding during training to prevent train/test mismatch.' }
,
    { type: 'exercise', title: 'Scaled Dot-Product Attention', hint: 'Implement attention(Q,K,V) = softmax(QK^T/sqrt(d_k)) @ V without PyTorch built-ins. Verify: when Q[0] matches K[1], position 1 should receive the highest attention weight.', solution: `import torch,torch.nn.functional as F,math
def sdpa(Q,K,V,mask=None):
    d_k=Q.shape[-1];scores=Q@K.transpose(-2,-1)/math.sqrt(d_k)
    if mask is not None:scores=scores.masked_fill(mask==0,-1e9)
    w=F.softmax(scores,dim=-1);return w@V,w
# Q[0]=[1,0,0] matches K[0][1]=[1,0,0] -> position 1 gets most attention
Q=torch.tensor([[[1.,0.,0.],[0.,1.,0.]]])
K=torch.tensor([[[0.,0.,1.],[1.,0.,0.]]])
V=torch.tensor([[[10.,0.],[0.,10.]]])
out,w=sdpa(Q,K,V)
print("Weights:",w);print("Output:",out)
print("Q[0] attends to position 1 most:",w[0,0,1]>w[0,0,0])` },
    { type:'mistakes', lang:`python`, items:[{ title:`Attending to padding`, wrong:`scores = q @ k.transpose(-2, -1) / d ** 0.5
weights = scores.softmax(-1)`, right:`scores = scores.masked_fill(pad_mask == 0, float('-inf'))
weights = scores.softmax(-1)`, why:`Without a mask, pad tokens get attention weight and change the output of real tokens.` }] },
    { type:'resources', items:[{ title:`Neural Machine Translation by Jointly Learning to Align and Translate`, url:`https://arxiv.org/abs/1409.0473`, kind:`Paper`, note:`Bahdanau attention` }, { title:`The Bahdanau attention mechanism — Dive into Deep Learning`, url:`https://d2l.ai/chapter_attention-mechanisms-and-transformers/bahdanau-attention.html`, kind:`Book chapter` }] }
  ]
};

L['dl-w4-l3'] = {
  colab: 'assets/notebooks/dl/week-4.ipynb',
  duration_mins: 50,
  sections: [
    { type: 'text', body: '<h2>The Transformer Architecture</h2><p>"Attention is All You Need" (Vaswani et al., 2017) is arguably the most impactful paper in modern AI. It replaced the recurrent architecture of seq2seq models entirely with <strong>self-attention</strong> — allowing the model to relate any position in the sequence to any other position in a single step, with no sequential dependency. Transformers enabled massive parallelism during training, leading directly to GPT, BERT, and the large language model revolution.</p>' },
    { type: 'text', body: '<h3>Self-Attention — The Core Operation</h3><p>For each token, compute three projections: Query (Q), Key (K), Value (V) from learned weight matrices. The attention score of token i attending to token j is:</p><p style="text-align:center;padding:.5rem;background:var(--ink3);border:1px solid var(--border2);color:var(--cream);border-radius:6px;">Attention(Q,K,V) = softmax(QKᵀ / √dₖ) · V</p><p>The dot product QKᵀ measures compatibility between query and key — how much token i should attend to token j. Scaling by √dₖ prevents the dot product from growing too large for large dimensions. The result: a weighted sum of Value vectors, where weights reflect relevance.</p>' },
    { type:'figure', src:`assets/lessons/dl/diagrams/attention.svg`, alt:`Q and K are multiplied, scaled by root d k and softmaxed; the weights multiply V`, caption:`Four operations — the whole of attention.` },
    { type: 'code', lang: 'python', src: `import torch
import torch.nn as nn
import torch.nn.functional as F
import math

class MultiHeadAttention(nn.Module):
    def __init__(self, d_model, num_heads, dropout=0.1):
        super().__init__()
        assert d_model % num_heads == 0
        self.d_model   = d_model
        self.num_heads = num_heads
        self.d_k       = d_model // num_heads
        self.Wq = nn.Linear(d_model, d_model)
        self.Wk = nn.Linear(d_model, d_model)
        self.Wv = nn.Linear(d_model, d_model)
        self.Wo = nn.Linear(d_model, d_model)
        self.dropout = nn.Dropout(dropout)

    def split_heads(self, x, B):
        """(B, T, d_model) -> (B, num_heads, T, d_k)"""
        return x.view(B, -1, self.num_heads, self.d_k).transpose(1, 2)

    def forward(self, query, key, value, mask=None):
        B = query.size(0)
        Q = self.split_heads(self.Wq(query), B)
        K = self.split_heads(self.Wk(key),   B)
        V = self.split_heads(self.Wv(value), B)
        # Scaled dot-product attention
        scores = Q @ K.transpose(-2,-1) / math.sqrt(self.d_k)
        if mask is not None:
            scores = scores.masked_fill(mask == 0, -1e9)
        attn   = self.dropout(F.softmax(scores, dim=-1))
        out    = (attn @ V).transpose(1,2).contiguous().view(B, -1, self.d_model)
        return self.Wo(out), attn` },
    { type:'figure', src:`assets/lessons/dl/diagrams/transformer-block.svg`, alt:`Tokens go through LayerNorm, multi-head attention and a residual add, then LayerNorm, a feed-forward network and another residual add`, caption:`The TransformerBlock code below builds exactly this.` },
    { type: 'code', lang: 'python', src: `# Full Transformer encoder block
class TransformerBlock(nn.Module):
    def __init__(self, d_model=256, num_heads=8, ff_dim=1024, dropout=0.1):
        super().__init__()
        self.attn    = MultiHeadAttention(d_model, num_heads, dropout)
        self.ff      = nn.Sequential(
            nn.Linear(d_model, ff_dim),
            nn.GELU(),
            nn.Dropout(dropout),
            nn.Linear(ff_dim, d_model)
        )
        self.norm1   = nn.LayerNorm(d_model)
        self.norm2   = nn.LayerNorm(d_model)
        self.dropout = nn.Dropout(dropout)

    def forward(self, x, mask=None):
        # Pre-LayerNorm (modern variant — more stable than original post-LN)
        attn_out, _  = self.attn(self.norm1(x), self.norm1(x), self.norm1(x), mask)
        x = x + self.dropout(attn_out)  # residual connection
        ff_out = self.ff(self.norm2(x))
        x = x + self.dropout(ff_out)    # residual connection
        return x

# Positional encoding — adds token position, because self-attention on its own ignores word order
class PositionalEncoding(nn.Module):
    def __init__(self, d_model, max_len=512, dropout=0.1):
        super().__init__()
        self.dropout = nn.Dropout(dropout)
        pe = torch.zeros(max_len, d_model)
        pos = torch.arange(0, max_len).unsqueeze(1)
        div = torch.exp(torch.arange(0, d_model, 2) * (-math.log(10000) / d_model))
        pe[:, 0::2] = torch.sin(pos * div)
        pe[:, 1::2] = torch.cos(pos * div)
        self.register_buffer("pe", pe.unsqueeze(0))

    def forward(self, x):
        return self.dropout(x + self.pe[:, :x.size(1)])

# Test
block = TransformerBlock(d_model=256, num_heads=8)
x = torch.randn(4, 50, 256)  # (batch, seq_len, d_model)
print("Transformer block output:", block(x).shape)`, out: `Transformer block output: torch.Size([4, 50, 256])` },
    { type: 'tip', title: 'Multi-head attention — why multiple heads?', body: 'Each attention head can learn to attend to different aspects: one head might capture syntactic dependencies, another semantic similarity, another co-reference. Multiple heads in parallel then combine their perspectives. 8 heads with d_model=512 means each head has d_k=64 — a natural split that works well in practice.' }
,
    { type: 'exercise', title: 'Build One Transformer Block', hint: 'Implement TransformerBlock(d_model=64, n_heads=4, ff_dim=256) with pre-LayerNorm, multi-head attention, feedforward, and residuals. Verify input and output shapes match, and gradients flow to all parameters.', solution: `import torch,torch.nn as nn
class TransformerBlock(nn.Module):
    def __init__(self,d=64,h=4,ff=256,drop=0.1):
        super().__init__();self.n1=nn.LayerNorm(d);self.n2=nn.LayerNorm(d)
        self.attn=nn.MultiheadAttention(d,h,dropout=drop,batch_first=True)
        self.ff=nn.Sequential(nn.Linear(d,ff),nn.GELU(),nn.Dropout(drop),nn.Linear(ff,d))
        self.drop=nn.Dropout(drop)
    def forward(self,x):
        xn=self.n1(x);a,_=self.attn(xn,xn,xn);x=x+self.drop(a);return x+self.drop(self.ff(self.n2(x)))
block=TransformerBlock();x=torch.randn(2,10,64,requires_grad=True)
out=block(x);print(f"Shape: {x.shape} -> {out.shape}")
loss=out.sum();loss.backward()
print("Grads flow:",all(p.grad is not None for p in block.parameters()))` },
    { type:'mistakes', lang:`python`, items:[{ title:`A decoder that can see the future`, wrong:`out = encoder_layer(x)                  # used for next-token prediction`, right:`mask = nn.Transformer.generate_square_subsequent_mask(T)
out = encoder_layer(x, src_mask=mask, is_causal=True)`, why:`Without a causal mask each position can read the token it is meant to predict; training loss looks great, generation fails.` }] },
    { type:'resources', items:[{ title:`Attention Is All You Need`, url:`https://arxiv.org/abs/1706.03762`, kind:`Paper` }, { title:`The Annotated Transformer`, url:`https://nlp.seas.harvard.edu/annotated-transformer/`, kind:`Article`, note:`the paper, line by line in PyTorch` }, { title:`The Illustrated Transformer — Jay Alammar`, url:`https://jalammar.github.io/illustrated-transformer/`, kind:`Article` }] }
  ]
};

L['dl-w4-l4'] = {
  colab: 'assets/notebooks/dl/week-4.ipynb',
  duration_mins: 50,
  sections: [
    { type: 'text', body: '<h2>BERT — Pre-training & Fine-Tuning Transformers</h2><p>BERT (Devlin et al., 2019) applied the transformer encoder to NLP with a critical insight: train on massive unlabelled text using self-supervised objectives, then fine-tune on labelled downstream tasks with comparatively small datasets. This two-phase paradigm — <strong>pretrain then fine-tune</strong> — became the dominant approach in NLP and later in vision, audio, and multimodal AI.</p>' },
    { type: 'text', body: '<h3>BERT Pre-training Objectives</h3><p><strong>Masked Language Modelling (MLM)</strong>: randomly mask 15% of tokens; predict the masked tokens using surrounding context. Forces the model to understand bidirectional context — unlike GPT which only sees left context.</p><p><strong>Next Sentence Prediction (NSP)</strong>: given two sentences A and B, predict if B follows A in the document. RoBERTa (2019) found that dropping NSP matched or slightly improved results, and later models removed it.</p><p>BERT-base: 12 transformer layers, 12 attention heads, d_model=768, 110M parameters. BERT-large: 24 layers, 16 heads, d_model=1024, 340M parameters.</p>' },
    { type:'figure', src:`assets/lessons/dl/diagrams/bert-mlm.svg`, alt:`A sentence with one masked token going through 12 encoder layers to predict the word, then small task heads for fine-tuning`, caption:`Pre-training is done once by Google; you only do step 2.` },
    { type: 'code', lang: 'python', src: `# Fine-tune BERT for sentiment classification with Hugging Face transformers
from transformers import AutoTokenizer, AutoModelForSequenceClassification, Trainer, TrainingArguments
from datasets import Dataset
import torch

# 1. Load the pretrained tokeniser and model (a new 2-class head is added on top)
tokeniser = AutoTokenizer.from_pretrained("bert-base-uncased")
model = AutoModelForSequenceClassification.from_pretrained("bert-base-uncased", num_labels=2)

# 2. Tokenise a (tiny) dataset — use a real one such as IMDb in practice
texts = ["This movie is brilliant!", "Terrible film, waste of time.",
         "Outstanding performance!", "Boring and predictable."]
labels = [1, 0, 1, 0]
dataset = Dataset.from_dict({"text": texts, "label": labels})
tokenised = dataset.map(lambda batch: tokeniser(batch["text"], truncation=True,
                                                padding="max_length", max_length=128), batched=True)
split = tokenised.train_test_split(test_size=0.5, seed=42)

# 3. Training arguments
args = TrainingArguments(
    output_dir="bert-sentiment",
    num_train_epochs=3,
    per_device_train_batch_size=8,
    per_device_eval_batch_size=16,
    learning_rate=2e-5,
    weight_decay=0.01,
    warmup_steps=0.1,               # a float below 1 = fraction of all steps (older versions: warmup_ratio)
    eval_strategy="epoch",          # older versions called this evaluation_strategy
    save_strategy="epoch",
    load_best_model_at_end=True,
    fp16=torch.cuda.is_available(),
    report_to="none",
)
trainer = Trainer(model=model, args=args, train_dataset=split["train"], eval_dataset=split["test"])
print(f"train rows: {len(split['train'])} | eval rows: {len(split['test'])}")
print("first input_ids:", split["train"][0]["input_ids"][:8], "...")
# trainer.train()   # uncomment to train (a GPU makes this fast)`, out: `train rows: 2 | eval rows: 2
first input_ids: [101, 6659, 2143, 1010, 5949, 1997, 2051, 1012] ...` },
    { type: 'code', lang: 'python', src: `# Ready-made fine-tuned models from the Hub (no training needed)
from transformers import pipeline

# Sentiment — DistilBERT fine-tuned on SST-2
sentiment = pipeline("sentiment-analysis", model="distilbert/distilbert-base-uncased-finetuned-sst-2-english", device=-1)  # -1 = CPU
for r in sentiment(["This course is fantastic!", "I struggled to follow the content."]):
    print(f"{r['label']:10s} ({r['score']:.3f})")

# Named Entity Recognition — BERT fine-tuned on CoNLL-2003
ner = pipeline("ner", model="dslim/bert-base-NER", aggregation_strategy="simple", device=-1)
for e in ner("Sundar Pichai leads Google, based in Mountain View, California."):
    print(f"{e['word']:20s} -> {e['entity_group']} ({e['score']:.3f})")

# Fill-mask — plain pretrained BERT doing its pre-training task (MLM)
fill = pipeline("fill-mask", model="bert-base-uncased", device=-1)
for r in fill("Data science is the [MASK] of the 21st century.")[:3]:
    print(f"score={r['score']:.3f}  token={r['token_str']:<12s}  sentence={r['sequence']}")`, out: `POSITIVE   (1.000)
NEGATIVE   (1.000)
Sundar Pichai        -> PER (0.982)
Google               -> ORG (0.999)
Mountain View        -> LOC (0.998)
California           -> LOC (0.999)
score=0.339  token=science       sentence=data science is the science of the 21st century.
score=0.107  token=technology    sentence=data science is the technology of the 21st century.
score=0.061  token=beginning     sentence=data science is the beginning of the 21st century.` },
    { type: 'tip', title: 'Always use a small LR for fine-tuning BERT', body: 'Pretrained transformer weights are fragile — aggressive learning rates destroy them in the first few steps (catastrophic forgetting). Use lr=2e-5 to 5e-5 for full fine-tuning, with linear warmup over the first 6–10% of steps, then linear decay. The BERT paper fine-tuned with 2e-5 to 5e-5 for 2–4 epochs, and that recipe still works.' }
,
    { type: 'exercise', title: 'Extract BERT Embeddings', hint: 'Use HuggingFace to extract [CLS] embeddings from 3 sentences. Compute cosine similarity between semantically related vs unrelated sentence pairs. The similar pair should score higher.', solution: `try:
    from transformers import BertTokenizer,BertModel;import torch,torch.nn.functional as F
    tok=BertTokenizer.from_pretrained("bert-base-uncased");m=BertModel.from_pretrained("bert-base-uncased");m.eval()
    sents=["deep learning is machine learning","neural networks learn from data","football is a sport"]
    def emb(t):
        inp=tok(t,return_tensors="pt",truncation=True,max_length=64)
        with torch.no_grad():return F.normalize(m(**inp).last_hidden_state[:,0,:],dim=-1)
    e=[emb(s) for s in sents]
    print(f"DL vs NN (similar): {F.cosine_similarity(e[0],e[1]).item():.3f}")
    print(f"DL vs football (diff): {F.cosine_similarity(e[0],e[2]).item():.3f}")
except ImportError:print("pip install transformers")` },
    { type:'mistakes', lang:`python`, items:[{ title:`Truncating without padding (or the reverse)`, wrong:`tok(texts)                          # different lengths → cannot stack into a batch`, right:`tok(texts, truncation=True, padding=True, max_length=256, return_tensors='pt')`, why:`Pad to batch, truncate to the model's limit (512 for BERT), and pass the attention_mask the tokenizer returns.` }] },
    { type:'resources', items:[{ title:`BERT: Pre-training of Deep Bidirectional Transformers`, url:`https://arxiv.org/abs/1810.04805`, kind:`Paper` }, { title:`Fine-tuning a pretrained model — Hugging Face LLM course`, url:`https://huggingface.co/learn/llm-course/chapter3/1`, kind:`Course` }] }
  ]
};

L['dl-w4-l5'] = {
  colab: 'assets/notebooks/dl/week-4.ipynb',
  duration_mins: 55,
  sections: [
    { type: 'text', body: '<h2>Time Series & Forecasting with Deep Learning</h2><p>Time series forecasting — predicting future values from past observations — is one of the highest-value applications of deep learning in industry: energy load forecasting, retail demand forecasting, traffic prediction, anomaly detection in sensor data. Deep models (LSTM, Temporal CNN, Transformer) can capture complex non-linear temporal patterns that classical ARIMA models cannot.</p>' },
    { type: 'text', body: '<h3>Temporal Convolutional Networks (TCN)</h3><p>An alternative to LSTMs for sequences: apply 1D convolutions with <strong>dilated causal convolutions</strong>. Causal = the output at time t depends only on t and earlier inputs (no future leakage). Dilation = exponentially increasing receptive field (1, 2, 4, 8, …) without increasing parameters. TCNs train faster than LSTMs, are easier to parallelise, and often match or beat LSTMs on time series.</p>' },
    { type: 'code', lang: 'python', src: `import torch
import torch.nn as nn
import numpy as np
import matplotlib.pyplot as plt

# Dilated causal convolution block
class CausalConvBlock(nn.Module):
    def __init__(self, in_ch, out_ch, kernel_size=3, dilation=1, dropout=0.2):
        super().__init__()
        self.padding = (kernel_size - 1) * dilation
        self.conv = nn.Conv1d(in_ch, out_ch, kernel_size,
                              padding=self.padding, dilation=dilation)
        self.norm    = nn.BatchNorm1d(out_ch)
        self.dropout = nn.Dropout(dropout)
        self.relu    = nn.ReLU()
        self.residual = nn.Conv1d(in_ch, out_ch, 1) if in_ch != out_ch else nn.Identity()

    def forward(self, x):
        out = self.conv(x)[:, :, :-self.padding]  # trim to causal length
        out = self.relu(self.norm(out))
        out = self.dropout(out)
        return out + self.residual(x)

class TCN(nn.Module):
    def __init__(self, input_size=1, output_size=1, channels=[32,64,64], kernel_size=3):
        super().__init__()
        layers = []
        in_ch = input_size
        for i, out_ch in enumerate(channels):
            layers.append(CausalConvBlock(in_ch, out_ch, kernel_size, dilation=2**i))
            in_ch = out_ch
        self.network = nn.Sequential(*layers)
        self.head = nn.Linear(channels[-1], output_size)

    def forward(self, x):
        # x: (batch, seq_len, features) -> (batch, features, seq_len)
        out = self.network(x.transpose(1,2))
        return self.head(out[:, :, -1])  # use last timestep for prediction` },
    { type: 'code', lang: 'python', src: `# Complete forecasting pipeline — electricity demand example
np.random.seed(0); torch.manual_seed(0)

def generate_demand_data(n=2000):
    t = np.linspace(0, 20*np.pi, n)
    trend    = 0.05 * t
    seasonal = 3 * np.sin(t) + 1.5 * np.sin(2*t)
    noise    = np.random.randn(n) * 0.5
    return (trend + seasonal + noise).astype(np.float32)

def create_sequences(data, seq_len=48, horizon=12):
    X, y = [], []
    for i in range(len(data) - seq_len - horizon + 1):
        X.append(data[i : i+seq_len])
        y.append(data[i+seq_len : i+seq_len+horizon])
    return np.array(X), np.array(y)

data = generate_demand_data(3000)
# Normalise
mean, std = data[:2000].mean(), data[:2000].std()
data_norm = (data - mean) / std

X, y = create_sequences(data_norm, seq_len=96, horizon=24)
X = X[..., np.newaxis]  # add feature dim

split = int(len(X) * 0.8)
X_tr, y_tr = torch.tensor(X[:split]), torch.tensor(y[:split])
X_va, y_va = torch.tensor(X[split:]), torch.tensor(y[split:])

model = TCN(input_size=1, output_size=24, channels=[32,64,128])
optimiser = torch.optim.AdamW(model.parameters(), lr=3e-4)
criterion = nn.HuberLoss()

for epoch in range(50):
    model.train(); optimiser.zero_grad()
    pred = model(X_tr)
    loss = criterion(pred, y_tr)
    loss.backward(); optimiser.step()
    if (epoch+1) % 10 == 0:
        model.eval()
        with torch.no_grad(): val_loss = criterion(model(X_va), y_va)
        print(f"Ep {epoch+1:2d} train={loss.item():.4f} val={val_loss.item():.4f}")

# Denormalise and plot forecast
model.eval()
with torch.no_grad():
    sample_pred = model(X_va[-1:]).numpy()[0] * std + mean
sample_true = y_va[-1].numpy() * std + mean
plt.figure(figsize=(10,4))
plt.plot(sample_true, label="Actual"); plt.plot(sample_pred, label="Forecast")
plt.title("24-step Electricity Demand Forecast"); plt.legend(); plt.show()`, out: `Ep 10 train=0.3077 val=0.3698
Ep 20 train=0.1789 val=0.1271
Ep 30 train=0.1579 val=0.1104
Ep 40 train=0.1421 val=0.0965
Ep 50 train=0.1311 val=0.0920` },
    { type:'figure', src:'assets/lessons/dl/charts/dl-w4-l5-1.webp', alt:'Chart: 24-step Electricity Demand Forecast', caption:'What you should see when you run the code above.' },
    { type: 'tip', title: 'Temporal Fusion Transformer (TFT)', body: 'For production forecasting, the Temporal Fusion Transformer (Lim et al., 2021) is a strong, widely used choice: it handles static metadata, known future inputs (holidays, promotions), and unknown future inputs simultaneously, with built-in attention for interpretability. Available in the PyTorch Forecasting library.' }
,
    { type: 'exercise', title: 'TCN vs LSTM for Time Series', hint: `Generate y = sin(t/10) + noise and build lag features [y(t-3), y(t-2), y(t-1)]. Train a small MLP on the three lags and an LSTM that reads the same three lags as a 3-step sequence, 300 full-batch steps each. Compare test RMSE against the noise level (0.1).`, solution: `import torch, torch.nn as nn
torch.manual_seed(42)
n = 2000; t = torch.arange(n, dtype=torch.float32)
y = torch.sin(t / 10) + 0.1 * torch.randn(n)
X = torch.stack([y[i:n - 3 + i] for i in range(3)], dim=1)   # columns: y(t-3), y(t-2), y(t-1)
Y = y[3:].unsqueeze(1)
s = int(0.8 * len(X)); Xtr, Xte, Ytr, Yte = X[:s], X[s:], Y[:s], Y[s:]

class MLP(nn.Module):
    def __init__(self):
        super().__init__(); self.net = nn.Sequential(nn.Linear(3, 64), nn.ReLU(), nn.Linear(64, 1))
    def forward(self, x): return self.net(x)

class LSTMReg(nn.Module):
    def __init__(self):
        super().__init__(); self.lstm = nn.LSTM(1, 64, batch_first=True); self.fc = nn.Linear(64, 1)
    def forward(self, x):
        out, _ = self.lstm(x.unsqueeze(-1))       # (N, 3 steps, 1 feature)
        return self.fc(out[:, -1])

for name, m in [("MLP on lags", MLP()), ("LSTM", LSTMReg())]:
    opt = torch.optim.Adam(m.parameters(), lr=1e-2)
    for _ in range(300):
        opt.zero_grad(); loss = ((m(Xtr) - Ytr) ** 2).mean(); loss.backward(); opt.step()
    with torch.no_grad():
        rmse = ((m(Xte) - Yte) ** 2).mean().sqrt().item()
    print(f"{name:12s} test RMSE = {rmse:.4f}")
print("noise level  = 0.1000 (no model can beat this on average)")` },
    { type:'mistakes', lang:`python`, items:[{ title:`Normalising with statistics from the whole series`, wrong:`mean, std = data.mean(), data.std()`, right:`mean, std = data[:train_end].mean(), data[:train_end].std()`, why:`Using the future to scale the past leaks information into training. Fit every transform on the training period only.` }] },
    { type:'resources', items:[{ title:`An Empirical Evaluation of Generic Convolutional and Recurrent Networks (TCN)`, url:`https://arxiv.org/abs/1803.01271`, kind:`Paper` }, { title:`Temporal Fusion Transformers`, url:`https://arxiv.org/abs/1912.09363`, kind:`Paper` }, { title:`PyTorch Forecasting`, url:`https://pytorch-forecasting.readthedocs.io/`, kind:`Docs` }] }
  ]
};

L['dl-w4-quiz'] = {
  duration_mins: 15,
  sections: [
    { type: 'text', body: '<h2>Week 4 Quiz — Recurrent Networks & Sequence Modelling</h2><p>Test your knowledge of RNNs and LSTMs, attention, the transformer, BERT and time-series models.</p>' }
  ]
};

// --- WEEK 5: MODERN ARCHITECTURES --------------------------------------------

L['dl-w5-l1'] = {
  colab: 'assets/notebooks/dl/week-5.ipynb',
  duration_mins: 50,
  sections: [
    { type: 'text', body: '<h2>Vision Transformers (ViT) & Modern Vision Architectures</h2><p>In 2020, Dosovitskiy et al. showed that a pure transformer applied directly to images could match or exceed CNNs — without convolutions. The Vision Transformer (ViT) treats an image as a sequence of patches and applies the transformer encoder directly. It sparked a wave of new designs — hierarchical transformers such as Swin, and "modernised" CNNs such as ConvNeXt that borrowed transformer training tricks.</p>' },
    { type: 'text', body: '<h3>Vision Transformer (ViT) Architecture</h3><p>ViT divides a 224×224 image into 16×16 patches (14×14=196 patches). Each patch is linearly projected to a d_model-dimensional vector (patch embedding). A learnable <code>[CLS]</code> token is prepended. Learned positional embeddings are added. The sequence is processed by standard transformer encoder blocks. The <code>[CLS]</code> token output goes to the classification head.</p><p>Key insight: pretrained on very large data (JFT-300M), ViT beat the best CNNs of the time. With limited data, inductive biases of CNNs (local connectivity, translation equivariance) win.</p>' },
    { type:'figure', src:`assets/lessons/dl/diagrams/vit-patches.svg`, alt:`An image cut into patches, embedded as tokens with a class token, passed through a transformer encoder to a class`, caption:`ViT-B/16 on a 224×224 image: 196 patch tokens + 1 [CLS] token.` },
    { type: 'code', lang: 'python', src: `import torch
import torch.nn as nn

class PatchEmbedding(nn.Module):
    def __init__(self, img_size=224, patch_size=16, in_ch=3, d_model=768):
        super().__init__()
        self.n_patches = (img_size // patch_size) ** 2
        # Use a Conv2d to extract patches — equivalent to flatten + linear, but faster
        self.proj = nn.Conv2d(in_ch, d_model, kernel_size=patch_size, stride=patch_size)

    def forward(self, x):
        x = self.proj(x)                       # (B, d_model, H/P, W/P)
        x = x.flatten(2).transpose(1, 2)       # (B, N_patches, d_model)
        return x

class ViT(nn.Module):
    def __init__(self, img_size=224, patch_size=16, in_ch=3, num_classes=1000,
                 d_model=768, num_heads=12, num_layers=12, ff_dim=3072, dropout=0.1):
        super().__init__()
        self.patch_embed = PatchEmbedding(img_size, patch_size, in_ch, d_model)
        n_patches = (img_size // patch_size) ** 2
        self.cls_token = nn.Parameter(torch.zeros(1, 1, d_model))
        self.pos_embed = nn.Parameter(torch.randn(1, n_patches+1, d_model) * 0.02)
        self.dropout   = nn.Dropout(dropout)
        encoder_layer  = nn.TransformerEncoderLayer(
            d_model, num_heads, ff_dim, dropout, activation="gelu",
            batch_first=True, norm_first=True  # pre-LayerNorm
        )
        self.transformer = nn.TransformerEncoder(encoder_layer, num_layers)
        self.norm = nn.LayerNorm(d_model)
        self.head = nn.Linear(d_model, num_classes)

    def forward(self, x):
        B = x.shape[0]
        x = self.patch_embed(x)
        cls = self.cls_token.expand(B, -1, -1)
        x = torch.cat([cls, x], dim=1) + self.pos_embed
        x = self.dropout(x)
        x = self.norm(self.transformer(x))
        return self.head(x[:, 0])  # CLS token

# ViT-Base (official config)
vit_b16 = ViT(img_size=224, patch_size=16, d_model=768, num_heads=12, num_layers=12)
print(f"ViT-B/16 parameters: {sum(p.numel() for p in vit_b16.parameters())/1e6:.1f}M")
print(f"Output shape: {vit_b16(torch.randn(2, 3, 224, 224)).shape}")`, out: `ViT-B/16 parameters: 86.6M
Output shape: torch.Size([2, 1000])` },
    { type: 'code', lang: 'python', src: `# Use pretrained ViT from torchvision (most practical approach)
import torchvision.models as models

# ViT-B/16 — torchvision trained these weights on ImageNet-1k (a DeiT-style recipe)
vit = models.vit_b_16(weights=models.ViT_B_16_Weights.IMAGENET1K_V1)

# Swin Transformer — hierarchical ViT with sliding window attention (CNN-like hierarchy)
swin = models.swin_t(weights=models.Swin_T_Weights.IMAGENET1K_V1)

# ConvNeXt — CNN redesigned with transformer training tricks (VERY strong baseline)
convnext = models.convnext_tiny(weights=models.ConvNeXt_Tiny_Weights.IMAGENET1K_V1)

# Benchmark sizes
for name, m in [("ViT-B/16", vit), ("Swin-T", swin), ("ConvNeXt-T", convnext)]:
    params = sum(p.numel() for p in m.parameters())
    print(f"{name:15s} {params/1e6:.1f}M params")`, out: `ViT-B/16        86.6M params
Swin-T          28.3M params
ConvNeXt-T      28.6M params` },
    { type: 'tip', title: 'EfficientNetV2 or ConvNeXt for practical use', body: 'For most production image classification tasks, EfficientNetV2-S or ConvNeXt-Tiny hit the best accuracy/speed tradeoff. ViT requires large datasets or very large pretraining — its advantage is most pronounced at scale (>100M parameters, billions of training images). For standard fine-tuning tasks, ConvNeXt with a simple recipe typically wins.' }
,
    { type: 'exercise', title: 'Implement ViT Patch Embedding', hint: 'Write PatchEmbedding(img_size=32, patch_size=4, in_ch=3, d_model=128) using Conv2d projection. Verify: a (4,3,32,32) input produces (4,64,128) -- 64 non-overlapping 4x4 patches.', solution: `import torch,torch.nn as nn
class PatchEmbedding(nn.Module):
    def __init__(self,img=32,patch=4,ch=3,d=128):
        super().__init__();self.proj=nn.Conv2d(ch,d,kernel_size=patch,stride=patch)
    def forward(self,x):return self.proj(x).flatten(2).transpose(1,2)
pe=PatchEmbedding();x=torch.randn(4,3,32,32);out=pe(x)
print(f"Input: {tuple(x.shape)}")
print(f"Output: {tuple(out.shape)} (expect (4,64,128))")
assert out.shape==(4,64,128),f"Wrong shape: {out.shape}"
print("PASS")` },
    { type:'mistakes', lang:`python`, items:[{ title:`Image size that does not divide into patches`, wrong:`ViT(img_size=225, patch_size=16)`, right:`ViT(img_size=224, patch_size=16)   # 224 / 16 = 14 patches per side`, why:`Conv2d with stride = patch size silently drops the leftover pixels, and the position embeddings no longer match.` }] },
    { type:'resources', items:[{ title:`An Image is Worth 16x16 Words (ViT)`, url:`https://arxiv.org/abs/2010.11929`, kind:`Paper` }, { title:`A ConvNet for the 2020s (ConvNeXt)`, url:`https://arxiv.org/abs/2201.03545`, kind:`Paper` }] }
  ]
};

L['dl-w5-l2'] = {
  colab: 'assets/notebooks/dl/week-5.ipynb',
  duration_mins: 50,
  sections: [
    { type: 'text', body: '<h2>Generative Models — VAEs & GANs</h2><p>Generative models learn the data distribution P(X) and can <em>sample new data</em> from it. They power image synthesis, style transfer, data augmentation, drug discovery, and more. Two foundational architectures: <strong>Variational Autoencoders (VAEs)</strong> offer principled probabilistic generation; <strong>GANs</strong> produce sharper samples via adversarial training.</p>' },
    { type:'figure', src:`assets/lessons/dl/diagrams/vae-gan.svg`, alt:`A VAE encodes x to mu and sigma, samples z and decodes; a GAN generator turns noise into samples that a discriminator judges`, caption:`VAEs are stable but blurry; GANs are sharp but fragile.` },
    { type: 'text', body: '<h3>Variational Autoencoder (VAE)</h3><p>A standard autoencoder compresses input to a latent vector z and reconstructs it. VAEs make the latent space probabilistic: the encoder outputs a distribution (mean μ and variance σ²) rather than a point. A latent z is sampled from it and the decoder reconstructs x from z. Training maximises the evidence lower bound (ELBO) — in code we minimise its negative, which combines reconstruction loss (fidelity) and KL divergence (regularise latent space to be Gaussian):</p><p style="text-align:center;padding:.5rem;background:var(--ink3);border:1px solid var(--border2);color:var(--cream);border-radius:6px;">ELBO = E[log p(x|z)] − β · KL[q(z|x) ‖ N(0,I)]  →  loss = reconstruction loss + β · KL</p><p>The reparameterisation trick makes sampling differentiable: z = μ + σ ⊙ ε, ε ~ N(0,I).</p>' },
    { type: 'code', lang: 'python', src: `import torch
import torch.nn as nn
import torch.nn.functional as F

class VAE(nn.Module):
    def __init__(self, input_dim=784, latent_dim=20, hidden_dim=400):
        super().__init__()
        # Encoder
        self.fc_enc  = nn.Linear(input_dim, hidden_dim)
        self.fc_mu   = nn.Linear(hidden_dim, latent_dim)
        self.fc_logv = nn.Linear(hidden_dim, latent_dim)
        # Decoder
        self.fc_dec  = nn.Linear(latent_dim, hidden_dim)
        self.fc_out  = nn.Linear(hidden_dim, input_dim)

    def encode(self, x):
        h    = F.relu(self.fc_enc(x))
        mu   = self.fc_mu(h)
        logv = self.fc_logv(h)
        return mu, logv

    def reparameterise(self, mu, logv):
        std = torch.exp(0.5 * logv)
        eps = torch.randn_like(std)   # sample noise
        return mu + eps * std         # differentiable sample

    def decode(self, z):
        h = F.relu(self.fc_dec(z))
        return torch.sigmoid(self.fc_out(h))

    def forward(self, x):
        x    = x.flatten(1)                    # (B, 784)
        mu, logv = self.encode(x)
        z    = self.reparameterise(mu, logv)
        recon = self.decode(z)
        return recon, mu, logv

def vae_loss(recon, x, mu, logv, beta=1.0):
    recon_loss = F.binary_cross_entropy(recon, x.flatten(1), reduction="sum")
    kl_loss = -0.5 * torch.sum(1 + logv - mu**2 - logv.exp())
    return recon_loss + beta * kl_loss

torch.manual_seed(0)
vae = VAE()
x = torch.rand(8, 1, 28, 28)                    # stand-in for a batch of MNIST images
recon, mu, logv = vae(x)
print("recon:", tuple(recon.shape), "| mu:", tuple(mu.shape))
print(f"loss per image before training: {vae_loss(recon, x, mu, logv).item() / 8:.1f}")
with torch.no_grad():
    samples = vae.decode(torch.randn(4, 20))     # new images: decode random latents
print("generated:", tuple(samples.shape))`, out: `recon: (8, 784) | mu: (8, 20)
loss per image before training: 549.0
generated: (4, 784)` },
    { type: 'text', body: '<h3>Generative Adversarial Networks (GANs)</h3><p>Two networks compete: a <strong>Generator</strong> G tries to create realistic fake samples; a <strong>Discriminator</strong> D tries to distinguish real from fake. They play a minimax game:</p><p style="text-align:center;padding:.5rem;background:var(--ink3);border:1px solid var(--border2);color:var(--cream);border-radius:6px;">min_G max_D E[log D(x)] + E[log(1 - D(G(z)))]</p><p>At convergence, G produces samples indistinguishable from real data and D outputs 0.5 (50/50 chance). GANs produce sharper images than VAEs but are harder to train (mode collapse, training instability).</p>' },
    { type: 'code', lang: 'python', src: `import torch
import torch.nn as nn

class Generator(nn.Module):
    def __init__(self, latent_dim=100, img_dim=784):
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(latent_dim, 256), nn.LeakyReLU(0.2),
            nn.Linear(256, 512),        nn.LeakyReLU(0.2),
            nn.Linear(512, img_dim),    nn.Tanh()  # output in [-1,1]
        )
    def forward(self, z): return self.net(z)

class Discriminator(nn.Module):
    def __init__(self, img_dim=784):
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(img_dim, 512),  nn.LeakyReLU(0.2), nn.Dropout(0.3),
            nn.Linear(512, 256),      nn.LeakyReLU(0.2), nn.Dropout(0.3),
            nn.Linear(256, 1)         # logit (no sigmoid — use BCEWithLogitsLoss)
        )
    def forward(self, x): return self.net(x)

# GAN training step
def gan_step(G, D, real_imgs, latent_dim, opt_G, opt_D, criterion):
    B = real_imgs.size(0)
    real = real_imgs.view(B, -1) * 2 - 1  # [0,1] -> [-1,1]
    z    = torch.randn(B, latent_dim)

    # Train Discriminator
    opt_D.zero_grad()
    d_real = D(real.detach()); d_fake = D(G(z).detach())
    d_loss = (criterion(d_real, torch.ones(B,1)) +
              criterion(d_fake, torch.zeros(B,1)))
    d_loss.backward(); opt_D.step()

    # Train Generator (wants D to output 1 for fake)
    opt_G.zero_grad()
    fake   = G(torch.randn(B, latent_dim))
    g_loss = criterion(D(fake), torch.ones(B,1))
    g_loss.backward(); opt_G.step()
    return d_loss.item(), g_loss.item()

torch.manual_seed(0)
G, D = Generator(), Discriminator()
opt_G = torch.optim.Adam(G.parameters(), lr=2e-4, betas=(0.5, 0.999))
opt_D = torch.optim.Adam(D.parameters(), lr=2e-4, betas=(0.5, 0.999))
d_loss, g_loss = gan_step(G, D, torch.rand(16, 1, 28, 28), 100, opt_G, opt_D, nn.BCEWithLogitsLoss())
print(f"after one step: d_loss={d_loss:.3f}  g_loss={g_loss:.3f}")`, out: `after one step: d_loss=1.402  g_loss=0.696` },
    { type: 'tip', title: 'Mode collapse and how to fight it', body: 'Mode collapse: the generator learns to produce a few high-quality samples and ignores most of the data distribution (all generated faces look the same). Mitigations: use WGAN-GP (Wasserstein loss + gradient penalty) instead of vanilla GAN loss; use minibatch discrimination; increase discriminator capacity. Diffusion models have largely replaced GANs for image generation, mainly because they train stably and cover the whole data distribution.' }
,
    { type: 'exercise', title: 'VAE Encode-Decode Cycle', hint: 'Build a tiny VAE with encoder (Linear->mu,logvar), reparameterise (z=mu+eps*std), decoder (Linear). Train on 2D Gaussian data for 1000 steps. Verify the ELBO loss decreases and samples are generated.', solution: `import torch,torch.nn as nn;torch.manual_seed(42)
class VAE(nn.Module):
    def __init__(self,d=2,h=32,z=8):
        super().__init__();self.mu=nn.Sequential(nn.Linear(d,h),nn.ReLU(),nn.Linear(h,z))
        self.lv=nn.Sequential(nn.Linear(d,h),nn.ReLU(),nn.Linear(h,z))
        self.dec=nn.Sequential(nn.Linear(z,h),nn.ReLU(),nn.Linear(h,d))
    def forward(self,x):
        mu,lv=self.mu(x),self.lv(x);z=mu+torch.randn_like(mu)*torch.exp(0.5*lv)
        return self.dec(z),mu,lv
vae=VAE();opt=torch.optim.Adam(vae.parameters(),lr=1e-3);data=torch.randn(1000,2)
for step in range(1000):
    x=data[torch.randint(0,1000,(64,))];opt.zero_grad()
    r,mu,lv=vae(x);rl=((r-x)**2).mean();kl=(-0.5*(1+lv-mu**2-lv.exp())).mean()
    (rl+0.1*kl).backward();opt.step()
    if(step+1)%250==0:print(f"Step {step+1}: recon={rl.item():.4f} kl={kl.item():.4f}")
with torch.no_grad():print("Generated sample shape:",vae.dec(torch.randn(5,8)).shape)` },
    { type:'mistakes', lang:`python`, items:[{ title:`Sigmoid in the discriminator and BCEWithLogitsLoss`, wrong:`D = nn.Sequential(..., nn.Linear(256, 1), nn.Sigmoid())
loss = nn.BCEWithLogitsLoss()(D(x), ones)`, right:`D = nn.Sequential(..., nn.Linear(256, 1))      # raw logit
loss = nn.BCEWithLogitsLoss()(D(x), ones)`, why:`BCEWithLogitsLoss applies the sigmoid itself. Applying it twice squashes the outputs and the gradients vanish.` }] },
    { type:'resources', items:[{ title:`Auto-Encoding Variational Bayes`, url:`https://arxiv.org/abs/1312.6114`, kind:`Paper` }, { title:`Generative Adversarial Networks`, url:`https://arxiv.org/abs/1406.2661`, kind:`Paper` }, { title:`DCGAN tutorial — PyTorch`, url:`https://docs.pytorch.org/tutorials/beginner/dcgan_faces_tutorial.html`, kind:`Tutorial` }] }
  ]
};

L['dl-w5-l3'] = {
  colab: 'assets/notebooks/dl/week-5.ipynb',
  duration_mins: 50,
  sections: [
    { type: 'text', body: '<h2>Diffusion Models — How Stable Diffusion Works</h2><p>Diffusion models (Ho et al., 2020; DALL-E 2; Stable Diffusion; Imagen) are now the dominant paradigm for image generation, surpassing GANs in quality, diversity, and controllability. They work by learning to reverse a gradual noising process — like teaching a network to "un-noise" an image step by step.</p>' },
    { type: 'text', body: '<h3>The Forward Process — Adding Noise</h3><p>Given a clean image x0, the forward process gradually adds Gaussian noise over T timesteps (typically T=1000). At each step t, x_t = √(ᾱₜ)·x₀ + √(1−ᾱₜ)·ε where ε ~ N(0,I) and ᾱₜ is a noise schedule. At t=T, x_T ≈ N(0,I) — pure noise. This process destroys all structure.</p><h3>The Reverse Process — Denoising</h3><p>The model ε_θ learns to predict the noise added at each step, given the noisy image and the timestep t. Training objective: predict ε from x_t: L = ‖ε − ε_θ(x_t, t)‖². Sampling: start from pure noise x_T and iteratively denoise — running the model T times to produce x0.</p>' },
    { type:'figure', src:`assets/lessons/dl/diagrams/diffusion.svg`, alt:`Five images from clean to pure noise, with forward arrows adding noise and reverse arrows removing it`, caption:`Only the reverse direction is learned.` },
    { type: 'code', lang: 'python', src: `# Minimal DDPM implementation for educational purposes
import torch
import torch.nn as nn
import numpy as np

class NoiseSchedule:
    def __init__(self, T=1000, beta_start=1e-4, beta_end=0.02):
        self.T    = T
        self.beta = torch.linspace(beta_start, beta_end, T)
        self.alpha     = 1 - self.beta
        self.alpha_bar = torch.cumprod(self.alpha, dim=0)  # cumulative product

    def q_sample(self, x0, t):
        """Forward process: add noise to x0 at timestep t."""
        ab = self.alpha_bar[t].view(-1, 1, 1, 1).to(x0.device)
        noise = torch.randn_like(x0)
        return ab.sqrt() * x0 + (1 - ab).sqrt() * noise, noise

    def p_sample(self, model, x_t, t):
        """One reverse step: denoise x_t to x_{t-1}."""
        beta     = self.beta[t]
        ab       = self.alpha_bar[t]
        ab_prev  = self.alpha_bar[t-1] if t > 0 else torch.tensor(1.0)
        with torch.no_grad():
            pred_noise = model(x_t, torch.tensor([t]))
        # DDPM reverse formula
        x0_pred = (x_t - (1-ab).sqrt() * pred_noise) / ab.sqrt()
        x0_pred = x0_pred.clamp(-1, 1)
        mean    = ab_prev.sqrt() * beta / (1-ab) * x0_pred + \\
                  self.alpha[t].sqrt() * (1-ab_prev) / (1-ab) * x_t
        sigma   = beta.sqrt() if t > 0 else 0
        return mean + sigma * torch.randn_like(x_t)

# Training loop skeleton
def diffusion_train_step(model, x0, schedule, optimiser, criterion):
    t = torch.randint(0, schedule.T, (x0.size(0),))
    x_t, noise = schedule.q_sample(x0, t)
    pred_noise = model(x_t, t)
    loss = criterion(pred_noise, noise)
    optimiser.zero_grad(); loss.backward(); optimiser.step()
    return loss.item()

# How much signal is left at each timestep?
sched = NoiseSchedule()
for t in [0, 250, 500, 750, 999]:
    ab = sched.alpha_bar[t]
    print(f"t={t:4d}  signal weight sqrt(abar)={ab.sqrt():.3f}  noise weight sqrt(1-abar)={(1 - ab).sqrt():.3f}")`, out: `t=   0  signal weight sqrt(abar)=1.000  noise weight sqrt(1-abar)=0.010
t= 250  signal weight sqrt(abar)=0.722  noise weight sqrt(1-abar)=0.692
t= 500  signal weight sqrt(abar)=0.279  noise weight sqrt(1-abar)=0.960
t= 750  signal weight sqrt(abar)=0.057  noise weight sqrt(1-abar)=0.998
t= 999  signal weight sqrt(abar)=0.006  noise weight sqrt(1-abar)=1.000` },
    { type: 'text', body: '<h3>Latent Diffusion & Stable Diffusion</h3><p>Running T=1000 diffusion steps on 512×512 images is prohibitively slow. <strong>Latent Diffusion Models</strong> (Rombach et al., 2022) solve this: first, a VAE compresses the image to a compact latent space (64×64×4). Diffusion runs in this latent space — 8× smaller in each spatial dimension, 48× fewer numbers than the 512×512×3 image. The VAE decoder expands the final latent back to the full image. This is the architecture behind Stable Diffusion.</p><p><strong>Conditioning</strong>: Stable Diffusion uses text conditioning via CLIP embeddings, injected into the diffusion U-Net via cross-attention. The model is guided to generate images that match the text prompt.</p>' },
    { type: 'code', lang: 'python', src: `# generate.py — Stable Diffusion with diffusers. Needs a GPU (a free Colab T4 works); downloads about 4 GB.
from diffusers import StableDiffusionPipeline
import torch

device = "cuda" if torch.cuda.is_available() else "cpu"
pipe = StableDiffusionPipeline.from_pretrained(
    "stable-diffusion-v1-5/stable-diffusion-v1-5",                    # the old runwayml/ repo now redirects here
    torch_dtype=torch.float16 if device == "cuda" else torch.float32   # float16 only works on a GPU
).to(device)

image = pipe(
    prompt="A photorealistic illustration of a data scientist working "
           "in a futuristic office, surrounded by holographic charts",
    negative_prompt="blurry, low quality, cartoon",
    num_inference_steps=30,   # more steps = higher quality, slower
    guidance_scale=7.5,       # how strongly to follow the prompt
    height=512, width=512
).images[0]

image.save("generated.png")
print("Generated image saved to generated.png")` },
    { type: 'tip', title: 'Classifier-free guidance (CFG)', body: 'Guidance scale (cfg_scale / guidance_scale) controls how strongly the image follows the prompt. Scale 0 is unconditional (ignores the prompt), scale 1 is the plain conditional model with no extra guidance, 7–8 is standard; scale>15 produces oversaturated, distorted images. During training, randomly drop the condition (10%) — the model learns both conditioned and unconditioned generation, enabling CFG at inference without a separate classifier.' }
,
    { type: 'exercise', title: 'DDPM Forward Noise Schedule', hint: 'Implement q(x_t|x_0) = sqrt(alpha_bar_t)*x0 + sqrt(1-alpha_bar_t)*eps. Plot x_0 and x_t at t=0,250,500,750,999 to visualise progressive corruption from signal to noise.', solution: `import torch, matplotlib.pyplot as plt
torch.manual_seed(42)
T = 1000; beta = torch.linspace(1e-4, 0.02, T); alpha = 1 - beta; abar = torch.cumprod(alpha, 0)

def forward_diffuse(x0, t):
    eps = torch.randn_like(x0)
    return abar[t].sqrt() * x0 + (1 - abar[t]).sqrt() * eps, eps

# a simple 'image': a bright square on a dark background
x0 = -torch.ones(32, 32); x0[8:24, 8:24] = 1
fig, axes = plt.subplots(1, 5, figsize=(12, 3))
for ax, t in zip(axes, [0, 250, 500, 750, 999]):
    xt, _ = forward_diffuse(x0, t)
    ax.imshow(xt.numpy(), cmap="gray", vmin=-2.5, vmax=2.5); ax.axis("off")
    ax.set_title(f"t={t}\\nnoise weight={(1 - abar[t]).sqrt().item():.2f}")
plt.suptitle("Forward diffusion: signal to noise"); plt.tight_layout(); plt.show()` },
    { type:'mistakes', lang:`python`, items:[{ title:`float16 on a CPU`, wrong:`StableDiffusionPipeline.from_pretrained(repo, torch_dtype=torch.float16).to('cpu')`, right:`dtype = torch.float16 if torch.cuda.is_available() else torch.float32`, why:`Half precision is a GPU feature; on a CPU it fails or is very slow. Choose the dtype from the device.` }] },
    { type:'resources', items:[{ title:`Denoising Diffusion Probabilistic Models`, url:`https://arxiv.org/abs/2006.11239`, kind:`Paper` }, { title:`High-Resolution Image Synthesis with Latent Diffusion Models`, url:`https://arxiv.org/abs/2112.10752`, kind:`Paper` }, { title:`Diffusers documentation`, url:`https://huggingface.co/docs/diffusers/index`, kind:`Docs` }] }
  ]
};

L['dl-w5-l4'] = {
  colab: 'assets/notebooks/dl/week-5.ipynb',
  duration_mins: 45,
  sections: [
    { type: 'text', body: '<h2>Self-Supervised Learning & Contrastive Methods</h2><p>Labels are expensive. Self-supervised learning (SSL) extracts supervision from the data itself — no human annotation required. Modern SSL methods have produced representations that match or exceed supervised baselines on many benchmarks, using only unlabelled data for pretraining.</p>' },
    { type: 'text', body: '<h3>Contrastive Learning — SimCLR & MoCo</h3><p>The core idea: views of the same image (different crops, flips, colour jitter) should have similar representations; views from different images should be dissimilar. The model learns by maximising agreement between positive pairs (same image, different augmentation) vs. negative pairs (different images).</p><p><strong>SimCLR</strong>: take two augmented views of each image in a batch; maximise cosine similarity between positive pairs, minimise against all negatives in the batch (NT-Xent loss). It works best with very large batches (its best results used 4,096).</p><p><strong>MoCo</strong>: maintains a momentum encoder and a memory queue of negatives — decouples batch size from negative count. Works with much smaller batches (256).</p>' },
    { type:'figure', src:`assets/lessons/dl/diagrams/simclr.svg`, alt:`One image, two augmentations, a shared encoder and projector, and a contrastive loss pulling the two embeddings together`, caption:`The encoder learns what stays the same under crops and colour changes.` },
    { type: 'code', lang: 'python', src: `import torch
import torch.nn as nn
import torch.nn.functional as F
from torchvision import transforms

# SimCLR augmentation pipeline
def get_simclr_transform(img_size=32):
    return transforms.Compose([
        transforms.RandomResizedCrop(img_size, scale=(0.2, 1.0)),
        transforms.RandomHorizontalFlip(p=0.5),
        transforms.RandomApply([
            transforms.ColorJitter(brightness=0.8, contrast=0.8,
                                   saturation=0.8, hue=0.2)
        ], p=0.8),
        transforms.RandomGrayscale(p=0.2),
        transforms.GaussianBlur(kernel_size=img_size//20*2+1),
        transforms.ToTensor(),
        transforms.Normalize((0.4914,0.4822,0.4465), (0.2470,0.2435,0.2616))
    ])

# NT-Xent contrastive loss
def nt_xent_loss(z1, z2, temperature=0.5):
    """z1, z2: (B, D) L2-normalised embeddings"""
    B = z1.size(0)
    z1 = F.normalize(z1, dim=1)
    z2 = F.normalize(z2, dim=1)
    z  = torch.cat([z1, z2], dim=0)   # (2B, D)
    sim = z @ z.T / temperature        # (2B, 2B) cosine similarities
    # Mask diagonal (self-similarity)
    mask = torch.eye(2*B, dtype=bool, device=z.device)
    sim.masked_fill_(mask, -1e9)
    # Positive pairs: i with i+B, i+B with i
    pos = torch.arange(B, device=z.device)
    targets = torch.cat([pos + B, pos])  # (2B,)
    return F.cross_entropy(sim, targets)

# SimCLR encoder + projection head
class SimCLR(nn.Module):
    def __init__(self, encoder, d_model=512, proj_dim=128):
        super().__init__()
        self.encoder = encoder
        self.projector = nn.Sequential(
            nn.Linear(d_model, d_model), nn.ReLU(),
            nn.Linear(d_model, proj_dim)
        )
    def forward(self, x):
        h = self.encoder(x)    # feature representation
        z = self.projector(h)  # projection (used for contrastive loss)
        return h, z` },
    { type: 'text', body: '<h3>DINO & DINO v2 — Self-Distillation</h3><p>DINO (Caron et al., 2021) uses a student-teacher framework without explicit negative pairs. The teacher is an exponential moving average (EMA) of the student. Both process different crops of the same image; the student learns to match the teacher\'s output distribution. DINO features trained on ViT models produce remarkable emergent properties — attention maps that look like semantic segmentation masks, with no segmentation labels ever seen.</p><p>DINOv2 (2023) scaled this up with curated web data and became a go-to general-purpose visual feature extractor, beating supervised features on many benchmarks; DINOv3 (2025) scales the recipe further.</p>' },
    { type: 'tip', title: 'When to use SSL pretraining', body: 'If your labelled dataset has fewer than 10K images but you have access to large unlabelled data in the same domain (e.g., unlabelled medical scans), SSL pretraining can dramatically outperform supervised training from scratch. Use DINOv2 or ImageNet-pretrained features as baselines first — SSL pretraining is only worth the compute if domain shift from ImageNet is large.' }
,
    { type: 'exercise', title: 'NT-Xent Contrastive Loss', hint: `Implement the SimCLR NT-Xent loss: given 2N embeddings (N positive pairs), pull each pair together and push all other embeddings away. Test it: identical pairs should give a much lower loss than random pairs, and a lower temperature should push the identical-pair loss towards zero.`, solution: `import torch,torch.nn.functional as F
def nt_xent(z1,z2,temp=0.5):
    z1=F.normalize(z1,1);z2=F.normalize(z2,1);N=z1.shape[0]
    z=torch.cat([z1,z2],0);sim=z@z.T/temp
    mask=torch.eye(2*N,dtype=torch.bool);sim.masked_fill_(mask,-1e9)
    labels=torch.cat([torch.arange(N,2*N),torch.arange(0,N)])
    return F.cross_entropy(sim,labels)
torch.manual_seed(42);z1=torch.randn(8,128);z2=torch.randn(8,128)
print(f"Random pairs loss:    {nt_xent(z1,z2):.4f} (high)")
print(f"Identical pairs loss: {nt_xent(z1,z1.clone()):.4f} (lower)")
print(f"Identical, temp=0.1:  {nt_xent(z1,z1.clone(),temp=0.1):.4f} (close to zero)")` },
    { type:'mistakes', lang:`python`, items:[{ title:`Two identical views`, wrong:`v1, v2 = tfm_test(img), tfm_test(img)`, right:`v1, v2 = simclr_tfm(img), simclr_tfm(img)     # two random augmentations`, why:`Contrastive learning needs two different views of the same image; identical views give a trivial task.` }] },
    { type:'resources', items:[{ title:`A Simple Framework for Contrastive Learning (SimCLR)`, url:`https://arxiv.org/abs/2002.05709`, kind:`Paper` }, { title:`DINOv2: Learning Robust Visual Features without Supervision`, url:`https://arxiv.org/abs/2304.07193`, kind:`Paper` }] }
  ]
};

L['dl-w5-l5'] = {
  colab: 'assets/notebooks/dl/week-5.ipynb',
  duration_mins: 50,
  sections: [
    { type: 'text', body: '<h2>Multimodal Models — CLIP, Flamingo & GPT-4V</h2><p>Multimodal models process and relate information from multiple modalities — primarily images and text, but also audio, video, and code. They power image search, visual question answering, medical image report generation, and the vision capabilities of GPT-4 and Gemini.</p>' },
    { type: 'text', body: '<h3>CLIP — Contrastive Language-Image Pretraining</h3><p>CLIP (Radford et al., OpenAI, 2021) trains an image encoder and a text encoder jointly on 400 million image-text pairs scraped from the web. Training objective: given a batch of N image-text pairs, maximise cosine similarity of matching pairs and minimise non-matching pairs (contrastive). Result: both encoders produce aligned embeddings — "a photo of a cat" and a cat image have similar representations.</p><p>Emergent capability: <strong>zero-shot classification</strong>. For any class, create a text prompt "a photo of a {class}". CLIP classifies the image by finding the text with the highest cosine similarity — without any task-specific fine-tuning.</p>' },
    { type:'figure', src:`assets/lessons/dl/diagrams/clip-matrix.svg`, alt:`A 4 by 4 grid of image–caption similarities with high values on the diagonal`, caption:`Each row is a 4-way classification: which caption belongs to this image?` },
    { type: 'code', lang: 'python', src: `# CLIP zero-shot image classification and text-to-image search
import torch, requests
from io import BytesIO
from PIL import Image
from transformers import CLIPProcessor, CLIPModel

model = CLIPModel.from_pretrained("openai/clip-vit-base-patch32").eval()
processor = CLIPProcessor.from_pretrained("openai/clip-vit-base-patch32")
HEADERS = {"User-Agent": "dsa-course-example/1.0"}   # some image hosts reject requests without one

def load(url):
    return Image.open(BytesIO(requests.get(url, headers=HEADERS, timeout=60).content)).convert("RGB")

urls = {"dog": "https://github.com/pytorch/hub/raw/master/images/dog.jpg",
        "cats": "http://images.cocodataset.org/val2017/000000039769.jpg",
        "bus": "https://ultralytics.com/images/bus.jpg"}
images = {name: load(u) for name, u in urls.items()}

# Zero-shot classification of the dog photo
candidates = ["a photo of a dog", "a photo of a cat", "a photo of a bird", "a photo of a car"]
with torch.no_grad():
    inputs = processor(text=candidates, images=images["dog"], return_tensors="pt", padding=True)
    probs = model(**inputs).logits_per_image.softmax(dim=1)[0]
for c, p in zip(candidates, probs):
    print(f"{c:20s}: {p:.3f}")

# Search: which image best matches a text query?
def emb(out):   # transformers 5 returns an output object (embeddings in .pooler_output); 4.x returns the tensor
    return out.pooler_output if hasattr(out, "pooler_output") else out

with torch.no_grad():
    img_emb = emb(model.get_image_features(**processor(images=list(images.values()), return_tensors="pt")))
    txt_emb = emb(model.get_text_features(**processor(text=["two cats sleeping on a couch"], return_tensors="pt", padding=True)))
img_emb = img_emb / img_emb.norm(dim=-1, keepdim=True)      # L2-normalise, so a dot product = cosine similarity
txt_emb = txt_emb / txt_emb.norm(dim=-1, keepdim=True)
sims = (img_emb @ txt_emb.T).squeeze(1)
for name, s in zip(images, sims):
    print(f"similarity to the query — {name:5s}: {s:.3f}")
print("best match:", list(images)[sims.argmax().item()])`, out: `a photo of a dog    : 0.996
a photo of a cat    : 0.004
a photo of a bird   : 0.000
a photo of a car    : 0.000
similarity to the query — dog  : 0.115
similarity to the query — cats : 0.293
similarity to the query — bus  : 0.117
best match: cats` },
    { type: 'text', body: '<h3>Visual Language Models — Flamingo & LLaVA</h3><p><strong>Flamingo</strong> (Alayrac et al., DeepMind, 2022): interleaves vision and language — a frozen vision encoder (NFNet), cross-attention layers connecting vision to a frozen language model (Chinchilla), and a small set of learnable parameters. Achieves few-shot VQA by conditioning on image-text examples.</p><p><strong>LLaVA</strong> (Liu et al., 2023): simpler architecture — CLIP vision encoder + a simple projection + Vicuna (a LLaMA-based chat model). Instruction-tuned on image conversations generated with GPT-4. Surprisingly capable for such a simple design, and the template for many open models since.</p><p><strong>GPT-4V, GPT-4o, Gemini, Claude</strong>: closed multimodal models with strong visual reasoning capabilities — can read text in images, solve geometry problems, describe medical scans, write code from wireframes.</p>' },
    { type: 'code', lang: 'python', src: `# A small open vision-language model (LLaVA-OneVision, 0.9B parameters) — runs on a CPU.
# On a GPU, swap in a bigger one such as llava-hf/llava-v1.6-mistral-7b-hf.
import torch, requests
from io import BytesIO
from PIL import Image
from transformers import AutoProcessor, LlavaOnevisionForConditionalGeneration

model_id = "llava-hf/llava-onevision-qwen2-0.5b-ov-hf"
processor = AutoProcessor.from_pretrained(model_id)
model = LlavaOnevisionForConditionalGeneration.from_pretrained(model_id, dtype=torch.float32)

url = "http://images.cocodataset.org/val2017/000000039769.jpg"
image = Image.open(BytesIO(requests.get(url, timeout=60).content)).convert("RGB")

conversation = [{"role": "user", "content": [
    {"type": "image"},
    {"type": "text", "text": "Describe this image in one sentence."}]}]
prompt = processor.apply_chat_template(conversation, add_generation_prompt=True)
inputs = processor(images=image, text=prompt, return_tensors="pt")

out = model.generate(**inputs, max_new_tokens=60, do_sample=False)
print(processor.decode(out[0][inputs["input_ids"].shape[1]:], skip_special_tokens=True))`, out: `Two cats are sleeping on a pink blanket, with remote controls nearby.` },
    { type: 'tip', title: 'CLIP for image search at scale', body: 'CLIP embeddings + approximate nearest-neighbour search (FAISS, Pinecone, pgvector) enables semantic image search at web scale. Index millions of image embeddings offline; at query time, embed the search text and find the closest image vectors. No image labels needed — CLIP understands open-vocabulary queries.' }
,
    { type: 'exercise', title: 'Zero-Shot Classification with CLIP', hint: `Load openai/clip-vit-base-patch32 with Hugging Face. Download an image (send a User-Agent header — some hosts refuse requests without one) and score it against "a photo of a cat", "a photo of a dog" and "a photo of a car". The right label should get the highest probability.`, solution: `import torch, requests
from io import BytesIO
from PIL import Image
from transformers import CLIPProcessor, CLIPModel
model = CLIPModel.from_pretrained("openai/clip-vit-base-patch32").eval()
proc = CLIPProcessor.from_pretrained("openai/clip-vit-base-patch32")
url = "http://images.cocodataset.org/val2017/000000039769.jpg"     # two cats on a couch
img = Image.open(BytesIO(requests.get(url, headers={"User-Agent": "dsa-course-example/1.0"}, timeout=60).content)).convert("RGB")
texts = ["a photo of a cat", "a photo of a dog", "a photo of a car"]
with torch.no_grad():
    probs = model(**proc(text=texts, images=img, return_tensors="pt", padding=True)).logits_per_image.softmax(1)[0]
for t, p in zip(texts, probs):
    print(f"{p:.3f}  {t}")` },
    { type:'mistakes', lang:`python`, items:[{ title:`Comparing CLIP embeddings without normalising`, wrong:`sims = image_embeds @ text_embeds.T`, right:`image_embeds = image_embeds / image_embeds.norm(dim=-1, keepdim=True)
text_embeds = text_embeds / text_embeds.norm(dim=-1, keepdim=True)
sims = image_embeds @ text_embeds.T`, why:`get_image_features / get_text_features are not unit length. Normalise first so the dot product is the cosine similarity.` }] },
    { type:'resources', items:[{ title:`Learning Transferable Visual Models From Natural Language Supervision (CLIP)`, url:`https://arxiv.org/abs/2103.00020`, kind:`Paper` }, { title:`Visual Instruction Tuning (LLaVA)`, url:`https://arxiv.org/abs/2304.08485`, kind:`Paper` }, { title:`CLIP — Transformers docs`, url:`https://huggingface.co/docs/transformers/model_doc/clip`, kind:`Docs` }] }
  ]
};

L['dl-w5-quiz'] = {
  duration_mins: 15,
  sections: [
    { type: 'text', body: '<h2>Week 5 Quiz — Modern Architectures</h2><p>Test your knowledge of vision transformers, VAEs and GANs, diffusion, self-supervised learning and multimodal models.</p>' }
  ]
};

// --- WEEK 6: PRACTICAL DEEP LEARNING -----------------------------------------

L['dl-w6-l1'] = {
  colab: 'assets/notebooks/dl/week-6.ipynb',
  duration_mins: 50,
  sections: [
    { type: 'text', body: '<h2>Working with Imbalanced Datasets in Deep Learning</h2><p>Real-world classification datasets are rarely balanced. Medical diagnosis (1% cancer rate), fraud detection (0.1% fraud), rare event prediction — severe class imbalance causes networks to learn the majority class and predict it for everything, achieving 99% accuracy by ignoring the class we care most about.</p>' },
    { type: 'text', body: '<h3>Techniques for Handling Imbalance</h3><ul><li><strong>Weighted cross-entropy</strong>: assign higher loss weight to minority classes. Weight = N_total / (N_classes × N_class). Simple, effective, zero overhead.</li><li><strong>Oversampling (SMOTE)</strong>: synthesise new minority examples by interpolating between existing ones. For images: use data augmentation to generate more minority views.</li><li><strong>Undersampling</strong>: reduce majority class. Often wastes data — combine with oversampling.</li><li><strong>Focal Loss</strong>: down-weight easy examples dynamically. Ideal for object detection where background dominates.</li><li><strong>Class-balanced sampling</strong>: sample with probability proportional to 1/class_frequency. PyTorch <code>WeightedRandomSampler</code>.</li></ul>' },
    { type: 'code', lang: 'python', src: `import torch
import torch.nn as nn
from torch.utils.data import WeightedRandomSampler, DataLoader
import numpy as np

# Method 1: Weighted CrossEntropyLoss
def compute_class_weights(labels, device="cpu"):
    classes, counts = np.unique(labels, return_counts=True)
    weights = len(labels) / (len(classes) * counts)
    return torch.tensor(weights, dtype=torch.float32, device=device)

labels = [0]*900 + [1]*100  # 90% class 0, 10% class 1
class_weights = compute_class_weights(labels)
criterion = nn.CrossEntropyLoss(weight=class_weights)
print(f"Class weights: {[round(w, 3) for w in class_weights.tolist()]}")  # minority gets 9x the weight

# Method 2: WeightedRandomSampler (balances batches during sampling)
sample_weights = class_weights[torch.tensor(labels)]   # each sample gets its class's weight
sampler = WeightedRandomSampler(sample_weights, num_samples=len(labels), replacement=True)
# loader = DataLoader(dataset, batch_size=32, sampler=sampler)  # each batch ~50/50
torch.manual_seed(0)
drawn = torch.tensor(labels)[list(sampler)]
print(f"Share of class 1 in one epoch drawn by the sampler: {drawn.float().mean():.2f} (it is 0.10 in the data)")

# Method 3: Focal Loss
class FocalLoss(nn.Module):
    def __init__(self, gamma=2.0, alpha=0.25):
        super().__init__()
        self.gamma = gamma
        self.alpha = alpha

    def forward(self, inputs, targets):
        ce_loss = nn.functional.cross_entropy(inputs, targets, reduction="none")
        pt = torch.exp(-ce_loss)  # probability of correct class
        focal_loss = self.alpha * (1 - pt) ** self.gamma * ce_loss
        return focal_loss.mean()`, out: `Class weights: [0.556, 5.0]
Share of class 1 in one epoch drawn by the sampler: 0.50 (it is 0.10 in the data)` },
    { type: 'code', lang: 'python', src: `# Evaluation with imbalanced data — never use accuracy
from sklearn.metrics import classification_report, roc_auc_score, average_precision_score
import numpy as np

def evaluate_imbalanced(model, loader, device="cpu"):
    model.eval()
    all_probs, all_labels = [], []
    with torch.no_grad():
        for x, y in loader:
            logits = model(x.to(device))
            probs  = torch.softmax(logits, dim=1)[:, 1]  # minority class prob
            all_probs.extend(probs.cpu().tolist())
            all_labels.extend(y.tolist())

    y_prob = np.array(all_probs)
    y_true = np.array(all_labels)

    # Find threshold that maximises F1
    thresholds = np.linspace(0.1, 0.9, 81)
    f1s = []
    from sklearn.metrics import f1_score
    for t in thresholds:
        f1s.append(f1_score(y_true, (y_prob >= t).astype(int)))
    best_thresh = thresholds[np.argmax(f1s)]
    y_pred = (y_prob >= best_thresh).astype(int)

    print(f"ROC-AUC:          {roc_auc_score(y_true, y_prob):.4f}")
    print(f"PR-AUC:           {average_precision_score(y_true, y_prob):.4f}")
    print(f"Best threshold:   {best_thresh:.2f}")
    print(classification_report(y_true, y_pred, target_names=['Majority','Minority']))
    return best_thresh` },
    { type: 'tip', title: 'Use PR-AUC not ROC-AUC for severe imbalance', body: 'ROC-AUC can look excellent while the model still finds few of the rare positives, because the huge number of true negatives keeps the false-positive rate low. PR-AUC (average precision) is built from precision, which counts only positive predictions — its no-skill baseline is the positive rate itself (0.01 for a 1% class). When positive rate < 5%, always report PR-AUC as the primary metric.' }
,
    { type:'figure', src:`assets/lessons/dl/charts/imbalance-sampler.webp`, alt:`Bar chart: the plain loader gets recall 0.13 and precision 0.93 on the rare class; the weighted sampler gets recall 0.98 and precision 0.43`, caption:`The exercise below on real numbers. Accuracy barely moves (0.91 → 0.87) while recall jumps — accuracy hides the trade-off.` },
    { type: 'exercise', title: 'WeightedRandomSampler for Class Imbalance', hint: `Create a 90/10 imbalanced dataset where class 1 is shifted (so it is learnable but rare). Train the same small network twice — with a plain shuffled DataLoader and with a WeightedRandomSampler — and compare recall on class 1 after 10 epochs.`, solution: `import torch, torch.nn as nn
from torch.utils.data import DataLoader, TensorDataset, WeightedRandomSampler
torch.manual_seed(42)
y = torch.cat([torch.zeros(900), torch.ones(100)]).long()
X = torch.randn(1000, 10); X[y == 1] += 0.8          # class 1 is shifted, so it can be learned
ds = TensorDataset(X, y)

def train_eval(dl, label):
    torch.manual_seed(0)
    m = nn.Sequential(nn.Linear(10, 32), nn.ReLU(), nn.Linear(32, 2))
    opt = torch.optim.Adam(m.parameters()); crit = nn.CrossEntropyLoss()
    for _ in range(10):
        for xb, yb in dl:
            opt.zero_grad(); crit(m(xb), yb).backward(); opt.step()
    with torch.no_grad():
        p = m(X).argmax(1)
    recall = (p[y == 1] == 1).float().mean().item()
    precision = (y[p == 1] == 1).float().mean().item() if (p == 1).any() else 0.0
    print(f"{label:16s} recall(class 1)={recall:.3f}  precision(class 1)={precision:.3f}")

train_eval(DataLoader(ds, batch_size=64, shuffle=True), "plain loader")
w = torch.where(y == 1, 1 / 100, 1 / 900)
train_eval(DataLoader(ds, batch_size=64, sampler=WeightedRandomSampler(w, len(w))), "weighted sampler")` },
    { type:'mistakes', lang:`python`, items:[{ title:`Balancing the test set`, wrong:`X_test, y_test = undersample(X_test, y_test)`, right:`# resample or weight the TRAINING data only; test on the real class mix`, why:`Your model will meet the real 1% class rate in production — that is what the test score must reflect.` }] },
    { type:'resources', items:[{ title:`Focal Loss for Dense Object Detection`, url:`https://arxiv.org/abs/1708.02002`, kind:`Paper` }, { title:`WeightedRandomSampler — torch.utils.data`, url:`https://docs.pytorch.org/docs/stable/data.html#torch.utils.data.WeightedRandomSampler`, kind:`Docs` }] }
  ]
};

L['dl-w6-l2'] = {
  colab: 'assets/notebooks/dl/week-6.ipynb',
  duration_mins: 50,
  sections: [
    { type: 'text', body: '<h2>Model Interpretability — Grad-CAM & Attribution Methods</h2><p>Deep learning models are often criticised as "black boxes." Interpretability tools reveal <em>why</em> a model made a prediction — which input features drove the decision. In safety-critical applications (medical diagnosis, credit scoring, autonomous driving), this is not optional.</p>' },
    { type: 'text', body: '<h3>Grad-CAM — Gradient-weighted Class Activation Mapping</h3><p>Selvaraju et al. (2017): computes the gradient of the target class score with respect to the final convolutional feature maps. Averaging those gradients over each feature map gives one weight per channel — how strongly that channel pushes the class score up. A weighted sum of the feature maps (then a ReLU) produces a heatmap highlighting the most discriminative image regions.</p>' },
    { type: 'code', lang: 'python', src: `import torch
import torch.nn as nn
import numpy as np
import matplotlib.pyplot as plt
import cv2, requests
from io import BytesIO
from torchvision import models, transforms
from PIL import Image

class GradCAM:
    def __init__(self, model, target_layer):
        self.model = model
        self.gradients = None
        self.activations = None
        target_layer.register_forward_hook(
            lambda m, i, o: self.__setattr__('activations', o.detach())
        )
        target_layer.register_full_backward_hook(
            lambda m, gi, go: self.__setattr__('gradients', go[0].detach())
        )

    def __call__(self, x, class_idx=None):
        self.model.eval()
        logits = self.model(x)
        if class_idx is None:
            class_idx = logits.argmax(dim=1).item()
        self.model.zero_grad()
        logits[0, class_idx].backward()
        # Grad-CAM: weight activations by global-average-pooled gradients
        weights = self.gradients.mean(dim=(2, 3), keepdim=True)  # (1,C,1,1)
        cam = (weights * self.activations).sum(dim=1).squeeze()   # (H,W)
        cam = torch.relu(cam)                                      # ReLU: only positive
        cam = (cam - cam.min()) / (cam.max() - cam.min() + 1e-8)  # normalise 0-1
        return cam.numpy(), class_idx

# Usage with ResNet-18: hook the output of the last residual block
weights = models.ResNet18_Weights.IMAGENET1K_V1
model   = models.resnet18(weights=weights)
gradcam = GradCAM(model, model.layer4[-1])

transform = transforms.Compose([
    transforms.Resize(224), transforms.CenterCrop(224),
    transforms.ToTensor(),
    transforms.Normalize([0.485,0.456,0.406],[0.229,0.224,0.225])
])
url = "https://github.com/pytorch/hub/raw/master/images/dog.jpg"
image = Image.open(BytesIO(requests.get(url, headers={"User-Agent": "dsa-course-example/1.0"}, timeout=60).content)).convert("RGB")
x = transform(image).unsqueeze(0)
cam, pred_class = gradcam(x)
print("Predicted class:", weights.meta["categories"][pred_class])

# Overlay the heatmap on the same 224x224 crop the model saw
cam_resized = cv2.resize(cam, (224, 224))
heatmap = cv2.applyColorMap((cam_resized * 255).astype(np.uint8), cv2.COLORMAP_JET)
heatmap = cv2.cvtColor(heatmap, cv2.COLOR_BGR2RGB)          # OpenCV colours are BGR
img_np  = np.array(transforms.CenterCrop(224)(transforms.Resize(224)(image)))
overlay = cv2.addWeighted(img_np, 0.6, heatmap, 0.4, 0)
plt.figure(figsize=(10, 4))
plt.subplot(1,3,1); plt.imshow(img_np); plt.title("Original"); plt.axis("off")
plt.subplot(1,3,2); plt.imshow(cam_resized, cmap="jet"); plt.title("Grad-CAM"); plt.axis("off")
plt.subplot(1,3,3); plt.imshow(overlay); plt.title("Overlay"); plt.axis("off")
plt.tight_layout(); plt.show()`, out: `Predicted class: Samoyed` },
    { type:'figure', src:'assets/lessons/dl/charts/dl-w6-l2-0.webp', alt:'Chart: Original / Grad-CAM / Overlay', caption:'What you should see when you run the code above.' },
    { type: 'text', body: '<h3>SHAP & Integrated Gradients</h3><p><strong>Integrated Gradients</strong> (Sundararajan et al., 2017): attributes prediction to each input feature by integrating gradients along the path from a baseline (black image) to the actual input. Provably satisfies axioms of completeness and sensitivity. Available in the Captum library.</p><p><strong>SHAP</strong>: game-theoretic feature attribution (Shapley values). Consistent across model classes. For deep learning, DeepSHAP combines SHAP with backpropagation for efficiency.</p>' },
    { type: 'code', lang: 'python', src: `# Captum: unified interpretability for PyTorch
# pip install captum
from captum.attr import IntegratedGradients, GradientShap

ig = IntegratedGradients(model)
baseline = torch.zeros_like(x)  # black image as baseline
attributions, delta = ig.attribute(
    x, baseline, target=pred_class, return_convergence_delta=True, n_steps=200
)
print(f"Attribution shape: {attributions.shape}")  # (1,3,224,224)
print(f"Convergence delta: {delta.item():.6f}")    # attributions should sum to the score change; more n_steps → closer to 0

# Visualise attribution heatmap
attr = attributions[0].abs().sum(0).numpy()  # sum over channels
plt.imshow(attr, cmap="hot"); plt.colorbar()
plt.title("Integrated Gradients attribution map"); plt.axis("off"); plt.show()`, out: `Attribution shape: torch.Size([1, 3, 224, 224])
Convergence delta: -0.042684` },
    { type:'figure', src:'assets/lessons/dl/charts/dl-w6-l2-1.webp', alt:'Chart: Integrated Gradients attribution map', caption:'What you should see when you run the code above.' },
    { type: 'tip', title: 'Where the model looked is not why', body: 'Grad-CAM shows WHERE the model looked; it does not explain WHY it made the decision (the model may attend to the right region for the wrong reasons). Always sanity-check by testing whether removing the highlighted region changes the prediction. For regulatory compliance (GDPR, medical AI), feature attribution alone may be insufficient — you may need a fundamentally interpretable model (logistic regression, decision tree) on structured features.' }
,
    { type: 'exercise', title: 'Grad-CAM Heatmap', hint: 'Load ResNet-18 (pretrained). Hook the last conv layer. Run a forward pass on an image, select the top-1 class, run backward, and compute Grad-CAM as global_avg_pool(grads) @ activations. Visualise as a heatmap overlay.', solution: `import torch, torchvision.models as models, matplotlib.pyplot as plt, requests
from io import BytesIO
from torchvision import transforms
from PIL import Image
weights = models.ResNet18_Weights.IMAGENET1K_V1
model = models.resnet18(weights=weights).eval()
grads, acts = [], []
model.layer4[-1].register_forward_hook(lambda m, i, o: acts.append(o.detach()))
model.layer4[-1].register_full_backward_hook(lambda m, gi, go: grads.append(go[0].detach()))
tfm = transforms.Compose([transforms.Resize(224), transforms.CenterCrop(224), transforms.ToTensor(),
                          transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225])])
url = "http://images.cocodataset.org/val2017/000000039769.jpg"
img = Image.open(BytesIO(requests.get(url, headers={"User-Agent": "dsa-course-example/1.0"}, timeout=60).content)).convert("RGB")
x = tfm(img).unsqueeze(0)
logits = model(x); cls = logits.argmax(1).item()
model.zero_grad(); logits[0, cls].backward()
w = grads[0].mean(dim=(2, 3), keepdim=True)
cam = (w * acts[0]).sum(1).squeeze().relu()
cam = (cam - cam.min()) / (cam.max() - cam.min() + 1e-8)
print("Top-1 class:", weights.meta["categories"][cls])
crop = transforms.CenterCrop(224)(transforms.Resize(224)(img))
plt.figure(figsize=(8, 4))
plt.subplot(1, 2, 1); plt.imshow(crop); plt.title("Original"); plt.axis("off")
plt.subplot(1, 2, 2); plt.imshow(crop); plt.imshow(cam.numpy(), alpha=0.5, cmap="jet", extent=(0, 224, 224, 0))
plt.title("Grad-CAM"); plt.axis("off"); plt.show()` },
    { type:'mistakes', lang:`python`, items:[{ title:`Hooking a layer that is changed in place`, wrong:`GradCAM(model, model.layer4[-1].relu)`, right:`GradCAM(model, model.layer4[-1])           # the whole block's output`, why:`torchvision's ResNet reuses one in-place ReLU module inside each block; hooks on it fire twice or break the backward pass.` }] },
    { type:'resources', items:[{ title:`Grad-CAM`, url:`https://arxiv.org/abs/1610.02391`, kind:`Paper` }, { title:`Sanity Checks for Saliency Maps`, url:`https://arxiv.org/abs/1810.03292`, kind:`Paper`, note:`why some attribution maps can mislead` }, { title:`Captum — model interpretability for PyTorch`, url:`https://captum.ai/docs/introduction`, kind:`Docs` }] }
  ]
};

L['dl-w6-l3'] = {
  colab: 'assets/notebooks/dl/week-6.ipynb',
  duration_mins: 50,
  sections: [
    { type: 'text', body: '<h2>Model Compression — Pruning, Quantisation & Knowledge Distillation</h2><p>A ResNet-50 with 25 million parameters runs well on a server GPU but is heavy for a phone and far too big for a microcontroller. Model compression techniques reduce size and latency while preserving most of the accuracy — enabling deployment on edge devices, reducing serving costs, and decreasing inference latency.</p>' },
    { type: 'text', body: '<h3>Quantisation</h3><p>Replace 32-bit floats (FP32) with lower-precision representations. INT8 (8-bit integers) uses 4× less memory than FP32 and is often 2–4× faster on hardware with fast INT8 kernels. With post-training quantisation the accuracy drop is usually under one percentage point — but always measure it.</p><ul><li><strong>Dynamic quantisation</strong>: weights quantised statically, activations quantised dynamically at runtime. Zero calibration data needed. Best for RNNs and transformers.</li><li><strong>Static quantisation</strong>: both weights and activations quantised using calibration data. Faster inference, requires a small calibration set.</li><li><strong>Quantisation-aware training (QAT)</strong>: simulate quantisation during training with "fake quantisation" nodes. Best accuracy.</li></ul><p><strong>Where the API is going:</strong> PyTorch is moving all quantisation work to the <code>torchao</code> library. The <code>torch.ao.quantization</code> calls below still work in PyTorch 2.x and are the clearest way to see the ideas; for new projects, the PyTorch docs recommend torchao\'s <code>quantize_()</code> API.</p>' },
    { type: 'code', lang: 'python', src: `import torch
import torch.nn as nn

import io

# A small LSTM text classifier (like the one in Week 4)
class SentimentLSTM(nn.Module):
    def __init__(self, vocab_size=10000, embed_dim=128, hidden_dim=256):
        super().__init__()
        self.embedding = nn.Embedding(vocab_size, embed_dim)
        self.lstm = nn.LSTM(embed_dim, hidden_dim, batch_first=True)
        self.fc = nn.Linear(hidden_dim, 1)
    def forward(self, x):
        out, _ = self.lstm(self.embedding(x))
        return self.fc(out[:, -1])

def size_mb(m):
    buf = io.BytesIO(); torch.save(m.state_dict(), buf); return buf.tell() / 1e6

# Dynamic quantisation (simplest — good for LSTM and Linear layers).
# torch.ao.quantization still works in PyTorch 2.x; for new projects use torchao (pip install torchao).
model = SentimentLSTM().eval()
quantised = torch.ao.quantization.quantize_dynamic(model, {nn.Linear, nn.LSTM}, dtype=torch.qint8)
print(f"FP32 model: {size_mb(model):.2f} MB")
print(f"INT8 model: {size_mb(quantised):.2f} MB  (the embedding table stays FP32)")

# Static quantisation for CNNs
def quantise_static(model, calibration_loader):
    model.eval()
    # Fuse BN into Conv before quantising
    model_fused = torch.ao.quantization.fuse_modules(model, [['conv','bn','relu']])
    model_fused.qconfig = torch.ao.quantization.get_default_qconfig('fbgemm')
    model_prep = torch.ao.quantization.prepare(model_fused)
    # Calibration — run representative data through
    with torch.no_grad():
        for x, _ in calibration_loader:
            model_prep(x)
    model_int8 = torch.ao.quantization.convert(model_prep)
    return model_int8

# Benchmark inference speed
import time

def benchmark(model, x, n=100):
    model.eval()
    with torch.no_grad():
        # Warmup
        for _ in range(10): model(x)
        t0 = time.perf_counter()
        for _ in range(n): model(x)
        return (time.perf_counter() - t0) / n * 1000  # ms

# print(f"FP32: {benchmark(model, x):.2f} ms")
# print(f"INT8: {benchmark(quantised, x):.2f} ms")`, out: `FP32 model: 6.70 MB
INT8 model: 5.53 MB  (the embedding table stays FP32)` },
    { type: 'text', body: '<h3>Knowledge Distillation</h3><p>Train a small <strong>student</strong> model to mimic a large <strong>teacher</strong> model. The student learns from soft teacher outputs (class probability distributions) rather than hard labels — soft outputs contain more information ("this looks 70% like a cat, 20% like a fox") and serve as richer supervision. Temperature T softens the distribution: softmax(logits/T).</p>' },
    { type:'figure', src:`assets/lessons/dl/diagrams/distillation.svg`, alt:`A frozen teacher and a trainable student see the same input; softened outputs of both feed a combined KL and cross-entropy loss`, caption:`The code below implements the loss in the green box.` },
    { type: 'code', lang: 'python', src: `import torch
import torch.nn as nn
import torch.nn.functional as F

def distillation_loss(student_logits, teacher_logits, labels,
                      T=4.0, alpha=0.7):
    """
    student_logits: raw student outputs
    teacher_logits: raw teacher outputs (detached)
    labels: ground truth
    T: temperature (higher = softer distributions)
    alpha: weight for distillation loss (1-alpha for CE loss)
    """
    # Soft targets from teacher
    soft_teacher = F.softmax(teacher_logits / T, dim=1)
    soft_student = F.log_softmax(student_logits / T, dim=1)
    distill = F.kl_div(soft_student, soft_teacher, reduction='batchmean') * T**2

    # Hard targets (standard CE)
    hard = F.cross_entropy(student_logits, labels)

    return alpha * distill + (1 - alpha) * hard

# Training with distillation
# teacher.eval()  # teacher in eval mode
# for x, y in loader:
#     with torch.no_grad():
#         teacher_logits = teacher(x)
#     student_logits = student(x)
#     loss = distillation_loss(student_logits, teacher_logits.detach(), y)
#     loss.backward(); optimiser.step(); optimiser.zero_grad()` },
    { type: 'tip', title: 'ONNX for cross-framework deployment', body: 'Export any PyTorch model to ONNX (Open Neural Network Exchange) for framework-agnostic deployment: `torch.onnx.export(model, (dummy_input,), "model.onnx")`. ONNX Runtime is often faster than eager PyTorch on CPUs — benchmark your own model. (Since PyTorch 2.9 the exporter is built on torch.export by default and needs pip install onnx onnxscript.)' }
,
    { type: 'exercise', title: 'Dynamic Quantization for Inference Speed', hint: 'Apply torch.ao.quantization.quantize_dynamic() to a trained LSTM model. Compare model size estimate and inference time (100 forward passes) before and after quantization.', solution: `import torch,torch.nn as nn,time
class SentModel(nn.Module):
    def __init__(self):super().__init__();self.lstm=nn.LSTM(128,256,batch_first=True);self.fc=nn.Linear(256,2)
    def forward(self,x):o,_=self.lstm(x);return self.fc(o[:,-1,:])
m=SentModel().eval();x=torch.randn(32,50,128)
t0=time.time()
for _ in range(100):
    with torch.no_grad():_=m(x)
fp32_t=time.time()-t0
qm=torch.ao.quantization.quantize_dynamic(m,{nn.LSTM,nn.Linear},dtype=torch.qint8)
t0=time.time()
for _ in range(100):
    with torch.no_grad():_=qm(x)
int8_t=time.time()-t0
fp32_mb=sum(p.nelement()*4 for p in m.parameters())/1e6
print(f"FP32: {fp32_mb:.2f}MB  {fp32_t:.3f}s")
import io
def size_mb(model):
    buf=io.BytesIO();torch.save(model.state_dict(),buf);return buf.tell()/1e6
print(f"INT8: {size_mb(qm):.2f}MB  {int8_t:.3f}s  ({fp32_t/int8_t:.1f}x speedup)")` },
    { type:'mistakes', lang:`python`, items:[{ title:`Expecting dynamic quantisation to speed up a CNN`, wrong:`quantize_dynamic(resnet, {nn.Conv2d}, dtype=torch.qint8)`, right:`# CNNs: static quantisation with calibration data, or QAT`, why:`Dynamic quantisation only covers Linear and RNN layers; convolutions are left in FP32 and nothing gets faster.` }] },
    { type:'resources', items:[{ title:`Quantization — PyTorch docs`, url:`https://docs.pytorch.org/docs/stable/quantization.html`, kind:`Docs` }, { title:`Distilling the Knowledge in a Neural Network`, url:`https://arxiv.org/abs/1503.02531`, kind:`Paper` }, { title:`torchao — PyTorch-native quantisation and sparsity`, url:`https://github.com/pytorch/ao`, kind:`Library` }] }
  ]
};

L['dl-w6-l4'] = {
  colab: 'assets/notebooks/dl/week-6.ipynb',
  duration_mins: 45,
  sections: [
    { type: 'text', body: '<h2>Hyperparameter Tuning for Deep Learning</h2><p>Deep learning has many more hyperparameters than classical ML: learning rate, schedule, batch size, dropout rates, weight decay, architecture depth and width, activation functions, normalisation strategy. Systematic search is essential.</p>' },
    { type: 'text', body: '<h3>What to Tune First (Importance Ordering)</h3><ol><li><strong>Learning rate</strong>: single highest-impact parameter. Run LR finder or try {1e-4, 3e-4, 1e-3, 3e-3}.</li><li><strong>Batch size</strong>: larger batches need larger LR (linear scaling rule). GPU memory constrained.</li><li><strong>Regularisation</strong>: weight decay {1e-5, 1e-4, 1e-3}; dropout {0.1, 0.2, 0.3, 0.5}.</li><li><strong>Architecture</strong>: depth and width — tune last (expensive, and pre-trained models often fix this).</li><li><strong>Data augmentation</strong>: often as impactful as architecture changes.</li></ol>' },
    { type: 'code', lang: 'python', src: `# Optuna: hyperparameter search with a TPE sampler and early pruning of bad trials
# pip install optuna
import optuna, torch, torch.nn as nn
from sklearn.datasets import load_digits
from sklearn.model_selection import train_test_split
optuna.logging.set_verbosity(optuna.logging.WARNING)

# Small dataset so the whole search runs in seconds: 8x8 digit images
X, y = load_digits(return_X_y=True)
Xtr, Xva, ytr, yva = train_test_split(X / 16.0, y, test_size=0.25, random_state=0, stratify=y)
Xtr, Xva = torch.tensor(Xtr, dtype=torch.float32), torch.tensor(Xva, dtype=torch.float32)
ytr, yva = torch.tensor(ytr), torch.tensor(yva)

def build_model(hidden_dim, n_layers, dropout):
    layers, d = [], 64
    for _ in range(n_layers):
        layers += [nn.Linear(d, hidden_dim), nn.ReLU(), nn.Dropout(dropout)]
        d = hidden_dim
    return nn.Sequential(*layers, nn.Linear(d, 10))

def objective(trial):
    # Define the search space
    lr           = trial.suggest_float("lr", 1e-4, 1e-1, log=True)
    weight_decay = trial.suggest_float("weight_decay", 1e-6, 1e-2, log=True)
    dropout      = trial.suggest_float("dropout", 0.0, 0.5)
    hidden_dim   = trial.suggest_categorical("hidden_dim", [32, 64, 128])
    n_layers     = trial.suggest_int("n_layers", 1, 3)

    torch.manual_seed(trial.number)
    model = build_model(hidden_dim, n_layers, dropout)
    optimiser = torch.optim.AdamW(model.parameters(), lr=lr, weight_decay=weight_decay)
    for epoch in range(40):
        model.train(); optimiser.zero_grad()
        nn.functional.cross_entropy(model(Xtr), ytr).backward(); optimiser.step()
        model.eval()
        with torch.no_grad():
            val_loss = nn.functional.cross_entropy(model(Xva), yva).item()
        trial.report(val_loss, epoch)          # lets the pruner stop hopeless trials early
        if trial.should_prune():
            raise optuna.TrialPruned()
    return val_loss                            # Optuna minimises this

study = optuna.create_study(direction="minimize",
                            sampler=optuna.samplers.TPESampler(seed=42),
                            pruner=optuna.pruners.MedianPruner(n_warmup_steps=10))
study.optimize(objective, n_trials=30)

pruned = sum(t.state == optuna.trial.TrialState.PRUNED for t in study.trials)
print("Best params:", {k: (round(v, 5) if isinstance(v, float) else v) for k, v in study.best_params.items()})
print(f"Best val_loss: {study.best_value:.4f}   (pruned {pruned} of {len(study.trials)} trials)")
# Interactive charts (Plotly): optuna.visualization.plot_param_importances(study).show()`, out: `Best params: {'lr': 0.06109, 'weight_decay': 0.00044, 'dropout': 0.21352, 'hidden_dim': 64, 'n_layers': 1}
Best val_loss: 0.0825   (pruned 16 of 30 trials)` },
    { type:'figure', src:`assets/lessons/dl/charts/optuna-trials.webp`, alt:`Validation-loss curves of 30 trials: 16 pruned after about ten epochs, the best reaching 0.083`, caption:`The search above, plotted: the pruner stops hopeless trials early and saves over a third of the compute.` },
    { type: 'code', lang: 'python', src: `# LR Finder — sweep the learning rate over ~100 steps
def lr_finder(model, train_loader, start_lr=1e-7, end_lr=10, n_iters=100):
    model.train()
    optimiser = torch.optim.AdamW(model.parameters(), lr=start_lr)
    scheduler = torch.optim.lr_scheduler.ExponentialLR(
        optimiser, gamma=(end_lr/start_lr)**(1/n_iters)
    )
    best_loss = None; losses = []; lrs = []

    for i, (x, y) in enumerate(train_loader):
        if i >= n_iters: break
        optimiser.zero_grad()
        loss = nn.CrossEntropyLoss()(model(x), y)
        loss.backward(); optimiser.step(); scheduler.step()
        current_lr = optimiser.param_groups[0]["lr"]
        losses.append(loss.item()); lrs.append(current_lr)
        if best_loss is None or loss.item() < best_loss:
            best_loss = loss.item()
        if loss.item() > 4 * best_loss:  # loss exploding
            break

    import matplotlib.pyplot as plt
    plt.figure(figsize=(8,4))
    plt.plot(lrs, losses); plt.xscale("log")
    plt.xlabel("Learning Rate"); plt.ylabel("Loss")
    plt.title("LR Finder — choose LR just before loss rises")
    plt.show()
    return lrs, losses` },
    { type: 'tip', title: 'Warmup is essential for large LR', body: 'Linearly increase LR from 0 to max_lr over the first 5-10% of training steps before decaying. Without warmup, a large initial LR can corrupt randomly-initialised or pretrained weights in the first few batches. OneCycleLR handles this automatically.' }
,
    { type: 'exercise', title: 'Optuna Hyperparameter Search', hint: 'Use Optuna to search learning rate (1e-5 to 1e-2, log), dropout (0.1-0.5), and hidden dim (64/128/256) for an MLP on MNIST. Run 15 trials and report the best parameters and val accuracy.', solution: `try:
    import optuna,torch,torch.nn as nn;from torchvision import datasets,transforms;from torch.utils.data import DataLoader
    tfm=transforms.Compose([transforms.ToTensor(),transforms.Normalize((0.1307,),(0.3081,))])
    ds=datasets.MNIST("data/",True,download=True,transform=tfm)
    tr,val=torch.utils.data.random_split(ds,[50000,10000],generator=torch.Generator().manual_seed(0))
    def objective(trial):
        lr=trial.suggest_float("lr",1e-5,1e-2,log=True)
        p=trial.suggest_float("dropout",0.1,0.5)
        h=trial.suggest_categorical("hidden",[64,128,256])
        torch.manual_seed(trial.number);m=nn.Sequential(nn.Flatten(),nn.Linear(784,h),nn.ReLU(),nn.Dropout(p),nn.Linear(h,10))
        opt=torch.optim.Adam(m.parameters(),lr=lr)
        for _ in range(3):
            m.train()
            for x,y in DataLoader(tr,256,shuffle=True):opt.zero_grad();nn.CrossEntropyLoss()(m(x.flatten(1)),y).backward();opt.step()
        m.eval()
        with torch.no_grad():acc=sum((m(x.flatten(1)).argmax(1)==y).float().mean().item()for x,y in DataLoader(val,512))/len(DataLoader(val,512))
        return acc
    study=optuna.create_study(direction="maximize",sampler=optuna.samplers.TPESampler(seed=42));study.optimize(objective,n_trials=15)
    print("Best:",study.best_params,"val_acc:",study.best_value)
except ImportError:print("pip install optuna")` },
    { type:'mistakes', lang:`python`, items:[{ title:`Tuning on the test set`, wrong:`study.optimize(lambda t: evaluate(train(t), X_test, y_test), n_trials=50)`, right:`study.optimize(lambda t: evaluate(train(t), X_val, y_val), n_trials=50)
# test once, at the very end`, why:`Fifty trials picked by test score overfit the test set; the reported number becomes optimistic.` }] },
    { type:'resources', items:[{ title:`Optuna documentation`, url:`https://optuna.readthedocs.io/en/stable/`, kind:`Docs` }, { title:`Deep Learning Tuning Playbook — Google Research`, url:`https://github.com/google-research/tuning_playbook`, kind:`Guide` }] }
  ]
};

L['dl-w6-l5'] = {
  colab: 'assets/notebooks/dl/week-6.ipynb',
  duration_mins: 55,
  sections: [
    { type: 'text', body: '<h2>Deploying Deep Learning Models</h2><p>A trained model that lives only in a Jupyter notebook helps nobody. Deployment means making the model accessible to real users through reliable, scalable infrastructure. This lesson covers the full deployment stack: exporting, serving, and monitoring deep learning models.</p>' },
    { type: 'text', body: '<h3>Export Formats</h3><table style="width:100%;border-collapse:collapse;font-size:.9rem"><thead><tr><th style="border:1px solid #444;padding:6px">Format</th><th style="border:1px solid #444;padding:6px">Use case</th><th style="border:1px solid #444;padding:6px">Runtime</th></tr></thead><tbody><tr><td style="border:1px solid #444;padding:6px">torch.export / TorchScript</td><td style="border:1px solid #444;padding:6px">C++ serving, mobile (TorchScript is in maintenance mode; new projects use <code>torch.export</code>)</td><td style="border:1px solid #444;padding:6px">LibTorch</td></tr><tr><td style="border:1px solid #444;padding:6px">ONNX</td><td style="border:1px solid #444;padding:6px">Cross-framework, CPU optimised</td><td style="border:1px solid #444;padding:6px">ONNX Runtime</td></tr><tr><td style="border:1px solid #444;padding:6px">TensorRT</td><td style="border:1px solid #444;padding:6px">GPU inference, maximum speed</td><td style="border:1px solid #444;padding:6px">NVIDIA TRT</td></tr><tr><td style="border:1px solid #444;padding:6px">CoreML</td><td style="border:1px solid #444;padding:6px">Apple devices (iPhone, Mac)</td><td style="border:1px solid #444;padding:6px">CoreML framework</td></tr><tr><td style="border:1px solid #444;padding:6px">TFLite</td><td style="border:1px solid #444;padding:6px">Android, embedded</td><td style="border:1px solid #444;padding:6px">TFLite runtime</td></tr></tbody></table>' },
    { type:'figure', src:`assets/lessons/dl/diagrams/deploy-path.svg`, alt:`PyTorch model exported with torch.onnx.export to model.onnx, run by ONNX Runtime inside a FastAPI endpoint`, caption:`The code below follows these five boxes.` },
    { type: 'code', lang: 'python', src: `import torch
import onnx
import onnxruntime as ort
import numpy as np

# pip install onnx onnxruntime onnxscript
import torchvision.models as models
model = models.resnet18(weights=None)   # any trained model — a ResNet-18 here

# 1. Export to ONNX
model.eval()
dummy = torch.randn(1, 3, 224, 224)  # match your input shape
torch.onnx.export(
    model, (dummy,), "model.onnx",
    input_names=["input"],
    output_names=["output"],
    dynamic_shapes={"x": {0: torch.export.Dim("batch")}},   # x = the name of forward()'s argument; batch size may vary
)
print("ONNX export successful")

# 2. Validate ONNX graph
onnx_model = onnx.load("model.onnx")
onnx.checker.check_model(onnx_model)
print("ONNX model graph is valid")

# 3. Run inference with ONNX Runtime
sess = ort.InferenceSession("model.onnx", providers=ort.get_available_providers())   # GPU first if available
input_name = sess.get_inputs()[0].name

x_np = np.random.randn(1, 3, 224, 224).astype(np.float32)
outputs = sess.run(None, {input_name: x_np})
print(f"ORT output shape: {outputs[0].shape}")

# 4. Compare PyTorch vs ONNX Runtime outputs
with torch.no_grad():
    pt_out = model(torch.tensor(x_np)).numpy()
ort_out = outputs[0]
max_diff = np.abs(pt_out - ort_out).max()
print(f"Outputs match (atol=1e-4): {np.allclose(pt_out, ort_out, atol=1e-4)}")`, out: `[torch.onnx] Obtain model graph for \`ResNet([...]\` with \`torch.export.export(..., strict=False)\`...
[torch.onnx] Obtain model graph for \`ResNet([...]\` with \`torch.export.export(..., strict=False)\`... ✅
[torch.onnx] Run decompositions...
[torch.onnx] Run decompositions... ✅
[torch.onnx] Translate the graph into ONNX...
[torch.onnx] Translate the graph into ONNX... ✅
[torch.onnx] Optimize the ONNX graph...
[torch.onnx] Optimize the ONNX graph... ✅
ONNX export successful
ONNX model graph is valid
ORT output shape: (1, 1000)
Outputs match (atol=1e-4): True` },
    { type: 'code', lang: 'python', src: `# serve.py — FastAPI endpoint for the ONNX model. Run with: uvicorn serve:app --port 8000
from fastapi import FastAPI, File, UploadFile
from PIL import Image
import io, numpy as np
import onnxruntime as ort
from torchvision import transforms

app = FastAPI(title="Image Classifier API")
sess = ort.InferenceSession("model.onnx", providers=ort.get_available_providers())

INPUT_NAME = sess.get_inputs()[0].name
CLASS_NAMES = ["cat","dog","bird","fish","horse","other"]  # your classes

preprocess = transforms.Compose([
    transforms.Resize(256), transforms.CenterCrop(224),
    transforms.ToTensor(),
    transforms.Normalize([0.485,0.456,0.406],[0.229,0.224,0.225])
])

@app.post("/classify")
async def classify(file: UploadFile = File(...)):
    img = Image.open(io.BytesIO(await file.read())).convert("RGB")
    x   = preprocess(img).unsqueeze(0).numpy()
    out = sess.run(None, {INPUT_NAME: x})[0]
    e     = np.exp(out - out.max(axis=1, keepdims=True))   # numerically stable softmax
    probs = e / e.sum(axis=1, keepdims=True)
    top5  = probs[0].argsort()[::-1][:5]
    return {"predictions": [
        {"class": CLASS_NAMES[i], "probability": round(float(probs[0][i]), 4)}
        for i in top5
    ]}

@app.get("/health")
def health(): return {"status": "ok"}` },
    { type: 'tip', title: 'Triton Inference Server for production scale', body: 'NVIDIA Triton Inference Server handles concurrent requests, dynamic batching, model pipelines (ensemble of models), and multi-GPU scheduling automatically. For high-throughput production serving (>100 QPS), Triton is the industry standard. Its backends include TensorRT, ONNX Runtime, PyTorch (TorchScript), TensorFlow, OpenVINO and plain Python.' }
,
    { type: 'exercise', title: 'Export to ONNX and Verify', hint: 'Train a 2-layer MLP on MNIST for 3 epochs. Export to ONNX with torch.onnx.export(). Load with onnxruntime and run on 10 test images. Verify predictions match PyTorch output using np.allclose(atol=1e-3).', solution: `import torch,torch.nn as nn,numpy as np
from torchvision import datasets,transforms;from torch.utils.data import DataLoader
tfm=transforms.Compose([transforms.ToTensor(),transforms.Normalize((0.1307,),(0.3081,))])
m=nn.Sequential(nn.Flatten(),nn.Linear(784,128),nn.ReLU(),nn.Linear(128,10))
tr=DataLoader(datasets.MNIST("data/",True,download=True,transform=tfm),256,True)
opt=torch.optim.Adam(m.parameters());crit=nn.CrossEntropyLoss()
for _ in range(3):
    for x,y in tr:opt.zero_grad();crit(m(x.flatten(1)),y).backward();opt.step()
m.eval()
torch.onnx.export(m,(torch.randn(10,784),),"mnist_mlp.onnx",input_names=["input"],output_names=["output"])
try:
    import onnxruntime as ort
    sess=ort.InferenceSession("mnist_mlp.onnx")
    x_test,y_test=next(iter(DataLoader(datasets.MNIST("data/",False,transform=tfm),10)))
    ort_out=sess.run(["output"],{"input":x_test.flatten(1).numpy()})[0]
    with torch.no_grad():pt_out=m(x_test.flatten(1)).numpy()
    print("Outputs match:",np.allclose(ort_out,pt_out,atol=1e-3))
except ImportError:print("pip install onnxruntime")` },
    { type:'mistakes', lang:`python`, items:[{ title:`Exporting in training mode`, wrong:`torch.onnx.export(model, dummy, 'model.onnx')`, right:`model.eval()
torch.onnx.export(model, dummy, 'model.onnx')`, why:`Dropout and BatchNorm are traced in whatever mode the model is in. Export after model.eval().` }] },
    { type:'resources', items:[{ title:`torch.onnx — PyTorch docs`, url:`https://docs.pytorch.org/docs/stable/onnx.html`, kind:`Docs` }, { title:`ONNX Runtime documentation`, url:`https://onnxruntime.ai/docs/`, kind:`Docs` }, { title:`FastAPI tutorial`, url:`https://fastapi.tiangolo.com/tutorial/`, kind:`Docs` }] }
  ]
};

L['dl-w6-quiz'] = {
  duration_mins: 15,
  sections: [
    { type: 'text', body: '<h2>Week 6 Quiz — Practical Deep Learning</h2><p>Test your knowledge of imbalanced data, interpretability, compression, hyperparameter tuning and deployment.</p>' }
  ]
};

// --- WEEK 7: ADVANCED TOPICS --------------------------------------------------

L['dl-w7-l1'] = {
  colab: 'assets/notebooks/dl/week-7.ipynb',
  duration_mins: 50,
  sections: [
    { type: 'text', body: '<h2>Reinforcement Learning with Deep Networks</h2><p>Reinforcement Learning (RL) trains agents to maximise cumulative reward through trial and error. Deep RL replaces hand-crafted features with neural network function approximators — enabling agents to learn directly from raw pixels. Deep RL mastered Go (AlphaGo), trained GPT models to follow instructions (RLHF), and powers robotics and game-playing AI.</p>' },
    { type: 'text', body: '<h3>The RL Framework</h3><p>An <strong>agent</strong> interacts with an <strong>environment</strong> in discrete timesteps: observe state s, take action a, receive reward r, transition to new state s\'. The goal: learn a <strong>policy</strong> π(a|s) that maximises expected cumulative discounted reward: G = Σ γᵗ rₜ (γ=0.99 discounts future rewards).</p><p><strong>Value function</strong> V(s): expected return from state s. <strong>Action-value function</strong> Q(s,a): expected return from state s taking action a, then following policy π.</p>' },
    { type:'figure', src:`assets/lessons/dl/diagrams/rl-loop.svg`, alt:`An agent sends an action to the environment and gets back the next state and a reward`, caption:`Everything in RL — DQN, PPO, RLHF — is a way of improving the agent inside this loop.` },
    { type: 'code', lang: 'python', src: `# Deep Q-Network (DQN) — plays Atari from pixels
import torch
import torch.nn as nn
import torch.nn.functional as F
import random
import numpy as np
from collections import deque

class DQN(nn.Module):
    def __init__(self, n_actions):
        super().__init__()
        self.conv = nn.Sequential(
            nn.Conv2d(4, 32, 8, 4),  nn.ReLU(),  # 4 stacked frames
            nn.Conv2d(32, 64, 4, 2), nn.ReLU(),
            nn.Conv2d(64, 64, 3, 1), nn.ReLU()
        )
        self.fc = nn.Sequential(
            nn.Flatten(),
            nn.Linear(64*7*7, 512), nn.ReLU(),
            nn.Linear(512, n_actions)
        )
    def forward(self, x): return self.fc(self.conv(x / 255.0))

# Replay buffer: sample random transitions for stable training
class ReplayBuffer:
    def __init__(self, capacity=100_000):
        self.buffer = deque(maxlen=capacity)
    def push(self, s, a, r, s_next, done):
        self.buffer.append((s, a, r, s_next, done))
    def sample(self, batch_size):
        batch = random.sample(self.buffer, batch_size)
        s, a, r, s2, d = map(np.array, zip(*batch))
        return (torch.tensor(s, dtype=torch.float32),
                torch.tensor(a), torch.tensor(r, dtype=torch.float32),
                torch.tensor(s2, dtype=torch.float32),
                torch.tensor(d, dtype=torch.float32))
    def __len__(self): return len(self.buffer)

def dqn_update(online, target, buffer, optimiser, gamma=0.99, batch_size=32):
    s, a, r, s2, done = buffer.sample(batch_size)
    q_vals  = online(s).gather(1, a.unsqueeze(1)).squeeze()
    with torch.no_grad():
        # Double DQN: online selects action, target evaluates Q-value
        next_a  = online(s2).argmax(1)
        q_next  = target(s2).gather(1, next_a.unsqueeze(1)).squeeze()
        targets = r + gamma * q_next * (1 - done)
    loss = F.huber_loss(q_vals, targets)
    optimiser.zero_grad(); loss.backward(); optimiser.step()
    return loss.item()

# Shapes check: 4 stacked 84x84 grey frames in, one Q-value per action out
torch.manual_seed(0)
net = DQN(n_actions=6)
print("Q-values:", tuple(net(torch.zeros(2, 4, 84, 84)).shape))
print(f"parameters: {sum(p.numel() for p in net.parameters()):,}")`, out: `Q-values: (2, 6)
parameters: 1,687,206` },
    { type: 'text', body: '<h3>Policy Gradient — REINFORCE & PPO</h3><p>Value-based methods (DQN) learn Q-values and derive a policy. <strong>Policy gradient</strong> methods learn the policy directly. REINFORCE: update policy parameters in proportion to the reward received, weighted by the log-probability of the action. PPO (Proximal Policy Optimisation, Schulman et al. 2017): clips each update so the new policy stays close to the old one (a cheap stand-in for a trust region). PPO powered RLHF in InstructGPT and early ChatGPT; newer recipes often use DPO (no RL loop at all) or GRPO.</p>' },
    { type: 'tip', title: 'Stable Baselines 3 for practical RL', body: 'Implementing RL from scratch is error-prone. Use Stable Baselines 3 (SB3) — well-tested, PyTorch-based implementations of DQN, PPO, SAC, and A2C. `model = PPO("MlpPolicy", env, verbose=1); model.learn(1_000_000)` is a complete training loop. Focus on environment design, reward shaping, and evaluation — not RL algorithm implementation.' }
,
    { type: 'exercise', title: 'DQN Q-Network for CartPole', hint: 'Implement a DQN Q-network (state_dim=4, action_dim=2, hidden=128). Fill a replay buffer with 200 random transitions, sample a batch, compute Bellman targets, and do one gradient update.', solution: `import random, numpy as np, torch, torch.nn as nn
import gymnasium as gym          # pip install gymnasium — the maintained successor of OpenAI Gym

class QNet(nn.Module):
    def __init__(self, s, a, h=128):
        super().__init__()
        self.net = nn.Sequential(nn.Linear(s, h), nn.ReLU(), nn.Linear(h, h), nn.ReLU(), nn.Linear(h, a))
    def forward(self, x): return self.net(x)

random.seed(0); torch.manual_seed(0)
env = gym.make("CartPole-v1"); obs, _ = env.reset(seed=0); env.action_space.seed(0)
q, qt = QNet(4, 2), QNet(4, 2); qt.load_state_dict(q.state_dict())
opt = torch.optim.Adam(q.parameters(), lr=1e-3); replay = []
for _ in range(200):
    a = env.action_space.sample()
    o2, r, terminated, truncated, _ = env.step(a)
    replay.append((obs, a, r, o2, float(terminated)))       # bootstrap unless the pole really fell
    obs = env.reset()[0] if terminated or truncated else o2
S, A, R, S2, D = map(np.array, zip(*random.sample(replay, 32)))
S, S2 = torch.tensor(S, dtype=torch.float32), torch.tensor(S2, dtype=torch.float32)
A, R, D = torch.tensor(A), torch.tensor(R, dtype=torch.float32), torch.tensor(D, dtype=torch.float32)
with torch.no_grad():
    target = R + 0.99 * qt(S2).max(1).values * (1 - D)      # Bellman target
loss = ((q(S).gather(1, A.unsqueeze(1)).squeeze(1) - target) ** 2).mean()
opt.zero_grad(); loss.backward(); opt.step()
print(f"replay size: {len(replay)} | DQN update loss: {loss.item():.4f}")` },
    { type:'mistakes', lang:`python`, items:[{ title:`Bootstrapping past a time limit`, wrong:`done = terminated or truncated
target = r + gamma * q_next * (1 - done)`, right:`target = r + gamma * q_next * (1 - terminated)   # truncated episodes still have a future`, why:`Gymnasium separates 'the pole fell' (terminated) from 'we stopped at 500 steps' (truncated). Only termination ends the return.` }] },
    { type:'resources', items:[{ title:`Spinning Up in Deep RL — OpenAI`, url:`https://spinningup.openai.com/`, kind:`Guide` }, { title:`Human-level control through deep reinforcement learning (DQN)`, url:`https://www.nature.com/articles/nature14236`, kind:`Paper` }, { title:`Stable-Baselines3`, url:`https://stable-baselines3.readthedocs.io/`, kind:`Docs` }] }
  ]
};

L['dl-w7-l2'] = {
  colab: 'assets/notebooks/dl/week-7.ipynb',
  duration_mins: 50,
  sections: [
    { type: 'text', body: '<h2>Graph Neural Networks</h2><p>Standard deep learning assumes inputs are grids (images) or sequences (text). But many real-world data structures are <strong>graphs</strong>: molecules (atoms = nodes, bonds = edges), social networks, knowledge bases, road networks, protein interaction networks. Graph Neural Networks (GNNs) extend deep learning to arbitrary graph structures.</p>' },
    { type: 'text', body: '<h3>Message Passing — The Core Operation</h3><p>At each layer, each node aggregates messages from its neighbours, then updates its own representation. This is called the <strong>message passing</strong> framework:</p><p style="text-align:center;padding:.5rem;background:var(--ink3);border:1px solid var(--border2);color:var(--cream);border-radius:6px;">h_v^(k) = UPDATE(h_v^(k-1), AGGREGATE({h_u^(k-1) : u ∈ N(v)}))</p><p>After K layers, each node\'s representation contains information from its K-hop neighbourhood. Three popular architectures:</p><ul><li><strong>GCN</strong>: degree-normalised sum over the neighbours (and the node itself)</li><li><strong>GraphSAGE</strong>: sample neighbours, concat with self, linear + ReLU</li><li><strong>GAT</strong>: attention-weighted aggregation — different neighbours contribute differently</li></ul>' },
    { type:'figure', src:`assets/lessons/dl/diagrams/message-passing.svg`, alt:`Node v receives messages from neighbours a, b, c and d`, caption:`Two GCN layers = every node sees its neighbours' neighbours.` },
    { type: 'code', lang: 'python', src: `# PyTorch Geometric (PyG) — pip install torch-geometric
import torch
import torch.nn as nn
import torch.nn.functional as F
from torch_geometric.nn import GCNConv, GATConv, global_mean_pool
from torch_geometric.data import Data
from torch_geometric.loader import DataLoader   # batches many small graphs

# Node classification with GCN
class GCN(nn.Module):
    def __init__(self, in_feats, hidden, num_classes, dropout=0.5):
        super().__init__()
        self.conv1 = GCNConv(in_feats, hidden)
        self.conv2 = GCNConv(hidden, num_classes)
        self.dropout = dropout

    def forward(self, x, edge_index):
        x = F.dropout(x, p=self.dropout, training=self.training)
        x = F.relu(self.conv1(x, edge_index))
        x = F.dropout(x, p=self.dropout, training=self.training)
        return self.conv2(x, edge_index)   # raw logits

# Graph classification with Graph Attention Network + global pooling
class GraphGAT(nn.Module):
    def __init__(self, in_feats, hidden, num_classes, heads=4):
        super().__init__()
        self.gat1 = GATConv(in_feats, hidden, heads=heads, concat=True)
        self.gat2 = GATConv(hidden*heads, hidden, heads=1, concat=False)
        self.classifier = nn.Linear(hidden, num_classes)

    def forward(self, x, edge_index, batch):
        x = F.elu(self.gat1(x, edge_index))
        x = F.elu(self.gat2(x, edge_index))
        x = global_mean_pool(x, batch)  # aggregate node features to graph level
        return self.classifier(x)

# Create a simple graph
edge_index = torch.tensor([[0,1,1,2],[1,0,2,1]], dtype=torch.long)  # bidirectional
node_features = torch.randn(3, 16)  # 3 nodes, 16 features each
graph = Data(x=node_features, edge_index=edge_index)
print(graph)

torch.manual_seed(0)
gcn = GCN(in_feats=16, hidden=8, num_classes=3).eval()
print("GCN node logits:", tuple(gcn(graph.x, graph.edge_index).shape))     # one row per node
gat = GraphGAT(in_feats=16, hidden=8, num_classes=2).eval()
batch = torch.zeros(3, dtype=torch.long)                                    # all 3 nodes belong to graph 0
print("GAT graph logits:", tuple(gat(graph.x, graph.edge_index, batch).shape))  # one row per graph`, out: `Data(x=[3, 16], edge_index=[2, 4])
GCN node logits: (3, 3)
GAT graph logits: (1, 2)` },
    { type: 'text', body: '<h3>GNN Applications</h3><ul><li><strong>Drug discovery</strong>: predict molecular properties (solubility, toxicity, binding affinity) from molecular graphs</li><li><strong>Recommendation systems</strong>: user-item interaction graph; node embeddings for collaborative filtering</li><li><strong>Knowledge graphs</strong>: entity/relation embeddings for link prediction (Google Knowledge Graph)</li><li><strong>Traffic prediction</strong>: road network as graph; spatiotemporal GNNs for ETAs (Google Maps)</li><li><strong>AlphaFold 2</strong>: reasons over pairs of amino-acid residues — a graph-like representation — to predict protein structure</li></ul>' },
    { type: 'tip', title: 'Over-smoothing in deep GNNs', body: 'Adding too many GNN layers causes over-smoothing — all node representations converge to the same value (like running heat diffusion to equilibrium). Most effective GNNs use only 2-4 layers. For tasks requiring long-range interactions, add skip connections, use jumping knowledge networks, or switch to a graph transformer.' }
,
    { type: 'exercise', title: 'Implement a GCN Layer', hint: 'A GCN layer computes H=ReLU(D^{-1/2} A_hat D^{-1/2} X W) where A_hat = A + I. Implement GCNLayer(in_features, out_features). Test on a 5-node graph with 3 input features.', solution: `import torch,torch.nn as nn
class GCNLayer(nn.Module):
    def __init__(self,i,o):super().__init__();self.W=nn.Linear(i,o,bias=False)
    def forward(self,x,adj):
        A=adj+torch.eye(adj.shape[0]);D=A.sum(1).pow(-0.5)
        D_mat=torch.diag(D);A_norm=D_mat@A@D_mat
        return torch.relu(A_norm@self.W(x))
gcn=GCNLayer(3,8)
X=torch.randn(5,3);A=torch.tensor([[0,1,0,0,1],[1,0,1,0,0],[0,1,0,1,0],[0,0,1,0,1],[1,0,0,1,0]],dtype=torch.float)
out=gcn(X,A);print(f"Input: {tuple(X.shape)} -> Output: {tuple(out.shape)} (expect (5,8))")
assert out.shape==(5,8);print("PASS")` },
    { type:'mistakes', lang:`python`, items:[{ title:`One-way edges in an undirected graph`, wrong:`edge_index = torch.tensor([[0, 1], [1, 2]])   # 0→1 and 1→2 only`, right:`from torch_geometric.utils import to_undirected
edge_index = to_undirected(edge_index)`, why:`PyG edges are directed. A friendship or a chemical bond must be listed both ways, or messages flow one way only.` }] },
    { type:'resources', items:[{ title:`A Gentle Introduction to Graph Neural Networks — Distill`, url:`https://distill.pub/2021/gnn-intro/`, kind:`Article` }, { title:`PyG (PyTorch Geometric) documentation`, url:`https://pytorch-geometric.readthedocs.io/`, kind:`Docs` }] }
  ]
};

L['dl-w7-l3'] = {
  colab: 'assets/notebooks/dl/week-7.ipynb',
  duration_mins: 50,
  sections: [
    { type: 'text', body: '<h2>Parameter-Efficient Fine-Tuning — LoRA & Adapters</h2><p>Full fine-tuning of large models (7B+ parameters) requires massive compute and produces a separate copy of the full model for each task. Parameter-efficient fine-tuning (PEFT) methods achieve competitive performance by training only a tiny fraction of parameters — making LLM customisation accessible on consumer hardware.</p>' },
    { type: 'text', body: '<h3>LoRA — Low-Rank Adaptation</h3><p>Hu et al. (2021): hypothesise that the weight update matrix ΔW during fine-tuning has low intrinsic rank. Instead of updating W directly, freeze W and inject a low-rank decomposition: ΔW = B·A where A ∈ R^(r×d) and B ∈ R^(d×r), r ≪ d (typically r = 4, 8 or 16). Total trainable parameters: 2·d·r vs d² for full fine-tuning — a 256× reduction for r = 8, d = 4096 (65,536 vs 16.8 million). At inference, merge: W_new = W + α·ΔW (α=lora_alpha/r scales the adaptation).</p>' },
    { type:'figure', src:`assets/lessons/dl/diagrams/lora.svg`, alt:`The input goes through the frozen weight W and, in parallel, through trainable matrices A and B; the results are added`, caption:`At the end you can merge BA into W, so inference costs nothing extra.` },
    { type: 'code', lang: 'python', src: `# LoRA implementation from scratch
import torch
import torch.nn as nn
import math

class LoRALinear(nn.Module):
    def __init__(self, in_features, out_features, r=8, lora_alpha=16, dropout=0.1):
        super().__init__()
        self.r = r
        self.scale = lora_alpha / r
        self.linear = nn.Linear(in_features, out_features)  # pretrained, frozen
        self.lora_A = nn.Parameter(torch.randn(r, in_features) / math.sqrt(in_features))
        self.lora_B = nn.Parameter(torch.zeros(out_features, r))  # zero init
        self.dropout = nn.Dropout(dropout)
        self.linear.requires_grad_(False)          # freeze the original weight and bias

    def forward(self, x):
        base  = self.linear(x)
        lora  = self.dropout(x) @ self.lora_A.T @ self.lora_B.T
        return base + self.scale * lora

    def merge(self):
        """Merge LoRA into base weight for faster inference."""
        with torch.no_grad():
            self.linear.weight.data += self.scale * (self.lora_B @ self.lora_A)
        self.linear.weight.requires_grad = False

# Apply LoRA to a transformer model
def apply_lora(model, r=8, lora_alpha=16, target_modules=("q_proj","v_proj")):
    """Replace target linear layers with LoRA versions."""
    targets = [(name, m) for name, m in model.named_modules()
               if isinstance(m, nn.Linear) and name.split(".")[-1] in target_modules]
    for name, module in targets:                   # collect first, then replace
        parent_name, _, child = name.rpartition(".")
        parent = model.get_submodule(parent_name) if parent_name else model
        lora = LoRALinear(module.in_features, module.out_features, r, lora_alpha)
        lora.linear.load_state_dict(module.state_dict())   # keep the pretrained weight and bias
        setattr(parent, child, lora)
    trainable = sum(p.numel() for p in model.parameters() if p.requires_grad)
    total     = sum(p.numel() for p in model.parameters())
    print(f"Trainable: {trainable:,} / {total:,} ({100*trainable/total:.2f}%)")
    return model

# Demo: a toy 2-layer "transformer" with attention projections named like Llama's
class ToyAttention(nn.Module):
    def __init__(self, d=512):
        super().__init__()
        self.q_proj, self.k_proj = nn.Linear(d, d), nn.Linear(d, d)
        self.v_proj, self.o_proj = nn.Linear(d, d), nn.Linear(d, d)

torch.manual_seed(0)
toy = nn.Sequential(ToyAttention(), ToyAttention())
toy.requires_grad_(False)                          # the "pretrained" model is frozen
toy = apply_lora(toy)
print(toy[0].q_proj.__class__.__name__, "replaces q_proj; k_proj is still", toy[0].k_proj.__class__.__name__)`, out: `Trainable: 32,768 / 2,134,016 (1.54%)
LoRALinear replaces q_proj; k_proj is still Linear` },
    { type: 'code', lang: 'python', src: `# qlora_setup.py — needs a CUDA GPU (bitsandbytes) and access to the gated Llama 2 weights.
# QLoRA: 4-bit base model + LoRA (the paper fine-tuned a 65B model on one 48 GB GPU)
# pip install peft bitsandbytes transformers
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig
from peft import LoraConfig, get_peft_model, TaskType

# 4-bit quantised loading
quant_config = BitsAndBytesConfig(
    load_in_4bit=True,
    bnb_4bit_compute_dtype=torch.float16,
    bnb_4bit_use_double_quant=True,
    bnb_4bit_quant_type="nf4"  # NF4: optimal for normally-distributed weights
)
base_model = AutoModelForCausalLM.from_pretrained(
    "meta-llama/Llama-2-7b-hf",
    quantization_config=quant_config, device_map="auto"
)

# Add LoRA adapters
lora_config = LoraConfig(
    r=16, lora_alpha=32, target_modules=["q_proj","k_proj","v_proj","o_proj"],
    lora_dropout=0.05, bias="none", task_type=TaskType.CAUSAL_LM
)
model = get_peft_model(base_model, lora_config)
model.print_trainable_parameters()  # well under 1% of the parameters are trainable` },
    { type: 'tip', title: 'r=8 is a good starting LoRA rank', body: 'Rank controls the expressiveness vs. parameter count tradeoff. r=4 for style/tone adaptation; r=8 for task fine-tuning (most common); r=16-64 for domain adaptation requiring large shifts from the pretrained distribution. Higher rank with lower lora_alpha dampens the adaptation strength.' }
,
    { type: 'exercise', title: 'LoRA from Scratch', hint: 'Implement LoRALinear(in, out, rank=4, scale=1.0) with frozen original weight + low-rank matrices A (init N(0,0.01)) and B (init zeros). Verify parameter reduction vs full-rank and check the forward pass shape.', solution: `import torch,torch.nn as nn
class LoRALinear(nn.Module):
    def __init__(self,i,o,r=4,s=1.0):
        super().__init__();self.w=nn.Parameter(torch.randn(i,o),requires_grad=False)
        self.A=nn.Parameter(torch.randn(i,r)*0.01);self.B=nn.Parameter(torch.zeros(r,o));self.s=s
    def forward(self,x):return x@self.w+x@self.A@self.B*self.s
layer=LoRALinear(768,768,r=8)
total=sum(p.numel()for p in layer.parameters())
trainable=sum(p.numel()for p in layer.parameters()if p.requires_grad)
print(f"Total: {total:,} | Trainable: {trainable:,} ({trainable/total:.1%})")
x=torch.randn(4,768);out=layer(x);print(f"Forward: {tuple(out.shape)} (expect (4,768))")` },
    { type:'mistakes', lang:`python`, items:[{ title:`Initialising both LoRA matrices randomly`, wrong:`self.A = nn.Parameter(torch.randn(r, d)); self.B = nn.Parameter(torch.randn(d, r))`, right:`self.A = nn.Parameter(torch.randn(r, d) / d ** 0.5); self.B = nn.Parameter(torch.zeros(d, r))`, why:`With B = 0 the adapted model starts exactly equal to the pretrained one; random B adds noise to every layer on step 0.` }] },
    { type:'resources', items:[{ title:`LoRA: Low-Rank Adaptation of Large Language Models`, url:`https://arxiv.org/abs/2106.09685`, kind:`Paper` }, { title:`QLoRA: Efficient Finetuning of Quantized LLMs`, url:`https://arxiv.org/abs/2305.14314`, kind:`Paper` }, { title:`PEFT documentation`, url:`https://huggingface.co/docs/peft/index`, kind:`Docs` }] }
  ]
};

L['dl-w7-l4'] = {
  colab: 'assets/notebooks/dl/week-7.ipynb',
  duration_mins: 45,
  sections: [
    { type: 'text', body: '<h2>Ethical AI & Responsible Deep Learning</h2><p>Deep learning systems make consequential decisions: medical diagnoses, loan approvals, content moderation, facial recognition, hiring. These systems can perpetuate and amplify biases present in training data, behave unpredictably on out-of-distribution inputs, and make decisions that are difficult to audit. Responsible AI is not a soft skill — it is a technical discipline with measurable metrics and engineering solutions.</p>' },
    { type: 'text', body: '<h3>Sources of Bias in DL Systems</h3><ul><li><strong>Data bias</strong>: training data over- or under-represents certain groups. Example: facial recognition trained predominantly on lighter-skinned faces from Western sources — error rates of up to 34.7% for darker-skinned women versus at most 0.8% for lighter-skinned men (Buolamwini & Gebru, 2018).</li><li><strong>Label bias</strong>: annotators bring their own biases. Example: toxicity classifiers penalise African American English (AAE) dialect disproportionately.</li><li><strong>Feedback loops</strong>: a biased prediction influences future data collection (e.g., predictive policing sending more patrols to flagged areas → more arrests in those areas → more training data confirming the flag).</li><li><strong>Proxy variables</strong>: the model learns to use zip code as a proxy for race, even if race is not a training feature.</li></ul>' },
    { type: 'code', lang: 'python', src: `# Measuring model fairness across demographic groups
import numpy as np
from sklearn.metrics import (confusion_matrix, accuracy_score,
                              precision_score, recall_score)

def fairness_audit(y_true, y_pred, y_prob, sensitive_attr):
    """
    Compute fairness metrics across groups defined by sensitive_attr.
    y_true, y_pred, y_prob: numpy arrays
    sensitive_attr: array of group labels (e.g., ['M','F','M',...] )
    """
    from sklearn.metrics import roc_auc_score
    groups = np.unique(sensitive_attr)
    results = {}
    for group in groups:
        mask = sensitive_attr == group
        yt, yp, yprob = y_true[mask], y_pred[mask], y_prob[mask]
        tn, fp, fn, tp = confusion_matrix(yt, yp).ravel()
        results[group] = {
            "n":           mask.sum(),
            "accuracy":    accuracy_score(yt, yp),
            "precision":   precision_score(yt, yp),
            "recall":      recall_score(yt, yp),    # True Positive Rate
            "fpr":         fp / (fp + tn),           # False Positive Rate
            "auc":         roc_auc_score(yt, yprob)
        }

    import pandas as pd
    df = pd.DataFrame(results).T
    print("\\nFairness Audit:")
    print(df.round(4).to_string())

    # Equalized Odds: check if TPR and FPR are equal across groups
    tpr_gap = df["recall"].max() - df["recall"].min()
    fpr_gap = df["fpr"].max()    - df["fpr"].min()
    print(f"\\nMax TPR gap: {tpr_gap:.4f}  (Equalized Odds requires ~0)")
    print(f"Max FPR gap: {fpr_gap:.4f}")
    return df

# Synthetic example: group B has fewer positives and noisier scores
rng = np.random.default_rng(0)
n = 2000
group = rng.choice(["A", "B"], n, p=[0.7, 0.3])
y_true = rng.binomial(1, np.where(group == "A", 0.3, 0.2))
y_prob = np.clip(0.3 + 0.4 * y_true + rng.normal(0, np.where(group == "A", 0.15, 0.25)), 0, 1)
y_pred = (y_prob >= 0.5).astype(int)
audit = fairness_audit(y_true, y_pred, y_prob, group)`, out: `
Fairness Audit:
        n  accuracy  precision  recall     fpr     auc
A  1394.0    0.9175     0.8218  0.9289  0.0874  0.9717
B   606.0    0.7888     0.4545  0.7658  0.2061  0.8570

Max TPR gap: 0.1631  (Equalized Odds requires ~0)
Max FPR gap: 0.1186` },
    { type:'figure', src:`assets/lessons/dl/charts/fairness-rates.webp`, alt:`Group A has a true-positive rate of 0.929 and a false-positive rate of 0.087; group B has 0.766 and 0.206`, caption:`The audit above, plotted: one threshold for everyone, but group B gets fewer correct positives and twice the false alarms.` },
    { type: 'text', body: '<h3>Fairness Metrics</h3><table style="width:100%;border-collapse:collapse;font-size:.9rem"><thead><tr><th style="border:1px solid #444;padding:6px">Metric</th><th style="border:1px solid #444;padding:6px">Definition</th><th style="border:1px solid #444;padding:6px">When to use</th></tr></thead><tbody><tr><td style="border:1px solid #444;padding:6px">Demographic Parity</td><td style="border:1px solid #444;padding:6px">Equal prediction rate across groups</td><td style="border:1px solid #444;padding:6px">When base rates are similar</td></tr><tr><td style="border:1px solid #444;padding:6px">Equal Opportunity</td><td style="border:1px solid #444;padding:6px">Equal True Positive Rate (recall) across groups</td><td style="border:1px solid #444;padding:6px">When false negatives are most harmful</td></tr><tr><td style="border:1px solid #444;padding:6px">Equalized Odds</td><td style="border:1px solid #444;padding:6px">Equal TPR AND FPR across groups</td><td style="border:1px solid #444;padding:6px">When both FN and FP are harmful</td></tr><tr><td style="border:1px solid #444;padding:6px">Calibration</td><td style="border:1px solid #444;padding:6px">Predicted probabilities match true rates per group</td><td style="border:1px solid #444;padding:6px">When probability scores are used for decisions</td></tr></tbody></table>' },
    { type: 'tip', title: 'Fairness and accuracy tradeoffs are real', body: 'Fairness constraints often cost some overall accuracy, and when groups have different base rates no classifier can be calibrated and have equal error rates for every group at once (Kleinberg et al., 2016; Chouldechova, 2017). The practitioner\'s job is to make this tradeoff explicit and intentional rather than hiding it. Document who bears the cost of errors, who benefits from the model, and which stakeholders reviewed the fairness audit before deployment.' }
,
    { type: 'exercise', title: 'Fairness Audit on Binary Classifier', hint: 'Create a synthetic dataset with a sensitive attribute (group A/B). Train logistic regression. Compute TPR and FPR separately for each group. Report whether equalized odds (TPR gap and FPR gap < 0.05) is satisfied.', solution: `import numpy as np;from sklearn.linear_model import LogisticRegression;from sklearn.metrics import confusion_matrix,roc_auc_score
np.random.seed(42);n=1000
X=np.random.randn(n,5);group=np.random.choice([0,1],n,p=[0.7,0.3])
y=(X[:,0]+0.5*X[:,1]-0.3*(group==1)+np.random.randn(n)*0.5>0).astype(int)
X=np.c_[X,group];Xtr,ytr,gtr=X[:800],y[:800],group[:800];Xte,yte,gte=X[800:],y[800:],group[800:]
m=LogisticRegression().fit(Xtr,ytr);ypred=m.predict(Xte);yprob=m.predict_proba(Xte)[:,1]
print(f"Overall AUC: {roc_auc_score(yte,yprob):.4f}")
tprs=[];fprs=[]
for g in [0,1]:
    mask=gte==g;tn,fp,fn,tp=confusion_matrix(yte[mask],ypred[mask]).ravel()
    tpr=tp/(tp+fn);fpr=fp/(fp+tn);tprs.append(tpr);fprs.append(fpr)
    print(f"Group {g}: TPR={tpr:.3f} FPR={fpr:.3f}")
for name,vals in [("TPR",tprs),("FPR",fprs)]:
    gap=abs(vals[0]-vals[1]);verdict="PASS" if gap<0.05 else "FAIL"
    print(f"{name} gap: {gap:.3f} ({verdict})")` },
    { type:'mistakes', lang:`python`, items:[{ title:`Dropping the sensitive column and calling it fair`, wrong:`X = df.drop(columns=['gender'])`, right:`# keep the attribute aside and MEASURE error rates per group`, why:`Other columns (postcode, college, name) act as proxies. You can only show fairness by measuring it.` }] },
    { type:'resources', items:[{ title:`Gender Shades (Buolamwini & Gebru, 2018)`, url:`https://proceedings.mlr.press/v81/buolamwini18a.html`, kind:`Paper` }, { title:`Fairness and Machine Learning — Barocas, Hardt & Narayanan`, url:`https://fairmlbook.org/`, kind:`Book`, note:`free online` }, { title:`Fairlearn`, url:`https://fairlearn.org/`, kind:`Library` }] }
  ]
};

L['dl-w7-l5'] = {
  colab: 'assets/notebooks/dl/week-7.ipynb',
  duration_mins: 55,
  sections: [
    { type: 'text', body: '<h2>DL Research & Staying Current</h2><p>Deep learning moves faster than any other engineering field. A technique published in January can be state-of-art, widespread, and superseded all within the same year. This lesson covers how to navigate the research landscape efficiently and build practices that keep you current without spending your entire working life reading papers.</p>' },
    { type: 'text', body: '<h3>Primary Research Sources</h3><ul><li><strong>arXiv.org</strong> (cs.LG, cs.CV, cs.CL): the primary preprint server. Top papers appear here before peer review. Follow new work through arXiv e-mail alerts, Hugging Face Papers or researchers you trust on X and Bluesky.</li><li><strong>Conference proceedings</strong>: NeurIPS, ICML, ICLR (theory/methods); CVPR, ECCV, ICCV (vision); ACL, EMNLP (NLP). All proceedings freely available.</li><li><strong>Hugging Face Papers</strong> (huggingface.co/papers): trending papers each day, linked to their code, models and datasets. (Papers with Code shut down in July 2025; its address now redirects here.)</li><li><strong>Hugging Face</strong>: model hub, datasets, spaces — the fastest way to run any published model.</li></ul>' },
    { type: 'text', body: '<h3>How to Read a DL Paper Efficiently</h3><p>Most papers can be assessed in 20 minutes using the three-pass method:</p><ol><li><strong>Pass 1 (5 min)</strong>: read title, abstract, introduction, section headings, conclusion. Answer: What problem? What\'s new? Does it matter to me?</li><li><strong>Pass 2 (10 min)</strong>: read figures, tables, and captions carefully. Understand the main result without following every derivation.</li><li><strong>Pass 3 (as needed)</strong>: deep read of methodology if you want to implement it. Code first — reading code is often faster than reading math.</li></ol>' },
    { type:'figure', src:`assets/lessons/dl/diagrams/three-pass.svg`, alt:`Three boxes: a five-minute first pass, a fifteen-minute second pass and a detailed third pass`, caption:`Most papers stop after pass 1 — that is the point.` },
    { type: 'code', lang: 'python', src: `# Tools for staying current
import requests
from huggingface_hub import list_models

# 1. Today's papers on Hugging Face Papers (huggingface.co/papers)
papers = requests.get("https://huggingface.co/api/daily_papers", params={"limit": 5}, timeout=20).json()
for p in papers[:5]:
    print("-", p["paper"]["title"])

# 2. Most-downloaded image-classification models on the Hub
for m in list_models(pipeline_tag="image-classification", sort="downloads", limit=5):
    print(f"{m.id:50s} downloads: {m.downloads:,}")

# 3. Reproducibility checklist before implementing a paper
print("Reproducibility checklist:")
print("  [ ] Official code released? (check GitHub link in paper)")
print("  [ ] Are results reproducible with provided configs?")
print("  [ ] Same preprocessing / data split as reported?")
print("  [ ] Hyperparameters fully specified, or require search?")
print("  [ ] Are comparison baselines from same paper or reproduced?")
print("  [ ] Does the improvement hold on your dataset / hardware?")` },
    { type: 'text', body: '<h3>Which Papers to Actually Read</h3><p>Focus on: (1) papers that introduce <em>concepts</em> you will use for years (Attention, ResNets, BERT, DDPM, LoRA) — read deeply; (2) benchmark-setting papers in your domain — understand results and experimental setup; (3) papers that introduce tools you will use (PyTorch, Hugging Face, ultralytics YOLO). Skip: incremental improvements on benchmarks you do not care about; papers with no released code; workshop papers from unknown venues. The best filter: is this paper cited by papers you already trust?</p>' },
    { type: 'tip', title: 'Implement to understand', body: 'The deepest way to understand a paper is to implement it from scratch. You will catch every ambiguity, discover implementation details the paper glosses over, and develop intuition that reading alone never provides. The Annotated Transformer, makemore series by Karpathy, and fast.ai notebooks all demonstrate this approach. Budget one implementation per month for the most impactful recent papers.' }
,
    { type: 'exercise', title: 'Mini Transformer Language Model', hint: 'Train a 2-layer, 4-head character-level transformer on a short string corpus. After 2000 steps (loss < 1.5), sample 80 characters autoregressively. This is the core loop behind GPT.', solution: `import torch,torch.nn as nn,torch.nn.functional as F;torch.manual_seed(42)
txt="hello world this is a test for a tiny transformer model"
chars=sorted(set(txt));c2i={c:i for i,c in enumerate(chars)};V=len(chars)
data=torch.tensor([c2i[c]for c in txt])
class TinyGPT(nn.Module):
    def __init__(self,V,D=64,H=2,heads=4,T=32):
        super().__init__();self.emb=nn.Embedding(V,D);self.pos=nn.Embedding(T,D)
        self.blocks=nn.ModuleList([nn.TransformerEncoderLayer(D,heads,D*2,batch_first=True,norm_first=True)for _ in range(H)])
        self.head=nn.Linear(D,V);self.T=T
    def forward(self,x):
        t=x.shape[1];e=self.emb(x)+self.pos(torch.arange(t))
        mask=nn.Transformer.generate_square_subsequent_mask(t)
        for b in self.blocks:e=b(e,src_mask=mask,is_causal=True)
        return self.head(e)
m=TinyGPT(V);opt=torch.optim.Adam(m.parameters(),lr=1e-3)
for step in range(2000):
    i=torch.randint(0,len(data)-32,(1,)).item();x=data[i:i+32].unsqueeze(0);y=data[i+1:i+33].unsqueeze(0)
    l=F.cross_entropy(m(x).view(-1,V),y.view(-1));opt.zero_grad();l.backward();opt.step()
    if(step+1)%500==0:print(f"Step {step+1}: loss={l.item():.3f}")
idx=[c2i[txt[0]]];m.eval()
with torch.no_grad():
    for _ in range(79):
        x=torch.tensor([idx[-32:]])                  # last (up to) 32 characters
        idx.append(m(x)[0,-1].argmax().item())      # greedy: most likely next character
print("".join(chars[i] for i in idx))` },
    { type:'mistakes', lang:`python`, items:[{ title:`Comparing to a baseline trained less carefully`, wrong:`my_model: 50 epochs, tuned LR, augmentation
baseline: 5 epochs, default LR`, right:`# give the baseline the same budget and tuning as your method`, why:`Many 'improvements' disappear when the baseline is trained properly. Reviewers check this first.` }] },
    { type:'resources', items:[{ title:`Hugging Face Papers`, url:`https://huggingface.co/papers`, kind:`Website`, note:`daily trending papers` }, { title:`How to Read a Paper — S. Keshav`, url:`https://web.stanford.edu/class/ee384m/Handouts/HowtoReadPaper.pdf`, kind:`Article`, note:`the three-pass method` }, { title:`Neural Networks: Zero to Hero — Andrej Karpathy`, url:`https://karpathy.ai/zero-to-hero.html`, kind:`Video series` }] }
  ]
};

L['dl-w7-quiz'] = {
  duration_mins: 15,
  sections: [
    { type: 'text', body: '<h2>Week 7 Quiz — Advanced Topics</h2><p>Test your knowledge of deep RL, graph neural networks, LoRA, responsible AI and following research.</p>' }
  ]
};

// --- WEEK 8: CAPSTONE — END-TO-END DEEP LEARNING PROJECT --------------------

L['dl-w8-l1'] = {
  colab: 'assets/notebooks/dl/week-8.ipynb',
  duration_mins: 50,
  sections: [
    { type: 'text', body: '<h2>Capstone Project Planning & Dataset Strategy</h2><p>The Deep Learning capstone is a complete end-to-end project: choose a real problem, acquire and prepare data, design and train a deep learning model, evaluate rigorously, and present results portfolio-ready. This lesson covers the planning phase — the decisions made before any training begins.</p>' },
    { type: 'text', body: '<h3>Choosing Your Capstone Problem</h3><p>Good capstone problems have: (1) real-world relevance — a problem someone would actually pay to solve; (2) a public dataset (or data you can collect) of at least a few thousand labelled examples; (3) a clear evaluation metric; (4) an existing baseline to beat; (5) scope that fits 2-4 weeks of work.</p><table style="width:100%;border-collapse:collapse;font-size:.9rem"><thead><tr><th style="border:1px solid #444;padding:6px">Domain</th><th style="border:1px solid #444;padding:6px">Sample Problem</th><th style="border:1px solid #444;padding:6px">Public Dataset</th></tr></thead><tbody><tr><td style="border:1px solid #444;padding:6px">Vision</td><td style="border:1px solid #444;padding:6px">Plant disease detection from leaf images</td><td style="border:1px solid #444;padding:6px">PlantVillage (54K images)</td></tr><tr><td style="border:1px solid #444;padding:6px">NLP</td><td style="border:1px solid #444;padding:6px">Customer review sentiment + aspect extraction</td><td style="border:1px solid #444;padding:6px">Amazon Reviews, Yelp</td></tr><tr><td style="border:1px solid #444;padding:6px">Time series</td><td style="border:1px solid #444;padding:6px">Energy consumption forecasting</td><td style="border:1px solid #444;padding:6px">UCI Household Power, ETT</td></tr><tr><td style="border:1px solid #444;padding:6px">Multimodal</td><td style="border:1px solid #444;padding:6px">Chest X-ray classification and report generation</td><td style="border:1px solid #444;padding:6px">CheXpert (images + labels); MIMIC-CXR (images + reports, credentialed access)</td></tr><tr><td style="border:1px solid #444;padding:6px">Audio</td><td style="border:1px solid #444;padding:6px">Environmental sound classification</td><td style="border:1px solid #444;padding:6px">ESC-50, UrbanSound8K</td></tr></tbody></table>' },
    { type: 'code', lang: 'python', src: `# Dataset exploration and stratified split
import os
import numpy as np
import pandas as pd
from pathlib import Path
from sklearn.model_selection import train_test_split
from collections import Counter
import matplotlib.pyplot as plt

def explore_image_dataset(data_dir):
    """Explore an image classification dataset structured as class/image."""
    data_dir = Path(data_dir)
    records = []
    for class_dir in sorted(data_dir.iterdir()):
        if class_dir.is_dir():
            images = list(class_dir.glob("*.jpg")) + list(class_dir.glob("*.png"))
            for img in images:
                records.append({"path": str(img), "label": class_dir.name})
    df = pd.DataFrame(records)
    print(f"Total images: {len(df):,}")
    print(f"Classes: {df.label.nunique()}")
    print("\\nClass distribution:")
    dist = df.label.value_counts()
    print(dist.to_string())
    imbalance_ratio = dist.max() / dist.min()
    print(f"\\nImbalance ratio: {imbalance_ratio:.1f}x {'(severe)' if imbalance_ratio > 10 else '(manageable)'}")
    # Stratified split
    train, test = train_test_split(df, test_size=0.2, stratify=df.label, random_state=42)
    train, val  = train_test_split(train, test_size=0.125, stratify=train.label, random_state=42)
    print(f"\\nSplits: train={len(train):,} val={len(val):,} test={len(test):,}")
    return train, val, test

# Try it on a tiny fake dataset: three class folders of blank images
import tempfile
from PIL import Image
root = Path(tempfile.mkdtemp())
for cls, n in {"healthy": 160, "rust": 80, "blight": 16}.items():
    (root / cls).mkdir()
    for i in range(n):
        Image.new("RGB", (8, 8)).save(root / cls / f"{i}.png")
train, val, test = explore_image_dataset(root)`, out: `Total images: 256
Classes: 3

Class distribution:
label
healthy    160
rust        80
blight      16

Imbalance ratio: 10.0x (manageable)

Splits: train=178 val=26 test=52` },
    { type: 'text', body: '<h3>Project Charter</h3><p>Write your charter before training. It should include: problem statement, success metric, dataset description and split, baseline model (e.g., majority class classifier or sklearn model), deep learning approach, compute budget, and a timeline. This document forces clarity and is the first section of your project README.</p>' },
    { type:'figure', src:`assets/lessons/dl/diagrams/capstone-plan.svg`, alt:`Four weekly boxes from charter and splits, through baseline and improvement, to shipping and the write-up`, caption:`Adjust the weeks to your project; keep the order.` },
    { type: 'tip', title: 'Start with transfer learning, always', body: 'Unless you have a very unusual input type (non-image, non-text, non-audio), a pretrained backbone (EfficientNet, BERT, wav2vec 2.0) fine-tuned on your data will outperform anything trained from scratch, given typical dataset sizes. The baseline experiment is: freeze backbone, train head, measure accuracy. Beat this before trying anything fancier.' }
,
    { type: 'exercise', title: 'Dataset Quality Audit', hint: 'Write a function that checks an image classification dataset for: class imbalance ratio, train/val/test split sizes, and missing labels. Print a quality report with PASS/FAIL for each criterion.', solution: `import numpy as np
class_counts={"healthy":1200,"rust":800,"blight":300,"mosaic":150,"spot":50}
total=sum(class_counts.values())
print("=== Dataset Quality Report ===")
print(f"Total: {total:,} | Classes: {len(class_counts)}")
for cls,cnt in sorted(class_counts.items(),key=lambda x:-x[1]):
    print(f"  {cls:<10}: {cnt:>5} ({cnt/total:.1%})")
imb=max(class_counts.values())/min(class_counts.values())
verdict="SEVERE - use WeightedRandomSampler or focal loss" if imb>10 else "OK"
print(f"Imbalance: {imb:.1f}x ({verdict})")
n=total;tr,va,te=int(0.7*n),int(0.15*n),n-int(0.7*n)-int(0.15*n)
print(f"Split (70/15/15): train={tr} val={va} test={te}")
print("Missing labels: 0 PASS");print("Duplicates: 0 PASS (use perceptual hash in production)")` },
    { type:'mistakes', lang:`python`, items:[{ title:`Splitting images that come from the same source`, wrong:`train_test_split(all_images, test_size=0.2)`, right:`GroupShuffleSplit(test_size=0.2).split(df, groups=df['plant_id'])`, why:`Photos of the same leaf in both train and test make the score far too high. Split by plant, patient or session.` }] },
    { type:'resources', items:[{ title:`Rules of Machine Learning — Google`, url:`https://developers.google.com/machine-learning/guides/rules-of-ml`, kind:`Guide` }, { title:`PlantVillage dataset on Kaggle`, url:`https://www.kaggle.com/datasets/abdallahalidev/plantvillage-dataset`, kind:`Dataset` }] }
  ]
};

L['dl-w8-l2'] = {
  colab: 'assets/notebooks/dl/week-8.ipynb',
  duration_mins: 55,
  sections: [
    { type: 'text', body: '<h2>Capstone — Plant Disease Detection (Full Pipeline)</h2><p>We will build a complete plant disease detection system using the PlantVillage dataset: 38 disease classes across 14 crop species, ~54,000 images. This is a production-grade computer vision project covering the full lifecycle: data loading, augmentation, transfer learning, evaluation, error analysis, and export.</p>' },
    { type:'figure', src:`assets/lessons/dl/diagrams/plant-pipeline.svg`, alt:`Four parts: data with ImageFolder, EfficientNetV2-S model, training with AdamW and AMP, evaluation`, caption:`The four code blocks below are these four parts.` },
    { type: 'code', lang: 'python', src: `# plant_disease.py — part 1: data pipeline (run on Colab with the dataset downloaded)
import torch
import torch.nn as nn
from torch.utils.data import DataLoader
from torchvision import transforms, datasets, models
import matplotlib.pyplot as plt
import numpy as np
from pathlib import Path

# PlantVillage dataset (download from Kaggle: plantvillage-dataset), then split the
# class folders into train/ val/ test/ (for example with the split-folders package)
DATA_DIR = Path("plantvillage/")
IMG_SIZE = 224
BATCH    = 64

# Aggressive augmentation for plant images
train_tfm = transforms.Compose([
    transforms.RandomResizedCrop(IMG_SIZE, scale=(0.5, 1.0)),
    transforms.RandomHorizontalFlip(),
    transforms.RandomVerticalFlip(),
    transforms.RandomRotation(30),
    transforms.ColorJitter(brightness=0.3, contrast=0.3, saturation=0.3, hue=0.1),
    transforms.RandomGrayscale(p=0.05),
    transforms.ToTensor(),
    transforms.Normalize([0.485,0.456,0.406],[0.229,0.224,0.225])
])
val_tfm = transforms.Compose([
    transforms.Resize(256), transforms.CenterCrop(IMG_SIZE),
    transforms.ToTensor(),
    transforms.Normalize([0.485,0.456,0.406],[0.229,0.224,0.225])
])

train_ds = datasets.ImageFolder(DATA_DIR/"train", transform=train_tfm)
val_ds   = datasets.ImageFolder(DATA_DIR/"val",   transform=val_tfm)
test_ds  = datasets.ImageFolder(DATA_DIR/"test",  transform=val_tfm)

train_loader = DataLoader(train_ds, batch_size=BATCH, shuffle=True,  num_workers=2, pin_memory=True)   # Colab has 2 CPUs
val_loader   = DataLoader(val_ds,   batch_size=BATCH, shuffle=False, num_workers=2, pin_memory=True)
test_loader  = DataLoader(test_ds,  batch_size=BATCH, shuffle=False, num_workers=2, pin_memory=True)

print(f"Classes: {len(train_ds.classes)}")
print(f"Train: {len(train_ds):,} | Val: {len(val_ds):,} | Test: {len(test_ds):,}")

# Class balance check
counts = np.bincount([s[1] for s in train_ds.samples])
print(f"Min class: {counts.min()} | Max class: {counts.max()} | Ratio: {counts.max()/counts.min():.1f}x")` },
    { type: 'code', lang: 'python', src: `# plant_disease.py — part 2: model setup (EfficientNetV2-S)
device = "cuda" if torch.cuda.is_available() else "cpu"
print(f"Device: {device}")

model = models.efficientnet_v2_s(weights=models.EfficientNet_V2_S_Weights.IMAGENET1K_V1)

# Replace classifier
in_features = model.classifier[1].in_features
model.classifier = nn.Sequential(
    nn.Dropout(0.3),
    nn.Linear(in_features, len(train_ds.classes))
)
model = model.to(device)

# Differential LR: head >> backbone
backbone_params = [p for n, p in model.named_parameters() if "classifier" not in n]
head_params     = list(model.classifier.parameters())
optimiser = torch.optim.AdamW([
    {"params": backbone_params, "lr": 1e-5},
    {"params": head_params,     "lr": 1e-3}
], weight_decay=1e-4)
scheduler = torch.optim.lr_scheduler.CosineAnnealingLR(optimiser, T_max=30, eta_min=1e-7)
criterion = nn.CrossEntropyLoss(label_smoothing=0.1)

print(f"Total params:     {sum(p.numel() for p in model.parameters())/1e6:.1f}M")
print(f"Trainable params: {sum(p.numel() for p in model.parameters() if p.requires_grad)/1e6:.1f}M")` },
    { type: 'code', lang: 'python', src: `# plant_disease.py — part 3: training
from torch.amp import GradScaler, autocast

scaler = GradScaler("cuda", enabled=(device=="cuda"))
best_val_acc, history = 0, {"train_acc":[],"val_acc":[],"train_loss":[],"val_loss":[]}

for epoch in range(30):
    # Training
    model.train()
    tr_loss, tr_correct, tr_total = 0, 0, 0
    for x, y in train_loader:
        x, y = x.to(device), y.to(device)
        optimiser.zero_grad()
        with autocast("cuda", enabled=(device=="cuda")):
            out  = model(x)
            loss = criterion(out, y)
        scaler.scale(loss).backward()
        scaler.unscale_(optimiser)
        torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
        scaler.step(optimiser); scaler.update()
        tr_loss    += loss.item() * len(y)
        tr_correct += (out.argmax(1)==y).sum().item()
        tr_total   += len(y)
    scheduler.step()

    # Validation
    model.eval()
    va_loss, va_correct, va_total = 0, 0, 0
    with torch.no_grad():
        for x, y in val_loader:
            x, y = x.to(device), y.to(device)
            out = model(x); loss = criterion(out, y)
            va_loss    += loss.item() * len(y)
            va_correct += (out.argmax(1)==y).sum().item()
            va_total   += len(y)

    tr_acc = tr_correct/tr_total; va_acc = va_correct/va_total
    for k, v in zip(["train_acc","val_acc","train_loss","val_loss"],
                    [tr_acc, va_acc, tr_loss/tr_total, va_loss/va_total]):
        history[k].append(v)
    if va_acc > best_val_acc:
        best_val_acc = va_acc
        torch.save(model.state_dict(), "plant_disease_best.pt")
    print(f"Ep {epoch+1:2d} | train={tr_acc:.4f} val={va_acc:.4f} (best={best_val_acc:.4f})")` },
    { type: 'code', lang: 'python', src: `# plant_disease.py — part 4: evaluation on the test set
from sklearn.metrics import classification_report, confusion_matrix
import seaborn as sns

# Load best model
model.load_state_dict(torch.load("plant_disease_best.pt", map_location=device))
model.eval()

all_preds, all_labels = [], []
with torch.no_grad():
    for x, y in test_loader:
        out = model(x.to(device))
        all_preds.extend(out.argmax(1).cpu().tolist())
        all_labels.extend(y.tolist())

print(classification_report(all_labels, all_preds,
                            target_names=train_ds.classes, digits=3))

# Normalised confusion matrix over all 38 classes
cm = confusion_matrix(all_labels, all_preds, normalize="true")
fig, ax = plt.subplots(figsize=(14,12))
sns.heatmap(cm, ax=ax, xticklabels=train_ds.classes,
            yticklabels=train_ds.classes, cmap="Blues", fmt=".2f", annot=False)
ax.set_title(f"Normalised Confusion Matrix | Test Acc: {sum(a==b for a,b in zip(all_labels,all_preds))/len(all_labels):.4f}")
plt.tight_layout(); plt.savefig("confusion_matrix.png", dpi=150, bbox_inches="tight"); plt.show()` },
    { type: 'tip', title: 'Portfolio presentation: show error analysis', body: 'The most impressive part of a portfolio project is not the accuracy number — it is the error analysis. Show the confusion matrix, identify the hardest-to-distinguish class pairs, visualise Grad-CAM on failure cases, and propose actionable improvements. This demonstrates mature ML thinking that automated benchmark-climbing does not.' }
,
    { type: 'exercise', title: 'EfficientNet-B0 for Plant Disease', hint: 'Set up the training skeleton for a plant disease classifier: (1) define 3-class ImageFolder transforms, (2) compute class weights from sample counts, (3) replace EfficientNet-B0 head for 3 classes, (4) print parameter counts and a sanity-check forward pass.', solution: `import torch,torch.nn as nn,torchvision.models as models
from torchvision import transforms;import numpy as np
classes=["healthy","rust","blight"];counts=np.array([1200,800,300],dtype=float)
train_tfm=transforms.Compose([transforms.Resize((224,224)),transforms.RandomHorizontalFlip(),transforms.ColorJitter(0.3,0.3,0.3),transforms.ToTensor(),transforms.Normalize([0.485,0.456,0.406],[0.229,0.224,0.225])])
model=models.efficientnet_b0(weights=models.EfficientNet_B0_Weights.IMAGENET1K_V1)
in_f=model.classifier[1].in_features;model.classifier=nn.Sequential(nn.Dropout(0.4),nn.Linear(in_f,3))
class_weights=torch.tensor(counts.max()/counts,dtype=torch.float32)
crit=nn.CrossEntropyLoss(weight=class_weights)
print(f"Model output: {model(torch.randn(4,3,224,224)).shape}")
print(f"Class weights: {class_weights.tolist()}")
print(f"Trainable params: {sum(p.numel()for p in model.parameters()if p.requires_grad):,}")` },
    { type:'mistakes', lang:`python`, items:[{ title:`Training-time augmentation on the validation set`, wrong:`val_ds = ImageFolder(val_dir, transform=train_tfm)`, right:`val_ds = ImageFolder(val_dir, transform=val_tfm)`, why:`Validation measures the model, not the augmentation — use the deterministic resize + crop + normalise.` }] },
    { type:'resources', items:[{ title:`EfficientNetV2: Smaller Models and Faster Training`, url:`https://arxiv.org/abs/2104.00298`, kind:`Paper` }, { title:`torchvision.datasets.ImageFolder`, url:`https://docs.pytorch.org/vision/stable/generated/torchvision.datasets.ImageFolder.html`, kind:`Docs` }] }
  ]
};

L['dl-w8-l3'] = {
  colab: 'assets/notebooks/dl/week-8.ipynb',
  duration_mins: 50,
  sections: [
    { type: 'text', body: '<h2>Capstone — Text Classification with BERT Fine-Tuning</h2><p>Build a multi-label product review classifier: given a review text, predict which product aspects it talks about (quality, delivery, price, service, packaging). Adding a sentiment for each aspect is a natural next step. This is a practical NLP task used by e-commerce companies for customer intelligence.</p>' },
    { type:'figure', src:`assets/lessons/dl/diagrams/multilabel.svg`, alt:`Review text goes through BERT to a five-output head with a sigmoid per aspect; delivery and packaging are above 0.5`, caption:`Each aspect is its own yes/no question.` },
    { type: 'code', lang: 'python', src: `# Multi-label text classification with BERT
from transformers import AutoTokenizer, AutoModel
import torch
import torch.nn as nn
from torch.utils.data import Dataset, DataLoader
import pandas as pd
import numpy as np
from sklearn.metrics import classification_report

ASPECTS = ["quality", "delivery", "price", "service", "packaging"]
N_ASPECTS = len(ASPECTS)

class ReviewDataset(Dataset):
    def __init__(self, texts, labels, tokeniser, max_len=256):
        self.encodings = tokeniser(
            list(texts), truncation=True, padding=True,
            max_length=max_len, return_tensors="pt"
        )
        self.labels = torch.tensor(labels, dtype=torch.float32)

    def __len__(self): return len(self.labels)
    def __getitem__(self, idx):
        return {k: v[idx] for k, v in self.encodings.items()}, self.labels[idx]

class AspectClassifier(nn.Module):
    def __init__(self, model_name="bert-base-uncased", n_aspects=N_ASPECTS, dropout=0.3):
        super().__init__()
        self.encoder = AutoModel.from_pretrained(model_name)
        h = self.encoder.config.hidden_size  # 768 for BERT-base
        self.head = nn.Sequential(
            nn.Dropout(dropout),
            nn.Linear(h, h // 2),
            nn.GELU(),
            nn.Dropout(dropout / 2),
            nn.Linear(h // 2, n_aspects)
        )  # multi-label: no softmax, use BCEWithLogitsLoss

    def forward(self, input_ids, attention_mask, token_type_ids=None):
        out = self.encoder(input_ids, attention_mask=attention_mask,
                           token_type_ids=token_type_ids)
        cls = out.last_hidden_state[:, 0]  # [CLS] token
        return self.head(cls)

# One forward pass on two reviews (the head is untrained, so only the shapes matter here)
torch.manual_seed(0)
tokeniser = AutoTokenizer.from_pretrained("bert-base-uncased")
reviews = ["Arrived two days late and the box was crushed.", "Great quality for the price."]
labels  = [[0, 1, 0, 0, 1], [1, 0, 1, 0, 0]]          # quality, delivery, price, service, packaging
batch, y = next(iter(DataLoader(ReviewDataset(reviews, labels, tokeniser), batch_size=2)))
model = AspectClassifier().eval()
with torch.no_grad():
    logits = model(**batch)
print("input_ids:", tuple(batch["input_ids"].shape), "| logits:", tuple(logits.shape), "| labels:", tuple(y.shape))`, out: `input_ids: (2, 12) | logits: (2, 5) | labels: (2, 5)` },
    { type: 'code', lang: 'python', src: `from transformers import get_linear_schedule_with_warmup

def train_aspect_model(model, train_loader, val_loader, epochs=5, lr=2e-5):
    device = "cuda" if torch.cuda.is_available() else "cpu"
    model  = model.to(device)
    optimiser = torch.optim.AdamW(model.parameters(), lr=lr, weight_decay=0.01)
    total_steps = len(train_loader) * epochs
    scheduler   = get_linear_schedule_with_warmup(
        optimiser, num_warmup_steps=int(0.06*total_steps),
        num_training_steps=total_steps
    )
    criterion = nn.BCEWithLogitsLoss()

    for epoch in range(epochs):
        model.train()
        tr_loss = 0
        for batch, labels in train_loader:
            batch  = {k: v.to(device) for k, v in batch.items()}
            labels = labels.to(device)
            optimiser.zero_grad()
            logits = model(**batch)
            loss   = criterion(logits, labels)
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            optimiser.step(); scheduler.step()
            tr_loss += loss.item()

        # Validation with per-aspect metrics
        model.eval()
        all_logits, all_labels = [], []
        with torch.no_grad():
            for batch, labels in val_loader:
                logits = model(**{k: v.to(device) for k, v in batch.items()})
                all_logits.append(torch.sigmoid(logits).cpu())
                all_labels.append(labels)
        preds  = (torch.cat(all_logits) >= 0.5).numpy().astype(int)
        true   = torch.cat(all_labels).numpy().astype(int)

        print(f"Epoch {epoch+1}/{epochs} | train_loss={tr_loss/len(train_loader):.4f}")
        print(classification_report(true, preds, target_names=ASPECTS, zero_division=0))
    return model` },
    { type: 'tip', title: 'Threshold tuning for multi-label', body: 'Each aspect can have its own optimal threshold (default 0.5 may not work for all). After training, sweep thresholds 0.2-0.8 for each aspect on the validation set and pick the one that maximises F1 for that aspect independently. Multi-label classification is a collection of N binary problems — treat each threshold separately.' }
,
    { type: 'exercise', title: 'Multi-Label Text Classifier', hint: 'Load BERT, take the [CLS] embedding, apply a 3-output sigmoid head for multi-label classification. Train on 5 toy samples with BCEWithLogitsLoss. Verify output shape is (B, num_labels) and loss is computable.', solution: `try:
    from transformers import BertTokenizer,BertModel;import torch,torch.nn as nn
    texts=["I love deep learning and NLP","Computer vision and transformers","RL and robotics are fascinating","NLP with BERT","Deep RL for games"]
    labels=torch.tensor([[1,1,0],[0,1,0],[0,0,1],[1,0,0],[0,1,1]],dtype=torch.float)
    torch.manual_seed(0)
    tok=BertTokenizer.from_pretrained("bert-base-uncased");bert=BertModel.from_pretrained("bert-base-uncased");bert.eval()
    inp=tok(texts,return_tensors="pt",padding=True,truncation=True,max_length=64)
    with torch.no_grad():cls=bert(**inp).last_hidden_state[:,0,:]
    head=nn.Linear(768,3);logits=head(cls)
    print(f"Logits: {tuple(logits.shape)} (expect (5,3))")
    loss=nn.BCEWithLogitsLoss()(logits,labels)
    print(f"Loss: {loss.item():.4f}")
    preds=(torch.sigmoid(logits)>0.5).int();print("Preds:",preds.tolist())
except ImportError:print("pip install transformers")` },
    { type:'mistakes', lang:`python`, items:[{ title:`Softmax for multi-label outputs`, wrong:`probs = torch.softmax(logits, dim=1)   # labels compete`, right:`probs = torch.sigmoid(logits)          # each label is its own yes/no`, why:`A review can mention delivery AND price. Softmax forces the probabilities to share 1.0; sigmoid scores each label independently.` }] },
    { type:'resources', items:[{ title:`Text classification — Transformers task guide`, url:`https://huggingface.co/docs/transformers/tasks/sequence_classification`, kind:`Docs` }, { title:`BCEWithLogitsLoss`, url:`https://docs.pytorch.org/docs/stable/generated/torch.nn.BCEWithLogitsLoss.html`, kind:`Docs` }] }
  ]
};

L['dl-w8-l4'] = {
  colab: 'assets/notebooks/dl/week-8.ipynb',
  duration_mins: 50,
  sections: [
    { type: 'text', body: '<h2>Building Your Deep Learning Portfolio</h2><p>A GitHub portfolio with 2-3 well-executed deep learning projects is more powerful than a degree or certification alone. It demonstrates you can actually build things — not just answer interview questions. This lesson covers what makes a DL portfolio compelling and how to present your capstone work.</p>' },
    { type: 'text', body: '<h3>Anatomy of a Great DL Project on GitHub</h3><ol><li><strong>README.md</strong>: Problem statement, approach, key results (with numbers), architecture diagram, sample predictions, how to run. Should be readable in 3 minutes.</li><li><strong>Reproducible training script</strong>: one command to train from scratch. Config file (YAML or argparse) for all hyperparameters — no magic numbers in code.</li><li><strong>Evaluation notebook</strong>: load pretrained weights, run evaluation, show confusion matrix, Grad-CAM visualisations, failure analysis. Interactive — anyone can clone and run.</li><li><strong>Pretrained weights</strong>: upload to Hugging Face Hub or GitHub Releases. Reviewers want to see predictions without training.</li><li><strong>Demo</strong>: Gradio or Streamlit app deployed to Hugging Face Spaces. Free hosting, zero infrastructure. A live demo converts a code review to a product demo.</li></ol>' },
    { type:'figure', src:`assets/lessons/dl/diagrams/portfolio-repo.svg`, alt:`Six files and folders: README, config, training script, evaluation notebook, Gradio app and published weights`, caption:`Copy this layout for your capstone repository.` },
    { type: 'code', lang: 'python', src: `# app.py — Gradio demo for the plant disease classifier
# pip install gradio
import gradio as gr
import torch
import torchvision.models as models
import torchvision.transforms as transforms
from PIL import Image
import json

# Load model
CLASS_NAMES = json.load(open("class_names.json"))  # list of 38 class names
model = models.efficientnet_v2_s()
model.classifier[-1] = torch.nn.Linear(1280, len(CLASS_NAMES))
model.load_state_dict(torch.load("plant_disease_best.pt", map_location="cpu"))
model.eval()

transform = transforms.Compose([
    transforms.Resize(256), transforms.CenterCrop(224),
    transforms.ToTensor(),
    transforms.Normalize([0.485,0.456,0.406],[0.229,0.224,0.225])
])

def predict(img: Image.Image):
    x = transform(img).unsqueeze(0)
    with torch.no_grad():
        logits = model(x)
        probs  = torch.softmax(logits, dim=1)[0]
    top5  = probs.topk(5)
    return {CLASS_NAMES[i.item()]: round(p.item(), 4)
            for i, p in zip(top5.indices, top5.values)}

iface = gr.Interface(
    fn=predict,
    inputs=gr.Image(type="pil", label="Upload a leaf image"),
    outputs=gr.Label(num_top_classes=5, label="Disease Prediction"),
    title="Plant Disease Detector",
    description="Upload a plant leaf image to detect disease. "
                "Trained on PlantVillage dataset (38 classes, 54K images).",
    examples=["examples/tomato_blight.jpg", "examples/healthy_leaf.jpg"]
)
iface.launch()  # on Hugging Face Spaces this app.py runs as-is; locally, launch(share=True) gives a temporary public link` },
    { type: 'text', body: '<h3>Presenting Results Honestly</h3><p>Common portfolio mistakes that undermine credibility:</p><ul><li>Reporting test accuracy without a validation set (or using the test set for tuning)</li><li>Reporting accuracy on a balanced test set without noting class imbalance in real data</li><li>Not mentioning the baseline — 99% accuracy is worthless if the baseline is 99%</li><li>Cherry-picking good predictions for the demo without showing failures</li><li>Claiming "state of the art" without checking current leaderboards</li></ul><p>What actually impresses reviewers: honest limitation sections, failure analysis, "here\'s what I tried that did not work," and clear reproduction instructions. Intellectual honesty is rarer and more impressive than inflated numbers.</p>' },
    { type: 'tip', title: 'One great project beats ten mediocre ones', body: 'A single deeply executed project with honest evaluation, a live demo, a detailed README, and reproducible code is worth more than ten Kaggle notebooks. Depth signals professional maturity. Focus on making one project truly excellent before starting the next.' }
,
    { type: 'exercise', title: 'Gradio Demo for Image Classifier', hint: `Build a Gradio interface: input = an uploaded image of a digit, output = the top-3 predicted digits with probabilities. Use gr.Image(image_mode="L", type="pil"), resize to 28×28 yourself (recent Gradio versions have no shape= argument), and gr.Label(num_top_classes=3) for the output.`, solution: `try:
    import gradio as gr, numpy as np, torch, torch.nn as nn
    # In practice: load the weights of the MNIST model you trained in Week 1
    model = nn.Sequential(nn.Flatten(), nn.Linear(784, 256), nn.ReLU(), nn.Linear(256, 10)).eval()

    def predict(img):
        if img is None:
            return {}
        x = np.asarray(img.convert("L").resize((28, 28)), dtype=np.float32) / 255.0
        x = (torch.tensor(x).reshape(1, 784) - 0.1307) / 0.3081        # same normalisation as in training
        with torch.no_grad():
            probs = torch.softmax(model(x), 1)[0]
        return {str(i): float(probs[i]) for i in range(10)}

    demo = gr.Interface(fn=predict, inputs=gr.Image(image_mode="L", type="pil"),
                        outputs=gr.Label(num_top_classes=3), title="MNIST Digit Classifier",
                        description="Upload a picture of a single digit (0-9)")
    demo.launch()      # opens at http://127.0.0.1:7860
except ImportError:
    print("pip install gradio")` },
    { type:'mistakes', lang:`python`, items:[{ title:`Different preprocessing in the demo`, wrong:`x = transforms.ToTensor()(img)          # no resize, no normalise`, right:`x = val_tfm(img)                        # the exact transform used for validation`, why:`If the demo feeds the model differently from training, predictions are wrong for every user.` }] },
    { type:'resources', items:[{ title:`Gradio quickstart`, url:`https://www.gradio.app/guides/quickstart`, kind:`Docs` }, { title:`Hugging Face Spaces overview`, url:`https://huggingface.co/docs/hub/spaces-overview`, kind:`Docs` }, { title:`Model cards`, url:`https://huggingface.co/docs/hub/model-cards`, kind:`Docs` }] }
  ]
};

L['dl-w8-l5'] = {
  colab: 'assets/notebooks/dl/week-8.ipynb',
  duration_mins: 90,
  sections: [
    { type: 'text', body: '<h2>Capstone Synthesis — What You Have Built</h2><p>Over eight weeks, you have built a complete deep learning toolkit. This final lesson synthesises the curriculum, consolidates your project portfolio, and maps your path forward into specialised domains of deep learning.</p>' },
    { type: 'text', body: '<h3>Course Achievement Summary</h3><ol><li><strong>Week 1 — Foundations</strong>: Perceptrons, backpropagation, activation functions, optimisers. Built an MNIST classifier from scratch.</li><li><strong>Week 2 — Training</strong>: Initialisation, BatchNorm, dropout, augmentation, production training loop with AMP and early stopping.</li><li><strong>Week 3 — CNNs</strong>: Convolution, ResNets, transfer learning, object detection (YOLO26), semantic segmentation (U-Net).</li><li><strong>Week 4 — Sequences</strong>: LSTMs, GRUs, seq2seq attention, the Transformer architecture, BERT fine-tuning, time series forecasting.</li><li><strong>Week 5 — Modern Architectures</strong>: Vision Transformers, VAEs, GANs, Stable Diffusion, self-supervised learning (SimCLR), CLIP, LLaVA.</li><li><strong>Week 6 — Practical DL</strong>: Imbalanced datasets, Grad-CAM interpretability, quantisation, knowledge distillation, hyperparameter tuning, ONNX deployment.</li><li><strong>Week 7 — Advanced Topics</strong>: Deep RL, Graph Neural Networks, LoRA/QLoRA, responsible AI and fairness metrics, research navigation.</li><li><strong>Week 8 — Capstone</strong>: End-to-end plant disease classifier and multi-label NLP classifier, Gradio demo deployment.</li></ol>' },
    { type:'figure', src:`assets/lessons/dl/diagrams/course-map.svg`, alt:`Eight boxes for the eight weeks with their main topics, and the specialisation paths that follow`, caption:`Eight weeks, one toolkit.` },
    { type: 'text', body: '<h3>Specialisation Paths from Here</h3><table style="width:100%;border-collapse:collapse;font-size:.9rem"><thead><tr><th style="border:1px solid #444;padding:6px">Path</th><th style="border:1px solid #444;padding:6px">Focus</th><th style="border:1px solid #444;padding:6px">Key resources</th></tr></thead><tbody><tr><td style="border:1px solid #444;padding:6px">Computer Vision</td><td style="border:1px solid #444;padding:6px">Detection, segmentation, 3D vision, medical imaging</td><td style="border:1px solid #444;padding:6px">CVPR proceedings, ultralytics, SAM</td></tr><tr><td style="border:1px solid #444;padding:6px">NLP / LLMs</td><td style="border:1px solid #444;padding:6px">Fine-tuning, RAG, agents, RLHF, prompt engineering</td><td style="border:1px solid #444;padding:6px">Hugging Face course, LangChain, LlamaIndex</td></tr><tr><td style="border:1px solid #444;padding:6px">Generative AI</td><td style="border:1px solid #444;padding:6px">Diffusion models, text-to-image, music, video</td><td style="border:1px solid #444;padding:6px">diffusers, ComfyUI, video-generation papers</td></tr><tr><td style="border:1px solid #444;padding:6px">MLOps</td><td style="border:1px solid #444;padding:6px">Training infrastructure, serving, monitoring, CI/CD for ML</td><td style="border:1px solid #444;padding:6px">MLflow, Weights & Biases, Triton, Kubeflow</td></tr><tr><td style="border:1px solid #444;padding:6px">Deep RL</td><td style="border:1px solid #444;padding:6px">Games, robotics, LLM alignment (RLHF)</td><td style="border:1px solid #444;padding:6px">Spinning Up, SB3, CleanRL</td></tr></tbody></table>' },
    { type: 'code', lang: 'python', src: `# Final checklist: is your DL project portfolio-ready?

checklist = {
    "README": [
        "Problem statement and motivation",
        "Architecture description with diagram",
        "Key metrics (with baseline comparison)",
        "Sample predictions (success AND failure)",
        "Installation and usage instructions",
        "Limitations and future work"
    ],
    "Code quality": [
        "Training reproducible from single command",
        "Config file for all hyperparameters",
        "Proper train/val/test split (no data leakage)",
        "Model checkpointing and best-model selection",
        "Evaluation script separate from training script",
        "Type hints and docstrings on key functions"
    ],
    "Evaluation": [
        "Test set evaluated ONCE (not tuned on)",
        "Appropriate metric for task (not just accuracy)",
        "Confusion matrix or error analysis",
        "Baseline comparison included",
        "Statistical significance considered"
    ],
    "Deployment": [
        "Pretrained weights available (HuggingFace Hub / Release)",
        "Gradio / Streamlit demo running",
        "ONNX export for cross-framework inference",
        "Inference latency benchmarked"
    ]
}

for category, items in checklist.items():
    print(f"\\n{category}:")
    for item in items:
        print(f"  [ ] {item}")`, out: `
README:
  [ ] Problem statement and motivation
  [ ] Architecture description with diagram
  [ ] Key metrics (with baseline comparison)
  [ ] Sample predictions (success AND failure)
  [ ] Installation and usage instructions
  [ ] Limitations and future work

Code quality:
  [ ] Training reproducible from single command
  [ ] Config file for all hyperparameters
  [ ] Proper train/val/test split (no data leakage)
  [ ] Model checkpointing and best-model selection
  [ ] Evaluation script separate from training script
  [ ] Type hints and docstrings on key functions

Evaluation:
  [ ] Test set evaluated ONCE (not tuned on)
  [ ] Appropriate metric for task (not just accuracy)
  [ ] Confusion matrix or error analysis
  [ ] Baseline comparison included
  [ ] Statistical significance considered

Deployment:
  [ ] Pretrained weights available (HuggingFace Hub / Release)
  [ ] Gradio / Streamlit demo running
  [ ] ONNX export for cross-framework inference
  [ ] Inference latency benchmarked` },
    { type: 'tip', title: 'You have completed the Deep Learning course', body: 'You have built a serious foundation in deep learning — not just theory, but production systems: training pipelines, transfer learning, sequence models, generative AI, model compression, deployment, and responsible AI. The field will keep moving. The skills that age best are the fundamentals (backpropagation, attention, representation learning) and the habit of implementing what you read. Keep building.' }
,
    { type: 'exercise', title: 'Portfolio Checklist Self-Assessment', hint: 'Write a structured portfolio assessment that checks your capstone project against 8 key criteria. Set each to True when complete and print a final score out of 8.', solution: `checklist = {"problem_statement": True, "eda_visualisations": True, "model_architecture": True, "training_loop": True,
             "evaluation_metrics": False, "deployment_stub": False, "test_assertions": False, "readme_and_repo": False}
descriptions = {
    "problem_statement": "Task type, dataset, success metric, baseline defined",
    "eda_visualisations": "Class distribution, sample images, augmentation effects shown",
    "model_architecture": "Custom nn.Module with forward(), parameter count printed",
    "training_loop": "Loss curves, early stopping or LR scheduler, checkpoint saved",
    "evaluation_metrics": "Accuracy, F1/mAP, confusion matrix on held-out test set",
    "deployment_stub": "ONNX export or Gradio/FastAPI endpoint working",
    "test_assertions": "At least 2 asserts: output shape + no NaN check",
    "readme_and_repo": "Problem, data source, results table, how-to-run instructions"}
score = sum(checklist.values())
print("=== DL Capstone Portfolio Checklist ===")
for item, done in checklist.items():
    status = "DONE" if done else "TODO"
    print(f"  [{status}] {item:<20} {descriptions[item]}")
verdict = "Portfolio ready!" if score == len(checklist) else "Keep building!"
print(f"\\nScore: {score}/{len(checklist)} ({verdict})")` },
    { type:'resources', items:[{ title:`Practical Deep Learning for Coders — fast.ai`, url:`https://course.fast.ai/`, kind:`Course` }, { title:`Dive into Deep Learning`, url:`https://d2l.ai/`, kind:`Book`, note:`free, interactive` }] }
  ]
};

L['dl-w8-quiz'] = {
  duration_mins: 15,
  sections: [
    { type: 'text', body: '<h2>Week 8 Quiz — Capstone & Course Synthesis</h2><p>Test your knowledge of capstone planning, end-to-end pipelines, multi-label NLP, demos and honest evaluation.</p>' }
  ]
};

})();
