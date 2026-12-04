(()=>{
const L = window.DSA_LESSON_CONTENT || {};

/* ── MODULE 1: Generative AI Foundations ── */

L['genai-w1-l1'] = {
  colab: 'assets/notebooks/genai/week-1.ipynb', duration_mins: 20, sections: [
  { type:'text', body:`<h2>Discriminative vs Generative Models</h2><p>Most ML courses focus on <strong>discriminative models</strong> — models that learn P(y|x): given an input x, predict a label y. A spam classifier, a cat vs dog detector, a sentiment model — all discriminative. They learn a decision boundary, not the underlying data structure.</p><p><strong>Generative models</strong> learn the joint distribution P(x, y) or, for unconditional generation, the data distribution P(x) itself. They understand what data looks like, not just how to classify it. This is a fundamentally harder task — and it enables fundamentally new capabilities.</p>` },
  { type:'figure', src:`assets/lessons/genai/diagrams/gen-vs-disc.svg`, alt:`Two classes of points with a classifier's boundary on the left and density contours with a new sample on the right`, caption:`A discriminative model learns where one class ends; a generative model learns what each class looks like — so it can sample.` },
    { type:'text', body:`<h3>What Generative Models Can Do</h3><ul><li><strong>Synthesis:</strong> Generate new samples indistinguishable from real data (images, text, audio, video)</li><li><strong>Density estimation:</strong> Assign a probability score to any data point — useful for anomaly detection</li><li><strong>Completion/inpainting:</strong> Fill in missing parts of data consistent with the distribution</li><li><strong>Data augmentation:</strong> Generate additional training samples to combat data scarcity</li><li><strong>Compression:</strong> Encode data into compact latent representations</li><li><strong>Conditional generation:</strong> Generate data satisfying specified constraints (text prompt, class label, reference image)</li></ul>` },
  { type:'text', body:`<h3>The Core Challenge</h3><p>Real data (images, audio, text) lives in an astronomically high-dimensional space. A 256×256 RGB image has 196,608 dimensions. The set of natural images occupies a vanishingly small, highly structured manifold within this space. Generative models must learn to model this manifold — which is why they require so much data and compute.</p><p>Different model families approach this challenge differently, with different tradeoffs in training stability, sample quality, mode coverage, and generation speed.</p>` },
  { type:'code', lang:'python', src:`# The generative vs discriminative distinction in code
import torch
import torch.nn as nn

# Discriminative model: learns P(y | x)
class Discriminative(nn.Module):
    def __init__(self):
        super().__init__()
        self.net = nn.Sequential(nn.Linear(784, 256), nn.ReLU(), nn.Linear(256, 10))
    def forward(self, x):
        return self.net(x)  # → logits over 10 classes
    # Can classify but cannot generate new images

# Generative model: learns P(x) or P(x, y)
class Generative(nn.Module):
    def __init__(self, z_dim=64):
        super().__init__()
        self.z_dim = z_dim
        self.net = nn.Sequential(nn.Linear(z_dim, 256), nn.ReLU(), nn.Linear(256, 784), nn.Sigmoid())
    def forward(self, z):
        return self.net(z)  # → a generated 28×28 image (flattened) from random noise z
    def sample(self, n):
        z = torch.randn(n, self.z_dim)  # sample from the prior distribution
        return self.forward(z)          # → n new images

torch.manual_seed(0)
images = torch.rand(5, 784)             # five flattened 28×28 images
print("Discriminative:", tuple(Discriminative()(images).shape), "→ 10 class scores per image")
print("Generative:    ", tuple(Generative().sample(5).shape), "→ 5 new images (untrained, so still noise)")`, out: `Discriminative: (5, 10) → 10 class scores per image
Generative:     (5, 784) → 5 new images (untrained, so still noise)`},
  { type:'tip', body:`In practice, the line is blurring. Flow-based models and diffusion models can do both density estimation AND generation. And discriminative models fine-tuned as classifiers can be "inverted" for generation (though inefficiently). The distinction is primarily about the learning objective, not capability.` },
  { type:'text', body:`<h3>Why Now?</h3><p>Generative AI has existed for decades (Boltzmann Machines, 1985; VAEs, 2013; GANs, 2014). The explosion in 2022–2024 came from convergence of: (1) scale — massive compute and data, (2) Transformer architecture applied to images and audio, (3) diffusion models replacing GANs as the quality frontier, and (4) RLHF/instruction tuning making models followable by non-experts. The technology matured from research curiosity to commercial product.</p>` },
    { type:'exercise', title:`A classifier and a generator on the same data`, body:`Use scikit-learn's make_moons. LogisticRegression learns P(y|x); GaussianMixture learns P(x) — so it can both sample new points (.sample) and score how likely a point is (.score).`, hint:`Start from the lesson's code above — the solution reuses the same building blocks. Compare your printed numbers with the solution's.`, solution:`import numpy as np
from sklearn.datasets import make_moons
from sklearn.linear_model import LogisticRegression
from sklearn.mixture import GaussianMixture

X, y = make_moons(1000, noise=0.08, random_state=0)

# Discriminative: learns P(y | x) — it can label points, but not create them
clf = LogisticRegression().fit(X, y)
print(f"classifier accuracy: {clf.score(X, y):.1%}")

# Generative: learns P(x) — it can create points AND say how typical a point is
gmm = GaussianMixture(n_components=10, random_state=0).fit(X)
new_points, _ = gmm.sample(5)
print("5 brand-new points:\\n", new_points.round(2))
outlier = np.array([[0.5, 2.0]])
print(f"log-density of a real point: {gmm.score(X[:1]):.2f}   of an outlier at (0.5, 2.0): {gmm.score(outlier):.2f}")` },
    { type:'mistakes', lang:`python`, items:[{ title:`Expecting a classifier to generate`, wrong:`clf.predict(noise)  # 'draw me a cat'`, right:`gmm.sample(5)  # a model of P(x) can sample`, why:`A discriminative model only learned where classes end; it has no model of what the data looks like.` }, { title:`Treating generation as copying`, wrong:`assume outputs are new because the model 'learned'`, right:`check nearest training neighbours of samples`, why:`Generative models can memorise; check for near-copies before you publish outputs.` }] },
    { type:'resources', items:[{ title:`An Introduction to Variational Autoencoders (Kingma & Welling)`, url:`https://arxiv.org/abs/1906.02691`, kind:`Paper`, note:`section 1 compares generative and discriminative modelling` }, { title:`Hugging Face Papers — trending generative AI research`, url:`https://huggingface.co/papers`, kind:`Site` }] }
  ]};

L['genai-w1-l2'] = {
  colab: 'assets/notebooks/genai/week-1.ipynb', duration_mins: 18, sections: [
  { type:'text', body:`<h2>Probability Density Estimation & Latent Spaces</h2><p>At the heart of every generative model is one core question: <em>what is the probability of this data point?</em> If you can answer this, you can generate new samples (sample from high-probability regions) and detect anomalies (flag low-probability inputs).</p>` },
  { type:'text', body:`<h3>The Density Estimation Problem</h3><p>Given a dataset D = {x₁, x₂, …, xₙ} drawn from an unknown distribution P_data(x), learn a model P_θ(x) that approximates P_data. Training maximises the log-likelihood of the observed data:</p><pre><code>max_θ Σᵢ log P_θ(xᵢ)</code></pre><p>For simple low-dimensional data this is tractable. For 512×512 images it is not — there's no closed-form parameterisation of the distribution over natural images. Generative model architectures are essentially different strategies for making this tractable.</p>` },
  { type:'text', body:`<h3>Latent Space</h3><p>Most generative models operate through a <strong>latent space</strong> — a lower-dimensional compressed representation of the data. The idea: while natural images have millions of pixels, the set of natural images is governed by far fewer degrees of freedom (style, content, lighting, perspective…). A 512-dimensional latent vector can describe an entire face image.</p><p>The latent space has remarkable properties when learned well:</p><ul><li><strong>Interpolation:</strong> Smoothly blend between two images by interpolating their latent vectors</li><li><strong>Arithmetic:</strong> Directions in a well-trained latent space carry meaning — the DCGAN paper showed z(man with glasses) − z(man) + z(woman) ≈ z(woman with glasses). (King − man + woman ≈ queen is the word-embedding version of the same idea.)</li><li><strong>Disentanglement:</strong> Independent dimensions control independent attributes (pose, lighting, age)</li></ul>` },
  { type:'code', lang:'python', src:`import torch
import matplotlib.pyplot as plt

def slerp(z1, z2, t):
    """Spherical linear interpolation between two latent vectors."""
    z1_norm = z1 / z1.norm()
    z2_norm = z2 / z2.norm()
    omega = torch.acos((z1_norm * z2_norm).sum().clamp(-1, 1))
    if omega.abs() < 1e-6:
        return (1 - t) * z1 + t * z2
    return (torch.sin((1 - t) * omega) / torch.sin(omega)) * z1 + \\
           (torch.sin(t * omega) / torch.sin(omega)) * z2

torch.manual_seed(0)
z1, z2 = torch.randn(512), torch.randn(512)     # two random latent vectors
steps = torch.linspace(0, 1, 9)
lerp_path = [(1 - t) * z1 + t * z2 for t in steps]
slerp_path = [slerp(z1, z2, t) for t in steps]
# In practice: pass each z through the decoder/generator to get the in-between images

print(f"Latent dim: {z1.shape[0]}; a N(0, I) sample has norm ≈ √512 = {512 ** 0.5:.1f}")
print(f"Slerp starts at z1: {torch.allclose(slerp_path[0], z1)}, ends at z2: {torch.allclose(slerp_path[-1], z2, atol=1e-5)}")
print(f"Norm at the midpoint — lerp: {lerp_path[4].norm():.1f}, slerp: {slerp_path[4].norm():.1f}")

plt.figure(figsize=(7.5, 3.8))
plt.plot(steps, [z.norm() for z in lerp_path], "o-", label="lerp (straight line)")
plt.plot(steps, [z.norm() for z in slerp_path], "s-", label="slerp (along the sphere)")
plt.axhline(512 ** 0.5, ls="--", c="grey", lw=1, label="typical norm √512")
plt.xlabel("interpolation t"); plt.ylabel("‖z‖")
plt.title("Lerp cuts through the low-density centre; slerp stays on the shell")
plt.legend(); plt.show()`, out: `Latent dim: 512; a N(0, I) sample has norm ≈ √512 = 22.6
Slerp starts at z1: True, ends at z2: True
Norm at the midpoint — lerp: 15.9, slerp: 23.3`},
    { type:'figure', src:'assets/lessons/genai/charts/genai-w1-l2-0.webp', alt:'Chart: Lerp cuts through the low-density centre; slerp stays on the shell', caption:'What you should see when you run the code above.' },
  { type:'text', body:`<h3>The Manifold Hypothesis</h3><p>Natural data (images of faces, sentences in English, musical notes) lies on a low-dimensional manifold embedded in a high-dimensional space. A generative model that learns this manifold can generate valid samples by sampling a point on the manifold. The quality of generation depends on how well the model has learned the manifold's shape, and whether sampling from it covers the full diversity of the training data (good <em>recall</em>) without generating off-manifold points (good <em>precision</em>).</p>` },
  { type:'tip', body:`Slerp (spherical linear interpolation) produces more natural image interpolations than linear interpolation for high-dimensional Gaussian latent spaces — because the data in a Gaussian lives on a shell at radius ≈ √dim, not in the centre. Lerp passes through the low-density centre and can produce blurry intermediate images.` },
    { type:'exercise', title:`How many latent dimensions do digits need?`, body:`Run PCA on scikit-learn's 8×8 digits (64 pixels) and look at the cumulative explained variance. PCA is a linear 'autoencoder' — it shows the manifold idea without any training.`, hint:`Start from the lesson's code above — the solution reuses the same building blocks. Compare your printed numbers with the solution's.`, solution:`import numpy as np
from sklearn.datasets import load_digits
from sklearn.decomposition import PCA

X = load_digits().data                       # 1,797 images × 64 pixels (values 0–16)
cum = np.cumsum(PCA().fit(X).explained_variance_ratio_)
for k in (2, 5, 10, 20, 30):
    print(f"{k:>2} latent dimensions keep {cum[k - 1]:.0%} of the variance")
print("dimensions needed for 90%:", int(np.argmax(cum >= 0.9)) + 1, "of 64")

pca10 = PCA(10).fit(X)
recon = pca10.inverse_transform(pca10.transform(X[:5]))
print(f"mean absolute pixel error when rebuilt from 10 numbers: {np.abs(recon - X[:5]).mean():.2f} (on a 0–16 scale)")` },
    { type:'mistakes', lang:`python`, items:[{ title:`Lerping between Gaussian latents`, wrong:`z = (1 - t) * z1 + t * z2`, right:`z = slerp(z1, z2, t)`, why:`Midpoints of a straight line have a much smaller norm than real samples, so they decode to washed-out images.` }, { title:`Reading meaning into single latent dimensions`, wrong:`z[17] must be 'smile'`, right:`find directions with labelled examples`, why:`Unless the model was trained for disentanglement, attributes are spread across many dimensions.` }] },
    { type:'resources', items:[{ title:`Sampling Generative Networks (slerp)`, url:`https://arxiv.org/abs/1609.04468`, kind:`Paper`, note:`why spherical interpolation looks better` }, { title:`Unsupervised Representation Learning with DCGANs`, url:`https://arxiv.org/abs/1511.06434`, kind:`Paper`, note:`the latent vector arithmetic examples` }] }
  ]};

L['genai-w1-l3'] = {
  colab: 'assets/notebooks/genai/week-1.ipynb', duration_mins: 20, sections: [
  { type:'text', body:`<h2>Survey of Generative Model Families</h2><p>Five major families of generative models, each with a different strategy for making density estimation tractable. Understanding their tradeoffs will help you choose the right tool for each problem.</p>` },
  { type:'figure', src:`assets/lessons/genai/diagrams/model-families.svg`, alt:`Table of VAE, GAN, normalising flow, diffusion and autoregressive models: how they generate, their objective and their trade-offs`, caption:`Five families, one goal: turn simple noise into realistic data.` },
    { type:'text', body:`<h3>1. Variational Autoencoders (VAEs)</h3><p>Learn a probabilistic encoder q(z|x) and decoder p(x|z). Maximise the Evidence Lower BOund (ELBO). Pros: stable training, explicit latent space, fast sampling. Cons: blurry outputs due to reconstruction loss averaging over possible decodings.</p><h3>2. Generative Adversarial Networks (GANs)</h3><p>Generator G produces samples; Discriminator D distinguishes real from fake. Trained adversarially — G tries to fool D, D tries to catch G. Pros: sharp, high-quality images at their best. Cons: training instability, mode collapse (generator ignores portions of the data distribution).</p>` },
  { type:'text', body:`<h3>3. Normalising Flows</h3><p>Learn a series of invertible transformations that map a simple distribution (Gaussian) to the data distribution. Exact density computation and exact sampling. Pros: exact likelihood, invertible encoding. Cons: constrained architecture (must be invertible), computationally expensive. Examples: RealNVP, Glow.</p><h3>4. Diffusion Models</h3><p>Gradually add Gaussian noise to data until it becomes pure noise (forward process). Learn to reverse this process (denoising). Pros: state-of-the-art image quality, stable training, excellent mode coverage. Cons: slow sampling (originally hundreds of denoising steps — better samplers and distillation now cut this to 1–50). Examples: DDPM, DDIM, Stable Diffusion.</p><h3>5. Autoregressive Models</h3><p>Model P(x) = ∏ P(xᵢ | x₁, …, xᵢ₋₁). Generate one element at a time. Exact likelihood. Pros: excellent for sequential data (text, audio), good diversity. Cons: slow generation (must generate sequentially). Examples: GPT for text, WaveNet for audio, PixelCNN for images.</p>` },
  { type:'text', body:`<h3>Comparison Table</h3><table style="width:100%;border-collapse:collapse;font-size:.83rem;"><tr style="background:rgba(255,255,255,.05)"><th style="padding:.5rem;text-align:left">Family</th><th>Image Quality</th><th>Training</th><th>Sampling Speed</th><th>Diversity</th></tr><tr><td style="padding:.4rem">VAE</td><td>Low-Medium</td><td>Stable</td><td>Fast</td><td>Good</td></tr><tr style="background:rgba(255,255,255,.03)"><td style="padding:.4rem">GAN</td><td>High</td><td>Unstable</td><td>Fast</td><td>Poor (mode collapse)</td></tr><tr><td style="padding:.4rem">Normalising Flow</td><td>Medium</td><td>Stable</td><td>Medium</td><td>Good</td></tr><tr style="background:rgba(255,255,255,.03)"><td style="padding:.4rem">Diffusion</td><td>Very High</td><td>Very Stable</td><td>Slow</td><td>Excellent</td></tr><tr><td style="padding:.4rem">Autoregressive</td><td>High (text/audio)</td><td>Stable</td><td>Slow</td><td>Good</td></tr></table>` },
  { type:'tip', body:`Today, diffusion and flow-matching models dominate image generation (FLUX, Stable Diffusion 3.5, Midjourney), natively multimodal models such as OpenAI GPT Image are a strong alternative, autoregressive Transformers dominate text (GPT, Claude, Gemini), and diffusion Transformers also power the video generators (Google Veo, Runway, Kling and the open Wan models). GANs remain relevant for real-time applications (face reenactment, style transfer) where sampling speed matters more than quality.` },
    { type:'exercise', title:`The smallest autoregressive generator`, body:`Count which character follows which in a list of city names (a bigram model), turn the counts into probabilities, then sample one character at a time. Because it multiplies conditional probabilities, it also gives an exact likelihood for any word.`, hint:`Start from the lesson's code above — the solution reuses the same building blocks. Compare your printed numbers with the solution's.`, solution:`import numpy as np

names = ["chennai", "mumbai", "delhi", "kolkata", "pune", "jaipur", "lucknow", "kanpur", "nagpur", "indore", "bhopal",
         "patna", "vadodara", "ludhiana", "agra", "nashik", "madurai", "rajkot", "meerut", "varanasi", "srinagar",
         "amritsar", "ranchi", "coimbatore", "vijayawada", "jodhpur", "raipur", "kota", "guwahati", "mysuru", "salem",
         "tiruppur", "erode", "vellore", "thanjavur", "tirunelveli"]
vocab = ["^"] + sorted(set("".join(names))) + ["$"]          # ^ = start, $ = end
idx = {c: i for i, c in enumerate(vocab)}
counts = np.ones((len(vocab), len(vocab)))                     # add-one smoothing
for n in names:
    seq = "^" + n + "$"
    for a, b in zip(seq, seq[1:]):
        counts[idx[a], idx[b]] += 1
counts[:, idx["^"]] = 0                                        # nothing can lead back to the start token
P = counts / counts.sum(1, keepdims=True)                      # P(next char | current char)

rng = np.random.default_rng(1)
def sample(max_len=14):
    out, c = "", "^"
    while len(out) < max_len:
        c = vocab[rng.choice(len(vocab), p=P[idx[c]])]
        if c == "$":
            break
        out += c
    return out

def log_likelihood(word):
    seq = "^" + word + "$"
    return sum(np.log(P[idx[a], idx[b]]) for a, b in zip(seq, seq[1:]))

print("generated:", [sample() for _ in range(8)])
for w in ["madurai", "nanpur", "ooooo"]:
    print(f"log P({w!r}) = {log_likelihood(w):.1f}")
print("A bigram model only sees one letter of context — that is why its names look odd, and why a short made-up")
print("word like 'nanpur' can score higher than a real city. Longer context (Transformers) fixes this.")` },
    { type:'mistakes', lang:`python`, items:[{ title:`Picking a family by hype`, wrong:`use diffusion for every task`, right:`match family to data and latency needs`, why:`Real-time or tiny-device generation may still favour GANs; text is autoregressive.` }, { title:`Comparing likelihoods across families`, wrong:`VAE ELBO vs GAN 'loss'`, right:`compare on the same metric (FID, human eval)`, why:`GANs give no likelihood at all, and a VAE's ELBO is only a lower bound.` }] },
    { type:'resources', items:[{ title:`Lilian Weng — What are diffusion models?`, url:`https://lilianweng.github.io/posts/2021-07-11-diffusion-models/`, kind:`Article` }, { title:`Density estimation using Real NVP`, url:`https://arxiv.org/abs/1605.08803`, kind:`Paper`, note:`normalising flows` }] }
  ]};

L['genai-w1-l4'] = {
  colab: 'assets/notebooks/genai/week-1.ipynb', duration_mins: 18, sections: [
  { type:'text', body:`<h2>Evaluating Generative Models — FID, IS & CLIP Score</h2><p>Evaluating generative models is uniquely difficult. Unlike classification, there is no single ground-truth label to compare against. A generated image could be high quality but completely different from any training sample — is that good or bad? This has led to a range of automated metrics, each capturing a different aspect of generation quality.</p>` },
  { type:'text', body:`<h3>Fréchet Inception Distance (FID)</h3><p>FID is the most widely used image generation metric. It compares the distribution of generated images to the distribution of real images using features from an InceptionV3 network:</p><ol><li>Extract Inception features for real and generated images</li><li>Fit a multivariate Gaussian to each set of features (μ_r, Σ_r) and (μ_g, Σ_g)</li><li>Compute Fréchet distance between the two Gaussians</li></ol><pre><code>FID = ||μ_r - μ_g||² + Tr(Σ_r + Σ_g - 2(Σ_r·Σ_g)^½)</code></pre><p>Lower FID = better. FID captures both quality (are generated images realistic?) and diversity (do they cover the training distribution?). Weakness: FID is biased upwards when it is computed on few samples, so the convention is 50,000 generated images and scores are only comparable at the same sample count (the chart below shows the effect).</p>` },
  { type:'code', lang:'python', src:`# FID from scratch: the Fréchet distance between two Gaussians fitted to feature vectors.
# Real use: features = InceptionV3 pool features (2048-d) of real and generated images,
#   e.g.  python -m pytorch_fid real_images/ generated_images/   (pip install pytorch-fid)
#   or torchmetrics.image.fid.FrechetInceptionDistance
import numpy as np
from scipy import linalg
import matplotlib.pyplot as plt

def fid(feats_real, feats_gen):
    mu_r, mu_g = feats_real.mean(0), feats_gen.mean(0)
    sigma_r = np.cov(feats_real, rowvar=False)
    sigma_g = np.cov(feats_gen, rowvar=False)
    covmean = linalg.sqrtm(sigma_r @ sigma_g).real        # (Σr·Σg)^½
    return float(((mu_r - mu_g) ** 2).sum() + np.trace(sigma_r + sigma_g - 2 * covmean))

# Toy "features": 64-d Gaussians, so we know the true answer
rng = np.random.default_rng(0)
dim = 64
real = rng.normal(0, 1, (20000, dim))
sizes = [250, 500, 1000, 2000, 5000, 10000]
same = [fid(real[:n], rng.normal(0.0, 1, (n, dim))) for n in sizes]     # identical distribution: true FID = 0
shifted = [fid(real[:n], rng.normal(0.3, 1, (n, dim))) for n in sizes]  # mean shifted by 0.3: true FID = 64 × 0.09 = 5.76
for n, a, b in zip(sizes, same, shifted):
    print(f"n = {n:>6,}: same distribution FID {a:6.2f}   shifted distribution FID {b:6.2f}")

plt.figure(figsize=(7.5, 3.8))
plt.plot(sizes, same, "o-", label="same distribution (true FID 0)")
plt.plot(sizes, shifted, "s-", label="shifted distribution (true FID 5.76)")
plt.axhline(5.76, ls="--", c="grey", lw=1)
plt.xscale("log"); plt.xlabel("samples per set"); plt.ylabel("FID")
plt.title("FID is biased upwards on small samples")
plt.legend(); plt.show()`, out: `n =    250: same distribution FID   8.77   shifted distribution FID  14.56
n =    500: same distribution FID   4.23   shifted distribution FID  10.01
n =  1,000: same distribution FID   2.35   shifted distribution FID   7.71
n =  2,000: same distribution FID   1.13   shifted distribution FID   6.87
n =  5,000: same distribution FID   0.44   shifted distribution FID   6.13
n = 10,000: same distribution FID   0.22   shifted distribution FID   5.83`},
    { type:'figure', src:'assets/lessons/genai/charts/genai-w1-l4-0.webp', alt:'Chart: FID is biased upwards on small samples', caption:'What you should see when you run the code above.' },
  { type:'text', body:`<h3>Inception Score (IS)</h3><p>IS measures two properties simultaneously: (1) Quality — generated images should be classifiable with high confidence (sharp, recognisable). (2) Diversity — over the full generated set, the marginal class distribution p(y) should be uniform. IS = exp(𝔼[KL(p(y|x) || p(y))]). Higher IS = better. Weaknesses: IS never looks at real data, and it cannot see diversity <em>within</em> a class — a model that outputs one perfect image per ImageNet class gets a near-maximal score while having collapsed completely inside each class.</p>` },
  { type:'text', body:`<h3>CLIP Score</h3><p>For text-to-image models, FID doesn't capture alignment between the text prompt and the generated image. CLIP Score measures this: embed both the text prompt and generated image using CLIP, compute cosine similarity. Higher = better prompt adherence. CLIP Score can be combined with FID: a good text-to-image model should have both high CLIP Score (following the prompt) and low FID (realistic distribution).</p><h3>Human Evaluation</h3><p>All automated metrics are proxies. For production systems, blind human evaluation — raters compare pairs of images and indicate which is more realistic, more aligned with the prompt, or more aesthetically pleasing — remains the gold standard. Common set-ups: Elo-style ratings from many pairwise votes (as on the public LMArena image leaderboards), crowd-sourcing platforms, or internal annotation teams.</p>` },
  { type:'tip', body:`When comparing model versions, always report FID with the <strong>same number of generated samples</strong> (typically 50K). FID calculated on 1K samples vs 50K samples is not comparable — FID decreases as sample count increases, even for the same model.` },
    { type:'exercise', title:`See the Inception Score's blind spot`, body:`IS = exp(mean KL(p(y|x) ‖ p(y))). Build p(y|x) matrices by hand: sharp predictions spread over all classes, sharp predictions all in ONE class, and flat (unrecognisable) predictions.`, hint:`Start from the lesson's code above — the solution reuses the same building blocks. Compare your printed numbers with the solution's.`, solution:`import numpy as np

def inception_score(p_yx):
    p_y = p_yx.mean(0, keepdims=True)                            # marginal class distribution
    kl = (p_yx * (np.log(p_yx) - np.log(p_y))).sum(1)
    return float(np.exp(kl.mean()))

rng = np.random.default_rng(0)
K, N = 10, 1000
def sharp(classes):
    p = np.full((N, K), 0.01)
    p[np.arange(N), classes] = 0.91                              # rows sum to 1
    return p

print(f"sharp, all 10 classes:   IS = {inception_score(sharp(rng.integers(0, K, N))):.2f}")
print(f"sharp, all one class:    IS = {inception_score(sharp(np.full(N, 3))):.2f}")
print(f"unrecognisable (flat):   IS = {inception_score(np.full((N, K), 1 / K)):.2f}")
print("Note: the first score is the same whether the images inside each class are all different or all identical —")
print("IS only sees which class an image looks like, never the variety within a class, and never looks at real data.")` },
    { type:'mistakes', lang:`python`, items:[{ title:`Comparing FIDs computed differently`, wrong:`FID 12 (5k samples) vs FID 9 (50k)`, right:`same sample count, same Inception weights`, why:`FID falls as the sample count grows and also changes with resizing and the feature extractor.` }, { title:`Trusting one metric`, wrong:`ship the model with the lowest FID`, right:`FID + CLIP score + human review`, why:`FID ignores prompt alignment; CLIP score ignores realism; neither catches harmful content.` }] },
    { type:'resources', items:[{ title:`GANs Trained by a Two Time-Scale Update Rule (introduces FID)`, url:`https://arxiv.org/abs/1706.08500`, kind:`Paper` }, { title:`TorchMetrics — Fréchet Inception Distance`, url:`https://lightning.ai/docs/torchmetrics/stable/image/frechet_inception_distance`, kind:`Docs` }] }
  ]};

L['genai-w1-l5'] = {
  colab: 'assets/notebooks/genai/week-1.ipynb', duration_mins: 18, sections: [
  { type:'text', body:`<h2>The Generative AI Landscape (2026)</h2><p>Generative AI is no longer a research curiosity — it's a production technology reshaping industries. Knowing the landscape helps you see where the techniques in this course are used. Product names change fast, so treat the examples as a snapshot of late 2026, not a buying guide.</p>` },
  { type:'figure', src:`assets/lessons/genai/diagrams/genai-landscape.svg`, alt:`Five columns — text and code, images, video and 3D, audio and music, science — with example products and the model family behind each`, caption:`The same handful of model families now power every kind of generated media.` },
    { type:'text', body:`<h3>Image &amp; Video</h3><ul><li><strong>Text-to-image:</strong> OpenAI GPT Image, Google's Gemini/Imagen image models, FLUX, Stable Diffusion 3.5, Midjourney, Ideogram — marketing assets, concept art, product mockups</li><li><strong>Image editing:</strong> Adobe Firefly, and instruction-based editing in GPT Image and Gemini ("remove the car, make it dusk")</li><li><strong>Video generation:</strong> Google Veo, Runway Gen-4.5, Kling and the open Wan models — advertising, short films, animation. OpenAI shut down Sora in 2026: a reminder that a hosted model can disappear, so keep your pipeline able to switch providers.</li><li><strong>3D generation:</strong> Microsoft TRELLIS, Tencent Hunyuan3D, Stability's Stable Fast 3D, TripoSR — game assets, product visualisation</li></ul>` },
  { type:'text', body:`<h3>Audio &amp; Music</h3><ul><li><strong>Text-to-speech:</strong> ElevenLabs, Google's Gemini TTS, OpenAI's Realtime voice models, and open models such as Kokoro, MMS-TTS and XTTS-v2 — podcasts, audiobooks, accessibility</li><li><strong>Voice cloning:</strong> a few seconds of reference audio is enough to imitate a voice — which is exactly why consent and disclosure matter</li><li><strong>Music generation:</strong> Suno, Udio, Stable Audio, Meta's MusicGen — background music, jingles</li><li><strong>Sound effects:</strong> AudioGen, Stable Audio — foley, sound design, game audio</li></ul>` },
  { type:'text', body:`<h3>Code, Text &amp; Multimodal</h3><ul><li><strong>Code generation:</strong> GitHub Copilot, Cursor, Claude Code, OpenAI Codex — completion, refactoring, test generation, whole-task coding agents</li><li><strong>Document generation:</strong> legal drafts, report summaries, marketing copy at scale (always with human review)</li><li><strong>Multimodal understanding:</strong> the GPT, Claude and Gemini model families read images, charts, screenshots and PDFs natively; open models such as Qwen-VL and Gemma run on your own hardware</li><li><strong>Science:</strong> AlphaFold 3 and RFdiffusion generate protein structures and binders for drug discovery</li></ul>` },
  { type:'text', body:`<h3>Responsible Generative AI</h3><p>The same technology that enables creative applications also enables harms:</p><ul><li><strong>Deepfakes:</strong> Realistic but fake videos of real people — misinformation, fraud</li><li><strong>Copyright:</strong> Models trained on copyrighted images; generated content may infringe</li><li><strong>Bias:</strong> Models reflect biases in training data — representation, stereotyping</li><li><strong>Synthetic media:</strong> AI-generated images indistinguishable from photos — erodes trust</li></ul><p>Mitigation: C2PA content provenance standard (watermarking), SafetyChecker in Stable Diffusion, NSFW filters, usage policies.</p>` },
  { type:'exercise', title:`Identify a Generative AI Application`, body:`<p>Pick one industry (healthcare, education, entertainment, e-commerce, or gaming) and identify: (1) three specific tasks where generative AI is currently used or could be used, (2) which model family (GAN, diffusion, autoregressive, etc.) would be most appropriate for each, and (3) what the main risks are for each application.</p>`, hint:`Think about what the input and output of each task is. Text input → image output suggests diffusion or autoregressive image models. Audio → audio suggests WaveNet-style or diffusion audio models. Be specific about the risk: patient data privacy for healthcare, age-appropriate content for education.`, solution:`Example — Education:
1. Generating personalised practice problems from a topic description → Autoregressive LLM (GPT, Claude or Gemini). Risk: incorrect/misleading content presented as authoritative.
2. Converting text lessons to narrated audio → TTS (XTTS/ElevenLabs). Risk: voice cloning without consent if instructor voice is used.
3. Generating diagrams from topic descriptions (e.g., "draw a neural network") → Text-to-image (Stable Diffusion / GPT Image). Risk: scientifically incorrect diagrams presented as accurate.` },
    { type:'mistakes', lang:`python`, items:[{ title:`Building on a single hosted model`, wrong:`hard-code one provider everywhere`, right:`wrap providers behind one interface`, why:`Models are renamed or shut down (DALL-E, gpt-image-1 and Sora all were) — plan for switching.` }, { title:`Skipping disclosure`, wrong:`post AI images as photos`, right:`label AI content and keep provenance`, why:`Undisclosed synthetic media erodes trust and may breach platform rules or law.` }] },
    { type:'resources', items:[{ title:`C2PA — Coalition for Content Provenance and Authenticity`, url:`https://c2pa.org/`, kind:`Site` }, { title:`Accurate structure prediction with AlphaFold 3`, url:`https://www.nature.com/articles/s41586-024-07487-w`, kind:`Paper` }] }
  ]};

L['genai-w1-quiz'] = { duration_mins: 10, sections: [
  { type:'text', body:`<h2>Module 1 Quiz</h2><p>Test your understanding of generative AI foundations, model families, and evaluation metrics.</p>` }
]};

/* ── MODULE 2: Autoencoders & Variational Autoencoders ── */

L['genai-w2-l1'] = {
  colab: 'assets/notebooks/genai/week-2.ipynb', duration_mins: 20, sections: [
  { type:'text', body:`<h2>Autoencoders — Architecture & Reconstruction</h2><p>An autoencoder is the simplest generative architecture: learn to compress data into a compact representation and then reconstruct it. By forcing data through a bottleneck, the model must learn the most important features to preserve.</p>` },
  { type:'text', body:`<h3>Architecture</h3><p>An autoencoder has two components:</p><ul><li><strong>Encoder</strong> f: x → z — maps input x to a latent code z (bottleneck)</li><li><strong>Decoder</strong> g: z → x̂ — reconstructs the input from z</li></ul><p>Trained by minimising reconstruction loss: L = ||x − g(f(x))||². The bottleneck dimension forces the encoder to discard irrelevant information and retain the most informative features. This is <em>unsupervised</em> — no labels required.</p>` },
  { type:'code', lang:'python', src:`import torch
import torch.nn as nn
import torch.optim as optim
import matplotlib.pyplot as plt
from torchvision import datasets, transforms
from torch.utils.data import DataLoader

class Autoencoder(nn.Module):
    def __init__(self, latent_dim=32):
        super().__init__()
        self.encoder = nn.Sequential(
            nn.Linear(784, 256), nn.ReLU(),
            nn.Linear(256, 64),  nn.ReLU(),
            nn.Linear(64, latent_dim)
        )
        self.decoder = nn.Sequential(
            nn.Linear(latent_dim, 64),  nn.ReLU(),
            nn.Linear(64, 256),         nn.ReLU(),
            nn.Linear(256, 784),        nn.Sigmoid()
        )
    def encode(self, x):   return self.encoder(x.view(-1, 784))
    def decode(self, z):   return self.decoder(z).view(-1, 1, 28, 28)
    def forward(self, x):  return self.decode(self.encode(x))

torch.manual_seed(0)
model = Autoencoder(latent_dim=32)
optimizer = optim.Adam(model.parameters(), lr=1e-3)
criterion = nn.MSELoss()

transform = transforms.ToTensor()
loader = DataLoader(datasets.MNIST('./data', train=True, download=True, transform=transform), batch_size=128, shuffle=True)

for epoch in range(3):                  # 3 epochs is enough to see it work; use 10–20 for crisp results
    total_loss = 0
    for x, _ in loader:                 # the labels (_) are never used
        recon = model(x)
        loss = criterion(recon, x)
        optimizer.zero_grad(); loss.backward(); optimizer.step()
        total_loss += loss.item()
    print(f"Epoch {epoch + 1}: reconstruction MSE = {total_loss / len(loader):.4f}")

# Compare 8 unseen test digits with their reconstructions from just 32 numbers
test = datasets.MNIST('./data', train=False, download=True, transform=transform)
x = torch.stack([test[i][0] for i in range(8)])
with torch.no_grad():
    recon = model(x)
fig, axes = plt.subplots(2, 8, figsize=(10, 2.8))
for i in range(8):
    axes[0, i].imshow(x[i, 0], cmap="gray"); axes[1, i].imshow(recon[i, 0], cmap="gray")
    axes[0, i].axis("off"); axes[1, i].axis("off")
axes[0, 0].set_title("test digits", loc="left", fontsize=10)
axes[1, 0].set_title("reconstructed from a 32-number code", loc="left", fontsize=10)
plt.tight_layout(); plt.show()`, out: `Epoch 1: reconstruction MSE = 0.0519
Epoch 2: reconstruction MSE = 0.0261
Epoch 3: reconstruction MSE = 0.0215`},
    { type:'figure', src:'assets/lessons/genai/charts/genai-w2-l1-0.webp', alt:'Chart produced by the code above', caption:'What you should see when you run the code above.' },
  { type:'text', body:`<h3>Undercomplete vs Overcomplete</h3><p><strong>Undercomplete:</strong> Bottleneck dimension &lt; input dimension. Forces compression — the model must learn meaningful structure. Common for most applications.<br><br><strong>Overcomplete:</strong> Bottleneck dimension ≥ input dimension. Risk: the model learns an identity mapping (copy input to output), ignoring the bottleneck. Requires regularisation (dropout, sparsity constraints) to be useful. Sparse autoencoders (used in feature analysis of LLMs) are overcomplete with L1 sparsity penalties.</p>` },
  { type:'tip', body:`Standard autoencoders have a major flaw: the latent space is not necessarily continuous or structured. Nearby latent points may decode to completely different images. This makes standard autoencoders poor at generation — sampling a random z often produces nonsense. VAEs fix this.` },
    { type:'exercise', title:`Choose the bottleneck size`, body:`Train the same autoencoder with bottlenecks of 2, 8, 32 and 128 for 3 epochs on 10,000 MNIST digits and compare the test reconstruction error. Where do the returns flatten out?`, hint:`Start from the lesson's code above — the solution reuses the same building blocks. Compare your printed numbers with the solution's.`, solution:`import torch
import torch.nn as nn
from torchvision import datasets, transforms
from torch.utils.data import DataLoader, Subset

torch.manual_seed(0)
tf = transforms.ToTensor()
loader = DataLoader(Subset(datasets.MNIST('./data', train=True, download=True, transform=tf), range(10000)), batch_size=128, shuffle=True)
test = torch.stack([datasets.MNIST('./data', train=False, download=True, transform=tf)[i][0] for i in range(1000)])

def make_ae(k):
    return nn.Sequential(nn.Flatten(), nn.Linear(784, 256), nn.ReLU(), nn.Linear(256, k),     # encoder → k numbers
                         nn.Linear(k, 256), nn.ReLU(), nn.Linear(256, 784), nn.Sigmoid())     # decoder

for k in (2, 8, 32, 128):
    torch.manual_seed(0)
    ae = make_ae(k)
    opt = torch.optim.Adam(ae.parameters(), lr=1e-3)
    for epoch in range(3):
        for x, _ in loader:
            loss = ((ae(x) - x.view(-1, 784)) ** 2).mean()
            opt.zero_grad(); loss.backward(); opt.step()
    with torch.no_grad():
        mse = ((ae(test) - test.view(-1, 784)) ** 2).mean()
    print(f"bottleneck {k:>3}: test MSE {mse:.4f}")` },
    { type:'mistakes', lang:`python`, items:[{ title:`Calling an autoencoder a generator`, wrong:`decode(torch.randn(1, 32))`, right:`use a VAE for sampling`, why:`A plain autoencoder's latent space has gaps; random codes decode to garbage.` }, { title:`Wrong output activation for the data range`, wrong:`Sigmoid output with pixels in [-1, 1]`, right:`Sigmoid for [0, 1], Tanh for [-1, 1]`, why:`If the decoder can't reach the target range, the loss can never get low.` }] },
    { type:'resources', items:[{ title:`PyTorch — Learning PyTorch with examples`, url:`https://docs.pytorch.org/tutorials/beginner/pytorch_with_examples.html`, kind:`Tutorial` }, { title:`Deep Learning (Goodfellow, Bengio, Courville) — Autoencoders chapter`, url:`https://www.deeplearningbook.org/contents/autoencoders.html`, kind:`Book` }] }
  ]};

L['genai-w2-l2'] = {
  colab: 'assets/notebooks/genai/week-2.ipynb', duration_mins: 18, sections: [
  { type:'text', body:`<h2>Denoising Autoencoders & Sparse Autoencoders</h2><p>Standard autoencoders can cheat: with a large bottleneck and a powerful enough encoder/decoder, they can memorise training data without learning meaningful features. Regularised autoencoders prevent this by adding constraints that force the model to learn structured representations.</p>` },
  { type:'text', body:`<h3>Denoising Autoencoders (DAE)</h3><p>Train the model to reconstruct clean data from corrupted input. Corruption can be Gaussian noise addition, random masking (dropout on inputs), or salt-and-pepper noise. The reconstruction objective becomes: L = ||x − g(f(x̃))||² where x̃ is the corrupted version of x.</p><p>By forcing reconstruction from noisy inputs, the model learns the local structure of the data manifold — it must understand what "correct" data looks like, not just memorise pixel values. This makes the learned representations more robust and more useful for downstream tasks.</p>` },
  { type:'code', lang:'python', src:`import torch
import torch.nn as nn
import torch.optim as optim
import matplotlib.pyplot as plt
from torchvision import datasets, transforms
from torch.utils.data import DataLoader

class DenoisingAutoencoder(nn.Module):
    def __init__(self, latent_dim=32):
        super().__init__()
        self.encoder = nn.Sequential(nn.Flatten(), nn.Linear(784, 256), nn.ReLU(), nn.Linear(256, latent_dim))
        self.decoder = nn.Sequential(nn.Linear(latent_dim, 256), nn.ReLU(), nn.Linear(256, 784), nn.Sigmoid())
    def forward(self, x):
        return self.decoder(self.encoder(x)).view(-1, 1, 28, 28)

def corrupt(x, noise_factor=0.4):
    """Add Gaussian noise and keep pixels in [0, 1]."""
    return (x + noise_factor * torch.randn_like(x)).clamp(0, 1)

torch.manual_seed(0)
transform = transforms.ToTensor()
loader = DataLoader(datasets.MNIST('./data', train=True, download=True, transform=transform), batch_size=128, shuffle=True)
dae = DenoisingAutoencoder()
optimizer = optim.Adam(dae.parameters(), lr=1e-3)
criterion = nn.MSELoss()

for epoch in range(3):
    total = 0
    for x, _ in loader:
        recon = dae(corrupt(x))          # input: the NOISY image
        loss = criterion(recon, x)       # target: the CLEAN image
        optimizer.zero_grad(); loss.backward(); optimizer.step()
        total += loss.item()
    print(f"Epoch {epoch + 1}: loss = {total / len(loader):.4f}")

test = datasets.MNIST('./data', train=False, download=True, transform=transform)
x = torch.stack([test[i][0] for i in range(8)])
noisy = corrupt(x)
with torch.no_grad():
    cleaned = dae(noisy)
fig, axes = plt.subplots(3, 8, figsize=(10, 4))
for i in range(8):
    for row, img in enumerate([noisy, cleaned, x]):
        axes[row, i].imshow(img[i, 0], cmap="gray"); axes[row, i].axis("off")
for row, name in enumerate(["noisy input", "denoised output", "original"]):
    axes[row, 0].set_title(name, loc="left", fontsize=10)
plt.tight_layout(); plt.show()`, out: `Epoch 1: loss = 0.0459
Epoch 2: loss = 0.0228
Epoch 3: loss = 0.0188`},
    { type:'figure', src:'assets/lessons/genai/charts/genai-w2-l2-0.webp', alt:'Chart produced by the code above', caption:'What you should see when you run the code above.' },
  { type:'text', body:`<h3>Sparse Autoencoders (SAE)</h3><p>Sparse autoencoders add an L1 regularisation penalty on the latent activations, encouraging most units to be zero at any given time:</p><pre><code>L = ||x − g(f(x))||² + λ||f(x)||₁</code></pre><p>This forces the model to represent each input using only a few active features — a "sparse code." Sparse codes are interpretable: each active dimension corresponds to a specific detected feature. In 2024, sparse autoencoders became a key tool in <strong>mechanistic interpretability</strong> — Anthropic and others train SAEs on intermediate LLM activations to find human-interpretable features encoded in model weights (colours, emotions, grammar concepts, safety-relevant patterns).</p>` },
  { type:'tip', body:`Masked Autoencoders (MAE, He et al. 2022) mask 75% of image patches and train a Vision Transformer to reconstruct them. This is essentially a denoising autoencoder at the patch level — and it produces excellent visual representations. Because the encoder only processes the visible 25% of patches, pre-training is about 3× faster than processing every patch.` },
    { type:'exercise', title:`An overcomplete sparse autoencoder`, body:`Use a 1,024-unit code (bigger than the 784 pixels) and add λ·mean|h| to the loss. Compare λ = 0, 0.001 and 0.01: reconstruction error and the share of code units that are active (> 0.001) per image.`, hint:`Start from the lesson's code above — the solution reuses the same building blocks. Compare your printed numbers with the solution's.`, solution:`import torch
import torch.nn as nn
from torchvision import datasets, transforms
from torch.utils.data import DataLoader, Subset

torch.manual_seed(0)
tf = transforms.ToTensor()
loader = DataLoader(Subset(datasets.MNIST('./data', train=True, download=True, transform=tf), range(10000)), batch_size=128, shuffle=True)
test = torch.stack([datasets.MNIST('./data', train=False, download=True, transform=tf)[i][0] for i in range(1000)])

def train(l1):
    torch.manual_seed(0)
    enc = nn.Sequential(nn.Flatten(), nn.Linear(784, 1024), nn.ReLU())       # overcomplete: 1,024 > 784
    dec = nn.Sequential(nn.Linear(1024, 784), nn.Sigmoid())
    opt = torch.optim.Adam(list(enc.parameters()) + list(dec.parameters()), lr=1e-3)
    for epoch in range(3):
        for x, _ in loader:
            h = enc(x)
            loss = ((dec(h) - x.view(-1, 784)) ** 2).mean() + l1 * h.abs().mean()
            opt.zero_grad(); loss.backward(); opt.step()
    with torch.no_grad():
        h = enc(test)
        mse = ((dec(h) - test.view(-1, 784)) ** 2).mean()
    return mse.item(), (h > 1e-3).float().mean().item()

for l1 in (0.0, 1e-3, 1e-2):
    mse, active = train(l1)
    print(f"λ = {l1:<6} test MSE {mse:.4f}   active units per image {active:6.1%}")` },
    { type:'mistakes', lang:`python`, items:[{ title:`Corrupting the target as well`, wrong:`loss = mse(dae(noisy), noisy)`, right:`loss = mse(dae(noisy), clean)`, why:`The model must learn to remove noise; comparing with the noisy input teaches it to copy noise.` }, { title:`Corrupting inputs at test time`, wrong:`model.forward adds noise always`, right:`add noise in the training loop only`, why:`Evaluation should use the clean or genuinely corrupted input, not fresh synthetic noise.` }] },
    { type:'resources', items:[{ title:`Masked Autoencoders Are Scalable Vision Learners`, url:`https://arxiv.org/abs/2111.06377`, kind:`Paper` }, { title:`Anthropic — Scaling Monosemanticity (sparse autoencoders on an LLM)`, url:`https://transformer-circuits.pub/2024/scaling-monosemanticity/`, kind:`Article` }] }
  ]};

L['genai-w2-l3'] = {
  colab: 'assets/notebooks/genai/week-2.ipynb', duration_mins: 22, sections: [
  { type:'text', body:`<h2>Variational Autoencoders — ELBO & Reparameterisation</h2><p>VAEs (Kingma & Welling, 2013) solve the generative limitation of standard autoencoders. Instead of encoding x to a single point z, the encoder outputs a distribution q(z|x) = N(μ, σ²). This ensures the latent space is continuous and structured — enabling true generation by sampling from it.</p>` },
  { type:'text', body:`<h3>The VAE Objective — ELBO</h3><p>VAEs maximise the Evidence Lower BOund (ELBO), which has two terms:</p><pre><code>ELBO = 𝔼[log p(x|z)]  −  KL(q(z|x) || p(z))
       ↑ Reconstruction    ↑ Regularisation
       (be faithful to x)   (keep latent space organised)</code></pre><p>The <strong>KL divergence term</strong> penalises the encoder distribution q(z|x) for diverging from the prior p(z) = N(0,I). This forces the latent space to be approximately standard normal — enabling generation by sampling z ~ N(0,I) and decoding.</p>` },
  { type:'text', body:`<h3>The Reparameterisation Trick</h3><p>Sampling z ~ N(μ, σ²) is not differentiable — gradients can't flow through a random sample. The reparameterisation trick rewrites the sample as:</p><pre><code>z = μ + σ · ε,   where ε ~ N(0, I)</code></pre><p>Now the randomness (ε) is separated from the parameters (μ, σ). Gradients flow through μ and σ during backprop while ε remains a fixed sample. This is the central technical innovation that makes VAE training with gradient descent possible.</p>` },
  { type:'figure', src:`assets/lessons/genai/diagrams/vae-reparam.svg`, alt:`An encoder outputs mu and sigma; z equals mu plus sigma times epsilon; a decoder reconstructs the digit`, caption:`Moving the randomness into ε is what lets gradients reach the encoder.` },
    { type:'code', lang:'python', src:`import torch
import torch.nn as nn
import torch.nn.functional as F
import matplotlib.pyplot as plt
from torchvision import datasets, transforms
from torch.utils.data import DataLoader

class VAE(nn.Module):
    def __init__(self, latent_dim=20):
        super().__init__()
        self.latent_dim = latent_dim
        # Encoder outputs mean and log-variance
        self.enc_shared = nn.Sequential(nn.Linear(784, 512), nn.ReLU())
        self.enc_mu     = nn.Linear(512, latent_dim)
        self.enc_logvar = nn.Linear(512, latent_dim)
        # Decoder
        self.decoder = nn.Sequential(
            nn.Linear(latent_dim, 512), nn.ReLU(),
            nn.Linear(512, 784), nn.Sigmoid()
        )

    def encode(self, x):
        h = self.enc_shared(x.view(-1, 784))
        return self.enc_mu(h), self.enc_logvar(h)

    def reparameterise(self, mu, logvar):
        std = torch.exp(0.5 * logvar)      # σ = exp(0.5 * log σ²)
        eps = torch.randn_like(std)        # ε ~ N(0, I)
        return mu + eps * std              # z = μ + σ·ε

    def decode(self, z):
        return self.decoder(z).view(-1, 1, 28, 28)

    def forward(self, x):
        mu, logvar = self.encode(x)
        z = self.reparameterise(mu, logvar)
        return self.decode(z), mu, logvar

    def loss(self, recon_x, x, mu, logvar, beta=1.0):
        # Reconstruction: binary cross-entropy over pixels
        bce = F.binary_cross_entropy(recon_x, x, reduction='sum')
        # KL divergence: closed form for N(mu, sigma) vs N(0, 1)
        kl = -0.5 * torch.sum(1 + logvar - mu.pow(2) - logvar.exp())
        return bce + beta * kl, bce, kl

torch.manual_seed(0)
loader = DataLoader(datasets.MNIST('./data', train=True, download=True, transform=transforms.ToTensor()),
                    batch_size=128, shuffle=True)
vae = VAE(latent_dim=20)
optimiser = torch.optim.Adam(vae.parameters(), lr=1e-3)

for epoch in range(5):
    tot = rec = kld = 0
    for x, _ in loader:
        recon, mu, logvar = vae(x)
        loss, bce, kl = vae.loss(recon, x, mu, logvar, beta=1.0)
        optimiser.zero_grad(); loss.backward(); optimiser.step()
        tot += loss.item(); rec += bce.item(); kld += kl.item()
    n = len(loader.dataset)
    print(f"Epoch {epoch + 1}: -ELBO per image {tot / n:6.1f}  (reconstruction {rec / n:6.1f} + KL {kld / n:4.1f})")

# Generation: sample z ~ N(0, I) and decode — impossible with a plain autoencoder
vae.eval()
with torch.no_grad():
    samples = vae.decode(torch.randn(32, 20))
plt.figure(figsize=(10, 2.8))
plt.imshow(samples.view(4, 8, 28, 28).permute(0, 2, 1, 3).reshape(4 * 28, 8 * 28), cmap="gray")
plt.title("32 new digits decoded from random z ~ N(0, I)"); plt.axis("off"); plt.show()`, out: `Epoch 1: -ELBO per image  158.7  (reconstruction  142.7 + KL 16.0)
Epoch 2: -ELBO per image  119.0  (reconstruction   96.0 + KL 23.0)
Epoch 3: -ELBO per image  113.1  (reconstruction   88.8 + KL 24.3)
Epoch 4: -ELBO per image  110.4  (reconstruction   85.7 + KL 24.8)
Epoch 5: -ELBO per image  108.8  (reconstruction   83.9 + KL 25.0)`},
    { type:'figure', src:'assets/lessons/genai/charts/genai-w2-l3-0.webp', alt:'Chart: 32 new digits decoded from random z ~ N(0, I)', caption:'What you should see when you run the code above.' },
  { type:'tip', body:`The β-VAE variant uses β > 1 in front of the KL term. Higher β forces stronger disentanglement (each latent dimension controls an independent generative factor) at the cost of reconstruction quality. β=4 is a common value for disentangled representations on MNIST and CelebA.` },
    { type:'exercise', title:`The β-VAE trade-off`, body:`Train the lesson's VAE (latent 10) for 3 epochs on 10,000 digits with β = 0.5, 1 and 4. Report the test reconstruction term and the KL term per image. Which way does each move as β grows?`, hint:`Start from the lesson's code above — the solution reuses the same building blocks. Compare your printed numbers with the solution's.`, solution:`import torch
import torch.nn as nn
from torchvision import datasets, transforms
from torch.utils.data import DataLoader, Subset

torch.manual_seed(0)
tf = transforms.ToTensor()
loader = DataLoader(Subset(datasets.MNIST('./data', train=True, download=True, transform=tf), range(10000)), batch_size=128, shuffle=True)
test = torch.stack([datasets.MNIST('./data', train=False, download=True, transform=tf)[i][0] for i in range(1000)])

import torch.nn.functional as F

class VAE(nn.Module):
    def __init__(self, k=10):
        super().__init__()
        self.enc = nn.Sequential(nn.Flatten(), nn.Linear(784, 400), nn.ReLU())
        self.mu, self.logvar = nn.Linear(400, k), nn.Linear(400, k)
        self.dec = nn.Sequential(nn.Linear(k, 400), nn.ReLU(), nn.Linear(400, 784), nn.Sigmoid())
    def forward(self, x):
        h = self.enc(x); mu, logvar = self.mu(h), self.logvar(h)
        z = mu + torch.exp(0.5 * logvar) * torch.randn_like(mu)
        return self.dec(z), mu, logvar

def terms(model, x):
    recon, mu, logvar = model(x)
    rec = F.binary_cross_entropy(recon, x.view(-1, 784), reduction='sum') / len(x)
    kl = -0.5 * torch.sum(1 + logvar - mu.pow(2) - logvar.exp()) / len(x)
    return rec, kl

for beta in (0.5, 1.0, 4.0):
    torch.manual_seed(0)
    vae = VAE()
    opt = torch.optim.Adam(vae.parameters(), lr=1e-3)
    for epoch in range(3):
        for x, _ in loader:
            rec, kl = terms(vae, x)
            loss = rec + beta * kl
            opt.zero_grad(); loss.backward(); opt.step()
    with torch.no_grad():
        rec, kl = terms(vae, test)
    print(f"β = {beta}: reconstruction {rec:6.1f}   KL {kl:5.1f}  (per image)")` },
    { type:'mistakes', lang:`python`, items:[{ title:`Sampling z with torch.normal(mu, sigma)`, wrong:`z = torch.normal(mu, std)`, right:`z = mu + std * torch.randn_like(std)`, why:`torch.normal is not differentiable with respect to mu and std — gradients never reach the encoder.` }, { title:`Averaging the reconstruction but summing the KL`, wrong:`mse(x̂, x) + kl.sum()`, right:`use the same reduction for both terms`, why:`A mean-reduced reconstruction is ~784× smaller, so the KL term dominates and outputs go blurry.` }] },
    { type:'resources', items:[{ title:`Auto-Encoding Variational Bayes`, url:`https://arxiv.org/abs/1312.6114`, kind:`Paper` }, { title:`An Introduction to Variational Autoencoders`, url:`https://arxiv.org/abs/1906.02691`, kind:`Paper`, note:`a gentle, complete tutorial` }] }
  ]};

L['genai-w2-l4'] = {
  colab: 'assets/notebooks/genai/week-2.ipynb', duration_mins: 18, sections: [
  { type:'text', body:`<h2>Sampling & Interpolating in the VAE Latent Space</h2><p>The whole point of a VAE over a standard autoencoder is a well-organised latent space. Once trained, you can sample new images, interpolate between existing ones, and perform latent arithmetic — all impossible with a standard AE.</p>` },
  { type:'code', lang:'python', src:`import torch
import torch.nn as nn
import torch.nn.functional as F
import numpy as np
import matplotlib.pyplot as plt
from torchvision import datasets, transforms
from torch.utils.data import DataLoader

class VAE(nn.Module):                      # same VAE as Lesson 3, compact
    def __init__(self, latent_dim=2):
        super().__init__()
        self.enc = nn.Sequential(nn.Linear(784, 512), nn.ReLU())
        self.mu, self.logvar = nn.Linear(512, latent_dim), nn.Linear(512, latent_dim)
        self.decoder = nn.Sequential(nn.Linear(latent_dim, 512), nn.ReLU(), nn.Linear(512, 784), nn.Sigmoid())
    def encode(self, x):
        h = self.enc(x.view(-1, 784)); return self.mu(h), self.logvar(h)
    def decode(self, z):
        return self.decoder(z).view(-1, 1, 28, 28)
    def forward(self, x):
        mu, logvar = self.encode(x)
        return self.decode(mu + torch.exp(0.5 * logvar) * torch.randn_like(mu)), mu, logvar

torch.manual_seed(0)
mnist = datasets.MNIST('./data', train=True, download=True, transform=transforms.ToTensor())
loader = DataLoader(mnist, batch_size=128, shuffle=True)
vae = VAE(latent_dim=2)                    # a 2-D latent space, so we can draw all of it
opt = torch.optim.Adam(vae.parameters(), lr=1e-3)
for epoch in range(5):
    total = 0
    for x, _ in loader:
        recon, mu, logvar = vae(x)
        loss = F.binary_cross_entropy(recon, x, reduction='sum') - 0.5 * torch.sum(1 + logvar - mu.pow(2) - logvar.exp())
        opt.zero_grad(); loss.backward(); opt.step(); total += loss.item()
    print(f"Epoch {epoch + 1}: loss per image {total / len(mnist):.1f}")
vae.eval()

# 1. Unconditional generation — sample from the prior N(0, I)
with torch.no_grad():
    generated = vae.decode(torch.randn(16, 2))      # → 16 new digits
print("Sampled from the prior:", tuple(generated.shape))

# 2. Latent interpolation between two real images
def interpolate(img1, img2, steps=8):
    with torch.no_grad():
        mu1, _ = vae.encode(img1)
        mu2, _ = vae.encode(img2)
        alphas = torch.linspace(0, 1, steps)
        return [vae.decode((1 - a) * mu1 + a * mu2) for a in alphas]

img1, label1 = mnist[0]
img2, label2 = mnist[1]
frames = interpolate(img1.unsqueeze(0), img2.unsqueeze(0))
print(f"Interpolation: {len(frames)} frames from a {label1} to a {label2}")`, out: `Epoch 1: loss per image 187.2
Epoch 2: loss per image 166.5
Epoch 3: loss per image 162.2
Epoch 4: loss per image 159.8
Epoch 5: loss per image 158.3
Sampled from the prior: (16, 1, 28, 28)
Interpolation: 8 frames from a 5 to a 0`},
  { type:'text', body:`<h3>Visualising the Latent Space</h3><p>For 2D latent VAEs trained on MNIST, you can visualise the entire latent space by sampling a grid of (z₁, z₂) values and decoding each. This reveals the structure: different digits occupy different regions, with smooth transitions between them. The KL term's regularisation packs the digit regions around the origin with no large empty gaps, so almost every point decodes to a plausible digit.</p>` },
  { type:'code', lang:'python', src:`# 2D latent space grid visualisation (needs latent_dim=2 — the VAE trained above)
def plot_latent_grid(vae_2d, n=15, fig_size=7):
    grid = np.linspace(-2.5, 2.5, n)
    canvas = np.zeros((28 * n, 28 * n))
    with torch.no_grad():
        for i, yi in enumerate(grid[::-1]):          # top row = large z₂
            for j, xj in enumerate(grid):
                z = torch.tensor([[xj, yi]], dtype=torch.float32)
                canvas[i * 28:(i + 1) * 28, j * 28:(j + 1) * 28] = vae_2d.decode(z).squeeze().numpy()
    plt.figure(figsize=(fig_size, fig_size))
    plt.imshow(canvas, cmap='gray', extent=[-2.5, 2.5, -2.5, 2.5])
    plt.xlabel("z₁"); plt.ylabel("z₂")
    plt.title('Decoding a 15 × 15 grid of the VAE\\'s 2-D latent space (MNIST)')
    plt.show()

plot_latent_grid(vae)`},
    { type:'figure', src:'assets/lessons/genai/charts/genai-w2-l4-1.webp', alt:'Chart: Decoding a 15 × 15 grid of the VAE’s 2-D latent space (MNIST)', caption:'What you should see when you run the code above.' },
  { type:'tip', body:`In practice, use t-SNE or UMAP to visualise high-dimensional VAE latent spaces (e.g., latent_dim=64) — they project to 2D while preserving cluster structure. Colour the points by class label to see whether the VAE has learned class-separable representations without any supervision.` },
    { type:'exercise', title:`Map the latent space by digit`, body:`Train a 2-D VAE for 3 epochs, encode 2,000 test digits to their means μ, and scatter them coloured by label. Which digits overlap — and do those pairs look alike?`, hint:`Start from the lesson's code above — the solution reuses the same building blocks. Compare your printed numbers with the solution's.`, solution:`import torch
import torch.nn as nn
import torch.nn.functional as F
import matplotlib.pyplot as plt
from torchvision import datasets, transforms
from torch.utils.data import DataLoader

torch.manual_seed(0)
tf = transforms.ToTensor()
loader = DataLoader(datasets.MNIST('./data', train=True, download=True, transform=tf), batch_size=128, shuffle=True)
test = datasets.MNIST('./data', train=False, download=True, transform=tf)

enc = nn.Sequential(nn.Flatten(), nn.Linear(784, 512), nn.ReLU())
mu_l, lv_l = nn.Linear(512, 2), nn.Linear(512, 2)
dec = nn.Sequential(nn.Linear(2, 512), nn.ReLU(), nn.Linear(512, 784), nn.Sigmoid())
params = [p for m in (enc, mu_l, lv_l, dec) for p in m.parameters()]
opt = torch.optim.Adam(params, lr=1e-3)
for epoch in range(3):
    for x, _ in loader:
        h = enc(x); mu, logvar = mu_l(h), lv_l(h)
        recon = dec(mu + torch.exp(0.5 * logvar) * torch.randn_like(mu))
        loss = F.binary_cross_entropy(recon, x.view(-1, 784), reduction='sum') - 0.5 * torch.sum(1 + logvar - mu.pow(2) - logvar.exp())
        opt.zero_grad(); loss.backward(); opt.step()

xs = torch.stack([test[i][0] for i in range(2000)]); ys = torch.tensor([test[i][1] for i in range(2000)])
with torch.no_grad():
    mu = mu_l(enc(xs))
for d in range(10):
    c = mu[ys == d].mean(0)
    print(f"digit {d}: centre ({c[0]:+.2f}, {c[1]:+.2f})")
plt.figure(figsize=(6, 5))
sc = plt.scatter(mu[:, 0], mu[:, 1], c=ys, cmap="tab10", s=4)
plt.colorbar(sc, label="digit"); plt.xlabel("μ₁"); plt.ylabel("μ₂"); plt.title("2,000 test digits in the VAE's latent space")
plt.show()` },
    { type:'mistakes', lang:`python`, items:[{ title:`Interpolating sampled z instead of means`, wrong:`z1 = vae.reparameterise(*vae.encode(x1))`, right:`mu1, _ = vae.encode(x1)`, why:`Use μ for deterministic encodings; a sampled z adds random jitter to every frame.` }, { title:`Decoding far outside the prior`, wrong:`grid = np.linspace(-10, 10, 15)`, right:`grid = np.linspace(-2.5, 2.5, 15)`, why:`The KL term keeps codes near N(0, I); far-away points were never trained and decode to noise.` }] },
    { type:'resources', items:[{ title:`Sampling Generative Networks`, url:`https://arxiv.org/abs/1609.04468`, kind:`Paper` }, { title:`PyTorch examples — VAE on MNIST`, url:`https://github.com/pytorch/examples/tree/main/vae`, kind:`Code` }] }
  ]};

L['genai-w2-l5'] = {
  colab: 'assets/notebooks/genai/week-2.ipynb', duration_mins: 20, sections: [
  { type:'text', body:`<h2>Conditional VAEs & VQ-VAE</h2><p>Standard VAEs generate from the full learned distribution. Conditional VAEs (CVAE) allow you to control what is generated. VQ-VAE replaces the continuous latent space with a discrete codebook — enabling crisp latent codes used as the foundation for modern image generation systems.</p>` },
  { type:'text', body:`<h3>Conditional VAE (CVAE)</h3><p>Feed the class label (or any conditioning signal) to both encoder and decoder. The encoder learns q(z|x, c), the decoder learns p(x|z, c). At generation time, specify c to control what class is generated, then sample z ~ N(0,I) for diversity within that class.</p>` },
  { type:'code', lang:'python', src:`import torch
import torch.nn as nn
import torch.nn.functional as F
import matplotlib.pyplot as plt
from torchvision import datasets, transforms
from torch.utils.data import DataLoader

class CVAE(nn.Module):
    def __init__(self, latent_dim=20, num_classes=10):
        super().__init__()
        # Condition: one-hot class label concatenated to the encoder AND decoder inputs
        self.enc_shared = nn.Sequential(nn.Linear(784 + num_classes, 512), nn.ReLU())
        self.enc_mu     = nn.Linear(512, latent_dim)
        self.enc_logvar = nn.Linear(512, latent_dim)
        self.decoder    = nn.Sequential(
            nn.Linear(latent_dim + num_classes, 512), nn.ReLU(),
            nn.Linear(512, 784), nn.Sigmoid()
        )
        self.num_classes = num_classes

    def decode(self, z, c):
        c_onehot = F.one_hot(c, self.num_classes).float()
        return self.decoder(torch.cat([z, c_onehot], dim=1)).view(-1, 1, 28, 28)

    def forward(self, x, c):
        c_onehot = F.one_hot(c, self.num_classes).float()
        h = self.enc_shared(torch.cat([x.view(-1, 784), c_onehot], dim=1))
        mu, logvar = self.enc_mu(h), self.enc_logvar(h)
        z = mu + torch.exp(0.5 * logvar) * torch.randn_like(mu)
        return self.decode(z, c), mu, logvar

torch.manual_seed(0)
loader = DataLoader(datasets.MNIST('./data', train=True, download=True, transform=transforms.ToTensor()),
                    batch_size=128, shuffle=True)
cvae = CVAE(latent_dim=4)   # a SMALL latent can't hold "which digit", so the decoder must use the label
opt = torch.optim.Adam(cvae.parameters(), lr=1e-3)
for epoch in range(10):                    # a conditional model needs a few more epochs to separate the classes
    total = 0
    for x, y in loader:                    # the labels are now used — as the condition
        recon, mu, logvar = cvae(x, y)
        loss = F.binary_cross_entropy(recon, x, reduction='sum') - 0.5 * torch.sum(1 + logvar - mu.pow(2) - logvar.exp())
        opt.zero_grad(); loss.backward(); opt.step(); total += loss.item()
    print(f"Epoch {epoch + 1}: loss per image {total / len(loader.dataset):.1f}")

# Generate: YOU choose the digit (c); random z supplies the handwriting style
cvae.eval()
with torch.no_grad():
    digits = torch.arange(10).repeat_interleave(6)          # six of each digit
    imgs = cvae.decode(torch.randn(60, 4), digits)
print("Generated", tuple(imgs.shape), "— six of each digit 0–9")
fig, axes = plt.subplots(6, 10, figsize=(9, 5.6))
for d in range(10):
    axes[0, d].set_title(str(d))
    for r in range(6):
        axes[r, d].imshow(imgs[d * 6 + r, 0], cmap="gray"); axes[r, d].axis("off")
plt.suptitle("Conditional VAE: each column asks for one digit"); plt.tight_layout(); plt.show()`, out: `Epoch 1: loss per image 163.1
Epoch 2: loss per image 132.3
Epoch 3: loss per image 128.0
Epoch 4: loss per image 125.7
Epoch 5: loss per image 124.1
Epoch 6: loss per image 122.9
Epoch 7: loss per image 122.0
Epoch 8: loss per image 121.1
Epoch 9: loss per image 120.5
Epoch 10: loss per image 119.9
Generated (60, 1, 28, 28) — six of each digit 0–9`},
    { type:'figure', src:'assets/lessons/genai/charts/genai-w2-l5-0.webp', alt:'Chart: 0 / 1 / 2 / 3 / 4 / 5 / 6 / 7 / 8 / 9', caption:'What you should see when you run the code above.' },
  { type:'text', body:`<h3>VQ-VAE — Vector Quantised VAE</h3><p>VQ-VAE (van den Oord et al. 2017) replaces the continuous latent distribution with a discrete codebook. The encoder outputs a continuous vector, which is then <em>snapped</em> to the nearest entry in a learned codebook of K embedding vectors. The decoder reconstructs from the quantised code.</p><p>Why discrete? Discrete codes are more interpretable, can be modelled with autoregressive models (like GPT), and avoid the blurriness that plagues continuous VAEs. VQ-VAE-2 (2019) showed that a hierarchy of codebooks plus an autoregressive prior over the codes could generate 256×256 ImageNet images and 1024×1024 faces competitive with the GANs of the time. Today, the VQ-VAE idea lives on in the "tokeniser" of image generation systems: DALL-E 1 predicted the tokens of a discrete VAE, and later autoregressive and masked image models (Parti, MaskGIT, Muse) predict VQGAN tokens.</p>` },
  { type:'tip', body:`Stable Diffusion's autoencoder is a continuous, KL-regularised VAE — not a VQ-VAE — but the idea is the same: compress a 512×512×3 image to a 64×64×4 latent (8× smaller on each side, 48× fewer numbers) before diffusion. This makes diffusion tractable on consumer GPUs by operating in the compressed latent space.` },
    { type:'exercise', title:`Dead codes in a codebook`, body:`Quantise 10,000 encoder vectors with a 512-entry codebook initialised (a) in one far-away corner and (b) from real encoder outputs. Count how many codes are ever used, then run a few k-means updates on (a). Do unused codes ever recover?`, hint:`Start from the lesson's code above — the solution reuses the same building blocks. Compare your printed numbers with the solution's.`, solution:`import torch

torch.manual_seed(0)
z_e = torch.randn(10000, 16)                          # stand-in encoder outputs

def used(codebook):
    return len(torch.cdist(z_e, codebook).argmin(1).unique())

corner = torch.rand(512, 16) * 0.01 + 3.0             # every code starts far from the data
from_data = z_e[torch.randperm(len(z_e))[:512]].clone()
print(f"codes used — corner init: {used(corner)}/512   data init: {used(from_data)}/512")

cb = corner.clone()
for _ in range(10):                                   # k-means / EMA-style updates move only the chosen codes
    idx = torch.cdist(z_e, cb).argmin(1)
    for k in idx.unique():
        cb[k] = z_e[idx == k].mean(0)
print(f"after 10 k-means updates of the corner init: {used(cb)}/512 — codes that are never chosen never move")` },
    { type:'mistakes', lang:`python`, items:[{ title:`Forgetting the straight-through estimator`, wrong:`z_q = codebook(idx)  # no gradient to the encoder`, right:`z_q = z_e + (z_q - z_e).detach()`, why:`argmin has no gradient; without the trick the encoder never learns.` }, { title:`Ignoring codebook usage`, wrong:`train and hope`, right:`log unique codes used per batch`, why:`Dead codes waste capacity; re-initialise them from encoder outputs or use EMA updates.` }] },
    { type:'resources', items:[{ title:`Neural Discrete Representation Learning (VQ-VAE)`, url:`https://arxiv.org/abs/1711.00937`, kind:`Paper` }, { title:`Generating Diverse High-Fidelity Images with VQ-VAE-2`, url:`https://arxiv.org/abs/1906.00446`, kind:`Paper` }] }
  ]};

L['genai-w2-quiz'] = { duration_mins: 10, sections: [
  { type:'text', body:`<h2>Module 2 Quiz</h2><p>Test your understanding of autoencoders, VAEs, and latent space properties.</p>` }
]};

/* ── MODULE 3: Generative Adversarial Networks ── */

L['genai-w3-l1'] = {
  colab: 'assets/notebooks/genai/week-3.ipynb', duration_mins: 20, sections: [
  { type:'text', body:`<h2>GAN Architecture — Generator vs Discriminator</h2><p>GANs (Goodfellow et al. 2014) introduced a completely different approach to generative modelling: instead of maximising likelihood, train two networks against each other. The result: dramatically sharper images than anything achievable with VAEs at the time.</p>` },
  { type:'text', body:`<h3>The Adversarial Game</h3><p>A GAN has two components trained simultaneously:</p><ul><li><strong>Generator G:</strong> Takes random noise z ~ p(z) and produces a fake sample G(z). Goal: make G(z) indistinguishable from real data.</li><li><strong>Discriminator D:</strong> Takes an input (real x or fake G(z)) and outputs a probability that it's real. Goal: correctly identify real vs fake.</li></ul><p>They play a minimax game: G tries to fool D; D tries to not be fooled. At equilibrium (Nash equilibrium), G produces samples from the true data distribution and D outputs 0.5 for everything (can't tell real from fake).</p>` },
  { type:'figure', src:`assets/lessons/genai/diagrams/gan-loop.svg`, alt:`Noise enters the generator, a fake digit and a real digit enter the discriminator, and the discriminator's gradient flows back to the generator`, caption:`Two networks, one game: D learns to tell real from fake, G learns from D's gradient.` },
    { type:'code', lang:'python', src:`import torch
import torch.nn as nn
import torch.optim as optim

# Simple GAN on MNIST
class Generator(nn.Module):
    def __init__(self, z_dim=100, img_dim=784):
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(z_dim, 256), nn.LeakyReLU(0.2),
            nn.Linear(256, 512),   nn.LeakyReLU(0.2),
            nn.Linear(512, img_dim), nn.Tanh()  # output in [-1, 1]
        )
    def forward(self, z): return self.net(z)

class Discriminator(nn.Module):
    def __init__(self, img_dim=784):
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(img_dim, 512), nn.LeakyReLU(0.2), nn.Dropout(0.3),
            nn.Linear(512, 256),     nn.LeakyReLU(0.2), nn.Dropout(0.3),
            nn.Linear(256, 1),       nn.Sigmoid()        # probability that the input is real
        )
    def forward(self, x): return self.net(x)

torch.manual_seed(0)
G = Generator(z_dim=100)
D = Discriminator()
g_opt = optim.Adam(G.parameters(), lr=2e-4, betas=(0.5, 0.999))
d_opt = optim.Adam(D.parameters(), lr=2e-4, betas=(0.5, 0.999))
criterion = nn.BCELoss()

z = torch.randn(16, 100)
fake = G(z)
print("G(z):", tuple(fake.shape), f"— values in [{fake.min():.2f}, {fake.max():.2f}]")
print("D(G(z)):", tuple(D(fake).shape), "— one 'probability real' per image")
print(f"Parameters — G: {sum(p.numel() for p in G.parameters()):,}   D: {sum(p.numel() for p in D.parameters()):,}")`, out: `G(z): (16, 784) — values in [-0.39, 0.37]
D(G(z)): (16, 1) — one 'probability real' per image
Parameters — G: 559,632   D: 533,505`},
  { type:'text', body:`<h3>Why LeakyReLU in the Discriminator?</h3><p>Standard ReLU kills all negative activations. In the discriminator, this can prevent gradients from flowing to the generator for certain inputs. LeakyReLU (slope 0.2 for negative inputs) maintains a small gradient everywhere, stabilising training. The generator usually uses ReLU (or LeakyReLU) in its hidden layers and Tanh at the output.</p>` },
  { type:'tip', body:`The betas=(0.5, 0.999) for Adam in GAN training are a well-established empirical finding from DCGAN. The default β₁=0.9 makes the optimizer too "momentum-heavy" and causes training instability. β₁=0.5 makes it more reactive to recent gradients, which helps during the adversarial back-and-forth.` },
    { type:'exercise', title:`The optimal discriminator, numerically`, body:`For a fixed generator the best discriminator is D*(x) = p_data(x) / (p_data(x) + p_g(x)). On a grid, compute D* and the value V(D*, G) for p_data = N(0, 1) and p_g = N(shift, 1). Check that V = 2·JS − log 4.`, hint:`Start from the lesson's code above — the solution reuses the same building blocks. Compare your printed numbers with the solution's.`, solution:`import numpy as np
from scipy.stats import norm

x = np.linspace(-10, 12, 44001)
dx = x[1] - x[0]
p_data = norm.pdf(x, 0, 1)
for shift in (0.0, 1.0, 3.0):
    p_g = norm.pdf(x, shift, 1)
    D = p_data / (p_data + p_g)                       # the best possible discriminator
    V = (p_data * np.log(D) + p_g * np.log(1 - D)).sum() * dx
    m = (p_data + p_g) / 2
    js = 0.5 * (p_data * np.log(p_data / m)).sum() * dx + 0.5 * (p_g * np.log(p_g / m)).sum() * dx
    print(f"generator mean {shift}: D*(0) = {D[np.argmin(abs(x))]:.2f}   V(D*, G) = {V:.3f}   2·JS − log 4 = {2 * js - np.log(4):.3f}")
print("When the generator is perfect (shift 0), D* = 0.5 everywhere and V reaches its minimum −log 4 ≈ −1.386.")` },
    { type:'mistakes', lang:`python`, items:[{ title:`Not detaching fakes for the D step`, wrong:`d_loss = bce(D(G(z)), zeros)`, right:`d_loss = bce(D(G(z).detach()), zeros)`, why:`Without detach, the discriminator step also pushes gradients (and updates) into the generator.` }, { title:`Mismatched data and generator ranges`, wrong:`pixels in [0, 1], G ends in Tanh`, right:`Normalize((0.5,), (0.5,)) to [-1, 1]`, why:`D can tell real from fake by the value range alone.` }] },
    { type:'resources', items:[{ title:`Generative Adversarial Networks (Goodfellow et al.)`, url:`https://arxiv.org/abs/1406.2661`, kind:`Paper` }, { title:`PyTorch — DCGAN tutorial`, url:`https://docs.pytorch.org/tutorials/beginner/dcgan_faces_tutorial.html`, kind:`Tutorial` }] }
  ]};

L['genai-w3-l2'] = {
  colab: 'assets/notebooks/genai/week-3.ipynb', duration_mins: 20, sections: [
  { type:'text', body:`<h2>GAN Loss Functions & Training Dynamics</h2><p>The loss functions define the adversarial game and are the most important design choice in GAN training. Different loss formulations lead to dramatically different training stability.</p>` },
  { type:'text', body:`<h3>Original Minimax Loss</h3><p>The original GAN objective:</p><pre><code>min_G max_D  𝔼[log D(x)] + 𝔼[log(1 − D(G(z)))]</code></pre><p>D maximises: correctly classifying real (log D(x) → 0) and fake (log(1−D(G(z))) → 0). G minimises: making D output high probability for fakes (log(1−D(G(z))) → −∞).</p><p><strong>The saturation problem:</strong> Early in training, D easily rejects fake samples (D(G(z)) ≈ 0). The generator's gradient ∂/∂G log(1−D(G(z))) vanishes near D(G(z))=0 — exactly when the generator needs the strongest learning signal. This is the vanishing gradient problem specific to GAN training.</p>` },
  { type:'code', lang:'python', src:`import torch
import torch.nn as nn
import matplotlib.pyplot as plt
from torchvision import datasets, transforms
from torch.utils.data import DataLoader

# The same networks as Lesson 1
G = nn.Sequential(nn.Linear(100, 256), nn.LeakyReLU(0.2), nn.Linear(256, 512), nn.LeakyReLU(0.2),
                  nn.Linear(512, 784), nn.Tanh())
D = nn.Sequential(nn.Linear(784, 512), nn.LeakyReLU(0.2), nn.Dropout(0.3),
                  nn.Linear(512, 256), nn.LeakyReLU(0.2), nn.Dropout(0.3), nn.Linear(256, 1), nn.Sigmoid())
criterion = nn.BCELoss()

def train_one_epoch(G, D, loader, g_opt, d_opt, z_dim=100, device='cpu'):
    G.train(); D.train()
    d_real_avg = d_fake_avg = 0
    for real_imgs, _ in loader:
        real_imgs = real_imgs.view(-1, 784).to(device)
        batch_size = real_imgs.size(0)
        real_labels = torch.ones(batch_size, 1, device=device)
        fake_labels = torch.zeros(batch_size, 1, device=device)

        # ── Train Discriminator ──
        z = torch.randn(batch_size, z_dim, device=device)
        fake_imgs = G(z).detach()  # detach: don't update G here
        d_real = D(real_imgs)
        d_fake = D(fake_imgs)
        d_loss = criterion(d_real, real_labels) + criterion(d_fake, fake_labels)
        d_opt.zero_grad(); d_loss.backward(); d_opt.step()

        # ── Train Generator (non-saturating) ──
        z = torch.randn(batch_size, z_dim, device=device)
        d_fake_for_g = D(G(z))
        # Non-saturating: G tries to make D output 1 ("real") for its fakes
        g_loss = criterion(d_fake_for_g, real_labels)
        g_opt.zero_grad(); g_loss.backward(); g_opt.step()

        d_real_avg += d_real.mean().item(); d_fake_avg += d_fake.mean().item()
    return d_real_avg / len(loader), d_fake_avg / len(loader)

torch.manual_seed(0)
transform = transforms.Compose([transforms.ToTensor(), transforms.Normalize((0.5,), (0.5,))])  # pixels → [-1, 1] to match Tanh
loader = DataLoader(datasets.MNIST('./data', train=True, download=True, transform=transform), batch_size=128, shuffle=True)
g_opt = torch.optim.Adam(G.parameters(), lr=2e-4, betas=(0.5, 0.999))
d_opt = torch.optim.Adam(D.parameters(), lr=2e-4, betas=(0.5, 0.999))

history = []
for epoch in range(15):
    d_real, d_fake = train_one_epoch(G, D, loader, g_opt, d_opt)
    history.append((d_real, d_fake))
    if epoch in (0, 4, 9, 14):
        print(f"Epoch {epoch + 1:>2}: mean D(real) = {d_real:.2f}   mean D(fake) = {d_fake:.2f}")

G.eval()
with torch.no_grad():
    samples = G(torch.randn(64, 100)).view(8, 8, 28, 28).permute(0, 2, 1, 3).reshape(224, 224)
fig, axes = plt.subplots(1, 2, figsize=(11, 4.4))
axes[0].plot(range(1, 16), [h[0] for h in history], "o-", label="D(real)")
axes[0].plot(range(1, 16), [h[1] for h in history], "s-", label="D(fake)")
axes[0].axhline(0.5, ls="--", c="grey", lw=1)
axes[0].set_xlabel("epoch"); axes[0].set_ylabel("mean D output"); axes[0].legend()
axes[0].set_title("The discriminator's view during training")
axes[1].imshow(samples, cmap="gray"); axes[1].axis("off"); axes[1].set_title("64 samples after 15 epochs")
plt.tight_layout(); plt.show()`, out: `Epoch  1: mean D(real) = 0.78   mean D(fake) = 0.42
Epoch  5: mean D(real) = 0.83   mean D(fake) = 0.17
Epoch 10: mean D(real) = 0.78   mean D(fake) = 0.22
Epoch 15: mean D(real) = 0.72   mean D(fake) = 0.28`},
    { type:'figure', src:'assets/lessons/genai/charts/genai-w3-l2-0.webp', alt:'Chart: The discriminator’s view during training / 64 samples after 15 epochs', caption:'What you should see when you run the code above.' },
  { type:'text', body:`<h3>Non-Saturating Generator Loss</h3><p>Instead of minimising log(1−D(G(z))), the generator maximises log(D(G(z))). Mathematically equivalent at the optimum, but provides much stronger gradients early in training when D(G(z)) is near 0. This is the standard choice in almost all practical GAN implementations.</p><h3>Training Balance</h3><p>GAN training is notoriously sensitive. Rules of thumb:</p><ul><li>Train D for k=1 steps per G step (k>1 can help if G is far ahead of D)</li><li>Monitor D(real) ≈ 0.7-0.8 and D(fake) ≈ 0.2-0.3 — if D(real) → 1 and D(fake) → 0, discriminator is winning; reduce its LR</li><li>If G and D losses collapse to the same value early, training likely has diverged</li></ul>` },
  { type:'tip', body:`Label smoothing in the discriminator (use 0.9 instead of 1.0 for real labels) prevents D from becoming overconfident and provides softer gradients for G. Instance noise (adding small Gaussian noise to both real and fake images fed to D) also stabilises early training.` },
    { type:'exercise', title:`Measure the saturation problem`, body:`Take discriminator logits from −8 to 2 for fake images. With autograd, compare the gradient of the saturating loss log(1 − D) with the non-saturating loss −log D. Which one is useful when D easily spots fakes?`, hint:`Start from the lesson's code above — the solution reuses the same building blocks. Compare your printed numbers with the solution's.`, solution:`import torch

logits = torch.tensor([-8.0, -4.0, -2.0, 0.0, 2.0], requires_grad=True)     # D's raw scores for fake images
D = torch.sigmoid(logits)
g_sat, = torch.autograd.grad(torch.log(1 - D).sum(), logits)                  # G minimises log(1 − D(G(z)))
g_ns, = torch.autograd.grad((-torch.log(torch.sigmoid(logits))).sum(), logits)  # G minimises −log D(G(z))
for d, a, b in zip(D.detach(), g_sat, g_ns):
    print(f"D(G(z)) = {d:.4f}:  saturating gradient {a:+.4f}   non-saturating gradient {b:+.4f}")
print("Early in training D(G(z)) ≈ 0: the saturating gradient is almost zero, the non-saturating one is about −1.")` },
    { type:'mistakes', lang:`python`, items:[{ title:`Using the saturating generator loss`, wrong:`g_loss = torch.log(1 - D(G(z))).mean()`, right:`g_loss = bce(D(G(z)), ones)`, why:`The saturating loss has almost no gradient exactly when D is winning — early in training.` }, { title:`Reading GAN losses like a classifier's`, wrong:`G loss went up, training is failing`, right:`watch D(real), D(fake) and samples`, why:`In an adversarial game both losses can rise while samples improve.` }] },
    { type:'resources', items:[{ title:`Improved Techniques for Training GANs`, url:`https://arxiv.org/abs/1606.03498`, kind:`Paper`, note:`minibatch discrimination, label smoothing, IS` }, { title:`ganhacks — practical tips`, url:`https://github.com/soumith/ganhacks`, kind:`Code` }] }
  ]};

L['genai-w3-l3'] = {
  colab: 'assets/notebooks/genai/week-3.ipynb', duration_mins: 20, sections: [
  { type:'text', body:`<h2>DCGAN — Deep Convolutional GAN</h2><p>DCGAN (Radford et al. 2015) was the first paper to make GAN training reliably stable for image generation, by establishing a set of architectural guidelines that have become standard practice.</p>` },
  { type:'text', body:`<h3>DCGAN Architectural Guidelines</h3><ul><li><strong>No pooling layers:</strong> Use strided convolutions in D (downsampling) and transposed convolutions in G (upsampling). Pooling discards spatial information; learned downsampling preserves it.</li><li><strong>Batch normalisation everywhere except:</strong> the output layer of G and the input layer of D — the DCGAN authors found that batch-norm on those two layers made samples oscillate and training unstable</li><li><strong>ReLU in G, LeakyReLU in D</strong></li><li><strong>Tanh output in G</strong> (produces values in [-1,1], matching data normalised to this range)</li><li><strong>No fully connected layers</strong> in the deep parts of G and D — all convolutions</li></ul>` },
  { type:'figure', src:`assets/lessons/genai/diagrams/dcgan-generator.svg`, alt:`A 100-dimensional noise vector grows through 4×4, 8×8, 16×16 and 32×32 feature maps to a 64×64 RGB image`, caption:`Transposed convolutions double the resolution and halve the channels at each step.` },
    { type:'code', lang:'python', src:`import torch
import torch.nn as nn

class DCGANGenerator(nn.Module):
    def __init__(self, z_dim=100, ngf=64):
        super().__init__()
        self.z_dim = z_dim
        self.net = nn.Sequential(
            # Input: z_dim × 1 × 1
            nn.ConvTranspose2d(z_dim, ngf*8, 4, 1, 0, bias=False),
            nn.BatchNorm2d(ngf*8), nn.ReLU(True),           # → 512 × 4 × 4
            nn.ConvTranspose2d(ngf*8, ngf*4, 4, 2, 1, bias=False),
            nn.BatchNorm2d(ngf*4), nn.ReLU(True),           # → 256 × 8 × 8
            nn.ConvTranspose2d(ngf*4, ngf*2, 4, 2, 1, bias=False),
            nn.BatchNorm2d(ngf*2), nn.ReLU(True),           # → 128 × 16 × 16
            nn.ConvTranspose2d(ngf*2, ngf,   4, 2, 1, bias=False),
            nn.BatchNorm2d(ngf),   nn.ReLU(True),           # → 64 × 32 × 32
            nn.ConvTranspose2d(ngf, 3,       4, 2, 1, bias=False),
            nn.Tanh()                                        # → 3 × 64 × 64 (no batch-norm on the output)
        )
    def forward(self, z): return self.net(z.view(-1, self.z_dim, 1, 1))

class DCGANDiscriminator(nn.Module):
    def __init__(self, ndf=64):
        super().__init__()
        self.net = nn.Sequential(
            # Input: 3 × 64 × 64 — no batch-norm on the input layer
            nn.Conv2d(3, ndf,   4, 2, 1, bias=False), nn.LeakyReLU(0.2, True),
            nn.Conv2d(ndf, ndf*2, 4, 2, 1, bias=False), nn.BatchNorm2d(ndf*2), nn.LeakyReLU(0.2, True),
            nn.Conv2d(ndf*2, ndf*4, 4, 2, 1, bias=False), nn.BatchNorm2d(ndf*4), nn.LeakyReLU(0.2, True),
            nn.Conv2d(ndf*4, ndf*8, 4, 2, 1, bias=False), nn.BatchNorm2d(ndf*8), nn.LeakyReLU(0.2, True),
            nn.Conv2d(ndf*8, 1, 4, 1, 0, bias=False), nn.Sigmoid()  # → 1 × 1 × 1
        )
    def forward(self, x): return self.net(x).view(-1, 1)

def weights_init(m):
    """DCGAN initialisation: conv weights ~ N(0, 0.02); batch-norm scale ~ N(1, 0.02), shift 0."""
    if isinstance(m, (nn.Conv2d, nn.ConvTranspose2d)):
        nn.init.normal_(m.weight, 0.0, 0.02)
    elif isinstance(m, nn.BatchNorm2d):
        nn.init.normal_(m.weight, 1.0, 0.02); nn.init.zeros_(m.bias)

torch.manual_seed(0)
G, D = DCGANGenerator(), DCGANDiscriminator()
G.apply(weights_init); D.apply(weights_init)
fake = G(torch.randn(4, 100))
print("Generator output:    ", tuple(fake.shape))
print("Discriminator output:", tuple(D(fake).shape))
print(f"Parameters — G: {sum(p.numel() for p in G.parameters()) / 1e6:.1f}M   D: {sum(p.numel() for p in D.parameters()) / 1e6:.1f}M")`, out: `Generator output:     (4, 3, 64, 64)
Discriminator output: (4, 1)
Parameters — G: 3.6M   D: 2.8M`},
  { type:'text', body:`<h3>Generating 64×64 Images</h3><p>DCGAN could generate convincing 64×64 bedroom images (LSUN dataset), faces (CelebA), and CIFAR-10 images that were visibly sharper than anything VAEs produced at the time (FID itself was only introduced in 2017). It established the visual benchmark that subsequent GAN work would try to surpass.</p>` },
  { type:'tip', body:`Initialise DCGAN weights from N(0, 0.02) for all conv and transposed-conv layers. The 0.02 standard deviation is critical — too large and early activations saturate; too small and training is slow. BatchNorm scales (gamma) start from N(1, 0.02) and shifts (beta) at 0 — the <code>weights_init</code> function above, applied with <code>G.apply(weights_init)</code>.` },
    { type:'exercise', title:`Design a DCGAN generator for 32×32`, body:`Output size of ConvTranspose2d = (in − 1)·stride − 2·padding + kernel. Work out the sizes first, then build the network for CIFAR-sized 32×32×3 images and check with a forward pass.`, hint:`Start from the lesson's code above — the solution reuses the same building blocks. Compare your printed numbers with the solution's.`, solution:`import torch
import torch.nn as nn

def convT_out(size, k, s, p):
    return (size - 1) * s - 2 * p + k

size = 1
for k, s, p in [(4, 1, 0), (4, 2, 1), (4, 2, 1), (4, 2, 1)]:
    size = convT_out(size, k, s, p)
    print("→", size)

def up(i, o, k=4, s=2, p=1):
    return [nn.ConvTranspose2d(i, o, k, s, p, bias=False), nn.BatchNorm2d(o), nn.ReLU(True)]

G = nn.Sequential(*up(100, 256, 4, 1, 0), *up(256, 128), *up(128, 64),
                  nn.ConvTranspose2d(64, 3, 4, 2, 1, bias=False), nn.Tanh())
out = G(torch.randn(2, 100, 1, 1))
print("output:", tuple(out.shape), f"— {sum(p.numel() for p in G.parameters()) / 1e6:.2f}M parameters")` },
    { type:'mistakes', lang:`python`, items:[{ title:`Batch-norm on G's output or D's input`, wrong:`BatchNorm2d after the final ConvTranspose2d`, right:`Tanh output, no batch-norm on those layers`, why:`The DCGAN paper found batch-norm there made samples oscillate and training unstable.` }, { title:`Default initialisation`, wrong:`use PyTorch's default init`, right:`G.apply(weights_init)  # N(0, 0.02)`, why:`DCGAN's recipe assumes small initial weights; defaults can saturate early activations.` }] },
    { type:'resources', items:[{ title:`Unsupervised Representation Learning with DCGANs`, url:`https://arxiv.org/abs/1511.06434`, kind:`Paper` }, { title:`Deconvolution and Checkerboard Artifacts (Distill)`, url:`https://distill.pub/2016/deconv-checkerboard/`, kind:`Article` }] }
  ]};

L['genai-w3-l4'] = {
  colab: 'assets/notebooks/genai/week-3.ipynb', duration_mins: 20, sections: [
  { type:'text', body:`<h2>Wasserstein GAN — Better Gradients with Earth Mover Distance</h2><p>Standard GAN training is notoriously unstable. WGAN (Arjovsky et al. 2017) provides a principled fix by replacing the JS divergence with the Wasserstein-1 (Earth Mover) distance, which provides meaningful gradients even when the real and generated distributions don't overlap.</p>` },
  { type:'text', body:`<h3>The Problem with JS Divergence</h3><p>The original GAN minimises the Jensen-Shannon (JS) divergence between real and generated distributions. When the two distributions have disjoint support (no overlapping regions) — which is common early in training — the JS divergence is constant (log 2) everywhere. This means the gradient vanishes: the generator receives no learning signal about which direction to move. This causes training to collapse or oscillate.</p>` },
  { type:'text', body:`<h3>Wasserstein Distance</h3><p>The Wasserstein-1 distance (W₁) measures the "minimum work" needed to transform one distribution into another — the Earth Mover distance. Unlike JS divergence, W₁ provides a continuous, meaningful signal even for disjoint distributions. WGAN replaces the discriminator with a <strong>critic</strong> (no sigmoid output) and trains it to maximise:</p><pre><code>W₁ ≈ 𝔼[critic(x_real)] − 𝔼[critic(G(z))]</code></pre><p>The critic must be 1-Lipschitz (constrained to not vary too rapidly). Original WGAN achieves this by clipping weights to [-0.01, 0.01] — crude but effective. WGAN-GP (Gulrajani et al. 2017) improves this with a gradient penalty instead.</p>` },
  { type:'code', lang:'python', src:`import torch
import torch.nn as nn
import numpy as np
import matplotlib.pyplot as plt

def gradient_penalty(critic, real, fake, lambda_gp=10):
    """WGAN-GP: push the critic's gradient norm towards 1 on points between real and fake."""
    alpha = torch.rand(real.size(0), *[1] * (real.dim() - 1), device=real.device)  # one α per sample
    x_hat = (alpha * real + (1 - alpha) * fake).requires_grad_(True)
    grads = torch.autograd.grad(critic(x_hat).sum(), x_hat, create_graph=True)[0]
    grad_norm = grads.flatten(1).norm(2, dim=1)   # one norm per SAMPLE — flatten C×H×W first
    return lambda_gp * ((grad_norm - 1) ** 2).mean()

def train_wgan_gp_step(G, critic, real, g_opt, c_opt, z_dim=100, n_critic=5):
    # Train the critic n_critic times per generator step
    for _ in range(n_critic):
        fake = G(torch.randn(real.size(0), z_dim)).detach()
        c_loss = critic(fake).mean() - critic(real).mean() + gradient_penalty(critic, real, fake)
        c_opt.zero_grad(); c_loss.backward(); c_opt.step()
    # Train the generator once
    g_loss = -critic(G(torch.randn(real.size(0), z_dim))).mean()
    g_opt.zero_grad(); g_loss.backward(); g_opt.step()
    return g_loss.item(), c_loss.item()

# A quick run on 2-D points: real data is a blob centred at (3, 3)
torch.manual_seed(0)
G = nn.Sequential(nn.Linear(8, 64), nn.ReLU(), nn.Linear(64, 2))
critic = nn.Sequential(nn.Linear(2, 64), nn.LeakyReLU(0.2), nn.Linear(64, 64), nn.LeakyReLU(0.2), nn.Linear(64, 1))  # no sigmoid, no batch-norm
g_opt = torch.optim.Adam(G.parameters(), lr=1e-4, betas=(0.0, 0.9))
c_opt = torch.optim.Adam(critic.parameters(), lr=1e-4, betas=(0.0, 0.9))
for step in range(1501):
    real = torch.randn(256, 2) * 0.5 + 3
    g_loss, c_loss = train_wgan_gp_step(G, critic, real, g_opt, c_opt, z_dim=8)
    if step % 500 == 0:
        with torch.no_grad():
            centre = G(torch.randn(2000, 8)).mean(0)
        print(f"step {step:>4}: critic loss {c_loss:6.2f}   generated centre ({centre[0]:.2f}, {centre[1]:.2f})")

# Why Wasserstein? Two point masses at distance θ (the WGAN paper's example)
theta = np.linspace(-1, 1, 401)
plt.figure(figsize=(7.5, 3.6))
plt.plot(theta, np.where(np.abs(theta) < 1e-9, 0, np.log(2)), label="Jensen–Shannon: flat log 2 — no gradient")
plt.plot(theta, np.abs(theta), label="Wasserstein-1 = |θ| — always points the way")
plt.xlabel("θ (distance between the two distributions)"); plt.ylabel("divergence")
plt.title("Distributions that don't overlap"); plt.legend(); plt.show()`, out: `step    0: critic loss   7.97   generated centre (0.00, 0.04)
step  500: critic loss  -3.15   generated centre (1.09, 0.83)
step 1000: critic loss  -1.13   generated centre (2.40, 2.10)
step 1500: critic loss  -0.33   generated centre (3.73, 3.77)`},
    { type:'figure', src:'assets/lessons/genai/charts/genai-w3-l4-0.webp', alt:'Chart: Distributions that don’t overlap', caption:'What you should see when you run the code above.' },
  { type:'tip', body:`The original WGAN (weight clipping) used RMSprop for the critic, because momentum-based optimisers became unstable with clipped weights. WGAN-GP removes the clipping and goes back to Adam — the paper uses lr=1e-4 and betas=(0, 0.9). Also remove BatchNorm from the critic: the gradient penalty is computed per sample, and batch-norm makes each output depend on the whole batch, which breaks that. The paper recommends LayerNorm instead.` },
    { type:'exercise', title:`What weight clipping does to a critic`, body:`Train a small 2-D critic with the original WGAN recipe (RMSprop, clip every weight to ±0.01) on real = N((3,3), I) vs fake = N(0, I). Afterwards, what share of the weights sit at the clipping boundary, and how does the critic's W₁ estimate compare with the true value √18 ≈ 4.24?`, hint:`Start from the lesson's code above — the solution reuses the same building blocks. Compare your printed numbers with the solution's.`, solution:`import torch
import torch.nn as nn

torch.manual_seed(0)
critic = nn.Sequential(nn.Linear(2, 64), nn.ReLU(), nn.Linear(64, 64), nn.ReLU(), nn.Linear(64, 1))
opt = torch.optim.RMSprop(critic.parameters(), lr=5e-4)
c = 0.01
for step in range(2000):
    real, fake = torch.randn(256, 2) + 3, torch.randn(256, 2)
    loss = critic(fake).mean() - critic(real).mean()
    opt.zero_grad(); loss.backward(); opt.step()
    for p in critic.parameters():
        p.data.clamp_(-c, c)                          # the original WGAN's Lipschitz "fix"

weights = torch.cat([p.data.flatten() for p in critic.parameters() if p.dim() > 1])
print(f"share of weights pinned at ±{c}: {(weights.abs() > 0.99 * c).float().mean():.0%}")
print(f"critic's W₁ estimate: {-loss.item():.4f}   (true W₁ = {18 ** 0.5:.2f})")
print("Clipping pushes weights to the boundary and shrinks the critic to a tiny scale — WGAN-GP's penalty avoids both.")` },
    { type:'mistakes', lang:`python`, items:[{ title:`Gradient-penalty norm over the wrong axis`, wrong:`grads.norm(2, dim=1)  # on [B, C, H, W]`, right:`grads.flatten(1).norm(2, dim=1)`, why:`The penalty needs one norm per sample; dim=1 only covers the channels.` }, { title:`Sigmoid or batch-norm in the critic`, wrong:`critic ends with nn.Sigmoid()`, right:`plain linear output, LayerNorm if needed`, why:`The critic outputs an unbounded score, and batch-norm breaks the per-sample gradient penalty.` }] },
    { type:'resources', items:[{ title:`Wasserstein GAN`, url:`https://arxiv.org/abs/1701.07875`, kind:`Paper` }, { title:`Improved Training of Wasserstein GANs (WGAN-GP)`, url:`https://arxiv.org/abs/1704.00028`, kind:`Paper` }] }
  ]};

L['genai-w3-l5'] = {
  colab: 'assets/notebooks/genai/week-3.ipynb', duration_mins: 18, sections: [
  { type:'text', body:`<h2>GAN Failure Modes & Remedies</h2><p>GAN training is a two-player game seeking a Nash equilibrium — but in practice, gradient descent dynamics don't guarantee convergence to it. Understanding the failure modes lets you diagnose and fix them quickly.</p>` },
  { type:'figure', src:`assets/lessons/genai/diagrams/gan-diagnosis.svg`, alt:`Four rows of GAN symptoms with their diagnosis and remedies`, caption:`Read the discriminator's outputs and the samples together — the losses alone can look healthy.` },
    { type:'text', body:`<h3>Mode Collapse</h3><p>The generator learns to produce only a small subset of the possible outputs — all generated images look similar, ignoring large parts of the data distribution. Example: a GAN trained on MNIST generates only "1"s and "7"s because those are the easiest to fool D with. Diagnosis: loss curves look healthy but generated samples are repetitive.</p><p><strong>Remedies:</strong></p><ul><li><strong>Minibatch discrimination:</strong> D receives statistics about the full batch (how similar the current sample is to other samples in the batch). Makes it harder to collapse — D detects low diversity.</li><li><strong>WGAN-GP:</strong> Principled loss that reduces mode collapse by design.</li><li><strong>Mode seeking regularisation:</strong> Penalise G for producing similar outputs for different z inputs.</li></ul>` },
  { type:'text', body:`<h3>Training Instability — Oscillation & Divergence</h3><p>GAN losses oscillate or diverge without converging. G and D losses cycle without decreasing. Diagnosis: loss curves that spike repeatedly or show no improvement after many epochs.</p><p><strong>Remedies:</strong></p><ul><li><strong>Gradient clipping:</strong> Limit the magnitude of gradients to prevent explosive updates</li><li><strong>Lower learning rate for D:</strong> A too-powerful D gives G no gradient to learn from</li><li><strong>Spectral normalisation:</strong> Constrain weight matrices so the critic's Lipschitz constant is bounded — smooths the training landscape (used in SN-GAN)</li><li><strong>Two-timescale update rule (TTUR):</strong> Different learning rates for G and D (e.g., 4e-4 for D, 1e-4 for G)</li></ul>` },
  { type:'text', body:`Train a DCGAN on MNIST (28×28, one channel). Three epochs are enough on a laptop CPU; 20+ epochs on a Colab GPU give cleaner digits. Then: (1) show a 4×4 grid of samples; (2) plot the generator and discriminator losses over training; (3) train a small digit classifier and use it to count which digits your generator draws in 1,000 samples — are all ten represented? (FID needs an ImageNet Inception network and 10,000+ images, which is overkill for MNIST; a class-coverage check answers the mode-collapse question directly.)` },
  { type:'exercise', title:`Train a DCGAN on MNIST and audit it for mode collapse`, body:`<p>Implement and train a DCGAN on the MNIST dataset for 50 epochs. At the end of training:</p><ol><li>Generate a 4×4 grid of random samples and display them</li><li>Calculate the FID score on 10,000 generated vs 10,000 real images</li><li>Plot the generator and discriminator loss curves over training</li><li>Identify whether you see any mode collapse (hint: do you see all 10 digits represented?)</li></ol>`, hint:`For 28×28 use three layers: 7×7 → 14×14 → 28×28 (the first ConvTranspose2d has kernel 7, stride 1). Normalise images to [-1, 1] to match Tanh, use the non-saturating generator loss, Adam with lr=2e-4 and betas=(0.5, 0.999), and no batch-norm on the discriminator's first layer.`, solution:`import torch
import torch.nn as nn
import matplotlib.pyplot as plt
from torchvision import datasets, transforms
from torch.utils.data import DataLoader

torch.manual_seed(0)
tf = transforms.Compose([transforms.ToTensor(), transforms.Normalize((0.5,), (0.5,))])
loader = DataLoader(datasets.MNIST('./data', train=True, download=True, transform=tf), batch_size=128, shuffle=True)

# 1. A 1-channel DCGAN for 28×28 images (7 → 14 → 28)
G = nn.Sequential(nn.ConvTranspose2d(100, 128, 7, 1, 0, bias=False), nn.BatchNorm2d(128), nn.ReLU(True),
                  nn.ConvTranspose2d(128, 64, 4, 2, 1, bias=False), nn.BatchNorm2d(64), nn.ReLU(True),
                  nn.ConvTranspose2d(64, 1, 4, 2, 1, bias=False), nn.Tanh())
D = nn.Sequential(nn.Conv2d(1, 64, 4, 2, 1), nn.LeakyReLU(0.2, True),          # no batch-norm on D's input layer
                  nn.Conv2d(64, 128, 4, 2, 1, bias=False), nn.BatchNorm2d(128), nn.LeakyReLU(0.2, True),
                  nn.Conv2d(128, 1, 7, 1, 0), nn.Flatten(), nn.Sigmoid())
for m in list(G.modules()) + list(D.modules()):
    if isinstance(m, (nn.Conv2d, nn.ConvTranspose2d)):
        nn.init.normal_(m.weight, 0.0, 0.02)
bce = nn.BCELoss()
g_opt = torch.optim.Adam(G.parameters(), lr=2e-4, betas=(0.5, 0.999))
d_opt = torch.optim.Adam(D.parameters(), lr=2e-4, betas=(0.5, 0.999))

g_hist, d_hist = [], []
for epoch in range(3):
    for i, (x, _) in enumerate(loader):
        b = x.size(0)
        ones, zeros = torch.ones(b, 1), torch.zeros(b, 1)
        fake = G(torch.randn(b, 100, 1, 1))
        d_loss = bce(D(x), ones) + bce(D(fake.detach()), zeros)
        d_opt.zero_grad(); d_loss.backward(); d_opt.step()
        g_loss = bce(D(fake), ones)                           # non-saturating generator loss
        g_opt.zero_grad(); g_loss.backward(); g_opt.step()
        if i % 50 == 0:
            g_hist.append(g_loss.item()); d_hist.append(d_loss.item())
    print(f"epoch {epoch + 1}: D loss {d_loss.item():.2f}   G loss {g_loss.item():.2f}")

# 2. A quick digit classifier to audit what the generator draws
clf = nn.Sequential(nn.Conv2d(1, 32, 3, 1, 1), nn.ReLU(), nn.MaxPool2d(2),
                    nn.Conv2d(32, 64, 3, 1, 1), nn.ReLU(), nn.MaxPool2d(2), nn.Flatten(), nn.Linear(64 * 7 * 7, 10))
c_opt = torch.optim.Adam(clf.parameters(), lr=1e-3)
for x, y in loader:                                           # one epoch is plenty
    loss = nn.functional.cross_entropy(clf(x), y)
    c_opt.zero_grad(); loss.backward(); c_opt.step()

test = datasets.MNIST('./data', train=False, download=True, transform=tf)
xt, yt = next(iter(DataLoader(test, batch_size=2000)))
G.eval(); clf.eval()
with torch.no_grad():
    print(f"classifier accuracy on real test digits: {(clf(xt).argmax(1) == yt).float().mean():.1%}")
    samples = G(torch.randn(1000, 100, 1, 1))
    counts = torch.bincount(clf(samples).argmax(1), minlength=10)
print("generated digits per class 0–9:", counts.tolist())
print("Possible mode collapse: some digits are rare" if counts.min() < 30 else "All ten digits appear — no obvious mode collapse")

fig, axes = plt.subplots(1, 2, figsize=(11, 4))
axes[0].plot(d_hist, label="D loss"); axes[0].plot(g_hist, label="G loss")
axes[0].set_xlabel("training step (×50)"); axes[0].legend(); axes[0].set_title("Losses")
axes[1].imshow(samples[:16].view(4, 4, 28, 28).permute(0, 2, 1, 3).reshape(112, 112), cmap="gray")
axes[1].axis("off"); axes[1].set_title("16 generated digits")
plt.tight_layout(); plt.show()` },
    { type:'mistakes', lang:`python`, items:[{ title:`Judging only by the losses`, wrong:`losses look stable → done`, right:`save sample grids every few epochs`, why:`Mode collapse can have perfectly healthy-looking loss curves.` }, { title:`Checking a handful of samples`, wrong:`look at 16 images`, right:`count classes over 1,000+ samples`, why:`Missing modes only show up statistically.` }] },
    { type:'resources', items:[{ title:`Spectral Normalization for GANs`, url:`https://arxiv.org/abs/1802.05957`, kind:`Paper` }, { title:`Improved Techniques for Training GANs`, url:`https://arxiv.org/abs/1606.03498`, kind:`Paper` }] }
  ]};

L['genai-w3-quiz'] = { duration_mins: 10, sections: [
  { type:'text', body:`<h2>Module 3 Quiz</h2><p>Test your understanding of GAN architecture, training dynamics, and failure modes.</p>` }
]};

/* ── MODULE 4: Advanced GANs & Conditional Generation ── */

L['genai-w4-l1'] = {
  colab: 'assets/notebooks/genai/week-4.ipynb', duration_mins: 18, sections: [
  { type:'text', body:`<h2>Conditional GAN (cGAN) — Class-Conditioned Synthesis</h2><p>Standard GANs generate random samples from the learned distribution. Conditional GANs (cGANs) allow you to specify <em>what</em> to generate by conditioning both G and D on additional information — class labels, text, or any other conditioning signal.</p>` },
  { type:'text', body:`<h3>cGAN Architecture</h3><p>The conditioning signal y (e.g., a class label) is fed to both the generator and discriminator:</p><ul><li><strong>Generator:</strong> G(z, y) — concatenate z and the label embedding, then generate</li><li><strong>Discriminator:</strong> D(x, y) — the discriminator must judge whether x is a realistic sample <em>for class y</em>, not just realistic in general</li></ul><p>This is crucial: a discriminator that ignores y would accept any realistic image regardless of class, failing to punish the generator for generating the wrong class.</p>` },
  { type:'figure', src:`assets/lessons/genai/diagrams/cgan.svg`, alt:`Noise and a class label feed the generator; the generated digit and the same label feed the discriminator`, caption:`Conditioning both players is what forces the generator to produce the class you asked for.` },
    { type:'code', lang:'python', src:`import torch
import torch.nn as nn

class ConditionalGenerator(nn.Module):
    def __init__(self, z_dim=100, n_classes=10, embed_dim=50, img_size=28):
        super().__init__()
        self.label_embed = nn.Embedding(n_classes, embed_dim)
        self.net = nn.Sequential(
            nn.Linear(z_dim + embed_dim, 256), nn.LeakyReLU(0.2),
            nn.Linear(256, 512),               nn.LeakyReLU(0.2),
            nn.Linear(512, img_size*img_size), nn.Tanh()
        )
    def forward(self, z, labels):
        label_emb = self.label_embed(labels)
        x = torch.cat([z, label_emb], dim=1)
        return self.net(x).view(-1, 1, 28, 28)

class ConditionalDiscriminator(nn.Module):
    def __init__(self, n_classes=10, embed_dim=50, img_size=28):
        super().__init__()
        self.label_embed = nn.Embedding(n_classes, embed_dim)
        self.net = nn.Sequential(
            nn.Linear(img_size*img_size + embed_dim, 512), nn.LeakyReLU(0.2),
            nn.Linear(512, 256), nn.LeakyReLU(0.2),
            nn.Linear(256, 1),   nn.Sigmoid()
        )
    def forward(self, x, labels):
        label_emb = self.label_embed(labels)
        x_flat = x.view(x.size(0), -1)
        return self.net(torch.cat([x_flat, label_emb], dim=1))

# Generate a specific digit at inference
cG = ConditionalGenerator()
z = torch.randn(10, 100)
labels = torch.arange(10)        # generate one of each digit
generated = cG(z, labels)        # → 10 images, one per class
print(generated.shape)           # (10, 1, 28, 28)`, out: `torch.Size([10, 1, 28, 28])`},
  { type:'text', body:`<h3>Projection Discriminator</h3><p>A more principled conditioning approach: instead of concatenating the label embedding to the discriminator input, project the label embedding and take a dot product with the discriminator's feature vector. This has a better probabilistic motivation and produces higher quality conditioned images in practice (used in BigGAN).</p>` },
  { type:'tip', body:`cGANs trained on ImageNet (1000 classes, 128×128) — BigGAN — achieved FID ~7.4 in 2018, better than the best unconditional GANs of the time. Class conditioning provides a strong structural signal that helps the generator avoid mode collapse.` },
    { type:'exercise', title:`Build a projection discriminator`, body:`Output = ψ(φ(x)) + ⟨embed(y), φ(x)⟩: the first term asks "is it realistic?", the inner product asks "does it match class y?". Check that the same images get different scores for different labels.`, hint:`Start from the lesson's code above — the solution reuses the same building blocks. Compare your printed numbers with the solution's.`, solution:`import torch
import torch.nn as nn

class ProjectionD(nn.Module):
    def __init__(self, n_classes=10, feat=128):
        super().__init__()
        self.phi = nn.Sequential(nn.Flatten(), nn.Linear(784, 256), nn.LeakyReLU(0.2), nn.Linear(256, feat), nn.LeakyReLU(0.2))
        self.psi = nn.Linear(feat, 1)                 # unconditional realism score
        self.embed = nn.Embedding(n_classes, feat)    # one vector per class
    def forward(self, x, y):
        h = self.phi(x)
        return self.psi(h).squeeze(1) + (self.embed(y) * h).sum(1)

torch.manual_seed(0)
D = ProjectionD()
x = torch.randn(4, 1, 28, 28)
print("scores as digit 3:", D(x, torch.full((4,), 3)).detach().numpy().round(3))
print("scores as digit 7:", D(x, torch.full((4,), 7)).detach().numpy().round(3))
print(f"parameters: {sum(p.numel() for p in D.parameters()):,}")` },
    { type:'mistakes', lang:`python`, items:[{ title:`Conditioning only the generator`, wrong:`D(x)  # D ignores the label`, right:`D(x, y)`, why:`If D never sees y, a realistic digit of the wrong class is never punished.` }, { title:`Class ids as raw numbers`, wrong:`torch.cat([z, labels.float()], 1)`, right:`torch.cat([z, embed(labels)], 1)`, why:`A single number implies 7 is 'more than' 3; an embedding or one-hot doesn't.` }] },
    { type:'resources', items:[{ title:`Conditional Generative Adversarial Nets`, url:`https://arxiv.org/abs/1411.1784`, kind:`Paper` }, { title:`cGANs with Projection Discriminator`, url:`https://arxiv.org/abs/1802.05637`, kind:`Paper` }] }
  ]};

L['genai-w4-l2'] = {
  colab: 'assets/notebooks/genai/week-4.ipynb', duration_mins: 20, sections: [
  { type:'text', body:`<h2>Pix2Pix — Image-to-Image Translation</h2><p>Pix2Pix (Isola et al. 2017) generalises cGAN to image-to-image translation: given a paired dataset of {input image, target image} pairs, learn a mapping from one image domain to another. The conditioning signal is now the full input image, not a class label.</p>` },
  { type:'text', body:`<h3>Applications</h3><ul><li>Semantic map → photo-realistic image (aerial maps → satellite photos)</li><li>Sketch → coloured rendering</li><li>Daytime photo → nighttime photo</li><li>Black-and-white → colourised</li><li>Edges → realistic product photo</li></ul>` },
  { type:'text', body:`<h3>Architecture</h3><p><strong>Generator:</strong> U-Net with skip connections — encoder compresses input to bottleneck, decoder generates output. Skip connections pass spatial structure from encoder to decoder, preserving fine details. Critical for tasks like sketch-to-image where fine lines must be preserved.<br><br><strong>Discriminator:</strong> PatchGAN — instead of classifying the full image as real/fake, classify overlapping N×N patches. This focuses the discriminator on local texture quality rather than global structure, and can be applied to images of any size. Typical patch size: 70×70.</p>` },
  { type:'figure', src:`assets/lessons/genai/diagrams/pix2pix.svg`, alt:`An edge image passes through a U-Net generator; a PatchGAN discriminator scores a grid of patches`, caption:`U-Net for structure, PatchGAN for texture, L1 for the overall layout.` },
    { type:'code', lang:'python', src:`import torch
import torch.nn as nn

class UNetBlock(nn.Module):
    """Basic U-Net encoder/decoder block (the skip connection is added by the full U-Net)."""
    def __init__(self, in_ch, out_ch, down=True, use_bn=True, dropout=False):
        super().__init__()
        layers = [nn.Conv2d(in_ch, out_ch, 4, 2, 1, bias=False) if down
                  else nn.ConvTranspose2d(in_ch, out_ch, 4, 2, 1, bias=False)]
        if use_bn: layers.append(nn.BatchNorm2d(out_ch))
        layers.append(nn.LeakyReLU(0.2) if down else nn.ReLU())
        if dropout: layers.append(nn.Dropout(0.5))
        self.net = nn.Sequential(*layers)
    def forward(self, x): return self.net(x)

class PatchGANDiscriminator(nn.Module):
    """70×70 PatchGAN discriminator."""
    def __init__(self, in_channels=6):  # input + target concatenated
        super().__init__()
        self.net = nn.Sequential(
            nn.Conv2d(in_channels, 64, 4, 2, 1),  nn.LeakyReLU(0.2),
            nn.Conv2d(64, 128, 4, 2, 1, bias=False), nn.BatchNorm2d(128), nn.LeakyReLU(0.2),
            nn.Conv2d(128, 256, 4, 2, 1, bias=False), nn.BatchNorm2d(256), nn.LeakyReLU(0.2),
            nn.Conv2d(256, 512, 4, 1, 1, bias=False), nn.BatchNorm2d(512), nn.LeakyReLU(0.2),
            nn.Conv2d(512, 1, 4, 1, 1)              # patch-level output
        )
    def forward(self, input_img, target_img):
        x = torch.cat([input_img, target_img], dim=1)  # D sees the input AND the (real or generated) output
        return self.net(x)

torch.manual_seed(0)
sketch, photo = torch.randn(1, 3, 256, 256), torch.randn(1, 3, 256, 256)
D = PatchGANDiscriminator()
print("PatchGAN output:", tuple(D(sketch, photo).shape), "→ a 30×30 grid of real/fake scores, one per overlapping 70×70 patch")
down, up = UNetBlock(3, 64), UNetBlock(64, 3, down=False)
print("U-Net block: down", tuple(down(sketch).shape), "→ up", tuple(up(down(sketch)).shape))`, out: `PatchGAN output: (1, 1, 30, 30) → a 30×30 grid of real/fake scores, one per overlapping 70×70 patch
U-Net block: down (1, 64, 128, 128) → up (1, 3, 256, 256)`},
  { type:'text', body:`<h3>Pix2Pix Loss</h3><p>Pix2Pix combines adversarial loss with L1 reconstruction loss: <code>L = L_GAN + λ · L_L1</code> where λ=100. The L1 loss ensures the output is globally similar to the target image; the GAN loss adds local sharpness that L1 alone would blur. This combination produces results far better than either loss alone.</p>` },
  { type:'tip', body:`Pix2Pix requires <em>paired</em> training data — each input must have a corresponding ground-truth output. For many tasks, paired data is expensive or impossible to collect. CycleGAN (next lesson) solves this with <em>unpaired</em> training.` },
    { type:'exercise', title:`Where does "70×70" come from?`, body:`Receptive field: start at 1; for each layer add (kernel − 1) × jump, then multiply jump by the stride. Compute it for the PatchGAN's five 4×4 convolutions (strides 2, 2, 2, 1, 1), then for a 3-layer version.`, hint:`Start from the lesson's code above — the solution reuses the same building blocks. Compare your printed numbers with the solution's.`, solution:`def receptive_field(layers):
    rf, jump = 1, 1
    for k, s in layers:
        rf += (k - 1) * jump
        jump *= s
    return rf

patchgan = [(4, 2), (4, 2), (4, 2), (4, 1), (4, 1)]
print("70×70 PatchGAN:", receptive_field(patchgan), "pixels")
print("one fewer stride-2 layer:", receptive_field([(4, 2), (4, 2), (4, 1), (4, 1)]), "pixels")
print("three stride-2 layers only:", receptive_field([(4, 2), (4, 2), (4, 2)]), "pixels")

size = 256                                            # output grid for a 256×256 input
for k, s in patchgan:
    size = (size + 2 * 1 - k) // s + 1                # padding 1 on every layer
print(f"256×256 input → {size}×{size} patch scores")` },
    { type:'mistakes', lang:`python`, items:[{ title:`Showing D only the output`, wrong:`D(fake_photo)`, right:`D(input_sketch, fake_photo)`, why:`Pix2Pix's D judges whether the output fits THIS input, not just whether it looks real.` }, { title:`Dropping the L1 term`, wrong:`loss = gan_loss`, right:`loss = gan_loss + 100 * l1_loss`, why:`Without L1 the output can be realistic but unrelated to the target layout.` }] },
    { type:'resources', items:[{ title:`Image-to-Image Translation with Conditional Adversarial Networks (Pix2Pix)`, url:`https://arxiv.org/abs/1611.07004`, kind:`Paper` }, { title:`pytorch-CycleGAN-and-pix2pix (official code)`, url:`https://github.com/junyanz/pytorch-CycleGAN-and-pix2pix`, kind:`Code` }] }
  ]};

L['genai-w4-l3'] = {
  colab: 'assets/notebooks/genai/week-4.ipynb', duration_mins: 18, sections: [
  { type:'text', body:`<h2>CycleGAN — Unpaired Domain Translation</h2><p>CycleGAN (Zhu et al. 2017) extends image-to-image translation to the unpaired setting: you have a collection of images from domain A (e.g., horses) and a separate collection from domain B (e.g., zebras), but no paired correspondences. The model must learn the translation without ever seeing horse-zebra pairs.</p>` },
  { type:'text', body:`<h3>Cycle Consistency Loss</h3><p>Without paired data, we can't measure reconstruction accuracy directly. CycleGAN uses a beautiful constraint: if you translate a horse to zebra and back to horse, you should recover the original horse. This <strong>cycle consistency</strong> loss constrains the translation to be meaningful without pairing:</p><pre><code>L_cycle = ||G_BA(G_AB(x_A)) − x_A||₁   +   ||G_AB(G_BA(x_B)) − x_B||₁</code></pre><p>The full CycleGAN loss combines two adversarial losses (one per direction) and two cycle consistency losses, with an optional identity loss to preserve colour when no translation is needed.</p>` },
  { type:'figure', src:`assets/lessons/genai/diagrams/cyclegan.svg`, alt:`Domain A (horses) and domain B (zebras) linked by two generators, each with a discriminator, plus the cycle-consistency loss`, caption:`Translate, translate back, and compare — no paired photos needed.` },
    { type:'code', lang:'python', src:`import torch
import torch.nn as nn

criterion = nn.MSELoss()      # CycleGAN uses the least-squares GAN loss

def cycle_gan_step(G_AB, G_BA, D_A, D_B, real_A, real_B, g_opt, d_A_opt, d_B_opt, lambda_cycle=10):
    # Generate translated images
    fake_B = G_AB(real_A)        # A → B
    fake_A = G_BA(real_B)        # B → A
    rec_A  = G_BA(fake_B)        # A → B → A (cycle)
    rec_B  = G_AB(fake_A)        # B → A → B (cycle)

    # Generator losses: fool both discriminators + come back to where you started
    pred_B, pred_A = D_B(fake_B), D_A(fake_A)
    g_adv = criterion(pred_B, torch.ones_like(pred_B)) + criterion(pred_A, torch.ones_like(pred_A))
    cycle_loss = (rec_A - real_A).abs().mean() + (rec_B - real_B).abs().mean()
    g_loss = g_adv + lambda_cycle * cycle_loss
    g_opt.zero_grad(); g_loss.backward(); g_opt.step()

    # Discriminator losses, one per domain
    d_losses = []
    for D, d_opt, real, fake in [(D_A, d_A_opt, real_A, fake_A), (D_B, d_B_opt, real_B, fake_B)]:
        p_real, p_fake = D(real), D(fake.detach())
        d_loss = 0.5 * (criterion(p_real, torch.ones_like(p_real)) + criterion(p_fake, torch.zeros_like(p_fake)))
        d_opt.zero_grad(); d_loss.backward(); d_opt.step()
        d_losses.append(d_loss.item())
    return g_loss.item(), cycle_loss.item(), d_losses

# Tiny stand-in networks so the step runs anywhere (the real CycleGAN uses ResNet generators and 70×70 PatchGANs)
def tiny_G(): return nn.Sequential(nn.Conv2d(3, 16, 3, 1, 1), nn.ReLU(), nn.Conv2d(16, 3, 3, 1, 1), nn.Tanh())
def tiny_D(): return nn.Sequential(nn.Conv2d(3, 16, 4, 2, 1), nn.LeakyReLU(0.2), nn.Conv2d(16, 1, 4, 1, 1))

torch.manual_seed(0)
G_AB, G_BA, D_A, D_B = tiny_G(), tiny_G(), tiny_D(), tiny_D()
g_opt = torch.optim.Adam(list(G_AB.parameters()) + list(G_BA.parameters()), lr=2e-4, betas=(0.5, 0.999))
d_A_opt = torch.optim.Adam(D_A.parameters(), lr=2e-4, betas=(0.5, 0.999))
d_B_opt = torch.optim.Adam(D_B.parameters(), lr=2e-4, betas=(0.5, 0.999))
real_A, real_B = torch.rand(2, 3, 64, 64) * 2 - 1, torch.rand(2, 3, 64, 64) * 2 - 1
for step in range(3):
    g, c, (dA, dB) = cycle_gan_step(G_AB, G_BA, D_A, D_B, real_A, real_B, g_opt, d_A_opt, d_B_opt)
    print(f"step {step}: G loss {g:.3f} | cycle loss {c:.3f} | D_A {dA:.3f} | D_B {dB:.3f}")`, out: `step 0: G loss 11.945 | cycle loss 0.997 | D_A 0.508 | D_B 0.516
step 1: G loss 11.933 | cycle loss 0.997 | D_A 0.503 | D_B 0.511
step 2: G loss 11.922 | cycle loss 0.997 | D_A 0.499 | D_B 0.505`},
  { type:'text', body:`<h3>Famous Applications</h3><ul><li><strong>Horse ↔ Zebra:</strong> The canonical demo — texture transfer preserving structure</li><li><strong>Summer ↔ Winter:</strong> Scene-level lighting and colour transformation</li><li><strong>Apple ↔ Orange:</strong> Shape-preserving style transfer</li><li><strong>Photo ↔ Monet painting:</strong> Artistic style transfer</li></ul><p>CycleGAN doesn't always work perfectly — it often fails when the translation needs large geometric changes (e.g., dog → cat changes shape, not just texture). It works best for texture/style changes where the underlying structure is preserved.</p>` },
  { type:'tip', body:`CycleGAN uses a buffer of previously generated fake images (size 50) to update the discriminators, rather than always using the latest G output. This reduces model oscillation — the discriminator doesn't overfit to the very latest generator's style.` },
    { type:'exercise', title:`CycleGAN's image history buffer`, body:`Write ImagePool(size=50): fill it with the first 50 fakes; after that, return a stored fake (and keep the new one) half the time, otherwise return the new fake. Tag each fake with the step that made it to see what the discriminator trains on.`, hint:`Start from the lesson's code above — the solution reuses the same building blocks. Compare your printed numbers with the solution's.`, solution:`import random
import torch

class ImagePool:
    def __init__(self, size=50):
        self.size, self.images = size, []
    def query(self, batch):
        out = []
        for img in batch:
            img = img.unsqueeze(0)
            if len(self.images) < self.size:          # still filling up
                self.images.append(img); out.append(img)
            elif random.random() < 0.5:               # swap: return an old fake, store the new one
                i = random.randrange(self.size)
                out.append(self.images[i].clone()); self.images[i] = img
            else:
                out.append(img)
        return torch.cat(out)

random.seed(0)
pool = ImagePool(50)
for step in range(100):
    used = pool.query(torch.full((4, 1), float(step)))   # 4 "fake images" tagged with their step
print("steps that produced the fakes D sees at step 99:", used.flatten().int().tolist())` },
    { type:'mistakes', lang:`python`, items:[{ title:`Using CycleGAN for paired data`, wrong:`CycleGAN on aligned before/after photos`, right:`Pix2Pix when pairs exist`, why:`Paired supervision is a much stronger signal; CycleGAN is for when pairs don't exist.` }, { title:`Expecting big shape changes`, wrong:`dog → cat with CycleGAN`, right:`texture and style changes`, why:`Cycle consistency strongly preserves geometry, so large shape changes usually fail.` }] },
    { type:'resources', items:[{ title:`Unpaired Image-to-Image Translation (CycleGAN)`, url:`https://arxiv.org/abs/1703.10593`, kind:`Paper` }, { title:`pytorch-CycleGAN-and-pix2pix (official code)`, url:`https://github.com/junyanz/pytorch-CycleGAN-and-pix2pix`, kind:`Code` }] }
  ]};

L['genai-w4-l4'] = {
  colab: 'assets/notebooks/genai/week-4.ipynb', duration_mins: 20, sections: [
  { type:'text', body:`<h2>StyleGAN — Style-Based Generator Architecture</h2><p>StyleGAN (Karras et al. 2019, NVIDIA) represented a major advance in image quality and controllability, introducing a generator architecture based on style transfer concepts that enables unprecedented control over generated image attributes.</p>` },
  { type:'text', body:`<h3>The Style-Based Generator</h3><p>Standard GAN generators feed z directly into the network. StyleGAN introduces a separate <strong>mapping network</strong> that maps z to an intermediate latent space W: f: Z → W. The W space is designed to be more disentangled than Z. Style vectors from W are injected at each resolution level of the synthesis network via <strong>Adaptive Instance Normalisation (AdaIN)</strong>:</p><pre><code>AdaIN(x, y) = y_s · (x − μ(x))/σ(x) + y_b</code></pre><p>where y_s and y_b (scale and bias) come from learned linear projections of the W vector. This means: different levels of the network are controlled by different aspects of the W vector, naturally separating coarse structure (early layers) from fine details (later layers).</p>` },
  { type:'figure', src:`assets/lessons/genai/diagrams/stylegan.svg`, alt:`z passes through an 8-layer mapping network to w, which sets the style of coarse, middle and fine synthesis layers`, caption:`Separating the mapping from the synthesis is what makes styles controllable and mixable.` },
    { type:'text', body:`<h3>Key Features</h3><ul><li><strong>Style mixing:</strong> Use w₁ for coarse layers (pose, shape) and w₂ for fine layers (colour, texture) — combine style from two images</li><li><strong>Stochastic variation:</strong> Add noise at each layer for fine-grained stochastic details (hair wisps, skin pores) without affecting overall style</li><li><strong>Progressive growing (StyleGAN 1 only):</strong> train at 4×4, then 8×8, 16×16… up to 1024×1024, inherited from ProGAN. StyleGAN2 dropped it in favour of skip and residual connections that train at full resolution from the start.</li><li><strong>Truncation trick:</strong> At inference, truncate W toward the mean W̄: w' = W̄ + ψ(w−W̄). ψ&lt;1 reduces diversity but improves average quality</li></ul>` },
  { type:'code', lang:'python', src:`# stylegan2_faces_colab.py — run in Colab with a GPU. It clones NVIDIA's official repo for its network loader;
# the .pkl contains code as well as weights, so only load pickles from sources you trust (here: NVIDIA).
import os, subprocess, sys
import torch
import matplotlib.pyplot as plt

if not os.path.isdir("stylegan3"):
    subprocess.run(["git", "clone", "-q", "https://github.com/NVlabs/stylegan3"], check=True)
sys.path.insert(0, "stylegan3")
import dnnlib, legacy                      # helpers from the repo

device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
url = "https://api.ngc.nvidia.com/v2/models/nvidia/research/stylegan2/versions/1/files/stylegan2-ffhq-256x256.pkl"
with dnnlib.util.open_url(url) as f:
    G = legacy.load_network_pkl(f)["G_ema"].to(device).eval()
print(f"z: {G.z_dim}-d · w: {G.w_dim}-d · style inputs (ws): {G.num_ws} · output: {G.img_resolution}px")

torch.manual_seed(1)
z = torch.randn(3, G.z_dim, device=device)
with torch.no_grad():
    w = G.mapping(z, None, truncation_psi=0.7)    # [3, num_ws, 512]: the same w copied to every layer
    faces = G.synthesis(w, noise_mode="const")    # 3 × 3 × 256 × 256, values in [-1, 1]
    # Style mixing: coarse layers 0–3 (pose, face shape) from face A, everything finer from face B
    mixed_w = w[0:1].clone()
    mixed_w[:, 4:] = w[1:2, 4:]
    mixed = G.synthesis(mixed_w, noise_mode="const")

show = lambda x: ((x[0].permute(1, 2, 0).clamp(-1, 1) + 1) / 2).cpu()
fig, axes = plt.subplots(1, 3, figsize=(9, 3.4))
for ax, img, title in zip(axes, [faces[0:1], faces[1:2], mixed], ["face A", "face B", "A's coarse styles + B's fine styles"]):
    ax.imshow(show(img)); ax.set_title(title, fontsize=10); ax.axis("off")
plt.show()`},
  { type:'tip', body:`StyleGAN3 (2021) fixed the "texture sticking" artefact in StyleGAN2 where textures appeared fixed to screen coordinates rather than object surfaces. StyleGAN3 uses alias-free operations that are equivariant to translation and rotation — textures move naturally with the generated object.` },
    { type:'exercise', title:`The truncation trick on a toy mapping network`, body:`Make an 8-layer MLP 'mapping network', map 10,000 random z to w, compute the average w̄, then truncate w' = w̄ + ψ(w − w̄) for ψ = 1, 0.7, 0.5 and 0. How does the spread change?`, hint:`Start from the lesson's code above — the solution reuses the same building blocks. Compare your printed numbers with the solution's.`, solution:`import torch
import torch.nn as nn

torch.manual_seed(0)
mapping = nn.Sequential(*[m for _ in range(8) for m in (nn.Linear(64, 64), nn.LeakyReLU(0.2))])
with torch.no_grad():
    w = mapping(torch.randn(10000, 64))
    w_avg = w.mean(0)
    for psi in (1.0, 0.7, 0.5, 0.0):
        w_t = w_avg + psi * (w - w_avg)
        print(f"ψ = {psi}: mean distance from w̄ = {(w_t - w_avg).norm(dim=1).mean():.4f}")
print("ψ scales every w towards the average: less diversity, fewer odd samples. ψ = 0 gives the 'average face'.")` },
    { type:'mistakes', lang:`python`, items:[{ title:`Loading untrusted pickles`, wrong:`legacy.load_network_pkl(random_url)`, right:`only NVIDIA's official or verified checkpoints`, why:`A pickle can run arbitrary code when loaded.` }, { title:`Mixing at the wrong layers`, wrong:`mixed_w[:, 1:] = w2[:, 1:]  # changes almost everything`, right:`mixed_w[:, 4:] = w2[:, 4:]  # keep coarse styles`, why:`Layer index decides which attributes come from which face.` }] },
    { type:'resources', items:[{ title:`A Style-Based Generator Architecture for GANs (StyleGAN)`, url:`https://arxiv.org/abs/1812.04948`, kind:`Paper` }, { title:`NVlabs/stylegan3 (official code, also loads StyleGAN2)`, url:`https://github.com/NVlabs/stylegan3`, kind:`Code` }] }
  ]};

L['genai-w4-l5'] = {
  colab: 'assets/notebooks/genai/week-4.ipynb', duration_mins: 20, sections: [
  { type:'text', body:`<h2>Super-Resolution & Image Restoration GANs</h2><p>GANs produce their most practical impact not just in generation from scratch, but in image enhancement — upscaling low-resolution images to high resolution with perceptually realistic detail that simple upsampling algorithms cannot provide.</p>` },
  { type:'text', body:`<h3>SRGAN — Photo-Realistic Super-Resolution</h3><p>SRGAN (Ledig et al. 2017) was the first method to produce 4× super-resolution with perceptually convincing texture and detail. Key innovations:</p><ul><li><strong>Perceptual loss:</strong> Instead of MSE on pixel values (which causes blur), compute MSE on VGG feature maps. This encourages perceptual similarity — the upsampled image should look like the high-res version in feature space, not match pixel-by-pixel.</li><li><strong>Adversarial loss:</strong> The discriminator ensures the output looks like a natural high-resolution image, adding realistic textures.</li><li><strong>ResNet generator:</strong> Deep residual network for stable training of the upsampling network.</li></ul>` },
  { type:'code', lang:'python', src:`# Real-ESRGAN 4× super-resolution with the official weights.
# The old \`realesrgan\` / \`basicsr\` pip packages import a torchvision module that was removed in 2023,
# so we load the same .pth file with spandrel (the model loader ComfyUI uses):  pip install spandrel
import urllib.request
import numpy as np
import torch
import matplotlib.pyplot as plt
from PIL import Image
from skimage import data
from spandrel import ModelLoader

urllib.request.urlretrieve("https://github.com/xinntao/Real-ESRGAN/releases/download/v0.1.0/RealESRGAN_x4plus.pth",
                           "RealESRGAN_x4plus.pth")
model = ModelLoader().load_from_file("RealESRGAN_x4plus.pth").eval()
print(f"{model.architecture.name}: ×{model.scale} upscaler, {sum(p.numel() for p in model.model.parameters()) / 1e6:.1f}M parameters")

original = Image.fromarray(data.chelsea()).crop((90, 0, 346, 256))      # a 256×256 photo
low_res = original.resize((64, 64), Image.BICUBIC)                       # simulate a tiny, low-quality input
x = torch.from_numpy(np.asarray(low_res)).permute(2, 0, 1).float().div(255).unsqueeze(0)
with torch.no_grad():
    y = model(x)                                                         # [1, 3, 256, 256]
upscaled = Image.fromarray((y[0].permute(1, 2, 0).clamp(0, 1).numpy() * 255).round().astype(np.uint8))
print(f"Input {low_res.size} → output {upscaled.size}")

fig, axes = plt.subplots(1, 4, figsize=(13, 3.6))
panels = [(low_res, "input 64×64"), (low_res.resize((256, 256), Image.BICUBIC), "bicubic ×4"),
          (upscaled, "Real-ESRGAN ×4"), (original, "original 256×256")]
for ax, (img, title) in zip(axes, panels):
    ax.imshow(img, interpolation="nearest"); ax.set_title(title, fontsize=10); ax.axis("off")
plt.tight_layout(); plt.show()`, out: `ESRGAN: ×4 upscaler, 16.7M parameters
Input (64, 64) → output (256, 256)`},
    { type:'figure', src:'assets/lessons/genai/charts/genai-w4-l5-0.webp', alt:'Chart: input 64×64 / bicubic ×4 / Real-ESRGAN ×4 / original 256×256', caption:'What you should see when you run the code above.' },
  { type:'text', body:`<h3>ESRGAN & Real-ESRGAN</h3><p><strong>ESRGAN</strong> (2018) improves SRGAN with a denser residual architecture (RRDB blocks), removes BatchNorm (which introduces artefacts in SR), and uses a relativistic discriminator that considers whether the real image looks more realistic than the fake, not just whether each is real/fake independently.<br><br><strong>Real-ESRGAN</strong> (2021) extends ESRGAN to handle real-world degradations (noise, compression artefacts, blur) rather than just clean downsampling. It uses a complex degradation pipeline during training to simulate real-world damage, making it the go-to model for practical photo enhancement.</p>` },
  { type:'text', body:`<h3>Other GAN-Based Restoration Tasks</h3><ul><li><strong>Inpainting:</strong> Fill missing regions (removed objects, damaged areas) — DeepFill, LaMa</li><li><strong>Denoising:</strong> Remove camera noise while preserving texture detail</li><li><strong>Deblurring:</strong> Restore motion blur from video frames</li><li><strong>Face restoration:</strong> GFPGAN, CodeFormer — restore old or degraded face photos using a GAN + pre-trained face prior</li></ul>` },
  { type:'tip', body:`For practical photo enhancement: use Real-ESRGAN for 4× upscaling, GFPGAN/CodeFormer for face restoration, and LaMa for object removal. All are available as pre-trained models — no training required for most use cases.` },
    { type:'exercise', title:`Why PSNR prefers blur`, body:`Downscale a 256×256 photo to 64×64, upscale it back with nearest, bilinear, bicubic and Lanczos, and score each against the original with PSNR and SSIM (skimage.metrics). Then reflect: why do GAN upscalers often score lower PSNR yet look sharper?`, hint:`Start from the lesson's code above — the solution reuses the same building blocks. Compare your printed numbers with the solution's.`, solution:`import numpy as np
from PIL import Image
from skimage import data
from skimage.metrics import peak_signal_noise_ratio as psnr, structural_similarity as ssim

hr = Image.fromarray(data.chelsea()).crop((90, 0, 346, 256))
lr = hr.resize((64, 64), Image.BICUBIC)
ref = np.asarray(hr)
for name, method in [("nearest", Image.NEAREST), ("bilinear", Image.BILINEAR), ("bicubic", Image.BICUBIC), ("lanczos", Image.LANCZOS)]:
    up = np.asarray(lr.resize((256, 256), method))
    print(f"{name:<9} PSNR {psnr(ref, up):5.2f} dB   SSIM {ssim(ref, up, channel_axis=2):.3f}")
print("PSNR rewards the pixel-wise average of all plausible details — a blur. A GAN invents ONE plausible texture,")
print("which looks real but rarely matches the exact original pixels, so its PSNR is often lower.")` },
    { type:'mistakes', lang:`python`, items:[{ title:`Installing the old realesrgan package`, wrong:`pip install realesrgan basicsr`, right:`load RealESRGAN_x4plus.pth with spandrel`, why:`basicsr imports torchvision.transforms.functional_tensor, which no longer exists.` }, { title:`Treating SR output as evidence`, wrong:`enhance CCTV, then identify a person`, right:`SR invents plausible detail`, why:`GAN upscalers hallucinate texture; never use them to recover facts.` }] },
    { type:'resources', items:[{ title:`Real-ESRGAN`, url:`https://arxiv.org/abs/2107.10833`, kind:`Paper` }, { title:`spandrel — load super-resolution models in PyTorch`, url:`https://github.com/chaiNNer-org/spandrel`, kind:`Code` }] }
  ]};

L['genai-w4-quiz'] = { duration_mins: 10, sections: [
  { type:'text', body:`<h2>Module 4 Quiz</h2><p>Test your knowledge of conditional GANs, image translation, StyleGAN, and super-resolution.</p>` }
]};

/* ── MODULE 5: Diffusion Models ── */

L['genai-w5-l1'] = {
  colab: 'assets/notebooks/genai/week-5.ipynb', duration_mins: 22, sections: [
  { type:'text', body:`<h2>The Forward Process: Adding Noise</h2><p><strong>Diffusion models</strong> are a class of generative models inspired by non-equilibrium thermodynamics. The key insight: gradually add Gaussian noise to data until it becomes pure noise, then train a neural network to reverse this process. Remarkably simple in concept; state-of-the-art in practice.</p><p>The forward diffusion process q(x_t | x_{t-1}) is defined as a Markov chain that gradually adds small amounts of Gaussian noise over T steps (typically T = 1000). At each step t, the noised sample x_t is:</p><pre><code>x_t = √(1 − β_t) · x_{t-1} + √β_t · ε,  where ε ~ N(0, I)</code></pre><p>β_t is a small noise schedule (e.g. linear from 0.0001 to 0.02). After enough steps, x_T is approximately N(0, I) — pure Gaussian noise, regardless of what x_0 was.</p>` },
  { type:'figure', src:`assets/lessons/genai/diagrams/diffusion-process.svg`, alt:`A shape gradually covered by noise from x0 to x1000, with forward arrows (adding noise) and reverse arrows (removing noise)`, caption:`Forward: fixed noise. Reverse: a network learns to remove it one step at a time.` },
    { type:'text', body:`<h3>The Nice Reparameterisation</h3><p>A key mathematical property: you can jump directly from x_0 to any noised x_t without iterating through all t steps. Defining α_t = 1 − β_t and ᾱ_t = ∏ᵢ₌₁ᵗ αᵢ (the cumulative product):</p><pre><code>x_t = √ᾱ_t · x_0 + √(1 − ᾱ_t) · ε,  where ε ~ N(0, I)</code></pre><p>This means during training you can sample any timestep t, compute x_t directly, and train the model to predict ε (the noise added). No need to iterate forward — enormously efficient.</p>` },
  { type:'code', lang:'python', src:`import math
import torch
import matplotlib.pyplot as plt
from skimage import data, transform as sk_transform

# Define the noise schedule
T = 1000
betas = torch.linspace(1e-4, 0.02, T)          # linear schedule (DDPM)
alphas = 1.0 - betas
alpha_bars = torch.cumprod(alphas, dim=0)      # ᾱ_t for all t

def forward_noising(x0, t, alpha_bars):
    """Jump directly to the noised version at timestep t."""
    ab = alpha_bars[t].view(-1, 1, 1, 1)       # shape for broadcasting
    noise = torch.randn_like(x0)
    xt = ab.sqrt() * x0 + (1 - ab).sqrt() * noise
    return xt, noise                           # noised image and the noise that was added

# Noise one real photo (scaled to [-1, 1]) at six timesteps
torch.manual_seed(0)
img = torch.tensor(sk_transform.resize(data.chelsea()[:, 75:375], (128, 128)), dtype=torch.float32).permute(2, 0, 1) * 2 - 1
ts = torch.tensor([0, 50, 150, 300, 500, 999])
xt, noise = forward_noising(img.expand(len(ts), -1, -1, -1), ts, alpha_bars)
for t in ts.tolist():
    print(f"t = {t:>3}: signal weight √ᾱ = {alpha_bars[t].sqrt():.3f}   noise weight √(1−ᾱ) = {(1 - alpha_bars[t]).sqrt():.3f}")

fig, axes = plt.subplots(1, 6, figsize=(13, 2.6))
for ax, x, t in zip(axes, xt, ts.tolist()):
    ax.imshow(((x.permute(1, 2, 0) + 1) / 2).clamp(0, 1)); ax.set_title(f"t = {t}", fontsize=10); ax.axis("off")
plt.tight_layout(); plt.show()

# Linear vs cosine schedule (Improved DDPM, 2021)
s = 0.008
f = torch.cos((torch.arange(T + 1) / T + s) / (1 + s) * math.pi / 2) ** 2
alpha_bars_cos = (f[1:] / f[0]).clamp(min=1e-5)
plt.figure(figsize=(7.5, 3.6))
plt.plot(alpha_bars, label="linear β schedule"); plt.plot(alpha_bars_cos, label="cosine schedule")
plt.xlabel("timestep t"); plt.ylabel("ᾱ_t (share of signal variance)")
plt.title("The linear schedule destroys the signal sooner"); plt.legend(); plt.show()`, out: `t =   0: signal weight √ᾱ = 1.000   noise weight √(1−ᾱ) = 0.010
t =  50: signal weight √ᾱ = 0.985   noise weight √(1−ᾱ) = 0.173
t = 150: signal weight √ᾱ = 0.887   noise weight √(1−ᾱ) = 0.463
t = 300: signal weight √ᾱ = 0.628   noise weight √(1−ᾱ) = 0.778
t = 500: signal weight √ᾱ = 0.279   noise weight √(1−ᾱ) = 0.960
t = 999: signal weight √ᾱ = 0.006   noise weight √(1−ᾱ) = 1.000`},
    { type:'figure', src:'assets/lessons/genai/charts/genai-w5-l1-0.webp', alt:'Chart: t = 0 / t = 50 / t = 150 / t = 300 / t = 500 / t = 999', caption:'What you should see when you run the code above.' },
    { type:'figure', src:'assets/lessons/genai/charts/genai-w5-l1-0-2.webp', alt:'Chart: The linear schedule destroys the signal sooner', caption:'What you should see when you run the code above.' },
  { type:'tip', body:`There are many noise schedules beyond linear: cosine schedule (Improved DDPM, 2021) gives better sample quality by avoiding too-rapid signal destruction at the start. Newer schedules (sigmoid, sqrt) further improve performance. The schedule is a hyperparameter worth tuning.` },
  { type:'text', body:`<h3>Why This Works for Generation</h3><p>The forward process is fixed and has no learnable parameters. Its sole purpose is to define a training curriculum: at timestep t, the model sees a noised image and must predict the noise that was added (equivalently, the clean image). By training across all timesteps from 1 to T, the model learns to denoise at every noise level — from removing heavy noise and sketching global structure (large t) to recovering fine detail (small t). Generation then just runs this denoising backwards from pure noise.</p>` },
    { type:'exercise', title:`When is half the signal gone?`, body:`Compute ᾱ_t for the linear (1e-4 → 0.02) and cosine schedules with T = 1000. Find the first t where ᾱ_t < 0.5 and where ᾱ_t < 0.1, and the final ᾱ_T.`, hint:`Start from the lesson's code above — the solution reuses the same building blocks. Compare your printed numbers with the solution's.`, solution:`import math
import torch

T = 1000
linear = torch.cumprod(1 - torch.linspace(1e-4, 0.02, T), dim=0)
s = 0.008
f = torch.cos((torch.arange(T + 1) / T + s) / (1 + s) * math.pi / 2) ** 2
cosine = (f[1:] / f[0]).clamp(min=1e-5)
for name, ab in [("linear", linear), ("cosine", cosine)]:
    half = int((ab < 0.5).nonzero()[0])
    tenth = int((ab < 0.1).nonzero()[0])
    print(f"{name:<7}: ᾱ < 0.5 from t = {half:>3},  ᾱ < 0.1 from t = {tenth:>3},  ᾱ_T = {ab[-1]:.5f}")
print("The linear schedule spends many steps on almost-pure noise; the cosine schedule spreads the work more evenly.")` },
    { type:'mistakes', lang:`python`, items:[{ title:`Mixing up ᾱ and α`, wrong:`x_t = alphas[t].sqrt() * x0 + ...`, right:`x_t = alpha_bars[t].sqrt() * x0 + ...`, why:`The closed-form jump uses the cumulative product ᾱ_t, not the single-step α_t.` }, { title:`Images in [0, 1] instead of [-1, 1]`, wrong:`x0 = to_tensor(img)`, right:`x0 = to_tensor(img) * 2 - 1`, why:`The noise schedule assumes data with roughly unit scale centred on zero.` }] },
    { type:'resources', items:[{ title:`Denoising Diffusion Probabilistic Models`, url:`https://arxiv.org/abs/2006.11239`, kind:`Paper` }, { title:`Improved Denoising Diffusion Probabilistic Models (cosine schedule)`, url:`https://arxiv.org/abs/2102.09672`, kind:`Paper` }] }
  ]};

L['genai-w5-l2'] = {
  colab: 'assets/notebooks/genai/week-5.ipynb', duration_mins: 25, sections: [
  { type:'text', body:`<h2>The Reverse Process & U-Net Architecture</h2><p>The <strong>reverse process</strong> is where learning happens. We want to learn p_θ(x_{t-1} | x_t) — given a noisy image at step t, predict the slightly less noisy image at step t-1. If we can do this accurately at every step, we can start from pure Gaussian noise x_T and iteratively denoise to get a clean sample x_0.</p><p>DDPM (Ho et al., 2020) parameterises the reverse process as a Gaussian: p_θ(x_{t-1} | x_t) = N(x_{t-1}; μ_θ(x_t, t), Σ_θ(x_t, t)). The neural network predicts the mean (and optionally variance) of this Gaussian at each step.</p>` },
  { type:'text', body:`<h3>The Training Objective</h3><p>DDPM simplifies the learning objective: instead of predicting x_{t-1} directly, the network ε_θ predicts the noise ε that was added to x_0 to produce x_t. The loss is simply:</p><pre><code>L_simple = E_{t, x_0, ε} [ ‖ε − ε_θ(x_t, t)‖² ]</code></pre><p>Sample a timestep t uniformly, noise x_0 to x_t, run the network to predict the noise, compute MSE. That's it. At inference, given x_t, we rearrange to compute x_{t-1} using the predicted noise.</p>` },
  { type:'text', body:`<h3>The U-Net Architecture</h3><p>The noise prediction network ε_θ is a <strong>time-conditioned U-Net</strong> — originally developed for biomedical image segmentation, repurposed brilliantly for diffusion. Architecture:</p><ul><li><strong>Encoder path:</strong> Downsampling blocks (ResNet + self-attention) compress the spatial resolution while building rich feature maps</li><li><strong>Bottleneck:</strong> Full self-attention at the smallest spatial resolution — global context</li><li><strong>Decoder path:</strong> Upsampling blocks with skip connections from the encoder — preserves fine-grained spatial detail</li><li><strong>Time conditioning:</strong> Timestep t is embedded (sinusoidal + MLP) and injected into every ResNet block — DDPM simply adds it to the feature maps; later models (ADM, Stable Diffusion's successors) use FiLM-style scale + shift, as in the code below</li></ul>` },
  { type:'figure', src:`assets/lessons/genai/diagrams/diffusion-unet.svg`, alt:`A U-Net with encoder, attention bottleneck and decoder, skip connections, and the timestep embedding fed into every block`, caption:`The network sees the noisy image and the timestep, and predicts the noise.` },
    { type:'code', lang:'python', src:`import math
import torch
import torch.nn as nn
import torch.nn.functional as F
import matplotlib.pyplot as plt

class SinusoidalTimeEmbedding(nn.Module):
    def __init__(self, dim):
        super().__init__()
        self.dim = dim
    def forward(self, t):
        half = self.dim // 2
        freqs = torch.exp(-math.log(10000) * torch.arange(half, device=t.device) / half)
        args = t[:, None].float() * freqs[None]
        return torch.cat([args.sin(), args.cos()], dim=-1)

class ResBlock(nn.Module):
    def __init__(self, ch, time_dim):
        super().__init__()
        self.conv1 = nn.Conv2d(ch, ch, 3, padding=1)
        self.conv2 = nn.Conv2d(ch, ch, 3, padding=1)
        self.time_proj = nn.Linear(time_dim, ch * 2)  # scale + shift (FiLM)
        self.norm = nn.GroupNorm(8, ch)
    def forward(self, x, t_emb):
        scale, shift = self.time_proj(t_emb).chunk(2, dim=-1)
        h = self.norm(x)
        h = h * (1 + scale[..., None, None]) + shift[..., None, None]  # FiLM
        h = torch.relu(self.conv1(h))
        return x + self.conv2(h)  # residual connection

torch.manual_seed(0)
embed = SinusoidalTimeEmbedding(128)
t = torch.tensor([1, 500, 999])
t_emb = embed(t)
block = ResBlock(64, 128)
x = torch.randn(3, 64, 32, 32)
print("time embeddings:", tuple(t_emb.shape))
print("ResBlock output:", tuple(block(x, t_emb).shape), "— same shape, but now conditioned on t")
print(f"cosine similarity of the embeddings — t=1 vs t=500: {F.cosine_similarity(t_emb[0], t_emb[1], dim=0):.2f}, "
      f"t=500 vs t=999: {F.cosine_similarity(t_emb[1], t_emb[2], dim=0):.2f}")

plt.figure(figsize=(8, 3.4))
plt.imshow(embed(torch.arange(0, 1000, 4)).T, aspect="auto", cmap="RdBu", extent=[0, 1000, 128, 0])
plt.xlabel("timestep t"); plt.ylabel("embedding dimension")
plt.title("Sinusoidal time embedding: fast waves tell nearby steps apart, slow ones give the rough position")
plt.colorbar(); plt.show()`, out: `time embeddings: (3, 128)
ResBlock output: (3, 64, 32, 32) — same shape, but now conditioned on t
cosine similarity of the embeddings — t=1 vs t=500: 0.26, t=500 vs t=999: 0.26`},
    { type:'figure', src:'assets/lessons/genai/charts/genai-w5-l2-0.webp', alt:'Chart: Sinusoidal time embedding: fast waves tell nearby steps apart, slow ones give the rough position', caption:'What you should see when you run the code above.' },
  { type:'tip', body:`DDPM's U-Net uses self-attention only at the 16×16 resolution; Stable Diffusion's U-Net works on a 64×64 latent and has attention blocks at 64, 32 and 16 — never on full-resolution pixels, where attention would be far too expensive. Those Stable Diffusion blocks also contain cross-attention to the text embeddings (next week).` },
    { type:'exercise', title:`Why noise prediction is hard at large t`, body:`Noise an image to x_t, then rebuild x₀ from x_t and the noise: x̂₀ = (x_t − √(1−ᾱ_t)·ε̂) / √ᾱ_t. With the true ε it is exact; now add a 10% error to ε̂ and see how the x₀ error grows with t.`, hint:`Start from the lesson's code above — the solution reuses the same building blocks. Compare your printed numbers with the solution's.`, solution:`import torch

T = 1000
alpha_bars = torch.cumprod(1 - torch.linspace(1e-4, 0.02, T), dim=0)
torch.manual_seed(0)
x0 = torch.rand(1, 3, 16, 16) * 2 - 1
eps = torch.randn_like(x0)
eps_err = 0.1 * torch.randn_like(eps)                  # a model that is 10% off
for t in (50, 300, 600, 900, 999):
    ab = alpha_bars[t]
    xt = ab.sqrt() * x0 + (1 - ab).sqrt() * eps
    perfect = (xt - (1 - ab).sqrt() * eps) / ab.sqrt()
    noisy = (xt - (1 - ab).sqrt() * (eps + eps_err)) / ab.sqrt()
    print(f"t = {t:>3}: perfect ε → exact x₀: {torch.allclose(perfect, x0, atol=1e-4)}   "
          f"10% ε error → x₀ error {(noisy - x0).abs().mean():.3f}  (amplified ×{((1 - ab) / ab).sqrt():.1f})")
print("That is why samplers take many small steps instead of jumping straight from x_T to x₀.")` },
    { type:'mistakes', lang:`python`, items:[{ title:`Same timestep for the whole batch`, wrong:`t = torch.randint(0, T, (1,))`, right:`t = torch.randint(0, T, (batch_size,))`, why:`Per-example timesteps give a much less noisy gradient across noise levels.` }, { title:`Predicting x₀ while labelling the loss as ε`, wrong:`loss = mse(model(xt, t), x0)  # sampler expects ε`, right:`keep training target and sampler consistent`, why:`Whether the network predicts ε, x₀ or v, the sampler must use the same parameterisation.` }] },
    { type:'resources', items:[{ title:`The Annotated Diffusion Model`, url:`https://huggingface.co/blog/annotated-diffusion`, kind:`Article` }, { title:`Hugging Face Diffusion Models course`, url:`https://huggingface.co/learn/diffusion-course/unit0/1`, kind:`Course` }] }
  ]};

L['genai-w5-l3'] = {
  colab: 'assets/notebooks/genai/week-5.ipynb', duration_mins: 20, sections: [
  { type:'text', body:`<h2>Score Matching & NCSN</h2><p>Parallel to DDPM, a different mathematical framework leads to the same destination: <strong>score matching</strong>. The score function is the gradient of the log-probability with respect to the data: s(x) = ∇_x log p(x). If you know the score at every point x, you can generate samples using <strong>Langevin dynamics</strong> — just follow the gradient of the log-probability with noise added.</p><p>Song & Ermon (2019) proposed <strong>Noise-Conditioned Score Networks (NCSN)</strong>: train a network s_θ(x, σ) to estimate ∇_x log p_σ(x) at multiple noise levels σ. At high noise, the score landscape is smooth (easy to learn). At low noise, it's sharp and complex. Learn it at all levels.</p>` },
  { type:'text', body:`<h3>Denoising Score Matching</h3><p>A key insight from Vincent (2011): instead of estimating the score of the clean data distribution (which requires normalisation constants), estimate the score of the noisy distribution. The denoising score matching objective becomes:</p><pre><code>L_DSM = E_{x, ε, σ} [ ‖ s_θ(x + σε, σ) + ε/σ ‖² ]</code></pre><p>This is equivalent to DDPM's noise prediction: predicting ε/σ is the same as predicting the score (scaled). Song et al. (2020) unified these frameworks under a <strong>stochastic differential equation (SDE)</strong> perspective — both DDPM and NCSN are special cases of a general continuous-time diffusion SDE.</p>` },
  { type:'code', lang:'python', src:`import math
import torch
import matplotlib.pyplot as plt

# A 2-D "dataset": four Gaussian blobs whose score we can write down exactly
means = torch.tensor([[-2., -2.], [-2., 2.], [2., -2.], [2., 2.]])
STD = 0.3

def score_net(x, sigma):
    """Exact score ∇x log p_σ(x) of the blobs blurred with noise σ — a trained NCSN learns to approximate this."""
    var = STD ** 2 + sigma ** 2
    diff = means[None] - x[:, None]                               # [N, 4, 2]
    weights = (-(diff ** 2).sum(-1) / (2 * var)).softmax(dim=1)   # how much each blob "owns" each point
    return (weights[..., None] * diff).sum(1) / var

def langevin_sampling(score_net, x, sigma, n_steps=100, step_size=0.1):
    """Langevin MCMC: follow the score uphill, plus a little noise."""
    for _ in range(n_steps):
        noise = torch.randn_like(x)
        x = x + 0.5 * step_size * score_net(x, sigma) + math.sqrt(step_size) * noise  # Langevin step
    return x

# Annealed Langevin: start at a large σ, gradually reduce it
torch.manual_seed(0)
sigmas = torch.logspace(math.log10(3.0), math.log10(0.05), 10)   # 10 noise levels, 3.0 → 0.05
x = torch.randn(2000, 2) * 3                                       # start from broad noise
snapshots = {"start: pure noise": x.clone()}
for i, sigma in enumerate(sigmas):
    step = 0.1 * (STD ** 2 + sigma.item() ** 2)                    # step size shrinks with the noise level
    x = langevin_sampling(score_net, x, sigma.item(), n_steps=100, step_size=step)
    if i == 4:
        snapshots[f"after σ = {sigma:.2f}"] = x.clone()
snapshots[f"final (σ = {sigmas[-1]:.2f})"] = x

nearest = torch.cdist(x, means).argmin(1)
print("samples per blob:", torch.bincount(nearest, minlength=4).tolist())
print(f"mean distance to the nearest blob centre: {torch.cdist(x, means).min(1).values.mean():.2f} (blob std {STD})")

fig, axes = plt.subplots(1, 3, figsize=(12, 4))
for ax, (title, pts) in zip(axes, snapshots.items()):
    ax.scatter(pts[:, 0], pts[:, 1], s=2, alpha=0.4)
    ax.scatter(means[:, 0], means[:, 1], c="red", marker="x", s=60)
    ax.set_xlim(-6, 6); ax.set_ylim(-6, 6); ax.set_aspect("equal"); ax.set_title(title, fontsize=10)
plt.suptitle("Annealed Langevin dynamics: coarse structure first, fine detail last"); plt.tight_layout(); plt.show()`, out: `samples per blob: [511, 468, 503, 518]
mean distance to the nearest blob centre: 0.38 (blob std 0.3)`},
    { type:'figure', src:'assets/lessons/genai/charts/genai-w5-l3-0.webp', alt:'Chart: start: pure noise / after σ = 0.49 / final (σ = 0.05)', caption:'What you should see when you run the code above.' },
  { type:'text', body:`<h3>Score vs Noise Prediction</h3><p>DDPM predicts ε (the noise); NCSN/Score matching predicts ∇_x log p (the score). These are related by:<br><br>ε_θ(x_t, t) ≈ −σ_t · s_θ(x_t, t)<br><br>Both parameterisations work; in practice many models predict something else: Stable Diffusion 2.x predicts the "velocity" v = √ᾱ·ε − √(1−ᾱ)·x₀, and flow-matching models (SD 3.5, FLUX) predict the direction from noise to data. All are rearrangements of the same information.</p>` },
  { type:'tip', body:`The SDE framework (Song et al., 2021) is the cleanest unification: the forward process is an SDE (stochastic differential equation), the reverse is also an SDE (or ODE) that can be solved with standard numerical solvers. This view makes it easy to plug in better ODE solvers (like DPM-Solver) for faster sampling.` },
    { type:'exercise', title:`Check the score of a Gaussian`, body:`For N(μ, σ²) the score is −(x − μ)/σ². Verify it with autograd on log_prob, then check the denoising target: for x̃ = x + σ·ε the score of the noise kernel is −ε/σ.`, hint:`Start from the lesson's code above — the solution reuses the same building blocks. Compare your printed numbers with the solution's.`, solution:`import torch

mu, sigma = 2.0, 0.5
x = torch.linspace(-1, 5, 7, requires_grad=True)
log_p = torch.distributions.Normal(mu, sigma).log_prob(x).sum()
score, = torch.autograd.grad(log_p, x)
print("autograd score:  ", score.numpy().round(2))
print("formula −(x−μ)/σ²:", (-(x.detach() - mu) / sigma ** 2).numpy().round(2))

torch.manual_seed(0)
x0, s = torch.tensor([1.0]), 0.3
e = torch.randn(1)
x_noisy = (x0 + s * e).requires_grad_(True)
kernel_score, = torch.autograd.grad(torch.distributions.Normal(x0, s).log_prob(x_noisy).sum(), x_noisy)
print(f"score of the noise kernel {kernel_score.item():.4f} = −ε/σ {(-e / s).item():.4f}")` },
    { type:'mistakes', lang:`python`, items:[{ title:`Sign error in the Langevin step`, wrong:`x = x - 0.5 * lr * score`, right:`x = x + 0.5 * lr * score`, why:`The score points uphill in log-probability; subtracting it walks away from the data.` }, { title:`Langevin at one tiny noise level`, wrong:`sigma = 0.01 for every step`, right:`anneal from large σ to small σ`, why:`At small σ the score is unreliable far from the data, and the chain mixes between modes very slowly.` }] },
    { type:'resources', items:[{ title:`Yang Song — Generative modeling by estimating gradients`, url:`https://yang-song.net/blog/2021/score/`, kind:`Article` }, { title:`Score-Based Generative Modeling through SDEs`, url:`https://arxiv.org/abs/2011.13456`, kind:`Paper` }] }
  ]};

L['genai-w5-l4'] = {
  colab: 'assets/notebooks/genai/week-5.ipynb', duration_mins: 18, sections: [
  { type:'text', body:`<h2>DDIM & Fast Sampling</h2><p>DDPM's main weakness: sampling requires T = 1000 sequential denoising steps — each requires a neural network forward pass. At ~50ms per pass on a GPU, generating one image takes ~50 seconds. This is unusable for real applications. <strong>DDIM</strong> (Denoising Diffusion Implicit Models, Song et al., 2020) solves this without any retraining.</p><p>DDPM's reverse process is <em>stochastic</em> — it adds noise at each step. DDIM derives a <em>deterministic</em> reverse process that achieves the same marginals (same x_t distribution) without the noise. This enables arbitrary step skipping: instead of stepping t = 1000→999→998→…→0, skip to t = 1000→900→800→…→0 (100 steps) or fewer.</p>` },
  { type:'text', body:`<h3>The DDIM Update Rule</h3><p>Given x_t and the predicted noise ε_θ(x_t, t), DDIM computes x_{t-1} as:</p><pre><code>x_{t-1} = √ᾱ_{t-1} · ( (x_t − √(1−ᾱ_t)·ε_θ) / √ᾱ_t )  +  √(1−ᾱ_{t-1}) · ε_θ</code></pre><p>The first term is the predicted x_0 rescaled to timestep t-1; the second term "re-noises" to match the noise level at t-1. When η = 0, no stochastic noise is added and the process is fully deterministic — same initial noise gives same final image.</p>` },
  { type:'code', lang:'python', src:`import math
import torch
import torch.nn as nn
import matplotlib.pyplot as plt
from sklearn.datasets import make_moons

T = 1000
betas = torch.linspace(1e-4, 0.02, T)
alpha_bars = torch.cumprod(1 - betas, dim=0)

class Denoiser(nn.Module):
    """Tiny noise-prediction network for 2-D points — it plays the U-Net's role."""
    def __init__(self, hidden=128):
        super().__init__()
        self.net = nn.Sequential(nn.Linear(2 + 32, hidden), nn.SiLU(), nn.Linear(hidden, hidden), nn.SiLU(),
                                 nn.Linear(hidden, hidden), nn.SiLU(), nn.Linear(hidden, 2))
    def forward(self, x, t):
        freqs = torch.exp(-math.log(1000) * torch.arange(16) / 16)
        args = t[:, None].float() * freqs[None]
        return self.net(torch.cat([x, args.sin(), args.cos()], dim=1))

# Train a DDPM on the "two moons" toy dataset
torch.manual_seed(0)
data = torch.tensor(make_moons(4000, noise=0.05, random_state=0)[0], dtype=torch.float32)
data = (data - data.mean(0)) / data.std(0)
model = Denoiser()
opt = torch.optim.Adam(model.parameters(), lr=2e-3)
for step in range(4000):
    x0 = data[torch.randint(0, len(data), (512,))]
    t = torch.randint(0, T, (512,))
    eps = torch.randn_like(x0)
    ab = alpha_bars[t][:, None]
    loss = ((model(ab.sqrt() * x0 + (1 - ab).sqrt() * eps, t) - eps) ** 2).mean()
    opt.zero_grad(); loss.backward(); opt.step()
print(f"training loss after 4,000 steps: {loss.item():.3f}")

@torch.no_grad()
def ddpm_sample(model, n):
    """Original DDPM: T stochastic steps."""
    x = torch.randn(n, 2)
    for t in range(T - 1, -1, -1):
        eps = model(x, torch.full((n,), t))
        mean = (x - betas[t] / (1 - alpha_bars[t]).sqrt() * eps) / (1 - betas[t]).sqrt()
        x = mean + betas[t].sqrt() * torch.randn_like(x) if t > 0 else mean
    return x

@torch.no_grad()
def ddim_sample(model, n, steps=50):
    """DDIM (η = 0): deterministic, and it can skip timesteps."""
    timesteps = torch.linspace(T - 1, 0, steps).long()   # evenly spaced subset of the T steps
    x = torch.randn(n, 2)                                 # start from noise
    for i, t in enumerate(timesteps):
        eps = model(x, torch.full((n,), int(t)))          # predict the noise
        ab_t = alpha_bars[t]
        x0_pred = (x - (1 - ab_t).sqrt() * eps) / ab_t.sqrt()   # predicted clean sample
        if i == len(timesteps) - 1:
            return x0_pred
        ab_prev = alpha_bars[timesteps[i + 1]]
        x = ab_prev.sqrt() * x0_pred + (1 - ab_prev).sqrt() * eps   # re-noise to the next (lower) level

def closeness(samples):
    """Mean distance from each sample to its nearest real point (lower = closer to the data)."""
    return torch.cdist(samples, data).min(1).values.mean().item()

runs = {"DDPM · 1000 steps": (ddpm_sample, {}, 1000), "DDIM · 50 steps": (ddim_sample, {"steps": 50}, 50),
        "DDIM · 10 steps": (ddim_sample, {"steps": 10}, 10)}
samples = {}
for name, (fn, kwargs, calls) in runs.items():
    torch.manual_seed(1)
    samples[name] = fn(model, 2000, **kwargs)
    print(f"{name:<18} {calls:>5} network calls   mean distance to data {closeness(samples[name]):.3f}")

fig, axes = plt.subplots(1, 4, figsize=(14, 3.6))
for ax, (title, pts) in zip(axes, [("training data", data)] + list(samples.items())):
    ax.scatter(pts[:, 0], pts[:, 1], s=1.5, alpha=0.5)
    ax.set_xlim(-2.5, 2.5); ax.set_ylim(-2.5, 2.5); ax.set_title(title, fontsize=10); ax.set_xticks([]); ax.set_yticks([])
plt.tight_layout(); plt.show()`, out: `training loss after 4,000 steps: 0.236
DDPM · 1000 steps   1000 network calls   mean distance to data 0.033
DDIM · 50 steps       50 network calls   mean distance to data 0.041
DDIM · 10 steps       10 network calls   mean distance to data 0.061`},
    { type:'figure', src:'assets/lessons/genai/charts/genai-w5-l4-0.webp', alt:'Chart: training data / DDPM · 1000 steps / DDIM · 50 steps / DDIM · 10 steps', caption:'What you should see when you run the code above.' },
  { type:'text', body:`<h3>Later Improvements</h3><p>DDIM sparked a line of faster samplers: <strong>DPM-Solver</strong> uses high-order ODE solvers (converges faster), <strong>DPM-Solver++</strong> further improves by solving in x-prediction space. <strong>PNDM</strong> uses pseudo-numerical methods from traditional ODE literature. All achieve high-quality samples in 10–25 steps compared to DDPM's 1000 — a 40–100× speedup without model changes.</p>` },
    { type:'exercise', title:`DDIM with a perfect model`, body:`If the whole 'dataset' is one point x*, the ideal noise prediction is known exactly: ε(x_t, t) = (x_t − √ᾱ_t·x*) / √(1−ᾱ_t). Run DDIM with 100, 10 and 2 steps from the same noise. Where does it land, and is it deterministic?`, hint:`Start from the lesson's code above — the solution reuses the same building blocks. Compare your printed numbers with the solution's.`, solution:`import torch

T = 1000
alpha_bars = torch.cumprod(1 - torch.linspace(1e-4, 0.02, T), dim=0)
target = torch.tensor([1.0, -1.0])

def oracle(x, t):                                     # the perfect noise predictor for a one-point dataset
    return (x - alpha_bars[t].sqrt() * target) / (1 - alpha_bars[t]).sqrt()

def ddim(x, steps):
    ts = torch.linspace(T - 1, 0, steps).long()
    for i, t in enumerate(ts):
        eps = oracle(x, t)
        x0 = (x - (1 - alpha_bars[t]).sqrt() * eps) / alpha_bars[t].sqrt()
        if i == len(ts) - 1:
            return x0
        nxt = ts[i + 1]
        x = alpha_bars[nxt].sqrt() * x0 + (1 - alpha_bars[nxt]).sqrt() * eps
    return x

torch.manual_seed(0)
noise = torch.randn(3, 2)
for steps in (100, 10, 2):
    print(f"{steps:>3} steps →", ddim(noise.clone(), steps).numpy().round(4).tolist())
print("same noise twice → identical result:", torch.equal(ddim(noise.clone(), 10), ddim(noise.clone(), 10)))` },
    { type:'mistakes', lang:`python`, items:[{ title:`Float timesteps used as indices`, wrong:`alpha_bars[torch.linspace(999, 0, 50)]`, right:`torch.linspace(999, 0, 50).long()`, why:`Indexing needs integer tensors; .long() also makes the rounding explicit.` }, { title:`Expecting DDIM to need retraining`, wrong:`train a separate DDIM model`, right:`reuse the DDPM model, change the sampler`, why:`DDIM is a different sampler for the same trained noise predictor.` }] },
    { type:'resources', items:[{ title:`Denoising Diffusion Implicit Models`, url:`https://arxiv.org/abs/2010.02502`, kind:`Paper` }, { title:`Diffusers — schedulers overview`, url:`https://huggingface.co/docs/diffusers/api/schedulers/overview`, kind:`Docs` }] }
  ]};

L['genai-w5-l5'] = {
  colab: 'assets/notebooks/genai/week-5.ipynb', duration_mins: 22, sections: [
  { type:'text', body:`<h2>Classifier-Free Guidance</h2><p>Unconditional diffusion models generate diverse samples — but for applications you want <em>conditional</em> generation: "generate a photo of a cat" or "generate an image matching this style." <strong>Classifier guidance</strong> (Dhariwal & Nichol, 2021) showed you could steer generation using the gradient of a classifier's output — but it requires training a separate noise-robust classifier. <strong>Classifier-free guidance (CFG)</strong> (Ho & Salimans, 2022) achieves the same without any classifier.</p>` },
  { type:'text', body:`<h3>How CFG Works</h3><p>Train a single conditional model ε_θ(x_t, t, c) that accepts a condition c (e.g. a text embedding). During training, randomly drop the condition (replace c with a null token ∅) ~10–20% of the time — this teaches the model to handle both conditioned and unconditioned generation.</p><p>At inference, run the model twice per step: once with the condition, once without. Interpolate the predicted noises:</p><pre><code>ε̃ = ε_θ(x_t, t, ∅) + γ · (ε_θ(x_t, t, c) − ε_θ(x_t, t, ∅))</code></pre><p>γ is the <strong>guidance scale</strong>. γ = 1 gives conditional generation. γ > 1 amplifies the conditioning signal — pushing generated images toward more "classically" conditioned outputs, trading diversity for prompt fidelity.</p>` },
  { type:'code', lang:'python', src:`import math
import torch
import torch.nn as nn
import matplotlib.pyplot as plt
from sklearn.datasets import make_moons

T = 1000
alpha_bars = torch.cumprod(1 - torch.linspace(1e-4, 0.02, T), dim=0)
NULL = 2                                          # label id for "no condition" (∅)

class CondDenoiser(nn.Module):
    """Noise predictor conditioned on a class label (0 = upper moon, 1 = lower moon, 2 = ∅)."""
    def __init__(self, hidden=128):
        super().__init__()
        self.label = nn.Embedding(3, 16)
        self.net = nn.Sequential(nn.Linear(2 + 32 + 16, hidden), nn.SiLU(), nn.Linear(hidden, hidden), nn.SiLU(),
                                 nn.Linear(hidden, hidden), nn.SiLU(), nn.Linear(hidden, 2))
    def forward(self, x, t, c):
        freqs = torch.exp(-math.log(1000) * torch.arange(16) / 16)
        args = t[:, None].float() * freqs[None]
        return self.net(torch.cat([x, args.sin(), args.cos(), self.label(c)], dim=1))

torch.manual_seed(0)
X, y = make_moons(4000, noise=0.05, random_state=0)
data, labels = torch.tensor(X, dtype=torch.float32), torch.tensor(y)
data = (data - data.mean(0)) / data.std(0)
model = CondDenoiser()
opt = torch.optim.Adam(model.parameters(), lr=2e-3)
for step in range(5000):
    idx = torch.randint(0, len(data), (512,))
    x0, c = data[idx], labels[idx].clone()
    c[torch.rand(512) < 0.15] = NULL              # drop the condition 15% of the time → one model learns both
    t = torch.randint(0, T, (512,)); eps = torch.randn_like(x0)
    ab = alpha_bars[t][:, None]
    loss = ((model(ab.sqrt() * x0 + (1 - ab).sqrt() * eps, t, c) - eps) ** 2).mean()
    opt.zero_grad(); loss.backward(); opt.step()

@torch.no_grad()
def cfg_ddim_sample(model, n, label, guidance_scale, steps=50):
    """Classifier-free guided DDIM sampling."""
    timesteps = torch.linspace(T - 1, 0, steps).long()
    cond, null = torch.full((n,), label), torch.full((n,), NULL)
    x = torch.randn(n, 2)
    for i, t in enumerate(timesteps):
        tt = torch.full((2 * n,), int(t))
        # one batched call: unconditional and conditional predictions together
        eps_uncond, eps_cond = model(torch.cat([x, x]), tt, torch.cat([null, cond])).chunk(2)
        eps = eps_uncond + guidance_scale * (eps_cond - eps_uncond)     # CFG
        ab_t = alpha_bars[t]
        x0_pred = (x - (1 - ab_t).sqrt() * eps) / ab_t.sqrt()
        if i == len(timesteps) - 1:
            return x0_pred
        ab_prev = alpha_bars[timesteps[i + 1]]
        x = ab_prev.sqrt() * x0_pred + (1 - ab_prev).sqrt() * eps
    return x

results = {}
for gs in [0.0, 1.0, 3.0, 7.0]:
    torch.manual_seed(1)
    s = cfg_ddim_sample(model, 2000, label=0, guidance_scale=gs)
    on_target = (labels[torch.cdist(s, data).argmin(1)] == 0).float().mean()   # does it look like the upper moon?
    results[gs] = s
    print(f"guidance {gs:>3}: {on_target:6.1%} of samples on the requested moon   spread (std) {s.std(0).mean():.2f}")

fig, axes = plt.subplots(1, 4, figsize=(14, 3.6))
for ax, (gs, pts) in zip(axes, results.items()):
    ax.scatter(data[:, 0], data[:, 1], s=1, c="lightgrey")
    ax.scatter(pts[:, 0], pts[:, 1], s=1.5, alpha=0.6)
    name = "γ = 0 (unconditional)" if gs == 0 else f"γ = {gs:g}"
    ax.set_title(name + ", asking for the upper moon", fontsize=10)
    ax.set_xlim(-3, 3); ax.set_ylim(-3, 3); ax.set_xticks([]); ax.set_yticks([])
plt.tight_layout(); plt.show()`, out: `guidance 0.0:  55.2% of samples on the requested moon   spread (std) 0.93
guidance 1.0:  98.8% of samples on the requested moon   spread (std) 0.68
guidance 3.0: 100.0% of samples on the requested moon   spread (std) 0.48
guidance 7.0: 100.0% of samples on the requested moon   spread (std) 0.38`},
    { type:'figure', src:'assets/lessons/genai/charts/genai-w5-l5-0.webp', alt:'Chart: γ = 0 (unconditional), asking for the upper moon / γ = 1, asking for the upper moon / γ = 3, asking for the upper moon / γ = 7, asking for the upper moon', caption:'What you should see when you run the code above.' },
  { type:'tip', body:`CFG is why Stable Diffusion has a "CFG scale" slider. Higher values = more literal prompt interpretation but more saturated/unnatural images. Most users find 6–9 optimal for photorealism; anime/illustration styles often use 5–7. Values above 12 cause artefacts (oversaturation, unnatural lighting).` },
  { type:'figure', src:`assets/lessons/genai/charts/sd-cfg-sweep.webp`, alt:`Four Stable Diffusion 1.5 images of the same prompt and seed at guidance scales 1, 3, 7.5 and 15`, caption:`Real Stable Diffusion 1.5 output, same seed: too little guidance ignores the prompt, too much over-saturates.` },
    { type:'exercise', title:'Implement a Minimal DDPM Training Loop', body:`Write a training loop for a small DDPM on a toy dataset (e.g. scikit-learn's two moons, or MNIST). The loop should: (1) sample a random timestep t for each example, (2) compute x_t using the closed-form formula, (3) predict the noise with a simple MLP, (4) compute MSE loss and update. Train for 100 iterations and verify the loss decreases.`, hint:`Use T=100 steps and a simple 3-layer MLP for fast iteration. The time embedding can just be a learned lookup table (nn.Embedding(T, 64)) for a toy model.`, solution:`import torch, torch.nn as nn
from sklearn.datasets import make_moons

torch.manual_seed(0)
data=torch.tensor(make_moons(4000,noise=0.05,random_state=0)[0],dtype=torch.float32)
T=100; betas=torch.linspace(1e-4,0.02,T); alphas=1-betas; abars=torch.cumprod(alphas,0)
class ToyDDPM(nn.Module):
    def __init__(self): super().__init__(); self.te=nn.Embedding(T,64); self.net=nn.Sequential(nn.Linear(2+64,128),nn.ReLU(),nn.Linear(128,2))
    def forward(self,x,t): return self.net(torch.cat([x,self.te(t)],dim=-1))

model=ToyDDPM(); opt=torch.optim.Adam(model.parameters(),lr=1e-3)
for step in range(200):
    x0=data[torch.randint(0,len(data),(256,))]  # a batch of real 2-D points
    t=torch.randint(0,T,(256,))
    ab=abars[t].unsqueeze(1); noise=torch.randn_like(x0)
    xt=ab.sqrt()*x0+(1-ab).sqrt()*noise
    pred=model(xt,t); loss=((pred-noise)**2).mean()
    opt.zero_grad(); loss.backward(); opt.step()
    if step%50==0: print(f"Step {step}: loss={loss.item():.4f}")` },
    { type:'mistakes', lang:`python`, items:[{ title:`Never dropping the condition in training`, wrong:`always train with the text embedding`, right:`replace it with ∅ for ~10–20% of batches`, why:`CFG needs an unconditional prediction; without condition dropout the model has never learned one.` }, { title:`Maxing the guidance scale`, wrong:`guidance_scale=20`, right:`start around 5–8 (SD 1.5) or 3.5–5 (SD 3.5, FLUX)`, why:`High guidance over-saturates colours and collapses variety.` }] },
    { type:'resources', items:[{ title:`Classifier-Free Diffusion Guidance`, url:`https://arxiv.org/abs/2207.12598`, kind:`Paper` }, { title:`Sander Dieleman — Guidance: a cheat code for diffusion models`, url:`https://sander.ai/2022/05/26/guidance.html`, kind:`Article` }] }
  ]};

L['genai-w5-quiz'] = { duration_mins: 10, sections: [
  { type:'text', body:`<h2>Module 5 Quiz</h2><p>Test your knowledge of diffusion models, score matching, and fast sampling techniques.</p>` }
]};

/* ── MODULE 6: Stable Diffusion & ControlNet ── */

L['genai-w6-l1'] = {
  colab: 'assets/notebooks/genai/week-6.ipynb', duration_mins: 20, sections: [
  { type:'text', body:`<h2>Latent Diffusion Models</h2><p>Standard pixel-space diffusion models (DDPM, NCSN) operate directly on raw images — an 512×512 image is a 786,432-dimensional vector. Running 1000 denoising steps in this space is enormously expensive. <strong>Latent Diffusion Models (LDM)</strong> (Rombach et al., 2022) solve this by running the diffusion process in a compressed <em>latent space</em> instead of pixel space.</p><p>The key insight: most of the information in an image can be compressed into a much smaller latent code without losing perceptual quality. An 8× spatial compression (factor 8 in each dimension) reduces a 512×512×3 image to a 64×64×4 latent — 48× fewer numbers (64× fewer spatial positions). Every denoising step works on that small latent, which is what made high-resolution diffusion affordable on consumer GPUs.</p>` },
  { type:'text', body:`<h3>The Two-Stage Architecture</h3><p><strong>Stage 1 — Autoencoder pre-training:</strong> Train a VQ-GAN or KL-regularised autoencoder (E, D) to encode images into compact latent codes: z = E(x), x̂ = D(z). Train this separately until reconstruction quality is high. Then freeze it.<br><br><strong>Stage 2 — Diffusion in latent space:</strong> Run standard DDPM/DDIM on z (the latent codes), not on x (pixels). The denoising U-Net operates entirely in the z space. At inference, denoise z_T → z_0, then decode: x = D(z_0).</p>` },
  { type:'code', lang:'python', src:`# Stage 1 of a latent diffusion model, for real: Stable Diffusion 1.5's VAE
import math
import torch
import matplotlib.pyplot as plt
from diffusers import AutoencoderKL
from skimage import data, transform as sk_transform

vae = AutoencoderKL.from_pretrained("stable-diffusion-v1-5/stable-diffusion-v1-5", subfolder="vae").eval()
sf = vae.config.scaling_factor                     # 0.18215 for SD 1.x — rescales latents to unit variance
img = sk_transform.resize(data.chelsea()[:, 75:375], (512, 512))     # a 512×512 RGB photo in [0, 1]
x = torch.tensor(img, dtype=torch.float32).permute(2, 0, 1)[None] * 2 - 1

with torch.no_grad():
    latent = vae.encode(x).latent_dist.mean * sf   # encode once
    recon = vae.decode(latent / sf).sample         # (diffusion would denoise in between)

print(f"image  {tuple(x.shape)} = {x.numel():,} numbers")
print(f"latent {tuple(latent.shape)} = {latent.numel():,} numbers ({x.numel() / latent.numel():.0f}× fewer)")
print(f"scaled latent: mean {latent.mean():.2f}, std {latent.std():.2f}")
mse = (((recon.clamp(-1, 1) - x) / 2) ** 2).mean().item()
print(f"reconstruction PSNR: {10 * math.log10(1 / mse):.1f} dB")

fig = plt.figure(figsize=(12, 4))
ax = fig.add_subplot(1, 6, (1, 2)); ax.imshow(img); ax.set_title("original 512×512×3", fontsize=10); ax.axis("off")
for c in range(4):
    ax = fig.add_subplot(2, 6, [3, 4, 9, 10][c]); ax.imshow(latent[0, c], cmap="coolwarm"); ax.axis("off")
    ax.set_title(f"latent channel {c}", fontsize=8)
ax = fig.add_subplot(1, 6, (5, 6)); ax.imshow(((recon[0].permute(1, 2, 0) + 1) / 2).clamp(0, 1)); ax.axis("off")
ax.set_title("decoded from 64×64×4", fontsize=10)
plt.tight_layout(); plt.show()`, out: `image  (1, 3, 512, 512) = 786,432 numbers
latent (1, 4, 64, 64) = 16,384 numbers (48× fewer)
scaled latent: mean 0.13, std 0.75
reconstruction PSNR: 32.9 dB`},
    { type:'figure', src:'assets/lessons/genai/charts/genai-w6-l1-0.webp', alt:'Chart: original 512×512×3 / latent channel 0 / latent channel 1 / latent channel 2 / latent channel 3 / decoded from 64×64×4', caption:'What you should see when you run the code above.' },
  { type:'text', body:`<h3>Why KL or VQ Regularisation?</h3><p>A plain autoencoder might learn arbitrarily scaled, discontinuous latent spaces — diffusion would struggle. Two approaches fix this:</p><ul><li><strong>KL regularisation:</strong> Add a small KL penalty to push the latent distribution toward N(0, I). SD 1.x uses this ("KL-VAE"). The latent space is continuous and roughly unit-Gaussian — diffusion's native noise.</li><li><strong>VQ (vector quantisation):</strong> Quantise latents to a discrete codebook — forces a clean, bounded representation. Better for highly structured domains but less flexible for conditioning.</li></ul>` },
  { type:'tip', body:`Stable Diffusion 1.x uses a KL-regularised VAE with 4 latent channels. The channels are not individually meaningful (none of them is "depth") — they are simply a compact code the decoder can turn back into pixels. The VAE and the CLIP text encoder stay frozen while the diffusion model trains; only the U-Net learns. SDXL retrained the same VAE architecture with better settings, and SD 3.x moved to a 16-channel VAE for finer detail.` },
    { type:'exercise', title:`Latent sizes across model generations`, body:`For each model compute the latent shape and the compression ratio: SD 1.5 at 512 and 768 px (8× downsampling, 4 channels), SDXL at 1024 px (8×, 4 channels), SD 3.5 / FLUX at 1024 px (8×, 16 channels). Also print the number of spatial positions attention has to cover.`, hint:`Start from the lesson's code above — the solution reuses the same building blocks. Compare your printed numbers with the solution's.`, solution:`configs = [("SD 1.5", 512, 8, 4), ("SD 1.5 at 768", 768, 8, 4), ("SDXL", 1024, 8, 4), ("SD 3.5 / FLUX", 1024, 8, 16)]
for name, px, f, ch in configs:
    lat = px // f
    ratio = px * px * 3 / (lat * lat * ch)
    print(f"{name:<14} {px}×{px}×3 → {lat}×{lat}×{ch}   {ratio:4.0f}× fewer numbers   {lat * lat:>6,} positions for attention")
print("More latent channels keep more detail (better text and faces) at the cost of a less compressed latent.")` },
    { type:'mistakes', lang:`python`, items:[{ title:`Forgetting the latent scaling factor`, wrong:`latents = vae.encode(x).latent_dist.sample()`, right:`... .sample() * vae.config.scaling_factor`, why:`The diffusion model was trained on scaled latents; unscaled ones have the wrong variance.` }, { title:`Encoding images in [0, 1]`, wrong:`vae.encode(to_tensor(img))`, right:`vae.encode(to_tensor(img) * 2 - 1)`, why:`SD's VAE expects inputs in [-1, 1]; [0, 1] inputs give washed-out reconstructions.` }] },
    { type:'resources', items:[{ title:`High-Resolution Image Synthesis with Latent Diffusion Models`, url:`https://arxiv.org/abs/2112.10752`, kind:`Paper` }, { title:`Diffusers — AutoencoderKL`, url:`https://huggingface.co/docs/diffusers/api/models/autoencoderkl`, kind:`Docs` }] }
  ]};

L['genai-w6-l2'] = {
  colab: 'assets/notebooks/genai/week-6.ipynb', duration_mins: 25, sections: [
  { type:'text', body:`<h2>Stable Diffusion Architecture</h2><p>Stable Diffusion (SD) is an LDM trained at scale on web image-text pairs — SD 1.x on subsets of LAION-5B (the English LAION-2B set, then a high-aesthetic subset). Three neural networks work together to enable text-to-image generation.</p><h3>Component 1: VAE (Variational Autoencoder)</h3><p>Encoder maps 512×512×3 images to 64×64×4 latents. Decoder maps back. The VAE is pre-trained on images and frozen during the main diffusion training. Inference: only the decoder runs (we only need to go latent → pixel at the end).</p>` },
  { type:'figure', src:`assets/lessons/genai/diagrams/stable-diffusion.svg`, alt:`Prompt into the CLIP text encoder, a U-Net denoising a 64×64×4 latent for 25–50 steps, and the VAE decoder producing a 512×512 image`, caption:`Three networks: only the U-Net was trained for text-to-image.` },
    { type:'text', body:`<h3>Component 2: CLIP Text Encoder</h3><p>OpenAI's CLIP model encodes the text prompt into a sequence of 77 token embeddings (each 768-dimensional for SD 1.x, 1024 for SD 2.x). These embeddings capture the semantic meaning of the prompt. The text encoder is also frozen during diffusion training — only the U-Net learns to attend to its outputs.</p><h3>Component 3: The Diffusion U-Net</h3><p>The only part that is actually trained for the text-to-image task. Accepts: (1) noisy latent x_t, (2) timestep t, (3) CLIP text embeddings. Outputs: predicted noise ε. Architecture additions vs standard U-Net:</p><ul><li><strong>Cross-attention layers:</strong> In every transformer block in the U-Net, spatial features attend to CLIP text tokens. This is how the prompt steers generation — the visual features literally attend to the words.</li><li><strong>Spatial transformers:</strong> Each resolution level has residual blocks interleaved with spatial transformer blocks (self-attention + cross-attention + FFN).</li></ul>` },
  { type:'code', lang:'python', src:`# Simplified cross-attention for text conditioning in the U-Net
import torch
import torch.nn as nn

class CrossAttention(nn.Module):
    """Spatial features (queries) attend to text token embeddings (keys and values)."""
    def __init__(self, spatial_dim, text_dim, heads=8):
        super().__init__()
        self.heads = heads
        self.q = nn.Linear(spatial_dim, spatial_dim, bias=False)
        self.k = nn.Linear(text_dim, spatial_dim, bias=False)
        self.v = nn.Linear(text_dim, spatial_dim, bias=False)
        self.out = nn.Linear(spatial_dim, spatial_dim)

    def forward(self, x, context):
        # x: [B, HW, spatial_dim] — flattened spatial features
        # context: [B, L, text_dim] — CLIP token embeddings (L = 77 in Stable Diffusion)
        B, N, C = x.shape
        L = context.shape[1]
        H = self.heads; D = C // H
        Q = self.q(x).reshape(B, N, H, D).transpose(1, 2)        # image queries
        K = self.k(context).reshape(B, L, H, D).transpose(1, 2)  # text keys
        V = self.v(context).reshape(B, L, H, D).transpose(1, 2)  # text values
        attn = ((Q @ K.transpose(-2, -1)) / D ** 0.5).softmax(-1)  # [B, H, N, L]
        out = (attn @ V).transpose(1, 2).reshape(B, N, C)
        return self.out(out), attn

torch.manual_seed(0)
xattn = CrossAttention(spatial_dim=320, text_dim=768)        # sizes from SD 1.5's first U-Net level
features = torch.randn(1, 64 * 64, 320)                      # a 64×64 latent feature map, flattened
text = torch.randn(1, 77, 768)                               # 77 CLIP token embeddings
out, attn = xattn(features, text)
print("output:", tuple(out.shape), "— same shape as the image features")
print("attention:", tuple(attn.shape), "— for every head and spatial position, weights over the 77 tokens")
print("weights per position sum to:", round(attn[0, 0, 0].sum().item(), 4))
# Each spatial position attends to all 77 text tokens — it learns which words matter where`, out: `output: (1, 4096, 320) — same shape as the image features
attention: (1, 8, 4096, 77) — for every head and spatial position, weights over the 77 tokens
weights per position sum to: 1.0`},
  { type:'text', body:`<h3>Full Inference Pipeline</h3><pre><code>1. Encode prompt → CLIP text embeddings (77 × 768)
2. Optionally encode negative prompt for CFG
3. Sample noise: z_T ~ N(0,I) in 64×64×4 latent space
4. Loop 50 DDIM steps:
   a. Predict ε_uncond = U-Net(z_t, t, null_emb)
   b. Predict ε_cond   = U-Net(z_t, t, text_emb)
   c. ε_guided = ε_uncond + 7.5 * (ε_cond − ε_uncond)  [CFG]
   d. DDIM step → z_{t-1}
5. VAE decode: z_0 → 512×512×3 image</code></pre>` },
  { type:'code', lang:`python`, src:`# The full pipeline in a few lines (a GPU takes seconds; a CPU takes a few minutes in float32)
import torch
import matplotlib.pyplot as plt
from diffusers import StableDiffusionPipeline, DPMSolverMultistepScheduler

device = "cuda" if torch.cuda.is_available() else "cpu"
dtype = torch.float16 if device == "cuda" else torch.float32
pipe = StableDiffusionPipeline.from_pretrained("stable-diffusion-v1-5/stable-diffusion-v1-5", torch_dtype=dtype).to(device)
pipe.scheduler = DPMSolverMultistepScheduler.from_config(pipe.scheduler.config)   # good images in ~25 steps
count = lambda m: f"{sum(p.numel() for p in m.parameters()) / 1e6:.0f}M"
print(f"U-Net {count(pipe.unet)} · CLIP text encoder {count(pipe.text_encoder)} · VAE {count(pipe.vae)} parameters")

prompt = "a watercolour painting of a lighthouse on a cliff at sunset"
tokens = pipe.tokenizer(prompt, padding="max_length", max_length=77, return_tensors="pt")
with torch.no_grad():
    text_emb = pipe.text_encoder(tokens.input_ids.to(device))[0]
print("prompt embeddings fed to cross-attention:", tuple(text_emb.shape))

image = pipe(prompt, num_inference_steps=25, guidance_scale=7.5,
             generator=torch.Generator("cpu").manual_seed(42)).images[0]
print("generated:", image.size)
plt.figure(figsize=(5, 5)); plt.imshow(image); plt.axis("off"); plt.title(prompt, fontsize=9); plt.show()`, out: `U-Net 860M · CLIP text encoder 123M · VAE 84M parameters
prompt embeddings fed to cross-attention: (1, 77, 768)
generated: (512, 512)` },
    { type:'figure', src:'assets/lessons/genai/charts/genai-w6-l2-1.webp', alt:'Chart: a watercolour painting of a lighthouse on a cliff at sunset', caption:'What you should see when you run the code above.' },
    { type:'tip', body:`SDXL (Stable Diffusion XL) adds a second text encoder (OpenCLIP ViT-G), trains at native 1024×1024, can hand the final low-noise steps to a separate refiner model, and uses a U-Net about three times larger (2.6B parameters vs 860M). SD 3.x replaces the U-Net with a Diffusion Transformer (DiT) and uses three separate text encoders (CLIP-L, CLIP-G, T5-XXL).` },
    { type:'exercise', title:`What happens after 77 tokens?`, body:`Load the CLIP tokenizer Stable Diffusion 1.x uses (openai/clip-vit-large-patch14), tokenise a long prompt, and print which words fall beyond the 77-token limit and are silently ignored.`, hint:`Start from the lesson's code above — the solution reuses the same building blocks. Compare your printed numbers with the solution's.`, solution:`from transformers import CLIPTokenizer

tok = CLIPTokenizer.from_pretrained("openai/clip-vit-large-patch14")
prompt = ("a highly detailed digital painting of an ancient library carved into a mountain, warm candle light, "
          "towering shelves of leather books, a spiral staircase, floating dust in sunbeams, a sleeping orange cat "
          "on a reading desk, intricate wood carvings, volumetric lighting, cinematic composition, ultra sharp focus, "
          "rich colours, by a master illustrator, trending art style, 8k resolution, wide angle lens, golden hour glow, "
          "with a small red umbrella leaning against the desk")
ids = tok(prompt).input_ids
print("tokens including start and end:", len(ids))
print("the model never sees:", repr(tok.decode(ids[76:-1])))
print("Put the important words first, or split the prompt (diffusers can encode long prompts in chunks with extra tools).")` },
    { type:'mistakes', lang:`python`, items:[{ title:`float16 on a CPU`, wrong:`torch_dtype=torch.float16 on CPU`, right:`float16 on CUDA, float32 on CPU`, why:`Many CPU kernels don't support half precision; you get errors or garbage.` }, { title:`Old model repo ids`, wrong:`"runwayml/stable-diffusion-v1-5"`, right:`"stable-diffusion-v1-5/stable-diffusion-v1-5"`, why:`The original repository was removed in 2024; the community mirror is the current home.` }] },
    { type:'resources', items:[{ title:`Stable Diffusion with Diffusers (blog)`, url:`https://huggingface.co/blog/stable_diffusion`, kind:`Article` }, { title:`SDXL: Improving Latent Diffusion Models`, url:`https://arxiv.org/abs/2307.01952`, kind:`Paper` }] }
  ]};

L['genai-w6-l3'] = {
  colab: 'assets/notebooks/genai/week-6.ipynb', duration_mins: 18, sections: [
  { type:'text', body:`<h2>DreamBooth Fine-Tuning</h2><p>Stable Diffusion is trained on billions of images — it knows what "a dog" looks like in general. But what if you want to generate <em>your specific dog</em> (Fluffy, a golden retriever) in new scenes? <strong>DreamBooth</strong> (Ruiz et al., 2022) fine-tunes the entire diffusion model on just 3–30 photos of a specific subject, binding it to a special token like [V].</p><p>After training: "a [V] dog in Paris" generates Fluffy in front of the Eiffel Tower. The subject identity is preserved; the scene is generated.</p>` },
  { type:'text', body:`<h3>The Training Setup</h3><p>Fine-tune the full U-Net (and optionally the text encoder) on: (1) subject images paired with the prompt "a [V] dog", and (2) a small set of regularisation images ("a dog") to prevent catastrophic forgetting of what generic dogs look like. [V] is a rare token the model has little prior meaning for — the paper and the diffusers examples use "sks".</p><p><strong>Prior preservation loss:</strong> Half the training batch uses real generated samples of the class ("a dog") with normal captions. This prevents the model from forgetting its original priors while it learns the specific subject.</p>` },
  { type:'figure', src:`assets/lessons/genai/diagrams/dreambooth.svg`, alt:`Your subject photos and generated class images both train the U-Net, which then generates the subject in new scenes`, caption:`The prior-preservation images stop the model forgetting what an ordinary dog looks like.` },
    { type:'code', lang:'bash', src:`# DreamBooth with the official diffusers example script (needs a GPU — the LoRA version fits a free Colab T4)
git clone https://github.com/huggingface/diffusers
cd diffusers/examples/dreambooth
pip install -r requirements.txt
accelerate launch train_dreambooth_lora.py \\
  --pretrained_model_name_or_path="stable-diffusion-v1-5/stable-diffusion-v1-5" \\
  --instance_data_dir="./my_dog" \\
  --instance_prompt="a photo of sks dog" \\
  --with_prior_preservation --prior_loss_weight=1.0 \\
  --class_data_dir="./class_dog" --class_prompt="a photo of dog" --num_class_images=200 \\
  --resolution=512 --train_batch_size=1 \\
  --learning_rate=1e-4 --max_train_steps=500 \\
  --output_dir="./dreambooth-sks-dog"
# ./my_dog holds your 5–20 photos; the script generates the 200 "class" images itself (prior preservation)`},
  { type:'text', body:`<h3>DreamBooth Limitations</h3><ul><li><strong>Full model fine-tune:</strong> One DreamBooth model per subject — can't easily combine two subjects or share models</li><li><strong>Identity drift:</strong> Without careful regularisation, the model forgets how to generate other subjects of the same class</li><li><strong>Compute and storage:</strong> every subject means fine-tuning the 860M-parameter U-Net and saving another ~3.4 GB checkpoint</li></ul><p>These limitations motivated LoRA (smaller adapters) and Textual Inversion (only learn the token embedding). Modern workflows often use LoRA instead of full DreamBooth.</p>` },
  { type:'tip', body:`For portrait photography: use DreamBooth with 10–15 close-up face photos, diverse lighting. Enable face restoration (GFPGAN) post-processing. Use "a [V] person" not "a [V] [firstname]" — the model doesn't know your name. Avoid blur, occlusions, or accessories that change across shots.` },
    { type:'exercise', title:`Prepare a DreamBooth training folder`, body:`Write prepare(folder): skip exact duplicates (hash the pixels), warn about small images, centre-crop to a square and resize to 512×512. Test it on a few stand-in photos made from scikit-image's cat picture.`, hint:`Start from the lesson's code above — the solution reuses the same building blocks. Compare your printed numbers with the solution's.`, solution:`import hashlib
from pathlib import Path
from PIL import Image
from skimage import data

folder = Path("my_subject"); folder.mkdir(exist_ok=True)
cat = data.chelsea()                                        # stand-in for your 5–20 photos of ONE subject
for i, arr in enumerate([cat, cat[:, ::-1], cat[20:280, 60:400], cat, cat[100:280, 150:330]]):
    Image.fromarray(arr.copy()).save(folder / f"photo_{i}.png")

def prepare(folder, out="prepared", size=512, min_side=384):
    out = Path(out); out.mkdir(exist_ok=True)
    seen, notes = {}, []
    for p in sorted(Path(folder).glob("*.png")):
        img = Image.open(p).convert("RGB")
        digest = hashlib.md5(img.tobytes()).hexdigest()
        if digest in seen:
            notes.append(f"{p.name}: duplicate of {seen[digest]} — skipped"); continue
        seen[digest] = p.name
        if min(img.size) < min_side:
            notes.append(f"{p.name}: short side only {min(img.size)} px — will look soft")
        s = min(img.size)
        left, top = (img.width - s) // 2, (img.height - s) // 2
        img.crop((left, top, left + s, top + s)).resize((size, size), Image.LANCZOS).save(out / p.name)
    return notes

for note in prepare(folder):
    print(note)
print("ready:", sorted(p.name for p in Path("prepared").glob("*.png")))` },
    { type:'mistakes', lang:`python`, items:[{ title:`Training on photos of people without consent`, wrong:`scrape someone's social media`, right:`only your own or consenting subjects`, why:`Personalised models of real people enable deepfakes and violate privacy.` }, { title:`Skipping prior preservation`, wrong:`fine-tune on 'sks dog' images only`, right:`--with_prior_preservation --class_prompt="a photo of dog"`, why:`Without class images the model forgets ordinary dogs and every dog becomes yours.` }] },
    { type:'resources', items:[{ title:`DreamBooth paper`, url:`https://arxiv.org/abs/2208.12242`, kind:`Paper` }, { title:`Diffusers — DreamBooth training`, url:`https://huggingface.co/docs/diffusers/training/dreambooth`, kind:`Docs` }] }
  ]};

L['genai-w6-l4'] = {
  colab: 'assets/notebooks/genai/week-6.ipynb', duration_mins: 18, sections: [
  { type:'text', body:`<h2>LoRA for Image Style Adaptation</h2><p><strong>LoRA</strong> (Low-Rank Adaptation) was introduced for LLMs (Hu et al., 2021) and rapidly adopted for diffusion models. Instead of fine-tuning the whole 860M-parameter U-Net (DreamBooth), LoRA adds tiny trainable rank-decomposition matrices to the existing weight matrices and trains only these — typically 0.1–1% of the original parameters.</p><p>For a weight matrix W ∈ ℝ^{m×n}, LoRA adds: W + ΔW = W + A·B, where A ∈ ℝ^{m×r} and B ∈ ℝ^{r×n} with rank r ≪ min(m,n). Only A and B are trained. Typical r = 4, 8, 16, or 32.</p>` },
  { type:'code', lang:'python', src:`import torch
import torch.nn as nn
import matplotlib.pyplot as plt

class LoRALinear(nn.Module):
    """Drop-in replacement for nn.Linear with LoRA adaptation."""
    def __init__(self, linear: nn.Linear, rank: int = 8, alpha: float = 16.0):
        super().__init__()
        self.linear = linear        # frozen original weights
        self.rank = rank
        self.scale = alpha / rank   # scaling factor (alpha / r)
        in_f, out_f = linear.in_features, linear.out_features
        self.lora_A = nn.Linear(in_f, rank, bias=False)
        self.lora_B = nn.Linear(rank, out_f, bias=False)
        # Initialise: A random, B zero → ΔW = 0 at the start
        nn.init.kaiming_uniform_(self.lora_A.weight)
        nn.init.zeros_(self.lora_B.weight)
        linear.requires_grad_(False)          # freeze the original weight and bias

    def forward(self, x):
        return self.linear(x) + self.scale * self.lora_B(self.lora_A(x))

# 1. Wrap one layer (320 → 320, like an SD 1.5 attention projection)
torch.manual_seed(0)
base = nn.Linear(320, 320)
lora = LoRALinear(base, rank=8)
x = torch.randn(4, 320)
print("identical output before training (B = 0):", torch.allclose(lora(x), base(x)))
print(f"trainable: {sum(p.numel() for p in lora.parameters() if p.requires_grad):,} "
      f"of {sum(p.numel() for p in lora.parameters()):,} parameters")

# 2. The real Stable Diffusion 1.5 U-Net with PEFT (what diffusers uses for LoRA training)
from diffusers import UNet2DConditionModel
from peft import LoraConfig

config = UNet2DConditionModel.load_config("stable-diffusion-v1-5/stable-diffusion-v1-5", subfolder="unet")
unet = UNet2DConditionModel.from_config(config)      # the architecture only — no 3.4 GB weight download
unet.requires_grad_(False)
total = sum(p.numel() for p in unet.parameters())
TARGETS = ("to_q", "to_k", "to_v", "to_out.0")       # the attention projections
shapes = [(m.in_features, m.out_features) for n, m in unet.named_modules()
          if isinstance(m, nn.Linear) and n.endswith(TARGETS)]
unet.add_adapter(LoraConfig(r=8, lora_alpha=8, init_lora_weights="gaussian", target_modules=list(TARGETS)))
trainable = sum(p.numel() for p in unet.parameters() if p.requires_grad)
print(f"U-Net: {total / 1e6:.0f}M parameters, {len(shapes)} attention projections")
print(f"LoRA r=8: {trainable / 1e6:.2f}M trainable ({trainable / total:.2%}) ≈ {trainable * 2 / 1e6:.1f} MB at fp16")
print("formula r·(in + out) gives the same count:", sum(8 * (i + o) for i, o in shapes) == trainable)

ranks = [4, 8, 16, 32, 64, 128]
sizes_mb = [sum(r * (i + o) for i, o in shapes) * 2 / 1e6 for r in ranks]
plt.figure(figsize=(7.5, 3.6))
bars = plt.bar([str(r) for r in ranks], sizes_mb)
plt.bar_label(bars, fmt="%.1f MB")
plt.xlabel("LoRA rank r"); plt.ylabel("adapter size (MB, fp16)")
plt.title(f"LoRA file size on SD 1.5's attention layers (full U-Net ≈ {total * 2 / 1e9:.1f} GB at fp16)")
plt.show()`, out: `identical output before training (B = 0): True
trainable: 5,120 of 107,840 parameters
U-Net: 860M parameters, 128 attention projections
LoRA r=8: 1.59M trainable (0.19%) ≈ 3.2 MB at fp16
formula r·(in + out) gives the same count: True`},
    { type:'figure', src:'assets/lessons/genai/charts/genai-w6-l4-0.webp', alt:'Chart: LoRA file size on SD 1.5’s attention layers (full U-Net ≈ 1.7 GB at fp16)', caption:'What you should see when you run the code above.' },
  { type:'text', body:`<h3>LoRA Composability</h3><p>One killer feature: multiple LoRAs can be merged at inference time with user-defined weights. A character LoRA + style LoRA + lighting LoRA can be combined:</p><pre><code>W_final = W_base + α₁·A₁B₁ + α₂·A₂B₂ + α₃·A₃B₃</code></pre><p>This enables creative combinations unavailable in any single fine-tuned model. The thriving <a href="https://civitai.com/" target="_blank" rel="noopener">CivitAI</a> community hosts thousands of LoRAs for SD — styles, characters, concepts — all composable with each other.</p>` },
  { type:'tip', body:`For training LoRAs: use kohya-ss (GUI + script) or Diffusers' LoRA training script. Key hyperparameters: rank (r=8 typical for styles, r=16–32 for complex subjects), alpha (usually = rank), learning rate (1e-4 for U-Net LoRA), and training steps (1000–3000 for a style, 500–1500 for a character).` },
    { type:'exercise', title:`Merge two LoRAs into one weight`, body:`A LoRA update is ΔW = B·A. Merge two adapters (rank 8 at weight 0.8, rank 4 at weight 0.5) into a plain nn.Linear and check it gives exactly the same output as running the adapters separately. What is the rank of the combined update?`, hint:`Start from the lesson's code above — the solution reuses the same building blocks. Compare your printed numbers with the solution's.`, solution:`import torch
import torch.nn as nn

torch.manual_seed(0)
base = nn.Linear(64, 64)
A1, B1 = torch.randn(8, 64) * 0.1, torch.randn(64, 8) * 0.1     # LoRA 1, rank 8
A2, B2 = torch.randn(4, 64) * 0.1, torch.randn(64, 4) * 0.1     # LoRA 2, rank 4
x = torch.randn(5, 64)

def with_adapters(x, w1, w2):
    return base(x) + w1 * x @ A1.T @ B1.T + w2 * x @ A2.T @ B2.T

merged = nn.Linear(64, 64)
with torch.no_grad():
    delta = 0.8 * B1 @ A1 + 0.5 * B2 @ A2
    merged.weight.copy_(base.weight + delta)
    merged.bias.copy_(base.bias)
    print("merged layer == base + adapters:", torch.allclose(merged(x), with_adapters(x, 0.8, 0.5), atol=1e-6))
print("rank of the combined update:", torch.linalg.matrix_rank(delta).item(), "(at most 8 + 4)")
print("Merging removes the extra matrix multiplies at inference — but you can no longer change the weights per request.")` },
    { type:'mistakes', lang:`python`, items:[{ title:`Stacking LoRAs at full strength`, wrong:`two LoRAs at weight 1.0 each`, right:`set_adapters(..., adapter_weights=[0.7, 0.5])`, why:`Adapters add up; two full-strength LoRAs often over-cook the image.` }, { title:`Forgetting to unload`, wrong:`load_lora_weights for every request`, right:`unload_lora_weights() before loading another`, why:`Adapters accumulate on the pipeline, so the next request inherits the previous style.` }] },
    { type:'resources', items:[{ title:`LoRA: Low-Rank Adaptation of Large Language Models`, url:`https://arxiv.org/abs/2106.09685`, kind:`Paper` }, { title:`Diffusers — LoRA training`, url:`https://huggingface.co/docs/diffusers/training/lora`, kind:`Docs` }] }
  ]};

L['genai-w6-l5'] = {
  colab: 'assets/notebooks/genai/week-6.ipynb', duration_mins: 22, sections: [
  { type:'text', body:`<h2>ControlNet</h2><p>Text prompts alone are imprecise control signals. You might write "a person standing with arms raised" but can't guarantee the exact pose. <strong>ControlNet</strong> (Zhang et al., 2023) adds spatial conditioning to Stable Diffusion: instead of (or in addition to) text, you provide an image condition — a pose skeleton, depth map, edge map, segmentation mask, or line drawing — and the model generates an image that respects this spatial structure while following the text prompt.</p>` },
  { type:'text', body:`<h3>Architecture</h3><p>ControlNet works by cloning the encoder half of the SD U-Net and adding it as a trainable side network, connected to the original frozen decoder via "zero convolution" layers (1×1 convolutions initialised to zero). The encoder processes the condition image; its activations are added to the corresponding decoder layers in the frozen U-Net.</p><p>Zero initialisation is critical: at the start of training, ControlNet adds exactly zero to the frozen U-Net — the model begins from the pre-trained distribution. As training progresses, the zero convolution weights grow to inject increasingly meaningful conditioning signal.</p>` },
  { type:'figure', src:`assets/lessons/genai/diagrams/controlnet.svg`, alt:`A frozen Stable Diffusion U-Net and a trainable encoder copy that reads the condition image, connected by zero convolutions`, caption:`Zero convolutions mean training starts from exactly the original model.` },
    { type:'code', lang:'python', src:`# ControlNet with diffusers: generate an image that follows the edges of a reference photo
import numpy as np
import cv2
import torch
import matplotlib.pyplot as plt
from PIL import Image
from skimage import data
from diffusers import ControlNetModel, StableDiffusionControlNetPipeline, UniPCMultistepScheduler

device = "cuda" if torch.cuda.is_available() else "cpu"
dtype = torch.float16 if device == "cuda" else torch.float32      # CPUs need float32 (slow, but it works)

controlnet = ControlNetModel.from_pretrained("lllyasviel/control_v11p_sd15_canny", torch_dtype=dtype)
pipe = StableDiffusionControlNetPipeline.from_pretrained(
    "stable-diffusion-v1-5/stable-diffusion-v1-5", controlnet=controlnet, torch_dtype=dtype
).to(device)
pipe.scheduler = UniPCMultistepScheduler.from_config(pipe.scheduler.config)

# The condition: Canny edges of a reference photo (no extra model needed; pose needs DWPose/OpenPose)
photo = np.array(Image.fromarray(data.chelsea()[:, 75:375]).resize((512, 512)))
edges = cv2.Canny(photo, 100, 200)
condition = Image.fromarray(np.stack([edges] * 3, axis=-1))

result = pipe(
    prompt="a glazed ceramic figurine of a cat, studio photo, soft light",
    negative_prompt="blurry, low quality, deformed",
    image=condition,                       # the edge map
    num_inference_steps=20,
    guidance_scale=7.5,
    controlnet_conditioning_scale=1.0,     # how strongly to follow the edges
    generator=torch.Generator("cpu").manual_seed(7),
).images[0]

fig, axes = plt.subplots(1, 3, figsize=(12, 4.2))
for ax, img, title in zip(axes, [photo, edges, result], ["reference photo", "Canny edges (the condition)", "ControlNet output"]):
    ax.imshow(img, cmap="gray" if img is edges else None); ax.set_title(title, fontsize=10); ax.axis("off")
plt.tight_layout(); plt.show()`},
    { type:'figure', src:'assets/lessons/genai/charts/genai-w6-l5-0.webp', alt:'Chart: reference photo / Canny edges (the condition) / ControlNet output', caption:'What you should see when you run the code above.' },
  { type:'text', body:`<h3>ControlNet Variants</h3><p>Multiple ControlNet models exist for different condition types, all trained on the same SD backbone:</p><ul><li><strong>Canny edges:</strong> Follow the edges of a sketch or line drawing</li><li><strong>Depth map:</strong> Respect 3D spatial structure (from a depth estimator such as Depth Anything or MiDaS)</li><li><strong>OpenPose / DWPose:</strong> Control human body pose precisely</li><li><strong>Segmentation mask:</strong> Control which objects appear where (ADE20K classes)</li><li><strong>Scribble:</strong> Loose hand-drawn control — fills in detail from rough strokes</li><li><strong>Normal map:</strong> Control surface normals for architectural/product imagery</li></ul><p>Multiple ControlNets can be stacked simultaneously (e.g. pose + depth + canny) with individual conditioning weights.</p>` },
  { type:'tip', body:`ControlNet v1.1 for SD 1.5 is the most widely deployed; ControlNets also exist for SDXL, SD 3.5 and FLUX, and T2I-Adapter is a smaller, composable alternative. In practice: use ControlNet for precise spatial layout (architecture, product photography, consistent character poses); use LoRA for style adaptation; combine both for full creative control.` },
    { type:'exercise', title:`Make your own ControlNet condition maps`, body:`From one photo, make Canny maps with low, medium and high thresholds and report the share of edge pixels; then make a looser 'scribble' map (blur, Canny, dilate). Which would give the model the most freedom?`, hint:`Start from the lesson's code above — the solution reuses the same building blocks. Compare your printed numbers with the solution's.`, solution:`import numpy as np
import cv2
import matplotlib.pyplot as plt
from skimage import data

gray = cv2.cvtColor(data.chelsea(), cv2.COLOR_RGB2GRAY)
maps = {}
for lo, hi in [(50, 100), (100, 200), (200, 300)]:
    maps[f"Canny {lo}/{hi}"] = cv2.Canny(gray, lo, hi)
soft = cv2.Canny(cv2.GaussianBlur(gray, (0, 0), 3), 30, 60)
maps["scribble (blur + dilate)"] = cv2.dilate(soft, np.ones((5, 5), np.uint8))
for name, m in maps.items():
    print(f"{name:<26} {(m > 0).mean():6.1%} edge pixels")

fig, axes = plt.subplots(1, 4, figsize=(14, 3.4))
for ax, (name, m) in zip(axes, maps.items()):
    ax.imshow(m, cmap="gray"); ax.set_title(name, fontsize=10); ax.axis("off")
plt.tight_layout(); plt.show()` },
    { type:'mistakes', lang:`python`, items:[{ title:`Wrong ControlNet for the condition`, wrong:`canny ControlNet with a depth map`, right:`match the ControlNet to the condition type`, why:`Each ControlNet was trained on one kind of condition image.` }, { title:`Condition image not matching the output size`, wrong:`condition 300×451, output 512×512`, right:`resize the condition to the output size`, why:`Mismatched sizes stretch the structure you were trying to control.` }] },
    { type:'resources', items:[{ title:`Adding Conditional Control to Text-to-Image Diffusion Models (ControlNet)`, url:`https://arxiv.org/abs/2302.05543`, kind:`Paper` }, { title:`Diffusers — ControlNet`, url:`https://huggingface.co/docs/diffusers/using-diffusers/controlnet`, kind:`Docs` }] }
  ]};

L['genai-w6-quiz'] = { duration_mins: 10, sections: [
  { type:'text', body:`<h2>Module 6 Quiz</h2><p>Test your understanding of latent diffusion models, Stable Diffusion architecture, DreamBooth, LoRA, and ControlNet.</p>` }
]};

/* ── MODULE 7: Multimodal AI & Audio Generation ── */

L['genai-w7-l1'] = {
  colab: 'assets/notebooks/genai/week-7.ipynb', duration_mins: 20, sections: [
  { type:'text', body:`<h2>Text-to-Image APIs: OpenAI GPT Image, Stability AI &amp; FLUX</h2><p>State-of-the-art text-to-image generation is accessible through several production APIs — no GPU required. Understanding their differences helps you choose the right tool for your application.</p><h3>OpenAI Images API (GPT Image models)</h3><p>OpenAI retired the DALL-E 2 and DALL-E 3 API models on 12 May 2026, and shut down the first GPT Image model (gpt-image-1) on 23 October 2026. The Images API now serves <strong>gpt-image-2</strong> and newer GPT Image models. They are natively multimodal: strong prompt following, good text rendering inside images, image <em>editing</em> from reference images, transparent backgrounds and built-in safety filtering. Two practical differences from DALL-E: the image always comes back as base64 (no temporary URL), and quality is set as low / medium / high (some newer models add higher levels). Model names change several times a year — check OpenAI's models page before you build, and keep the model name in one config value.</p>` },
  { type:'code', lang:'python', src:`from openai import OpenAI
from pathlib import Path
import base64

client = OpenAI()  # uses the OPENAI_API_KEY environment variable

# Text-to-image with a GPT Image model
response = client.images.generate(
    model="gpt-image-2",     # gpt-image-1 was shut down in Oct 2026 — check the models page for the newest version
    prompt="A photorealistic image of a red panda coding on a laptop in a cosy library, warm lighting",
    size="1024x1024",        # 1024x1024, 1024x1536 (portrait), 1536x1024 (landscape) or "auto"
    quality="medium",        # "low", "medium" or "high" — higher costs more
    output_format="png",     # "png", "jpeg" or "webp"
)

# GPT Image models always return base64 — decode and save
img_bytes = base64.b64decode(response.data[0].b64_json)
Path("output.png").write_bytes(img_bytes)
print("Saved output.png")
# background="transparent" gives a PNG with no background (logos, stickers);
# client.images.edit(...) takes one or more reference images to edit or combine`},
  { type:'text', body:`<h3>Stability AI (Stable Diffusion 3.5)</h3><p>Stability AI serves the Stable Diffusion family through its REST API (the older gRPC <code>stability_sdk</code> client is no longer used). Advantages: open-weight models you can also run yourself, a huge community ecosystem (LoRAs, ControlNets), lower cost per image and the option to fine-tune. Stable Diffusion 3 / 3.5 moved to a Diffusion Transformer (MMDiT) architecture with three text encoders, which greatly improved text rendering and prompt adherence.</p>` },
  { type:'code', lang:'python', src:`import os, requests
from pathlib import Path

# Stability AI REST API — Stable Diffusion 3.5
resp = requests.post(
    "https://api.stability.ai/v2beta/stable-image/generate/sd3",
    headers={
        "authorization": f"Bearer {os.environ['STABILITY_API_KEY']}",
        "accept": "image/*",            # return raw image bytes
    },
    files={"none": ""},                  # the endpoint expects multipart/form-data
    data={
        "prompt": "A data scientist presenting to executives, modern boardroom, professional photography",
        "model": "sd3.5-large",          # or "sd3.5-medium" (faster, cheaper)
        "aspect_ratio": "1:1",
        "seed": 42,
        "output_format": "png",
    },
)
if resp.status_code == 200:
    Path("sd35_output.png").write_bytes(resp.content)
    print("Saved sd35_output.png")
else:
    print("Error:", resp.json())         # e.g. content filtered, invalid key`},
  { type:'tip', body:`For production apps: OpenAI GPT Image for strong prompt following, editing and the simplest API; Stability AI for open-weight models, lower cost at scale and style diversity; Replicate, fal or Together for pay-per-image access to open models such as FLUX and Stable Diffusion 3.5 (including your own fine-tunes). Prices change often — compare current per-image pricing before you commit.` },
    { type:'exercise', title:`One function for every image provider`, body:`Write generate(prompt, provider) that looks up a provider function in a registry and retries rate-limit errors with exponential backoff and jitter. Test it with a fake provider that fails half the time — no API key needed.`, hint:`Start from the lesson's code above — the solution reuses the same building blocks. Compare your printed numbers with the solution's.`, solution:`import random
import time

class RateLimited(Exception):
    pass

def with_retries(fn, attempts=5, base_delay=0.05):
    for i in range(attempts):
        try:
            return fn()
        except RateLimited:
            if i == attempts - 1:
                raise
            delay = base_delay * 2 ** i * (1 + random.random())     # exponential backoff + jitter
            print(f"  rate-limited, retrying in {delay:.2f}s")
            time.sleep(delay)

PROVIDERS = {}
def provider(name):
    def register(fn):
        PROVIDERS[name] = fn
        return fn
    return register

@provider("fake")
def fake_generate(prompt, size):
    if random.random() < 0.5:
        raise RateLimited()
    return f"<{size} PNG for {prompt!r}>".encode()

@provider("openai")
def openai_generate(prompt, size):
    import base64
    from openai import OpenAI
    r = OpenAI().images.generate(model="gpt-image-2", prompt=prompt, size=size)
    return base64.b64decode(r.data[0].b64_json)

def generate(prompt, provider="fake", size="1024x1024"):
    return with_retries(lambda: PROVIDERS[provider](prompt, size))

random.seed(3)
print(generate("a red panda coding in a library"))` },
    { type:'figure', src:`assets/lessons/genai/diagrams/image-api-choice.svg`, alt:`Four needs mapped to four routes: GPT Image, the Stability AI API, hosted open models, and self-hosting`, caption:`Pick by constraints — editing, cost, openness, data location — then hide the choice behind one function.` },
    { type:'mistakes', lang:`python`, items:[{ title:`Using retired model names`, wrong:`model="dall-e-3"`, right:`model="gpt-image-2"  # check the models page`, why:`DALL-E was retired in May 2026 and gpt-image-1 in October 2026; old names now return errors.` }, { title:`Expecting a URL back`, wrong:`response.data[0].url`, right:`base64.b64decode(response.data[0].b64_json)`, why:`GPT Image models always return base64 image data.` }] },
    { type:'resources', items:[{ title:`OpenAI — image generation guide`, url:`https://developers.openai.com/api/docs/guides/image-generation`, kind:`Docs` }, { title:`Stability AI — Stable Diffusion 3.5 API`, url:`https://docs.stability.ai/api-reference/generate/stable-diffusion-35`, kind:`Docs` }] }
  ]};

L['genai-w7-l2'] = {
  colab: 'assets/notebooks/genai/week-7.ipynb', duration_mins: 18, sections: [
  { type:'text', body:`<h2>ComfyUI: Node-Based Workflows</h2><p><strong>ComfyUI</strong> is an open-source, node-based interface for building Stable Diffusion pipelines without writing code. Instead of a single-page interface (like AUTOMATIC1111), you connect nodes representing model loaders, samplers, encoders, decoders, and post-processors into a visual graph — like Blender's shader editor but for image generation.</p><p>Why this matters: ComfyUI makes complex pipelines (img2img + ControlNet + LoRA + upscaling + face restoration) inspectable, shareable as JSON, and reproducible. The entire SD community now shares ComfyUI workflows as JSON files rather than scripts.</p>` },
  { type:'text', body:`<h3>Core Node Types</h3><ul><li><strong>CheckpointLoaderSimple:</strong> Loads a .safetensors model (base model)</li><li><strong>CLIPTextEncode:</strong> Encodes a text prompt using the model's text encoder</li><li><strong>KSampler:</strong> Runs the denoising loop (sampler algorithm, steps, CFG, seed)</li><li><strong>VAEDecode / VAEEncode:</strong> Convert between pixel and latent space</li><li><strong>LoraLoader:</strong> Applies a LoRA adapter with a given strength</li><li><strong>ControlNetLoader + ControlNetApply:</strong> Apply ControlNet conditioning</li><li><strong>UpscaleModelLoader + ImageUpscaleWithModel:</strong> Real-ESRGAN upscaling</li></ul>` },
  { type:'figure', src:`assets/lessons/genai/diagrams/comfy-graph.svg`, alt:`ComfyUI nodes: Load Checkpoint, two CLIP Text Encode nodes, Empty Latent, KSampler, VAE Decode and Save Image`, caption:`The same graph exported as API-format JSON is what you send to ComfyUI's /prompt endpoint.` },
    { type:'code', lang:'python', src:`# comfy_client.py — drive a running ComfyUI server (default http://127.0.0.1:8188) from Python.
# Export the workflow with "Export (API)" in ComfyUI: the normal .json save has a different format.
import json, time, urllib.parse, urllib.request

COMFYUI_URL = "http://127.0.0.1:8188"

def queue_prompt(workflow: dict) -> str:
    """Queue a workflow (API format) and return its prompt_id."""
    payload = json.dumps({"prompt": workflow}).encode()
    req = urllib.request.Request(f"{COMFYUI_URL}/prompt", data=payload, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req) as r:
        return json.loads(r.read())["prompt_id"]

def wait_for_outputs(prompt_id: str, poll_seconds: float = 1.0) -> dict:
    """Poll /history until the job finishes; returns the output nodes."""
    while True:
        with urllib.request.urlopen(f"{COMFYUI_URL}/history/{prompt_id}") as r:
            history = json.loads(r.read())
        if prompt_id in history:
            return history[prompt_id]["outputs"]
        time.sleep(poll_seconds)

def download_images(outputs: dict) -> list[str]:
    saved = []
    for node in outputs.values():
        for img in node.get("images", []):
            query = urllib.parse.urlencode({"filename": img["filename"], "subfolder": img["subfolder"], "type": img["type"]})
            with urllib.request.urlopen(f"{COMFYUI_URL}/view?{query}") as r:
                open(img["filename"], "wb").write(r.read())
            saved.append(img["filename"])
    return saved

with open("my_workflow_api.json") as f:
    workflow = json.load(f)

# Node ids come from YOUR exported file — open it to find the prompt and sampler nodes
workflow["6"]["inputs"]["text"] = "a futuristic city at sunset"   # CLIPTextEncode (positive prompt)
workflow["3"]["inputs"]["seed"] = 42                              # KSampler
workflow["3"]["inputs"]["steps"] = 30

prompt_id = queue_prompt(workflow)
print("Queued:", prompt_id)
print("Saved:", download_images(wait_for_outputs(prompt_id)))`},
  { type:'tip', body:`ComfyUI Manager (plugin) makes it easy to install custom nodes for: AnimateDiff (video generation), IPAdapter (image-to-image style transfer), FaceID (consistent face generation), InstantID (face identity transfer), and more. Most new research gets a ComfyUI custom node before an official Diffusers integration.` },
    { type:'exercise', title:`Batch-edit a ComfyUI workflow`, body:`Given an API-format workflow (inline below), write helpers that find nodes by class_type and follow the KSampler's links to its positive and negative prompt nodes. Produce three variants with different prompts and seeds — never hard-code node ids.`, hint:`Start from the lesson's code above — the solution reuses the same building blocks. Compare your printed numbers with the solution's.`, solution:`import copy
import json

workflow = json.loads("""{
 "3": {"class_type": "KSampler", "inputs": {"seed": 1, "steps": 20, "cfg": 7, "model": ["4", 0], "positive": ["6", 0], "negative": ["7", 0], "latent_image": ["5", 0]}},
 "4": {"class_type": "CheckpointLoaderSimple", "inputs": {"ckpt_name": "v1-5-pruned-emaonly.safetensors"}},
 "5": {"class_type": "EmptyLatentImage", "inputs": {"width": 512, "height": 512, "batch_size": 1}},
 "6": {"class_type": "CLIPTextEncode", "inputs": {"text": "a cat", "clip": ["4", 1]}},
 "7": {"class_type": "CLIPTextEncode", "inputs": {"text": "blurry", "clip": ["4", 1]}}
}""")

def find(wf, class_type):
    return [k for k, node in wf.items() if node["class_type"] == class_type]

def variant(wf, positive, seed, negative="blurry, low quality"):
    wf = copy.deepcopy(wf)
    sampler = wf[find(wf, "KSampler")[0]]["inputs"]
    wf[sampler["positive"][0]]["inputs"]["text"] = positive     # follow the link, don't guess the id
    wf[sampler["negative"][0]]["inputs"]["text"] = negative
    sampler["seed"] = seed
    return wf

for i, (prompt, seed) in enumerate([("a lighthouse at dawn", 11), ("a lighthouse in a storm", 22), ("a lighthouse at night", 33)]):
    wf = variant(workflow, prompt, seed)
    s = wf[find(wf, "KSampler")[0]]["inputs"]
    print(f"variant {i}: seed {s['seed']}, prompt {wf[s['positive'][0]]['inputs']['text']!r}")
print("original untouched:", workflow["6"]["inputs"]["text"])` },
    { type:'mistakes', lang:`python`, items:[{ title:`Sending the normal saved workflow`, wrong:`the workflow.json from 'Save'`, right:`export with 'Export (API)'`, why:`The UI format stores layout and links differently; /prompt expects the API format.` }, { title:`Hard-coding node ids`, wrong:`workflow['6']['inputs']['text'] = prompt`, right:`look nodes up by class_type and links`, why:`Ids change whenever someone edits the graph.` }] },
    { type:'resources', items:[{ title:`ComfyUI documentation`, url:`https://docs.comfy.org/`, kind:`Docs` }, { title:`ComfyUI on GitHub`, url:`https://github.com/Comfy-Org/ComfyUI`, kind:`Code` }] }
  ]};

L['genai-w7-l3'] = {
  colab: 'assets/notebooks/genai/week-7.ipynb', duration_mins: 20, sections: [
  { type:'text', body:`<h2>CLIP: Contrastive Language-Image Pre-training</h2><p><strong>CLIP</strong> (Radford et al., OpenAI 2021) is arguably the most influential component in modern generative AI — it's the bridge between language and vision. CLIP is trained to align images and text in a shared embedding space: similar image-text pairs should have high cosine similarity; unrelated pairs should have low similarity.</p><p>Training: 400 million image-text pairs scraped from the web. For a batch of N image-text pairs, compute all N² similarity scores and train with contrastive loss to maximise the N matching pairs and minimise the N²-N non-matching pairs. Simple loss, massive scale, profound effect.</p>` },
  { type:'code', lang:'python', src:`import torch
import open_clip
from PIL import Image
from skimage import data

# Load a CLIP model (OpenAI's original ViT-B/32 weights, via OpenCLIP)
model, _, preprocess = open_clip.create_model_and_transforms("ViT-B-32", pretrained="openai")
tokenizer = open_clip.get_tokenizer("ViT-B-32")
model.eval()

image = preprocess(Image.fromarray(data.chelsea())).unsqueeze(0)       # a photo of a cat
labels = ["a cat", "a dog", "a car", "a landscape"]
texts = tokenizer([f"a photo of {label}" for label in labels])         # the prompt template helps zero-shot accuracy

with torch.no_grad():
    image_features = model.encode_image(image)     # [1, 512]
    text_features = model.encode_text(texts)       # [4, 512]
    # Normalise to the unit sphere
    image_features /= image_features.norm(dim=-1, keepdim=True)
    text_features /= text_features.norm(dim=-1, keepdim=True)
    cosine = (image_features @ text_features.T).squeeze(0)
    probs = (model.logit_scale.exp() * cosine).softmax(dim=-1)    # CLIP's learned temperature (×100)

for label, c, p in zip(labels, cosine, probs):
    print(f"{label:<12} cosine {c:.3f}   probability {p:.3f}")
print("softmax WITHOUT the temperature (almost uniform):", cosine.softmax(-1).numpy().round(3))`, out: `a cat        cosine 0.269   probability 0.994
a dog        cosine 0.217   probability 0.006
a car        cosine 0.192   probability 0.000
a landscape  cosine 0.183   probability 0.000
softmax WITHOUT the temperature (almost uniform): [0.264 0.25  0.244 0.242]`},
  { type:'code', lang:`python`, src:`# Zero-shot matching: 4 images × 4 captions (uses the model loaded above)
import matplotlib.pyplot as plt

photos = {"cat": data.chelsea(), "coffee": data.coffee(), "rocket": data.rocket(), "astronaut": data.astronaut()}
captions = ["a photo of a cat", "a cup of coffee", "a rocket on a launch pad", "an astronaut in a spacesuit"]
with torch.no_grad():
    img_emb = model.encode_image(torch.stack([preprocess(Image.fromarray(a)) for a in photos.values()]))
    txt_emb = model.encode_text(tokenizer(captions))
    img_emb /= img_emb.norm(dim=-1, keepdim=True)
    txt_emb /= txt_emb.norm(dim=-1, keepdim=True)
    sim = (img_emb @ txt_emb.T).numpy()

print("matching pairs (diagonal):", sim.diagonal().round(3))
print(f"mean of non-matching pairs: {(sim.sum() - sim.trace()) / 12:.3f}")
print("every image picks its own caption:", bool((sim.argmax(1) == range(4)).all()))

fig, ax = plt.subplots(figsize=(6.5, 4.8))
ax.imshow(sim, cmap="viridis")
ax.set_xticks(range(4), captions, rotation=25, ha="right"); ax.set_yticks(range(4), list(photos))
for i in range(4):
    for j in range(4):
        ax.text(j, i, f"{sim[i, j]:.2f}", ha="center", va="center", color="white" if sim[i, j] < sim.max() - 0.05 else "black")
ax.set_title("CLIP cosine similarity: matching pairs light up"); plt.tight_layout(); plt.show()`, out: `matching pairs (diagonal): [0.269 0.278 0.297 0.278]
mean of non-matching pairs: 0.172
every image picks its own caption: True` },
    { type:'figure', src:'assets/lessons/genai/charts/genai-w7-l3-1.webp', alt:'Chart: CLIP cosine similarity: matching pairs light up', caption:'What you should see when you run the code above.' },
    { type:'text', body:`<h3>How CLIP Enables Stable Diffusion</h3><p>CLIP's text encoder (a Transformer) converts prompts into 512–1024 dimensional vectors that capture rich semantic meaning. The SD U-Net's cross-attention layers learn to map from these text vectors to visual features — teaching the model what "impressionist painting" or "cyberpunk cityscape" should look like spatially.</p><p>CLIP is also used in evaluation: <strong>CLIP score</strong> measures prompt-image alignment by computing the cosine similarity between the CLIP embeddings of the generated image and the prompt. Raw CLIP cosine similarities are small numbers — around 0.25–0.35 for a well-matched image and caption — so libraries such as torchmetrics report 100 × cosine. Only compare scores computed with the same CLIP model.</p>` },
  { type:'text', body:`<h3>CLIP for Other Tasks</h3><ul><li><strong>Zero-shot classification:</strong> Compute similarity between image and "a photo of [class]" for all classes — no fine-tuning needed</li><li><strong>Image retrieval:</strong> Embed a query text and retrieve the closest images in a CLIP embedding database</li><li><strong>Semantic search:</strong> Find images by description across large photo libraries</li><li><strong>Content moderation:</strong> Flag images similar to "explicit content" or "violence" embeddings</li></ul>` },
  { type:'tip', body:`OpenCLIP (LAION) is an open-source CLIP reimplementation with models trained on LAION-400M and LAION-2B — often surpassing OpenAI's original. SDXL uses two text encoders: OpenAI's CLIP ViT-L and OpenCLIP's much larger ViT-bigG. SigLIP (Google, 2023) and SigLIP 2 (2025) replace CLIP's softmax loss with a sigmoid loss and are now common vision encoders in open VLMs.` },
    { type:'exercise', title:`Zero-shot CIFAR-10 and the prompt template`, body:`Classify 500 CIFAR-10 test images with CLIP ViT-B/32 and no training at all. Compare the templates "{}", "a photo of a {}." and "a blurry low-resolution photo of a {}." — CIFAR images are 32×32.`, hint:`Start from the lesson's code above — the solution reuses the same building blocks. Compare your printed numbers with the solution's.`, solution:`import torch
import open_clip
from torchvision import datasets

model, _, preprocess = open_clip.create_model_and_transforms("ViT-B-32", pretrained="openai")
tokenizer = open_clip.get_tokenizer("ViT-B-32")
model.eval()
test = datasets.CIFAR10("./data", train=False, download=True)
images = torch.stack([preprocess(test[i][0]) for i in range(500)])
labels = torch.tensor([test[i][1] for i in range(500)])

with torch.no_grad():
    img = model.encode_image(images)
    img /= img.norm(dim=-1, keepdim=True)
    for template in ["{}", "a photo of a {}.", "a blurry low-resolution photo of a {}."]:
        txt = model.encode_text(tokenizer([template.format(c) for c in test.classes]))
        txt /= txt.norm(dim=-1, keepdim=True)
        acc = ((img @ txt.T).argmax(1) == labels).float().mean()
        print(f"{template!r:<42} zero-shot accuracy {acc:.1%}")` },
    { type:'mistakes', lang:`python`, items:[{ title:`Softmax over raw cosines`, wrong:`(img @ txt.T).softmax(-1)`, right:`(model.logit_scale.exp() * img @ txt.T).softmax(-1)`, why:`Cosines are close together; without CLIP's ×100 temperature the probabilities are almost uniform.` }, { title:`Forgetting to normalise embeddings`, wrong:`image_features @ text_features.T`, right:`normalise both to unit length first`, why:`Unnormalised dot products mix length with direction.` }] },
    { type:'resources', items:[{ title:`Learning Transferable Visual Models From Natural Language Supervision (CLIP)`, url:`https://arxiv.org/abs/2103.00020`, kind:`Paper` }, { title:`OpenCLIP`, url:`https://github.com/mlfoundations/open_clip`, kind:`Code` }] }
  ]};

L['genai-w7-l4'] = {
  colab: 'assets/notebooks/genai/week-7.ipynb', duration_mins: 20, sections: [
  { type:'text', body:`<h2>Multimodal Vision-Language Models</h2><p>CLIP aligns images and text in a shared space but doesn't generate text about images. <strong>Vision-language models (VLMs)</strong> extend LLMs to understand images as inputs — enabling image captioning, visual question answering, document understanding, and multimodal reasoning.</p><h3>BLIP & BLIP-2</h3><p><strong>BLIP</strong> (2022): unified model for image captioning and VQA. Introduces a "Multimodal Mixture of Encoder-Decoder" — the same model handles both understanding and generation depending on which heads are active.<br><br><strong>BLIP-2</strong> (2023): adds a Q-Former (Querying Transformer) between a frozen CLIP image encoder and a frozen LLM. The Q-Former learns to extract the most task-relevant visual features via learned query tokens — 32 query tokens summarise an entire image into a compact representation the LLM can process. Achieves strong VQA performance while only training the lightweight Q-Former (~188M params) rather than the full image encoder or LLM.</p>` },
  { type:'figure', src:`assets/lessons/genai/diagrams/vlm-arch.svg`, alt:`Two VLM designs: BLIP-2 with a Q-Former and LLaVA-style models with an MLP projection, both between a vision encoder and an LLM`, caption:`Most open VLMs today use the simpler projection design.` },
    { type:'code', lang:'python', src:`# blip2_colab.py — BLIP-2 (3.9B parameters) needs a GPU: run it in Colab with a T4 runtime
from transformers import Blip2Processor, Blip2ForConditionalGeneration
from PIL import Image
import torch

processor = Blip2Processor.from_pretrained("Salesforce/blip2-opt-2.7b")
model = Blip2ForConditionalGeneration.from_pretrained(
    "Salesforce/blip2-opt-2.7b", dtype=torch.float16
).to("cuda")

image = Image.open("chart.png").convert("RGB")

# Image captioning
inputs = processor(images=image, return_tensors="pt").to("cuda", torch.float16)
caption_ids = model.generate(**inputs, max_new_tokens=50)
print("Caption:", processor.decode(caption_ids[0], skip_special_tokens=True))

# Visual question answering (BLIP-2 OPT expects this prompt format)
prompt = "Question: What is the trend shown in this chart? Answer:"
inputs = processor(images=image, text=prompt, return_tensors="pt").to("cuda", torch.float16)
answer_ids = model.generate(**inputs, max_new_tokens=50)
print("Answer:", processor.decode(answer_ids[0], skip_special_tokens=True))`},
  { type:'text', body:`<h3>Frontier multimodal models</h3><p>The frontier LLM families — OpenAI's GPT, Anthropic's Claude and Google's Gemini — are natively multimodal: images and PDFs go into the same context as text. Vision is not a bolt-on captioner: image patches are encoded into tokens that the model attends to alongside the words, so it can read charts, parse documents with figures, understand UI screenshots and reason across several images at once.</p><p>Open-weight VLMs use a simpler connector than BLIP-2's Q-Former: a vision encoder (often SigLIP), a small projection layer and an LLM. Qwen-VL, Gemma, InternVL and the tiny SmolVLM family all work this way. The example below runs SmolVLM (256M parameters) on a CPU — small enough to try anywhere, and small enough to make mistakes, so check its answers.</p>` },
  { type:'code', lang:`python`, src:`# A small open vision-language model that runs on a CPU: SmolVLM (256M parameters)
import torch
import matplotlib.pyplot as plt
from PIL import Image
from transformers import AutoProcessor, AutoModelForImageTextToText

# Make a chart to ask questions about
months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun"]
revenue = [12, 14, 13, 17, 21, 26]
fig, ax = plt.subplots(figsize=(6, 4))
ax.plot(months, revenue, marker="o", lw=3); ax.set_title("Monthly revenue (lakh rupees)"); ax.set_ylabel("lakh rupees")
fig.savefig("chart.png", dpi=100, bbox_inches="tight"); plt.close(fig)
image = Image.open("chart.png").convert("RGB")

model_id = "HuggingFaceTB/SmolVLM-256M-Instruct"
processor = AutoProcessor.from_pretrained(model_id)
model = AutoModelForImageTextToText.from_pretrained(model_id).eval()

def ask(question: str) -> str:
    messages = [{"role": "user", "content": [{"type": "image"}, {"type": "text", "text": question}]}]
    prompt = processor.apply_chat_template(messages, add_generation_prompt=True)
    inputs = processor(text=prompt, images=[image], return_tensors="pt")
    with torch.no_grad():
        out = model.generate(**inputs, max_new_tokens=60, do_sample=False)
    return processor.batch_decode(out[:, inputs["input_ids"].shape[1]:], skip_special_tokens=True)[0].strip()

for q in ["What kind of chart is this?", "Is revenue going up or down over the six months?", "What is the title of the chart?"]:
    print(f"Q: {q}\\nA: {ask(q)}\\n")`, out: `Q: What kind of chart is this?
A: Line chart.

Q: Is revenue going up or down over the six months?
A: Revenue is going up over the six months.

Q: What is the title of the chart?
A: Monthly revenue (lakh rupees).` },
    { type:'tip', body:`For production multimodal apps: a frontier API (GPT, Claude or Gemini) for complex reasoning over images and documents; their smaller, cheaper tiers for high-volume extraction; an open VLM (Qwen-VL, Gemma, InternVL, SmolVLM) when data must stay on your own servers. Prices and model names change every few months — compare on the providers' pricing pages and, above all, on a set of your own test images.` },
    { type:'exercise', title:`Check a small VLM against the truth`, body:`Draw a bar chart with known values, ask SmolVLM-256M three questions about it, and compare each answer with the true value. Small models are useful, but you must measure them.`, hint:`Start from the lesson's code above — the solution reuses the same building blocks. Compare your printed numbers with the solution's.`, solution:`import torch
import matplotlib.pyplot as plt
from PIL import Image
from transformers import AutoProcessor, AutoModelForImageTextToText

products, sales = ["Tea", "Coffee", "Juice", "Water"], [42, 75, 18, 30]
fig, ax = plt.subplots(figsize=(6, 4))
ax.bar(products, sales, color="#2E7A72"); ax.set_title("Units sold this week")
for i, v in enumerate(sales):
    ax.text(i, v + 1, str(v), ha="center")
fig.savefig("bars.png", dpi=100, bbox_inches="tight"); plt.close(fig)
image = Image.open("bars.png").convert("RGB")

model_id = "HuggingFaceTB/SmolVLM-256M-Instruct"
processor = AutoProcessor.from_pretrained(model_id)
model = AutoModelForImageTextToText.from_pretrained(model_id).eval()

def ask(question):
    messages = [{"role": "user", "content": [{"type": "image"}, {"type": "text", "text": question}]}]
    inputs = processor(text=processor.apply_chat_template(messages, add_generation_prompt=True), images=[image], return_tensors="pt")
    with torch.no_grad():
        out = model.generate(**inputs, max_new_tokens=30, do_sample=False)
    return processor.batch_decode(out[:, inputs["input_ids"].shape[1]:], skip_special_tokens=True)[0].strip()

checks = [("Which product sold the most?", "Coffee"), ("How many units of Tea were sold?", "42"), ("Which product sold the least?", "Juice")]
for q, truth in checks:
    a = ask(q)
    print(f"Q: {q}\\n   model: {a!r}   truth: {truth}   {'✓' if truth.lower() in a.lower() else '✗'}")` },
    { type:'mistakes', lang:`python`, items:[{ title:`Trusting VLM numbers blindly`, wrong:`copy the model's figure into a report`, right:`check values against the source data`, why:`VLMs can misread axes and invent numbers, especially small models.` }, { title:`Running a 3–4B VLM in float32 on a laptop`, wrong:`BLIP-2 OPT-2.7B on CPU`, right:`a GPU in float16, or a small model like SmolVLM`, why:`BLIP-2 needs ~15 GB in float32; it will swap or crash on most laptops.` }] },
    { type:'resources', items:[{ title:`BLIP-2 paper`, url:`https://arxiv.org/abs/2301.12597`, kind:`Paper` }, { title:`Transformers — image-text-to-text task guide`, url:`https://huggingface.co/docs/transformers/tasks/image_text_to_text`, kind:`Docs` }] }
  ]};

L['genai-w7-l5'] = {
  colab: 'assets/notebooks/genai/week-7.ipynb', duration_mins: 22, sections: [
  { type:'text', body:`<h2>Audio Generation: TTS, MusicGen & AudioCraft</h2><p>Generative AI has extended beyond images and text to audio — speech synthesis, music generation, and sound effect creation are now possible from text prompts or reference audio.</p><h3>Text-to-Speech (TTS)</h3><p>Modern TTS systems are near-indistinguishable from human speech in quality. Key models:</p><ul><li><strong>XTTS-v2 (Coqui):</strong> zero-shot voice cloning from about 6 seconds of reference audio, 17 languages. Coqui the company closed in early 2024; the weights remain on Hugging Face under a non-commercial licence.</li><li><strong>OpenAI:</strong> its Speech-API voices (tts-1, tts-1-hd, gpt-4o-mini-tts) shut down on 6 January 2027; speech now goes through the Realtime API (gpt-realtime models) — more powerful, but a streaming WebSocket API rather than one HTTP call</li><li><strong>MMS-TTS (Meta):</strong> small open VITS models for 1,100+ languages that run on a CPU — used in the example below (non-commercial licence)</li><li><strong>Open models:</strong> Kokoro (82M parameters, Apache-2.0) runs fast even on a CPU</li><li><strong>ElevenLabs:</strong> Best quality voice cloning, emotion control, multi-speaker dialogue. Commercial.</li><li><strong>Bark (Suno):</strong> Generates speech with non-verbal sounds (laughter, sighs), different languages, even simple singing</li></ul>` },
  { type:'code', lang:'python', src:`# Text-to-speech with an open model that runs on a CPU — Meta's MMS-TTS (English voice)
import numpy as np
import torch
import matplotlib.pyplot as plt
import scipy.io.wavfile as wav
from transformers import pipeline

tts = pipeline("text-to-speech", model="facebook/mms-tts-eng")     # licence: CC-BY-NC-4.0 (non-commercial)
torch.manual_seed(0)                                                 # VITS adds random variation; fix it for repeatability
speech = tts("Welcome to Data Science Academia. Today we'll explore neural networks.")
audio, rate = np.squeeze(speech["audio"]), speech["sampling_rate"]
wav.write("lecture_intro.wav", rate, audio)
print(f"{len(audio) / rate:.1f} seconds at {rate:,} Hz → lecture_intro.wav (tell listeners the voice is AI-generated)")

t = np.arange(len(audio)) / rate
plt.figure(figsize=(9, 2.8))
plt.plot(t, audio, lw=0.5, color="#10263D")
plt.xlabel("seconds"); plt.yticks([]); plt.title("Waveform of the generated sentence: one burst per word or phrase")
plt.show()
# Commercial use: Kokoro (Apache-2.0) is a strong small open TTS; hosted options are ElevenLabs, Google and OpenAI's Realtime API.`, out: `5.0 seconds at 16,000 Hz → lecture_intro.wav (tell listeners the voice is AI-generated)`},
    { type:'figure', src:'assets/lessons/genai/charts/genai-w7-l5-0.webp', alt:'Chart: Waveform of the generated sentence: one burst per word or phrase', caption:'What you should see when you run the code above.' },
  { type:'code', lang:`python`, src:`# Text-to-music with Meta's MusicGen — the small model runs on a CPU
import numpy as np
import torch
import matplotlib.pyplot as plt
import scipy.io.wavfile as wav
from transformers import pipeline

music_gen = pipeline("text-to-audio", model="facebook/musicgen-small", device=0 if torch.cuda.is_available() else -1)
torch.manual_seed(0)
music = music_gen("upbeat lo-fi hip hop with piano and soft drums, chill study music",
                  forward_params={"do_sample": True, "max_new_tokens": 256})   # 50 audio tokens ≈ 1 second
audio, rate = np.squeeze(music["audio"]), music["sampling_rate"]
wav.write("background_music.wav", rate=rate, data=audio)
print(f"{len(audio) / rate:.1f} seconds of audio at {rate:,} Hz → background_music.wav")

plt.figure(figsize=(9, 3.4))
plt.specgram(audio, Fs=rate, NFFT=1024, noverlap=512, cmap="magma")
plt.ylim(0, 8000); plt.xlabel("seconds"); plt.ylabel("frequency (Hz)")
plt.title("Spectrogram of the generated clip: drum hits are vertical lines, piano notes horizontal bands")
plt.colorbar(label="dB"); plt.show()`, out: `5.1 seconds of audio at 32,000 Hz → background_music.wav` },
    { type:'figure', src:'assets/lessons/genai/charts/genai-w7-l5-1.webp', alt:'Chart: Spectrogram of the generated clip: drum hits are vertical lines, piano notes horizontal bands', caption:'What you should see when you run the code above.' },
    { type:'text', body:`<h3>AudioCraft & Sound FX Generation</h3><p>Meta's <strong>AudioCraft</strong> framework (2023) includes:</p><ul><li><strong>MusicGen:</strong> Text-to-music with melody conditioning (hum or reference audio → stylistically similar music)</li><li><strong>AudioGen:</strong> Text-to-sound-effects ("footsteps on gravel", "thunderstorm with rain")</li><li><strong>EnCodec:</strong> Neural audio codec — compress audio at 24kHz into discrete tokens at 1.5 kbps (key for using audio in LLMs)</li></ul><p><strong>Suno AI</strong> and <strong>Udio</strong> (2024) take music generation further — full songs with lyrics, vocals, and professional mastering from a text prompt. Their architectures are not public; open research systems use either autoregressive Transformers over audio tokens (MusicGen) or latent diffusion (Stable Audio).</p>` },
  { type:'text', body:`<h3>Speech-to-Text: Whisper</h3><p>The reverse direction — transcribing speech to text — is solved by OpenAI's <strong>Whisper</strong>. Trained on 680,000 hours of multilingual audio, it transcribes about 100 languages (accuracy is excellent for English and widely used languages, weaker for low-resource ones) and copes well with accents and background noise. It is open source — run it locally, or with the faster <code>faster-whisper</code> library. In OpenAI's API, whisper-1 and the gpt-4o-transcribe models shut down in February 2027 in favour of gpt-transcribe; the open-source model is unaffected.</p>` },
  { type:'tip', body:`For a data science course platform: auto-generate TTS narrations for lessons (priced per character or per minute — check the current price list and estimate a whole course before you start), use Whisper to transcribe uploaded video lectures for searchable captions, generate background music for focus timers with MusicGen. These integrations are practical and cost-effective at small scale.` },
    { type:'exercise', title:`Analyse an audio clip with NumPy`, body:`Synthesise a 2-second C-major chord (C4, E4, G4) at 32 kHz with a fade-out. Report the duration, the loudness in dBFS (20·log10 of the RMS) and the three strongest frequencies from an FFT.`, hint:`Start from the lesson's code above — the solution reuses the same building blocks. Compare your printed numbers with the solution's.`, solution:`import numpy as np
from scipy.signal import find_peaks

rate = 32000                                           # MusicGen's sampling rate
t = np.arange(int(2.0 * rate)) / rate
chord = sum(np.sin(2 * np.pi * f * t) for f in (261.63, 329.63, 392.00)) / 3   # C4, E4, G4
chord *= np.exp(-1.5 * t)                              # fade out

rms_db = 20 * np.log10(np.sqrt((chord ** 2).mean()))
print(f"duration {len(chord) / rate:.2f} s · peak {np.abs(chord).max():.2f} · loudness {rms_db:.1f} dBFS")
spectrum = np.abs(np.fft.rfft(chord))
freqs = np.fft.rfftfreq(len(chord), 1 / rate)
peaks, _ = find_peaks(spectrum, height=spectrum.max() * 0.3, distance=20)
top = peaks[np.argsort(spectrum[peaks])[-3:]]
print("strongest frequencies (Hz):", sorted(freqs[top].round(1).tolist()))` },
    { type:'mistakes', lang:`python`, items:[{ title:`Cloning a voice without consent`, wrong:`clone a celebrity from a YouTube clip`, right:`consented voices or built-in voices only`, why:`Voice cloning enables fraud; most providers forbid it and many jurisdictions regulate it.` }, { title:`Not telling listeners it's AI`, wrong:`publish TTS as a human recording`, right:`disclose AI-generated audio`, why:`OpenAI's usage policies require disclosure, and listeners deserve to know.` }] },
    { type:'resources', items:[{ title:`Simple and Controllable Music Generation (MusicGen)`, url:`https://arxiv.org/abs/2306.05284`, kind:`Paper` }, { title:`OpenAI — text to speech guide`, url:`https://developers.openai.com/api/docs/guides/text-to-speech`, kind:`Docs` }] }
  ]};

L['genai-w7-quiz'] = { duration_mins: 10, sections: [
  { type:'text', body:`<h2>Module 7 Quiz</h2><p>Test your knowledge of text-to-image APIs, CLIP, vision-language models, and audio generation.</p>` }
]};

/* ── MODULE 8: Building & Deploying GenAI Applications ── */

L['genai-w8-l1'] = {
  colab: 'assets/notebooks/genai/week-8.ipynb', duration_mins: 22, sections: [
  { type:'text', body:`<h2>Building a Gradio Image Generation App</h2><p><strong>Gradio</strong> is the fastest way to turn a GenAI model into an interactive web app — no frontend experience needed. A typical Stable Diffusion demo goes from model to running web app in ~20 lines of Python. Gradio handles the UI, queueing, GPU management, and even provides free public sharing links via Hugging Face Spaces.</p>` },
  { type:'figure', src:`assets/lessons/genai/diagrams/gradio-app.svg`, alt:`Five steps of a Gradio app: load the model, define components, wire the event, queue requests, generate`, caption:`Load once, queue requests — the same shape as a production service.` },
    { type:'code', lang:'python', src:`# app.py — run with:  python app.py   (a GPU makes each image take seconds instead of minutes)
import gradio as gr
import torch
from diffusers import StableDiffusionPipeline, DPMSolverMultistepScheduler

device = "cuda" if torch.cuda.is_available() else "cpu"
dtype = torch.float16 if device == "cuda" else torch.float32

# Load the model once at startup (not per request)
pipe = StableDiffusionPipeline.from_pretrained("stable-diffusion-v1-5/stable-diffusion-v1-5", torch_dtype=dtype).to(device)
pipe.scheduler = DPMSolverMultistepScheduler.from_config(pipe.scheduler.config)

def generate_image(prompt, negative_prompt, steps, cfg_scale, seed, width, height):
    generator = torch.Generator(device).manual_seed(int(seed))
    result = pipe(
        prompt=prompt,
        negative_prompt=negative_prompt or None,
        num_inference_steps=int(steps),
        guidance_scale=cfg_scale,
        width=int(width),
        height=int(height),
        generator=generator,
    )
    return result.images[0]

with gr.Blocks(title="Image Generator") as app:
    gr.Markdown("## Stable Diffusion Image Generator\\nImages are AI-generated.")
    with gr.Row():
        with gr.Column():
            prompt = gr.Textbox(label="Prompt", lines=3)
            neg    = gr.Textbox(label="Negative prompt", lines=2)
            steps  = gr.Slider(10, 50, value=25, step=1, label="Steps")
            cfg    = gr.Slider(1, 15, value=7.5, label="CFG scale")
            seed   = gr.Number(value=42, label="Seed")
            with gr.Row():
                w = gr.Slider(512, 1024, value=512, step=64, label="Width")
                h = gr.Slider(512, 1024, value=512, step=64, label="Height")
            btn = gr.Button("Generate", variant="primary")
        output = gr.Image(label="Generated image", height=512)
    btn.click(generate_image, [prompt, neg, steps, cfg, seed, w, h], output)

app.queue(max_size=20)       # requests wait their turn instead of piling onto the GPU
app.launch(share=True)       # share=True adds a temporary public link (lasts up to a week)`},
  { type:'text', body:`<h3>Adding a LoRA Selector</h3><p>Real apps need model selection, LoRA loading, and result history. Gradio makes these straightforward:</p><pre><code>lora_dropdown = gr.Dropdown(choices=list_lora_files(), label="LoRA")   # your helper that lists .safetensors files
strength = gr.Slider(0, 1.5, value=0.8, label="LoRA strength")

# In generate_image():
pipe.unload_lora_weights()                     # drop the previous request's LoRA
if lora_path:
    pipe.load_lora_weights(lora_path, adapter_name="style")
    pipe.set_adapters(["style"], adapter_weights=[strength])
result = pipe(...)</code></pre>` },
  { type:'tip', body:`Deploy on Hugging Face Spaces: push app.py and requirements.txt (or run <code>gradio deploy</code>). Free CPU Spaces are fine for apps that call an API; for Stable Diffusion use a GPU Space — ZeroGPU Spaces borrow a GPU per request, or rent a dedicated GPU by the hour (check current prices). On a small GPU, <code>pipe.enable_model_cpu_offload()</code> trades speed for memory. Keep <code>app.queue()</code> on so requests wait in line instead of crashing the GPU.` },
    { type:'exercise', title:`Validate inputs before they reach the GPU`, body:`Write validate(prompt, steps, width, height) that raises gr.Error with a friendly message for an empty or over-long prompt, steps outside 1–50, sizes that aren't multiples of 8, or more than 1 megapixel. Test it without launching the app.`, hint:`Start from the lesson's code above — the solution reuses the same building blocks. Compare your printed numbers with the solution's.`, solution:`import gradio as gr

def validate(prompt, steps, width, height):
    if not prompt or not prompt.strip():
        raise gr.Error("Please enter a prompt.")
    if len(prompt) > 500:
        raise gr.Error("Prompt too long — 500 characters maximum.")
    if not 1 <= steps <= 50:
        raise gr.Error("Steps must be between 1 and 50.")
    if width % 8 or height % 8:
        raise gr.Error("Width and height must be multiples of 8.")
    if width * height > 1024 * 1024:
        raise gr.Error("This server allows at most 1 megapixel.")
    return prompt.strip()

tests = [("a cat in a hat", 25, 512, 512), ("   ", 25, 512, 512), ("a cat", 80, 512, 512),
         ("a cat", 25, 500, 512), ("a cat", 25, 2048, 1024)]
for args in tests:
    try:
        print("ok     ", args, "→", repr(validate(*args)))
    except gr.Error as e:
        print("refused", args, "→", e.message)` },
    { type:'mistakes', lang:`python`, items:[{ title:`Loading the model inside the handler`, wrong:`def generate(...): pipe = from_pretrained(...)`, right:`load once at module level`, why:`Reloading gigabytes of weights on every click makes each request slow.` }, { title:`No queue on a GPU app`, wrong:`app.launch()`, right:`app.queue(max_size=20); app.launch()`, why:`Without a queue, simultaneous requests compete for GPU memory.` }] },
    { type:'resources', items:[{ title:`Gradio — quickstart`, url:`https://gradio.app/guides/quickstart`, kind:`Docs` }, { title:`Hugging Face Spaces documentation`, url:`https://huggingface.co/docs/hub/spaces`, kind:`Docs` }] }
  ]};

L['genai-w8-l2'] = {
  colab: 'assets/notebooks/genai/week-8.ipynb', duration_mins: 22, sections: [
  { type:'text', body:`<h2>Multimodal Document Processing Pipeline</h2><p>A practical enterprise application: a pipeline that processes PDFs and documents containing both text and images, using GenAI to understand and summarise the visual content alongside the text. This is increasingly valuable for annual reports, research papers, technical manuals, and slide decks.</p>` },
  { type:'figure', src:`assets/lessons/genai/diagrams/doc-pipeline.svg`, alt:`PDF upload, a multimodal model, structured output, storage with vector search and a question-answering front end`, caption:`Let the model read the PDF directly, and ask for structured output you can store.` },
    { type:'code', lang:'python', src:`# doc_pipeline.py — needs ANTHROPIC_API_KEY.  Claude reads PDFs directly: the API gives the model each page's
# text AND an image of the page, so charts and tables are understood without rendering pages yourself.
import base64
from pathlib import Path
import anthropic

client = anthropic.Anthropic()
MODEL = "claude-opus-5-5"          # keep the model name in one place — names change

def ask_about_pdf(pdf_path: str, question: str) -> str:
    pdf_b64 = base64.standard_b64encode(Path(pdf_path).read_bytes()).decode()
    response = client.messages.create(
        model=MODEL,
        max_tokens=16000,
        messages=[{"role": "user", "content": [
            {"type": "document", "source": {"type": "base64", "media_type": "application/pdf", "data": pdf_b64}},
            {"type": "text", "text": question},
        ]}],
    )
    if response.stop_reason == "refusal":
        raise RuntimeError("The model declined this request")
    return "".join(block.text for block in response.content if block.type == "text")

ANALYSE = """For each page of this document:
1. Summarise the main content.
2. Describe every chart, diagram or figure and what it shows.
3. List the key numbers visible in charts and tables.
Finish with a one-paragraph executive summary."""

if __name__ == "__main__":
    print(ask_about_pdf("annual_report.pdf", ANALYSE))     # limits: 32 MB per request, up to 600 pages`},
  { type:'text', body:`<h3>Document Processing at Scale</h3><p>For high-volume document processing: use a queue (Celery + Redis) to process documents asynchronously; cache results in a vector database (Supabase pgvector) for semantic search; add a Gradio or Streamlit frontend for non-technical users to upload and query documents. This architecture handles hundreds of documents per hour on modest infrastructure.</p>` },
  { type:'tip', body:`For cost efficiency in document pipelines: send big, non-urgent jobs through the Message Batches API (half price, results within 24 hours); use prompt caching when many questions are asked about the same document; and try a smaller, cheaper model tier for simple page-by-page extraction while keeping the most capable model for the final synthesis — but measure quality on your own documents before switching.` },
    { type:'exercise', title:`Split a long PDF into batches`, body:`Make a 7-page PDF with Matplotlib's PdfPages, then write page_batches(n_pages, max_pages) and use pdfplumber to read the first line of each page, batch by batch. Real documents over the API's page limit need the same splitting.`, hint:`Start from the lesson's code above — the solution reuses the same building blocks. Compare your printed numbers with the solution's.`, solution:`import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
import pdfplumber

with PdfPages("report.pdf") as pdf:
    for i in range(1, 8):
        fig = plt.figure(figsize=(8.27, 11.69))
        fig.text(0.1, 0.9, f"Quarterly report - page {i}", fontsize=18)
        fig.text(0.1, 0.85, f"Revenue grew {i * 3}% compared with the previous quarter.", fontsize=11)
        pdf.savefig(fig); plt.close(fig)

def page_batches(n_pages, max_pages=3):
    return [(start, min(start + max_pages, n_pages)) for start in range(0, n_pages, max_pages)]

with pdfplumber.open("report.pdf") as pdf:
    n = len(pdf.pages)
    print("pages:", n, "→ batches:", page_batches(n))
    for start, end in page_batches(n):
        firsts = [(pdf.pages[i].extract_text() or "").splitlines()[0] for i in range(start, end)]
        print(f"pages {start + 1}–{end}:", firsts)` },
    { type:'mistakes', lang:`python`, items:[{ title:`Rasterising PDFs yourself`, wrong:`render every page to PNG first`, right:`send the PDF as a document block`, why:`The API already gives the model each page's text and image; extra rendering costs time and tokens.` }, { title:`Parsing free-text answers`, wrong:`json.loads(response.content[0].text)`, right:`messages.parse(..., output_format=Model)`, why:`Structured outputs guarantee valid JSON matching your schema.` }] },
    { type:'resources', items:[{ title:`Claude — PDF support`, url:`https://platform.claude.com/docs/en/build-with-claude/pdf-support`, kind:`Docs` }, { title:`Claude — structured outputs`, url:`https://platform.claude.com/docs/en/build-with-claude/structured-outputs`, kind:`Docs` }] }
  ]};

L['genai-w8-l3'] = {
  colab: 'assets/notebooks/genai/week-8.ipynb', duration_mins: 18, sections: [
  { type:'text', body:`<h2>Responsible AI: Watermarking & C2PA</h2><p>As generated images become indistinguishable from photographs, establishing provenance — "did a human take this photo or did AI generate it?" — has become critical. Two approaches are emerging as standards.</p><h3>Invisible Watermarking</h3><p>Embed an imperceptible signal into generated images that survives JPEG compression, resizing, and minor editing. Detection requires the watermark key — users can verify origin without visible marks. Key implementations:</p><ul><li><strong>Google SynthID:</strong> embedded by Google's own image, video, audio and text models (Imagen, Veo, Gemini) and robust to common edits. Google runs the image detector; only SynthID <em>Text</em> is open source (in Hugging Face Transformers) — you can't add SynthID to your own Stable Diffusion images.</li><li><strong>TreeRing:</strong> Research approach embedding watermarks in the initial noise vector — robust to image transformations.</li><li><strong>Stable Signature:</strong> Fine-tunes the VAE decoder to embed a unique watermark in every generated image — model-specific, robust.</li></ul>` },
  { type:'code', lang:'python', src:`# Invisible watermarking with the open-source invisible-watermark library (the one SDXL's pipeline uses)
# pip install invisible-watermark
import numpy as np
import cv2
import matplotlib.pyplot as plt
from skimage import data
from imwatermark import WatermarkEncoder, WatermarkDecoder

MESSAGE = "DSA-GENAI"                                         # 9 bytes = 72 bits
image = cv2.cvtColor(data.chelsea(), cv2.COLOR_RGB2BGR)       # the library expects OpenCV's BGR order

encoder = WatermarkEncoder()
encoder.set_watermark("bytes", MESSAGE.encode("utf-8"))
marked = encoder.encode(image, "dwtDctSvd")   # DWT + DCT + SVD. The faster "dwtDct" (SDXL's choice) fails to decode on some photos

decoder = WatermarkDecoder("bytes", len(MESSAGE) * 8)         # the length is in BITS and must match the message
diff = np.abs(marked.astype(int) - image.astype(int))
print(f"pixel change: max {diff.max()}, mean {diff.mean():.2f} (out of 255) — invisible to the eye")
print("decoded from the watermarked image:", decoder.decode(marked, "dwtDctSvd").decode("utf-8", errors="replace"))
print("decoded from the original image:   ", decoder.decode(image, "dwtDctSvd").decode("utf-8", errors="replace"))

# How robust is it? Re-read the mark after common edits
def jpeg(bgr, quality):
    ok, buf = cv2.imencode(".jpg", bgr, [cv2.IMWRITE_JPEG_QUALITY, quality])
    return cv2.imdecode(buf, cv2.IMREAD_COLOR)

def bit_accuracy(bgr):
    got = np.unpackbits(np.frombuffer(decoder.decode(bgr, "dwtDctSvd"), dtype=np.uint8))
    want = np.unpackbits(np.frombuffer(MESSAGE.encode(), dtype=np.uint8))
    return (got == want).mean()

h, w = marked.shape[:2]
edits = {"no edit": marked, "JPEG quality 90": jpeg(marked, 90), "JPEG quality 70": jpeg(marked, 70),
         "JPEG quality 50": jpeg(marked, 50), "resize to 50% and back": cv2.resize(cv2.resize(marked, (w // 2, h // 2)), (w, h)),
         "brightness +30": cv2.convertScaleAbs(marked, alpha=1, beta=30), "crop 10% off the top-left": marked[h // 10:, w // 10:]}
scores = {name: bit_accuracy(img) for name, img in edits.items()}
for name, s in scores.items():
    print(f"{name:<26} {s:5.0%} of bits recovered")

plt.figure(figsize=(8, 3.8))
plt.barh(list(scores)[::-1], list(scores.values())[::-1])
plt.axvline(0.5, ls="--", c="grey", lw=1); plt.text(0.51, -0.4, "random guessing", fontsize=9, color="grey")
plt.xlim(0, 1); plt.xlabel("share of the 72 watermark bits recovered")
plt.title("A frequency-domain watermark survives some edits, not all"); plt.tight_layout(); plt.show()`, out: `pixel change: max 31, mean 1.43 (out of 255) — invisible to the eye
decoded from the watermarked image: DSA-GENAI
decoded from the original image:    Yg��ó[Ӳ
no edit                     100% of bits recovered
JPEG quality 90             100% of bits recovered
JPEG quality 70              94% of bits recovered
JPEG quality 50              83% of bits recovered
resize to 50% and back      100% of bits recovered
brightness +30              100% of bits recovered
crop 10% off the top-left    58% of bits recovered`},
    { type:'figure', src:'assets/lessons/genai/charts/genai-w8-l3-0.webp', alt:'Chart: A frequency-domain watermark survives some edits, not all', caption:'What you should see when you run the code above.' },
  { type:'text', body:`<h3>C2PA (Coalition for Content Provenance and Authenticity)</h3><p>C2PA is an open standard for cryptographic content credentials — metadata attached to files that records who created it, when, with what tools, and how it was modified. Adobe, Microsoft, Google, OpenAI, and camera manufacturers all participate. The "Content Credentials" badge (a stylised CR icon) is beginning to appear in software and on web platforms.</p><p>For AI-generated content the manifest records a <code>c2pa.actions</code> assertion whose <code>digitalSourceType</code> is the IPTC term <code>trainedAlgorithmicMedia</code>, plus the generator's name and a timestamp (open-source tools: <code>c2patool</code> and the <code>c2pa</code> Python library). This is cryptographically signed and tamper-evident — editing the image without updating the manifest invalidates the signature. Content credentials persist across social media uploads (where platform support exists) and can be verified at contentcredentials.org.</p>` },
  { type:'tip', body:`Ethical responsibilities when deploying generative AI: (1) disclose when content is AI-generated (use C2PA or visible labels), (2) implement content filtering to prevent harmful/CSAM/deepfake generation, (3) respect copyright in training data (check licensing — don't fine-tune on scraped images without checking), (4) provide opt-out for people who don't want their data used in training, (5) store audit logs of what was generated when.` },
    { type:'exercise', title:`Stress-test the watermark`, body:`Watermark a photo as in the lesson, then measure the share of bits recovered after rotating by 1° and 5°, flipping horizontally, and adding Gaussian noise (σ = 5). Which edits break it?`, hint:`Start from the lesson's code above — the solution reuses the same building blocks. Compare your printed numbers with the solution's.`, solution:`import numpy as np
import cv2
from skimage import data
from imwatermark import WatermarkEncoder, WatermarkDecoder

MESSAGE = "DSA-GENAI"
image = cv2.cvtColor(data.chelsea(), cv2.COLOR_RGB2BGR)
enc = WatermarkEncoder(); enc.set_watermark("bytes", MESSAGE.encode())
marked = enc.encode(image, "dwtDctSvd")
dec = WatermarkDecoder("bytes", len(MESSAGE) * 8)

def bit_accuracy(bgr):
    got = np.unpackbits(np.frombuffer(dec.decode(bgr, "dwtDctSvd"), dtype=np.uint8))
    return (got == np.unpackbits(np.frombuffer(MESSAGE.encode(), dtype=np.uint8))).mean()

def rotate(img, deg):
    h, w = img.shape[:2]
    return cv2.warpAffine(img, cv2.getRotationMatrix2D((w / 2, h / 2), deg, 1.0), (w, h), borderMode=cv2.BORDER_REFLECT)

rng = np.random.default_rng(0)
edits = {"no edit": marked, "rotate 1°": rotate(marked, 1), "rotate 5°": rotate(marked, 5), "flip horizontally": marked[:, ::-1].copy(),
         "Gaussian noise σ=5": np.clip(marked + rng.normal(0, 5, marked.shape), 0, 255).astype(np.uint8)}
for name, img in edits.items():
    print(f"{name:<20} {bit_accuracy(img):5.0%} of bits recovered (50% = guessing)")` },
    { type:'figure', src:`assets/lessons/genai/diagrams/provenance.svg`, alt:`Invisible watermarks compared with C2PA content credentials`, caption:`Use both: the watermark survives metadata stripping, the manifest records the full history.` },
    { type:'mistakes', lang:`python`, items:[{ title:`Wrong decoder length`, wrong:`WatermarkDecoder('bytes', 32)  # 9-byte message`, right:`WatermarkDecoder('bytes', len(msg) * 8)`, why:`The length is in bits and must match what was embedded.` }, { title:`Relying on one provenance method`, wrong:`a watermark alone`, right:`watermark + C2PA + visible label`, why:`Watermarks can be weakened by edits; metadata can be stripped. Layer them.` }] },
    { type:'resources', items:[{ title:`invisible-watermark (the library in this lesson)`, url:`https://github.com/ShieldMnt/invisible-watermark`, kind:`Code` }, { title:`Content Credentials — verify a file`, url:`https://contentcredentials.org/verify`, kind:`Tool` }] }
  ]};

L['genai-w8-l4'] = {
  colab: 'assets/notebooks/genai/week-8.ipynb', duration_mins: 20, sections: [
  { type:'text', body:`<h2>Production Serving for GenAI Models</h2><p>Moving from a Gradio demo to a production system that serves thousands of users requires attention to throughput, latency, cost, and reliability. Image generation is compute-intensive (typically 3–30 GPU-seconds per image) — naive deployment doesn't scale.</p><h3>Key Production Challenges</h3><ul><li><strong>GPU cold starts:</strong> Loading a 3.4GB model takes 10–30 seconds — users can't wait for this per-request</li><li><strong>Concurrency:</strong> One GPU runs one generation (or one batch) at a time — parallelism needs more GPUs or careful batching</li><li><strong>Cost:</strong> a rented GPU is billed by the hour, busy or idle — at an illustrative $2/hr, 100 images an hour cost 2 cents each, but 10 images an hour cost 20 cents each. Utilisation decides your unit cost</li><li><strong>Queuing:</strong> Requests arrive faster than they're served — need a job queue with status updates</li></ul>` },
  { type:'figure', src:`assets/lessons/genai/diagrams/serving-queue.svg`, alt:`Client, FastAPI, Redis queue, GPU workers and object storage, with the client polling for status`, caption:`The API answers at once; the expensive work waits in a queue for a warm GPU.` },
    { type:'code', lang:'python', src:`# serve.py — FastAPI front end + Celery worker, with Redis as the queue.
# Run:  redis-server   ·   celery -A serve worker --concurrency=1   ·   uvicorn serve:app
import uuid
from celery import Celery
from celery.signals import worker_process_init
from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI()
celery_app = Celery("serve", broker="redis://localhost:6379/0", backend="redis://localhost:6379/1")
celery_app.conf.task_track_started = True       # report "started" while a job runs
pipe = None                                      # loaded once per worker process — never per request

@worker_process_init.connect
def load_model(**kwargs):
    global pipe
    import torch
    from diffusers import StableDiffusionPipeline
    pipe = StableDiffusionPipeline.from_pretrained("stable-diffusion-v1-5/stable-diffusion-v1-5",
                                                   torch_dtype=torch.float16).to("cuda")

class GenerationRequest(BaseModel):
    prompt: str
    negative_prompt: str = ""
    steps: int = 25
    cfg_scale: float = 7.5

@celery_app.task(name="generate_image")
def generate_image_task(params: dict) -> dict:
    image = pipe(params["prompt"], negative_prompt=params["negative_prompt"] or None,
                 num_inference_steps=params["steps"], guidance_scale=params["cfg_scale"]).images[0]
    path = f"/data/outputs/{generate_image_task.request.id}.png"   # or upload to S3 / Supabase Storage
    image.save(path)
    return {"url": path}

@app.post("/generate")
def submit_generation(req: GenerationRequest):
    """Queue the job and return at once with its id."""
    job_id = str(uuid.uuid4())
    generate_image_task.apply_async(args=[req.model_dump()], task_id=job_id)   # the Celery task id IS the job id
    return {"job_id": job_id, "status": "queued"}

@app.get("/status/{job_id}")
def get_status(job_id: str):
    result = celery_app.AsyncResult(job_id)
    if result.successful():
        return {"status": "complete", "image_url": result.result["url"]}
    if result.failed():
        return {"status": "failed"}
    return {"status": result.state.lower()}       # "pending" until a worker picks it up, then "started"`},
  { type:'text', body:`<h3>Managed GPU Inference Options</h3><p>For teams without GPU infrastructure:</p><ul><li><strong>Replicate:</strong> Deploy any model as a Cog container; pay per second of GPU time. Good for burst workloads.</li><li><strong>Modal:</strong> Serverless GPU functions with fast cold starts (model cached to volume); pay per second of GPU use. Best for production Python apps.</li><li><strong>RunPod Serverless:</strong> Deploy your Docker image as a serverless GPU endpoint. Cheaper than Replicate for high volume.</li><li><strong>AWS SageMaker / GCP Vertex:</strong> Managed ML serving with auto-scaling. More setup but better enterprise SLAs and compliance.</li></ul>` },
  { type:'tip', body:`For a student-facing platform at moderate scale (hundreds of generations/day): Modal or Replicate is most cost-effective (no idle GPU cost). At thousands/day: a dedicated GPU instance (RunPod, Lambda Labs) with a Celery queue beats per-second pricing. At hundreds of thousands/day: multi-region auto-scaling on cloud (SageMaker Inference).` },
    { type:'exercise', title:`What does one image really cost?`, body:`Write cost_per_image(price_per_hour, seconds_per_image, utilisation). Using an illustrative $1.20/hour GPU and 4 s per image, compare 100%, 50% and 10% utilisation, then compare a dedicated GPU with per-second serverless billing for 2,000 images a day.`, hint:`Start from the lesson's code above — the solution reuses the same building blocks. Compare your printed numbers with the solution's.`, solution:`def cost_per_image(price_per_hour, seconds_per_image, utilisation):
    images_per_hour = 3600 / seconds_per_image * utilisation
    return price_per_hour / images_per_hour

PRICE, SECONDS = 1.20, 4.0                             # illustrative numbers — use your provider's real prices
for u in (1.0, 0.5, 0.1):
    print(f"utilisation {u:>4.0%}: \${cost_per_image(PRICE, SECONDS, u):.4f} per image")

images_per_day = 2000
dedicated = PRICE * 24 * 30                            # the GPU runs (and bills) all month
serverless = images_per_day * 30 * SECONDS / 3600 * PRICE * 2.5   # pay only for busy seconds, at a higher rate
print(f"dedicated GPU: \${dedicated:,.0f}/month   serverless: \${serverless:,.0f}/month (assuming a 2.5× per-second premium)")
print(f"break-even: about {images_per_day * dedicated / serverless:,.0f} images a day")` },
    { type:'mistakes', lang:`python`, items:[{ title:`Polling an id Celery doesn't know`, wrong:`task.delay(job_id, params); AsyncResult(job_id)`, right:`task.apply_async(args=[...], task_id=job_id)`, why:`delay() makes its own task id; your job_id never matches it.` }, { title:`Loading the model per task`, wrong:`pipe = from_pretrained(...) inside the task`, right:`load in worker_process_init`, why:`Each task would pay the full model-loading cost.` }] },
    { type:'resources', items:[{ title:`Celery — first steps`, url:`https://docs.celeryq.dev/en/stable/getting-started/first-steps-with-celery.html`, kind:`Docs` }, { title:`Diffusers — speed up inference`, url:`https://huggingface.co/docs/diffusers/optimization/fp16`, kind:`Docs` }] }
  ]};

L['genai-w8-l5'] = {
  colab: 'assets/notebooks/genai/week-8.ipynb', duration_mins: 25, sections: [
  { type:'text', body:`<h2>Capstone Project: Full GenAI Application</h2><p>In this capstone, you'll build a complete, production-ready generative AI application that combines multiple techniques from this course. This project demonstrates mastery of the full GenAI stack: model integration, API design, UI, and responsible deployment.</p><h3>Project Options</h3><p>Choose one (or design your own with instructor approval):</p><ol><li><strong>Multimodal Story Generator:</strong> User provides a theme + style reference image → generate illustrated short story with matching images and TTS narration for each paragraph</li><li><strong>Document Intelligence System:</strong> Upload PDF reports → extract text + visual content → semantic search + Q&A + auto-generated executive summary</li><li><strong>Creative Portfolio Generator:</strong> Input: CV/resume text + professional headshot → output: portfolio website with AI-generated profile photo variants, bio, and project descriptions</li><li><strong>Brand Asset Creator:</strong> Input: company name + brand brief → output: logo variations (with background removal), social media templates, and product mockups</li></ol>` },
  { type:'text', body:`<h3>Required Components</h3><p>Whatever project you choose must include:</p><ul><li><strong>At least two GenAI modalities:</strong> e.g., text generation + image generation, or image understanding + TTS, or text-to-image + document analysis</li><li><strong>Streaming or async response:</strong> The UI must not freeze during generation — show progress or stream results</li><li><strong>Error handling:</strong> Graceful handling of content filter blocks, API rate limits, model timeouts, and invalid inputs</li><li><strong>Responsible AI features:</strong> Either invisible watermarking OR C2PA metadata OR an explicit AI disclosure label on all generated content</li><li><strong>Cost tracking:</strong> Log API calls and estimate cost per generation so you understand the economics</li></ul>` },
  { type:'figure', src:`assets/lessons/genai/diagrams/capstone-arch.svg`, alt:`A story LLM feeds an image model and a text-to-speech model, whose results stream into a Gradio UI`, caption:`Two modalities, streamed results, and a usage log around every call.` },
    { type:'code', lang:'python', src:`# story_app.py — needs ANTHROPIC_API_KEY and OPENAI_API_KEY.  Run:  python story_app.py
import base64
import tempfile
from pathlib import Path

import anthropic
import gradio as gr
import numpy
import openai
import scipy.io.wavfile
from pydantic import BaseModel
from transformers import pipeline

claude = anthropic.Anthropic()
oai = openai.OpenAI()
tts = pipeline("text-to-speech", model="facebook/mms-tts-eng")   # local narration (non-commercial licence)
OUT = Path(tempfile.mkdtemp())

class Story(BaseModel):
    title: str
    paragraphs: list[str]

def generate_story(theme: str, style_desc: str, num_paragraphs: int = 3):
    """Yield the story paragraph by paragraph, each with an illustration and a narration."""
    # 1. Story text — structured output, so the result always parses
    resp = claude.messages.parse(
        model="claude-opus-5-5",
        max_tokens=16000,
        messages=[{"role": "user", "content": f"Write a {num_paragraphs}-paragraph short story about: {theme}. "
                                              "Make each paragraph self-contained with vivid visual imagery."}],
        output_format=Story,
    )
    story = resp.parsed_output
    gallery, usage = [], {"images": 0, "tts_characters": 0}
    for i, para in enumerate(story.paragraphs, start=1):
        # 2. An illustration per paragraph
        img = oai.images.generate(model="gpt-image-2", prompt=f"{para[:300]} Art style: {style_desc}.",
                                  size="1024x1024", quality="medium")
        image_path = OUT / f"p{i}.png"
        image_path.write_bytes(base64.b64decode(img.data[0].b64_json))
        # 3. Narration with a local open TTS model (OpenAI's Speech-API voices shut down on 6 Jan 2027)
        speech = tts(para)
        audio_path = OUT / f"p{i}.wav"
        scipy.io.wavfile.write(audio_path, speech["sampling_rate"], numpy.squeeze(speech["audio"]))
        # 4. Cost tracking: count what you bill, multiply by the current price list
        usage["images"] += 1
        usage["tts_characters"] += len(para)
        gallery.append((str(image_path), para))
        yield gallery, str(audio_path), f"**{story.title}** · paragraph {i}/{len(story.paragraphs)} · usage so far: {usage}"

with gr.Blocks(title="Story Generator") as app:
    gr.Markdown("## Illustrated story generator\\nAll text, images and audio are AI-generated.")
    theme = gr.Textbox(label="Theme", value="a lighthouse keeper who befriends a whale")
    style = gr.Textbox(label="Art style", value="soft watercolour")
    btn = gr.Button("Generate", variant="primary")
    gallery = gr.Gallery(label="Story", columns=3)
    narration = gr.Audio(label="Latest narration")
    status = gr.Markdown()
    btn.click(generate_story, [theme, style], [gallery, narration, status])   # a generator → results stream in

app.launch()`},
  { type:'exercise', title:'Build Your Capstone: Week-by-Week Plan', body:`Create a 4-week implementation plan for your chosen capstone project. Week 1: design the system architecture (what models, what APIs, what data flow); Week 2: build the core generation pipeline with error handling; Week 3: build the Gradio UI with streaming and add responsible AI features; Week 4: deploy to Hugging Face Spaces, document API costs, conduct user testing with 3 classmates.`, hint:`Start with the simplest possible version that works end-to-end (even if slow/ugly), then add features. Never spend more than 2 days on any single component before having an end-to-end demo.`, solution:`# Architecture template (adapt for your project):
#
# Frontend: Gradio with gr.Blocks (streaming via yield)
# Orchestration: Python service that calls model APIs in sequence/parallel
# Storage: Supabase Storage for generated assets, Postgres for job logs
# Cost tracking: log each API call with model, tokens, estimated cost
#
# Responsible AI checklist:
# □ Add "Generated by AI" watermark or label to all outputs
# □ Log all prompts (for abuse detection)
# □ Implement content filtering (OpenAI's moderation endpoint for free)
# □ Add rate limiting (max 5 generations/user/hour)
# □ Store generation metadata (timestamp, model, prompt hash) for audit` },
    { type:'mistakes', lang:`python`, items:[{ title:`No cost log`, wrong:`call APIs in a loop`, right:`count images, characters and tokens per run`, why:`Generation costs scale with use; you can't price a product you don't measure.` }, { title:`Blocking the UI until everything is done`, wrong:`return all results at the end`, right:`yield partial results from the handler`, why:`Streaming shows progress and keeps users from refreshing and resubmitting.` }] },
    { type:'resources', items:[{ title:`Gradio — streaming outputs`, url:`https://gradio.app/guides/streaming-outputs`, kind:`Docs` }, { title:`Claude — vision`, url:`https://platform.claude.com/docs/en/build-with-claude/vision`, kind:`Docs` }] }
  ]};

L['genai-w8-quiz'] = { duration_mins: 10, sections: [
  { type:'text', body:`<h2>Module 8 Quiz</h2><p>Test your understanding of production GenAI deployment, responsible AI practices, and multimodal application architecture.</p>` }
]};

Object.assign(window.DSA_LESSON_CONTENT || (window.DSA_LESSON_CONTENT = {}), L);
})();
