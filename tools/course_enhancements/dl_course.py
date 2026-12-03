"""Deep Learning — portal course enhancement (Dec 2026 review).

    python tools/course_enhancements/dl_course.py            content + notebooks + SQL
    python tools/course_enhancements/dl_course.py --sql-only

Idempotent. Writes:
  content/lessons/dl-content.js     teaching diagrams, common-mistake boxes, "Go deeper" links, Colab links, quiz intros
  assets/notebooks/dl/week-N.ipynb  one practice notebook per week (opens in Google Colab from GitHub)
  admin/seed-dl-course.html         note that the quizzes now come from SQL
  docs/private/sql/dl-course.sql    80 quiz questions with explanations, for the owner to paste into Supabase
Order: tools/curation/sq_to_tl.py (once) → fix scripts → tools/diagrams/dl_course.py → this script →
       tools/lesson_runner.py dl-content.js --fix --add-out --charts-dir assets/lessons/dl/charts
       --prelude tools/curation/preludes/dl_prelude.py   (E:\\dsa-scratch\\nlpvenv python)
"""
from __future__ import annotations

import json
import random
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lessonkit import ROOT, LessonFile, notebook, shuffled_quiz, sql_text  # noqa: E402

FILE = "dl-content.js"
COURSE = "Deep Learning"
PREFIX = "dl"
D = "assets/lessons/dl/diagrams/"
C = "assets/lessons/dl/charts/"

# (lesson, src, alt, caption, position) — position = section index to insert after. Within a lesson list later positions first.
FIGURES = [
    ("dl-w1-l1", D + "neuron.svg", "Three inputs multiplied by weights, summed with a bias, passed through an activation to give the output",
     "A perceptron is exactly this; an MLP is many of them in layers.", 1),
    ("dl-w1-l3", D + "training-step.svg", "Forward pass through Linear, ReLU, Linear to the loss, gradients flowing back, and the four lines of a PyTorch training step",
     "zero_grad → forward → backward → step. Every training loop in this course is these four lines.", 2),
    ("dl-w3-l1", D + "convolution.svg", "A 3 by 3 filter over a 6 by 6 input produces one value of a 4 by 4 feature map",
     "One filter, nine weights, reused at every position.", 1),
    ("dl-w3-l2", D + "residual-block.svg", "Input x passes through two convolution layers to give F of x; a shortcut adds x back before the ReLU",
     "The block only has to learn the change F(x); doing nothing is easy.", 1),
    ("dl-w3-l3", D + "transfer-learning.svg", "Three columns of network blocks marked frozen or training for feature extraction, partial and full fine-tuning",
     "Less data → freeze more. Always give the new head a higher learning rate than the backbone.", 1),
    ("dl-w3-l5", D + "unet.svg", "U-Net encoder levels from 64 to 512 channels, a 1024-channel bottleneck and a mirrored decoder, joined by skip connections",
     "The skips give the decoder back the fine detail that pooling threw away.", 1),
    ("dl-w4-l1", D + "lstm-cell.svg", "The LSTM cell state running along the top, with forget, input and output gates",
     "Multiply by the forget gate, add new content — the cell state is never squashed by a weight matrix.", 2),
    ("dl-w4-l3", D + "transformer-block.svg", "Tokens go through LayerNorm, multi-head attention and a residual add, then LayerNorm, a feed-forward network and another residual add",
     "The TransformerBlock code below builds exactly this.", 2),
    ("dl-w4-l3", D + "attention.svg", "Q and K are multiplied, scaled by root d k and softmaxed; the weights multiply V",
     "Four operations — the whole of attention.", 1),
    ("dl-w5-l1", D + "vit-patches.svg", "An image cut into patches, embedded as tokens with a class token, passed through a transformer encoder to a class",
     "ViT-B/16 on a 224×224 image: 196 patch tokens + 1 [CLS] token.", 1),
    ("dl-w5-l2", D + "vae-gan.svg", "A VAE encodes x to mu and sigma, samples z and decodes; a GAN generator turns noise into samples that a discriminator judges",
     "VAEs are stable but blurry; GANs are sharp but fragile.", 0),
    ("dl-w5-l3", D + "diffusion.svg", "Five images from clean to pure noise, with forward arrows adding noise and reverse arrows removing it",
     "Only the reverse direction is learned.", 1),
    ("dl-w5-l5", D + "clip-matrix.svg", "A 4 by 4 grid of image–caption similarities with high values on the diagonal",
     "Each row is a 4-way classification: which caption belongs to this image?", 1),
    ("dl-w6-l5", D + "deploy-path.svg", "PyTorch model exported with torch.onnx.export to model.onnx, run by ONNX Runtime inside a FastAPI endpoint",
     "The code below follows these five boxes.", 1),
    ("dl-w7-l1", D + "rl-loop.svg", "An agent sends an action to the environment and gets back the next state and a reward",
     "Everything in RL — DQN, PPO, RLHF — is a way of improving the agent inside this loop.", 1),
    ("dl-w7-l2", D + "message-passing.svg", "Node v receives messages from neighbours a, b, c and d",
     "Two GCN layers = every node sees its neighbours' neighbours.", 1),
    ("dl-w2-l2", D + "dropout.svg", "Three small networks: two training steps with different units crossed out, and the full network at test time",
     "Each step trains a different random sub-network; the test-time network uses them all.", 1),
    ("dl-w2-l3", C + "early-stopping.webp", "Training loss falling for 600 epochs while validation loss bottoms out at epoch 39 and then rises",
     "The exercise below on real numbers: patience 20 stops at epoch 59 and restores epoch 39's weights.", "ex"),
    ("dl-w2-l4", D + "debug-ladder.svg", "Five steps: look at the data, overfit one batch, check gradient flow, check activations, train on the full data",
     "Climb in order — the first two steps catch most bugs.", 1),
    ("dl-w4-l4", D + "bert-mlm.svg", "A sentence with one masked token going through 12 encoder layers to predict the word, then small task heads for fine-tuning",
     "Pre-training is done once by Google; you only do step 2.", 1),
    ("dl-w5-l4", D + "simclr.svg", "One image, two augmentations, a shared encoder and projector, and a contrastive loss pulling the two embeddings together",
     "The encoder learns what stays the same under crops and colour changes.", 1),
    ("dl-w6-l1", C + "imbalance-sampler.webp", "Bar chart: the plain loader gets recall 0.13 and precision 0.93 on the rare class; the weighted sampler gets recall 0.98 and precision 0.43",
     "The exercise below on real numbers. Accuracy barely moves (0.91 → 0.87) while recall jumps — accuracy hides the trade-off.", "ex"),
    ("dl-w6-l3", D + "distillation.svg", "A frozen teacher and a trainable student see the same input; softened outputs of both feed a combined KL and cross-entropy loss",
     "The code below implements the loss in the green box.", 3),
    ("dl-w6-l4", C + "optuna-trials.webp", "Validation-loss curves of 30 trials: 16 pruned after about ten epochs, the best reaching 0.083",
     "The search above, plotted: the pruner stops hopeless trials early and saves over a third of the compute.", 2),
    ("dl-w7-l4", C + "fairness-rates.webp", "Group A has a true-positive rate of 0.929 and a false-positive rate of 0.087; group B has 0.766 and 0.206",
     "The audit above, plotted: one threshold for everyone, but group B gets fewer correct positives and twice the false alarms.", 2),
    ("dl-w7-l5", D + "three-pass.svg", "Three boxes: a five-minute first pass, a fifteen-minute second pass and a detailed third pass",
     "Most papers stop after pass 1 — that is the point.", 2),
    ("dl-w8-l1", D + "capstone-plan.svg", "Four weekly boxes from charter and splits, through baseline and improvement, to shipping and the write-up",
     "Adjust the weeks to your project; keep the order.", 3),
    ("dl-w8-l2", D + "plant-pipeline.svg", "Four parts: data with ImageFolder, EfficientNetV2-S model, training with AdamW and AMP, evaluation",
     "The four code blocks below are these four parts.", 0),
    ("dl-w8-l3", D + "multilabel.svg", "Review text goes through BERT to a five-output head with a sigmoid per aspect; delivery and packaging are above 0.5",
     "Each aspect is its own yes/no question.", 0),
    ("dl-w8-l4", D + "portfolio-repo.svg", "Six files and folders: README, config, training script, evaluation notebook, Gradio app and published weights",
     "Copy this layout for your capstone repository.", 1),
    ("dl-w8-l5", D + "course-map.svg", "Eight boxes for the eight weeks with their main topics, and the specialisation paths that follow",
     "Eight weeks, one toolkit.", 1),
    ("dl-w7-l3", D + "lora.svg", "The input goes through the frozen weight W and, in parallel, through trainable matrices A and B; the results are added",
     "At the end you can merge BA into W, so inference costs nothing extra.", 1),
]

# ── Common mistakes ─────────────────────────────────────────────────────────────────────────────────────────
M = lambda title, wrong, right, why: {"title": title, "wrong": wrong, "right": right, "why": why}
MISTAKES = {
    "dl-w1-l1": [M("Stacking linear layers with no activation",
                   "nn.Sequential(nn.Linear(2, 4), nn.Linear(4, 1))",
                   "nn.Sequential(nn.Linear(2, 4), nn.ReLU(), nn.Linear(4, 1))",
                   "Two linear layers in a row are just one linear layer — the network still cannot learn XOR.")],
    "dl-w1-l2": [M("Softmax before CrossEntropyLoss",
                   "loss = nn.CrossEntropyLoss()(torch.softmax(logits, 1), y)",
                   "loss = nn.CrossEntropyLoss()(logits, y)   # raw logits",
                   "CrossEntropyLoss applies log-softmax itself. A second softmax flattens the gradients and slows training.")],
    "dl-w1-l3": [M("Forgetting to zero the gradients",
                   "for x, y in loader:\n    loss = loss_fn(model(x), y)\n    loss.backward(); opt.step()",
                   "for x, y in loader:\n    opt.zero_grad()\n    loss = loss_fn(model(x), y)\n    loss.backward(); opt.step()",
                   "PyTorch adds new gradients to the old ones. Without zero_grad() every step uses the sum of all previous gradients.")],
    "dl-w1-l4": [M("Wrong target type for the loss",
                   "nn.CrossEntropyLoss()(logits, y.float())     # y = one float per row",
                   "nn.CrossEntropyLoss()(logits, y.long())      # class indices 0..K-1",
                   "CrossEntropyLoss wants class indices (int64) — or full probability rows of the same shape as the logits.")],
    "dl-w1-l5": [M("Evaluating in training mode",
                   "acc = (model(x_test).argmax(1) == y_test).float().mean()",
                   "model.eval()\nwith torch.no_grad():\n    acc = (model(x_test).argmax(1) == y_test).float().mean()",
                   "In train mode Dropout still drops units and BatchNorm uses batch statistics, so the test score is wrong and changes run to run.")],
    "dl-w2-l1": [M("BatchNorm with a batch of one",
                   "model.train(); model(x[:1])   # ValueError: Expected more than 1 value per channel",
                   "model.eval(); model(x[:1])    # uses the running statistics",
                   "In training mode BatchNorm needs a batch to compute a mean and variance. Predict in eval mode.")],
    "dl-w2-l2": [M("Augmenting the test set",
                   "test_ds = datasets.CIFAR10(root, train=False, transform=train_transform)",
                   "test_ds = datasets.CIFAR10(root, train=False, transform=test_transform)",
                   "Random crops and flips at test time make the score noisy and lower. Test data gets only resize + normalise.")],
    "dl-w2-l3": [M("Saving the whole model object",
                   "torch.save(model, 'model.pt')",
                   "torch.save(model.state_dict(), 'model.pt')\nmodel.load_state_dict(torch.load('model.pt'))",
                   "Pickling the model ties the file to your exact code layout, and recent PyTorch loads with weights_only=True by default. Save the state_dict.")],
    "dl-w2-l4": [M("Tuning before the model can overfit one batch",
                   "# loss stuck at 2.30 → try a bigger model, more epochs, another optimiser...",
                   "# first: train on ONE batch for 300 steps; the loss must go to ~0",
                   "If the model cannot memorise eight examples, there is a bug (labels, loss, shapes, learning rate) — tuning will not fix it.")],
    "dl-w2-l5": [M("Stepping a per-batch scheduler once per epoch",
                   "sched = OneCycleLR(opt, max_lr=0.1, total_steps=epochs * len(loader))\nfor epoch in range(epochs):\n    train_one_epoch(); sched.step()",
                   "for epoch in range(epochs):\n    for x, y in loader:\n        ...; opt.step(); sched.step()",
                   "OneCycleLR counts optimiser steps. Called once per epoch, the warm-up never finishes.")],
    "dl-w3-l1": [M("Channels-last images into Conv2d",
                   "x = torch.tensor(img_hwc)          # (H, W, 3)\nmodel(x.unsqueeze(0))",
                   "x = torch.tensor(img_hwc).permute(2, 0, 1)   # (3, H, W)\nmodel(x.unsqueeze(0).float() / 255)",
                   "PyTorch expects (batch, channels, height, width). transforms.ToTensor() does this conversion (and the scaling) for you.")],
    "dl-w3-l2": [M("A shortcut whose shape does not match",
                   "out = self.conv2(self.conv1(x))   # stride 2, 64 → 128 channels\nreturn out + x",
                   "self.shortcut = nn.Sequential(nn.Conv2d(64, 128, 1, stride=2, bias=False), nn.BatchNorm2d(128))\nreturn out + self.shortcut(x)",
                   "When a block changes the size or channel count, project x with a 1×1 convolution before adding.")],
    "dl-w3-l3": [M("Normalising with the wrong statistics",
                   "transforms.Normalize((0.5,), (0.5,))      # with an ImageNet-pretrained model",
                   "weights = models.ResNet18_Weights.DEFAULT\ntfm = weights.transforms()                # the exact preprocessing used in training",
                   "A pretrained network expects inputs scaled the way it was trained. weights.transforms() gives you exactly that.")],
    "dl-w3-l4": [M("Box coordinates in pixels in a YOLO label file",
                   "0 320 240 128 96          # class x_center y_center w h — in pixels",
                   "0 0.5 0.5 0.2 0.2         # all four numbers divided by image width / height",
                   "YOLO label files use normalised 0–1 coordinates. Pixel values put every box off the image and training learns nothing.")],
    "dl-w3-l5": [M("Resizing masks with interpolation",
                   "transforms.Resize((256, 256))(mask)       # bilinear by default",
                   "transforms.Resize((256, 256), interpolation=InterpolationMode.NEAREST)(mask)",
                   "Bilinear resizing blends class ids (between 1 and 3 you get 2). Masks must use nearest-neighbour.")],
    "dl-w4-l1": [M("Forgetting batch_first",
                   "lstm = nn.LSTM(64, 128)\nout, _ = lstm(x)   # x is (batch, seq, features)",
                   "lstm = nn.LSTM(64, 128, batch_first=True)",
                   "By default PyTorch RNNs expect (seq, batch, features). The code runs either way — and silently treats batches as time steps.")],
    "dl-w4-l2": [M("Attending to padding",
                   "scores = q @ k.transpose(-2, -1) / d ** 0.5\nweights = scores.softmax(-1)",
                   "scores = scores.masked_fill(pad_mask == 0, float('-inf'))\nweights = scores.softmax(-1)",
                   "Without a mask, pad tokens get attention weight and change the output of real tokens.")],
    "dl-w4-l3": [M("A decoder that can see the future",
                   "out = encoder_layer(x)                  # used for next-token prediction",
                   "mask = nn.Transformer.generate_square_subsequent_mask(T)\nout = encoder_layer(x, src_mask=mask, is_causal=True)",
                   "Without a causal mask each position can read the token it is meant to predict; training loss looks great, generation fails.")],
    "dl-w4-l4": [M("Truncating without padding (or the reverse)",
                   "tok(texts)                          # different lengths → cannot stack into a batch",
                   "tok(texts, truncation=True, padding=True, max_length=256, return_tensors='pt')",
                   "Pad to batch, truncate to the model's limit (512 for BERT), and pass the attention_mask the tokenizer returns.")],
    "dl-w4-l5": [M("Normalising with statistics from the whole series",
                   "mean, std = data.mean(), data.std()",
                   "mean, std = data[:train_end].mean(), data[:train_end].std()",
                   "Using the future to scale the past leaks information into training. Fit every transform on the training period only.")],
    "dl-w5-l1": [M("Image size that does not divide into patches",
                   "ViT(img_size=225, patch_size=16)",
                   "ViT(img_size=224, patch_size=16)   # 224 / 16 = 14 patches per side",
                   "Conv2d with stride = patch size silently drops the leftover pixels, and the position embeddings no longer match.")],
    "dl-w5-l2": [M("Sigmoid in the discriminator and BCEWithLogitsLoss",
                   "D = nn.Sequential(..., nn.Linear(256, 1), nn.Sigmoid())\nloss = nn.BCEWithLogitsLoss()(D(x), ones)",
                   "D = nn.Sequential(..., nn.Linear(256, 1))      # raw logit\nloss = nn.BCEWithLogitsLoss()(D(x), ones)",
                   "BCEWithLogitsLoss applies the sigmoid itself. Applying it twice squashes the outputs and the gradients vanish.")],
    "dl-w5-l3": [M("float16 on a CPU",
                   "StableDiffusionPipeline.from_pretrained(repo, torch_dtype=torch.float16).to('cpu')",
                   "dtype = torch.float16 if torch.cuda.is_available() else torch.float32",
                   "Half precision is a GPU feature; on a CPU it fails or is very slow. Choose the dtype from the device.")],
    "dl-w5-l4": [M("Two identical views",
                   "v1, v2 = tfm_test(img), tfm_test(img)",
                   "v1, v2 = simclr_tfm(img), simclr_tfm(img)     # two random augmentations",
                   "Contrastive learning needs two different views of the same image; identical views give a trivial task.")],
    "dl-w5-l5": [M("Comparing CLIP embeddings without normalising",
                   "sims = image_embeds @ text_embeds.T",
                   "image_embeds = image_embeds / image_embeds.norm(dim=-1, keepdim=True)\ntext_embeds = text_embeds / text_embeds.norm(dim=-1, keepdim=True)\nsims = image_embeds @ text_embeds.T",
                   "get_image_features / get_text_features are not unit length. Normalise first so the dot product is the cosine similarity.")],
    "dl-w6-l1": [M("Balancing the test set",
                   "X_test, y_test = undersample(X_test, y_test)",
                   "# resample or weight the TRAINING data only; test on the real class mix",
                   "Your model will meet the real 1% class rate in production — that is what the test score must reflect.")],
    "dl-w6-l2": [M("Hooking a layer that is changed in place",
                   "GradCAM(model, model.layer4[-1].relu)",
                   "GradCAM(model, model.layer4[-1])           # the whole block's output",
                   "torchvision's ResNet reuses one in-place ReLU module inside each block; hooks on it fire twice or break the backward pass.")],
    "dl-w6-l3": [M("Expecting dynamic quantisation to speed up a CNN",
                   "quantize_dynamic(resnet, {nn.Conv2d}, dtype=torch.qint8)",
                   "# CNNs: static quantisation with calibration data, or QAT",
                   "Dynamic quantisation only covers Linear and RNN layers; convolutions are left in FP32 and nothing gets faster.")],
    "dl-w6-l4": [M("Tuning on the test set",
                   "study.optimize(lambda t: evaluate(train(t), X_test, y_test), n_trials=50)",
                   "study.optimize(lambda t: evaluate(train(t), X_val, y_val), n_trials=50)\n# test once, at the very end",
                   "Fifty trials picked by test score overfit the test set; the reported number becomes optimistic.")],
    "dl-w6-l5": [M("Exporting in training mode",
                   "torch.onnx.export(model, dummy, 'model.onnx')",
                   "model.eval()\ntorch.onnx.export(model, dummy, 'model.onnx')",
                   "Dropout and BatchNorm are traced in whatever mode the model is in. Export after model.eval().")],
    "dl-w7-l1": [M("Bootstrapping past a time limit",
                   "done = terminated or truncated\ntarget = r + gamma * q_next * (1 - done)",
                   "target = r + gamma * q_next * (1 - terminated)   # truncated episodes still have a future",
                   "Gymnasium separates 'the pole fell' (terminated) from 'we stopped at 500 steps' (truncated). Only termination ends the return.")],
    "dl-w7-l2": [M("One-way edges in an undirected graph",
                   "edge_index = torch.tensor([[0, 1], [1, 2]])   # 0→1 and 1→2 only",
                   "from torch_geometric.utils import to_undirected\nedge_index = to_undirected(edge_index)",
                   "PyG edges are directed. A friendship or a chemical bond must be listed both ways, or messages flow one way only.")],
    "dl-w7-l3": [M("Initialising both LoRA matrices randomly",
                   "self.A = nn.Parameter(torch.randn(r, d)); self.B = nn.Parameter(torch.randn(d, r))",
                   "self.A = nn.Parameter(torch.randn(r, d) / d ** 0.5); self.B = nn.Parameter(torch.zeros(d, r))",
                   "With B = 0 the adapted model starts exactly equal to the pretrained one; random B adds noise to every layer on step 0.")],
    "dl-w7-l4": [M("Dropping the sensitive column and calling it fair",
                   "X = df.drop(columns=['gender'])",
                   "# keep the attribute aside and MEASURE error rates per group",
                   "Other columns (postcode, college, name) act as proxies. You can only show fairness by measuring it.")],
    "dl-w7-l5": [M("Comparing to a baseline trained less carefully",
                   "my_model: 50 epochs, tuned LR, augmentation\nbaseline: 5 epochs, default LR",
                   "# give the baseline the same budget and tuning as your method",
                   "Many 'improvements' disappear when the baseline is trained properly. Reviewers check this first.")],
    "dl-w8-l1": [M("Splitting images that come from the same source",
                   "train_test_split(all_images, test_size=0.2)",
                   "GroupShuffleSplit(test_size=0.2).split(df, groups=df['plant_id'])",
                   "Photos of the same leaf in both train and test make the score far too high. Split by plant, patient or session.")],
    "dl-w8-l2": [M("Training-time augmentation on the validation set",
                   "val_ds = ImageFolder(val_dir, transform=train_tfm)",
                   "val_ds = ImageFolder(val_dir, transform=val_tfm)",
                   "Validation measures the model, not the augmentation — use the deterministic resize + crop + normalise.")],
    "dl-w8-l3": [M("Softmax for multi-label outputs",
                   "probs = torch.softmax(logits, dim=1)   # labels compete",
                   "probs = torch.sigmoid(logits)          # each label is its own yes/no",
                   "A review can mention delivery AND price. Softmax forces the probabilities to share 1.0; sigmoid scores each label independently.")],
    "dl-w8-l4": [M("Different preprocessing in the demo",
                   "x = transforms.ToTensor()(img)          # no resize, no normalise",
                   "x = val_tfm(img)                        # the exact transform used for validation",
                   "If the demo feeds the model differently from training, predictions are wrong for every user.")],
}

# ── Go deeper ───────────────────────────────────────────────────────────────────────────────────────────────
R = lambda title, url, kind, note=None: {k: v for k, v in {"title": title, "url": url, "kind": kind, "note": note}.items() if v}
PT, TV, D2L, AX, HF = ("https://docs.pytorch.org/docs/stable/", "https://docs.pytorch.org/vision/stable/", "https://d2l.ai/",
                       "https://arxiv.org/abs/", "https://huggingface.co/docs/")
RESOURCES = {
    "dl-w1-l1": [R("Multilayer perceptrons — Dive into Deep Learning", D2L + "chapter_multilayer-perceptrons/mlp.html", "Book chapter", "free, with code"),
                 R("Neural networks — 3Blue1Brown", "https://www.3blue1brown.com/topics/neural-networks", "Video series", "the best visual intuition")],
    "dl-w1-l2": [R("Non-linear activations — PyTorch docs", PT + "nn.html#non-linear-activations-weighted-sum-nonlinearity", "Docs"),
                 R("Gaussian Error Linear Units (GELUs)", AX + "1606.08415", "Paper")],
    "dl-w1-l3": [R("A gentle introduction to torch.autograd", "https://docs.pytorch.org/tutorials/beginner/blitz/autograd_tutorial.html", "Tutorial"),
                 R("Forward propagation, backward propagation and computational graphs", D2L + "chapter_multilayer-perceptrons/backprop.html", "Book chapter")],
    "dl-w1-l4": [R("torch.optim — PyTorch docs", PT + "optim.html", "Docs", "optimisers and LR schedulers"),
                 R("Decoupled Weight Decay Regularization (AdamW)", AX + "1711.05101", "Paper"),
                 R("Adam — Dive into Deep Learning", D2L + "chapter_optimization/adam.html", "Book chapter")],
    "dl-w1-l5": [R("Learn the basics — PyTorch tutorials", "https://docs.pytorch.org/tutorials/beginner/basics/intro.html", "Tutorial", "data, model, training loop, saving"),
                 R("torchvision.datasets.MNIST", TV + "generated/torchvision.datasets.MNIST.html", "Docs")],
    "dl-w2-l1": [R("Batch Normalization (Ioffe & Szegedy, 2015)", AX + "1502.03167", "Paper"),
                 R("Delving Deep into Rectifiers — He initialisation", AX + "1502.01852", "Paper"),
                 R("torch.nn.init", PT + "nn.init.html", "Docs")],
    "dl-w2-l2": [R("Dropout: A Simple Way to Prevent Neural Networks from Overfitting", "https://jmlr.org/papers/v15/srivastava14a.html", "Paper"),
                 R("Transforming and augmenting images — torchvision", TV + "transforms.html", "Docs")],
    "dl-w2-l3": [R("Automatic Mixed Precision — torch.amp", PT + "amp.html", "Docs"),
                 R("Saving and loading models", "https://docs.pytorch.org/tutorials/beginner/saving_loading_models.html", "Tutorial")],
    "dl-w2-l4": [R("A Recipe for Training Neural Networks — Andrej Karpathy", "https://karpathy.github.io/2019/04/25/recipe/", "Article", "the debugging habits in this lesson, in depth"),
                 R("Anomaly detection — torch.autograd", PT + "autograd.html#debugging-and-anomaly-detection", "Docs")],
    "dl-w2-l5": [R("How to adjust the learning rate — torch.optim", PT + "optim.html#how-to-adjust-learning-rate", "Docs"),
                 R("When Does Label Smoothing Help?", AX + "1906.02629", "Paper"),
                 R("mixup: Beyond Empirical Risk Minimization", AX + "1710.09412", "Paper")],
    "dl-w3-l1": [R("CS231n: Convolutional Neural Networks", "https://cs231n.github.io/convolutional-networks/", "Course notes"),
                 R("A guide to convolution arithmetic for deep learning", AX + "1603.07285", "Paper", "padding, stride, dilation with pictures")],
    "dl-w3-l2": [R("Deep Residual Learning for Image Recognition", AX + "1512.03385", "Paper"),
                 R("Models and pre-trained weights — torchvision", TV + "models.html", "Docs")],
    "dl-w3-l3": [R("Transfer learning for computer vision", "https://docs.pytorch.org/tutorials/beginner/transfer_learning_tutorial.html", "Tutorial"),
                 R("EfficientNet: Rethinking Model Scaling for CNNs", AX + "1905.11946", "Paper")],
    "dl-w3-l4": [R("Ultralytics YOLO26", "https://docs.ultralytics.com/models/yolo26/", "Docs"),
                 R("Faster R-CNN: Towards Real-Time Object Detection with Region Proposal Networks", AX + "1506.01497", "Paper")],
    "dl-w3-l5": [R("U-Net: Convolutional Networks for Biomedical Image Segmentation", AX + "1505.04597", "Paper"),
                 R("Segment Anything", AX + "2304.02643", "Paper")],
    "dl-w4-l1": [R("Understanding LSTM Networks — Chris Olah", "https://colah.github.io/posts/2015-08-Understanding-LSTMs/", "Article"),
                 R("torch.nn.LSTM", PT + "generated/torch.nn.LSTM.html", "Docs")],
    "dl-w4-l2": [R("Neural Machine Translation by Jointly Learning to Align and Translate", AX + "1409.0473", "Paper", "Bahdanau attention"),
                 R("The Bahdanau attention mechanism — Dive into Deep Learning", D2L + "chapter_attention-mechanisms-and-transformers/bahdanau-attention.html", "Book chapter")],
    "dl-w4-l3": [R("Attention Is All You Need", AX + "1706.03762", "Paper"),
                 R("The Annotated Transformer", "https://nlp.seas.harvard.edu/annotated-transformer/", "Article", "the paper, line by line in PyTorch"),
                 R("The Illustrated Transformer — Jay Alammar", "https://jalammar.github.io/illustrated-transformer/", "Article")],
    "dl-w4-l4": [R("BERT: Pre-training of Deep Bidirectional Transformers", AX + "1810.04805", "Paper"),
                 R("Fine-tuning a pretrained model — Hugging Face LLM course", "https://huggingface.co/learn/llm-course/chapter3/1", "Course")],
    "dl-w4-l5": [R("An Empirical Evaluation of Generic Convolutional and Recurrent Networks (TCN)", AX + "1803.01271", "Paper"),
                 R("Temporal Fusion Transformers", AX + "1912.09363", "Paper"),
                 R("PyTorch Forecasting", "https://pytorch-forecasting.readthedocs.io/", "Docs")],
    "dl-w5-l1": [R("An Image is Worth 16x16 Words (ViT)", AX + "2010.11929", "Paper"),
                 R("A ConvNet for the 2020s (ConvNeXt)", AX + "2201.03545", "Paper")],
    "dl-w5-l2": [R("Auto-Encoding Variational Bayes", AX + "1312.6114", "Paper"),
                 R("Generative Adversarial Networks", AX + "1406.2661", "Paper"),
                 R("DCGAN tutorial — PyTorch", "https://docs.pytorch.org/tutorials/beginner/dcgan_faces_tutorial.html", "Tutorial")],
    "dl-w5-l3": [R("Denoising Diffusion Probabilistic Models", AX + "2006.11239", "Paper"),
                 R("High-Resolution Image Synthesis with Latent Diffusion Models", AX + "2112.10752", "Paper"),
                 R("Diffusers documentation", HF + "diffusers/index", "Docs")],
    "dl-w5-l4": [R("A Simple Framework for Contrastive Learning (SimCLR)", AX + "2002.05709", "Paper"),
                 R("DINOv2: Learning Robust Visual Features without Supervision", AX + "2304.07193", "Paper")],
    "dl-w5-l5": [R("Learning Transferable Visual Models From Natural Language Supervision (CLIP)", AX + "2103.00020", "Paper"),
                 R("Visual Instruction Tuning (LLaVA)", AX + "2304.08485", "Paper"),
                 R("CLIP — Transformers docs", HF + "transformers/model_doc/clip", "Docs")],
    "dl-w6-l1": [R("Focal Loss for Dense Object Detection", AX + "1708.02002", "Paper"),
                 R("WeightedRandomSampler — torch.utils.data", PT + "data.html#torch.utils.data.WeightedRandomSampler", "Docs")],
    "dl-w6-l2": [R("Grad-CAM", AX + "1610.02391", "Paper"),
                 R("Sanity Checks for Saliency Maps", AX + "1810.03292", "Paper", "why some attribution maps can mislead"),
                 R("Captum — model interpretability for PyTorch", "https://captum.ai/docs/introduction", "Docs")],
    "dl-w6-l3": [R("Quantization — PyTorch docs", PT + "quantization.html", "Docs"),
                 R("Distilling the Knowledge in a Neural Network", AX + "1503.02531", "Paper"),
                 R("torchao — PyTorch-native quantisation and sparsity", "https://github.com/pytorch/ao", "Library")],
    "dl-w6-l4": [R("Optuna documentation", "https://optuna.readthedocs.io/en/stable/", "Docs"),
                 R("Deep Learning Tuning Playbook — Google Research", "https://github.com/google-research/tuning_playbook", "Guide")],
    "dl-w6-l5": [R("torch.onnx — PyTorch docs", PT + "onnx.html", "Docs"),
                 R("ONNX Runtime documentation", "https://onnxruntime.ai/docs/", "Docs"),
                 R("FastAPI tutorial", "https://fastapi.tiangolo.com/tutorial/", "Docs")],
    "dl-w7-l1": [R("Spinning Up in Deep RL — OpenAI", "https://spinningup.openai.com/", "Guide"),
                 R("Human-level control through deep reinforcement learning (DQN)", "https://www.nature.com/articles/nature14236", "Paper"),
                 R("Stable-Baselines3", "https://stable-baselines3.readthedocs.io/", "Docs")],
    "dl-w7-l2": [R("A Gentle Introduction to Graph Neural Networks — Distill", "https://distill.pub/2021/gnn-intro/", "Article"),
                 R("PyG (PyTorch Geometric) documentation", "https://pytorch-geometric.readthedocs.io/", "Docs")],
    "dl-w7-l3": [R("LoRA: Low-Rank Adaptation of Large Language Models", AX + "2106.09685", "Paper"),
                 R("QLoRA: Efficient Finetuning of Quantized LLMs", AX + "2305.14314", "Paper"),
                 R("PEFT documentation", HF + "peft/index", "Docs")],
    "dl-w7-l4": [R("Gender Shades (Buolamwini & Gebru, 2018)", "https://proceedings.mlr.press/v81/buolamwini18a.html", "Paper"),
                 R("Fairness and Machine Learning — Barocas, Hardt & Narayanan", "https://fairmlbook.org/", "Book", "free online"),
                 R("Fairlearn", "https://fairlearn.org/", "Library")],
    "dl-w7-l5": [R("Hugging Face Papers", "https://huggingface.co/papers", "Website", "daily trending papers"),
                 R("How to Read a Paper — S. Keshav", "https://web.stanford.edu/class/ee384m/Handouts/HowtoReadPaper.pdf", "Article", "the three-pass method"),
                 R("Neural Networks: Zero to Hero — Andrej Karpathy", "https://karpathy.ai/zero-to-hero.html", "Video series")],
    "dl-w8-l1": [R("Rules of Machine Learning — Google", "https://developers.google.com/machine-learning/guides/rules-of-ml", "Guide"),
                 R("PlantVillage dataset on Kaggle", "https://www.kaggle.com/datasets/abdallahalidev/plantvillage-dataset", "Dataset")],
    "dl-w8-l2": [R("EfficientNetV2: Smaller Models and Faster Training", AX + "2104.00298", "Paper"),
                 R("torchvision.datasets.ImageFolder", TV + "generated/torchvision.datasets.ImageFolder.html", "Docs")],
    "dl-w8-l3": [R("Text classification — Transformers task guide", HF + "transformers/tasks/sequence_classification", "Docs"),
                 R("BCEWithLogitsLoss", PT + "generated/torch.nn.BCEWithLogitsLoss.html", "Docs")],
    "dl-w8-l4": [R("Gradio quickstart", "https://www.gradio.app/guides/quickstart", "Docs"),
                 R("Hugging Face Spaces overview", HF + "hub/spaces-overview", "Docs"),
                 R("Model cards", HF + "hub/model-cards", "Docs")],
    "dl-w8-l5": [R("Practical Deep Learning for Coders — fast.ai", "https://course.fast.ai/", "Course"),
                 R("Dive into Deep Learning", D2L, "Book", "free, interactive")],
}

# ── Quizzes ─────────────────────────────────────────────────────────────────────────────────────────────────
Q = lambda q, right, wrong, why, code=None: {"q": q, "right": right, "wrong": wrong, "why": why, "code": code}
QUIZZES = {
    1: [
        Q("Why can a single perceptron not learn XOR?", "XOR is not linearly separable", ["XOR has too many inputs", "The perceptron has no bias", "XOR needs a softmax output"],
          "One perceptron draws one straight line. No line separates (0,1),(1,0) from (0,0),(1,1); a hidden layer remaps the points so one does."),
        Q("What happens if you stack Linear layers with no activation between them?", "The stack is still one linear function", ["The network learns faster", "Gradients explode", "It becomes a convolutional network"],
          "A product of matrices is a matrix. Without non-linearities, depth adds nothing."),
        Q("Why did ReLU replace sigmoid in hidden layers?", "Its gradient is 1 for positive inputs, so it does not vanish through many layers", ["It outputs probabilities", "It is smooth everywhere", "It can never output zero"],
          "Sigmoid's gradient is at most 0.25 and near 0 for large inputs; multiplied over many layers it vanishes."),
        Q("A neuron whose ReLU input is always negative…", "outputs 0 and gets zero gradient — it is 'dead'", ["outputs 1", "has an exploding gradient", "turns into a linear unit"],
          "Leaky ReLU, ELU and GELU keep a small gradient for negative inputs."),
        Q("Which loss goes with raw logits for binary classification?", "BCEWithLogitsLoss", ["BCELoss", "MSELoss", "NLLLoss"],
          "BCEWithLogitsLoss applies the sigmoid inside, using the log-sum-exp trick, so it stays numerically stable."),
        Q("What does loss.backward() do?", "Computes the gradient of the loss with respect to every parameter", ["Updates the weights", "Resets the gradients to zero", "Runs the forward pass again"],
          "Autograd walks the computational graph backwards (chain rule) and fills each parameter's .grad. optimiser.step() then updates the weights."),
        Q("Why call optimiser.zero_grad() every step?", "PyTorch adds new gradients to the stored ones", ["It lowers the learning rate", "It frees GPU memory for the next batch", "It shuffles the data"],
          "Gradient accumulation is the default; without zeroing, each step would use the sum of all past gradients."),
        Q("How is AdamW different from Adam with weight_decay?", "AdamW applies weight decay directly to the weights, separate from the adaptive update", ["AdamW has no momentum", "AdamW uses a fixed learning rate", "AdamW only works for CNNs"],
          "In Adam the decay is folded into the gradient and then rescaled per parameter, which weakens it; AdamW decouples the two."),
        Q("Focal loss is mainly useful when…", "easy examples (often background) vastly outnumber hard ones", ["the dataset is perfectly balanced", "the task is regression", "the model has no hidden layers"],
          "The (1−p)^γ factor shrinks the loss of well-classified examples so the hard, rare ones dominate training."),
        Q("Why does the MNIST model end with Linear(…, 10) and no softmax?", "nn.CrossEntropyLoss expects raw logits and applies log-softmax itself", ["Softmax does not work on images", "Ten outputs are already probabilities", "Softmax would make the model too large"],
          "Use softmax only when you need probabilities at prediction time."),
    ],
    2: [
        Q("He (Kaiming) initialisation is designed for…", "ReLU networks", ["sigmoid output layers", "decision trees", "embedding tables"],
          "It sets the weight variance to 2/fan_in so the activation variance stays constant through ReLU layers. Xavier targets tanh/sigmoid."),
        Q("What does BatchNorm do during evaluation (model.eval())?", "Uses the running mean and variance collected during training", ["Uses the statistics of the current batch", "Is skipped completely", "Recomputes statistics on the test set"],
          "That is why one test image at a time gives the same answer as a full batch — and why forgetting model.eval() causes odd results."),
        Q("Which normalisation does a transformer use?", "LayerNorm", ["BatchNorm", "InstanceNorm", "No normalisation"],
          "LayerNorm normalises each token on its own, so it works with any batch size and sequence length."),
        Q("In PyTorch, dropout at test time…", "is switched off; surviving activations were already scaled by 1/(1−p) during training", ["drops the same units as in training", "multiplies all weights by p", "is applied twice"],
          "Inverted dropout scales during training, so model.eval() can simply skip it."),
        Q("Which augmentation is usually WRONG for handwritten digits?", "Horizontal flips", ["Small rotations", "Small shifts", "Slight scaling"],
          "A flipped 2, 3, 7 or 9 is no longer that digit. Augmentations must keep the label true."),
        Q("What does mixed precision (torch.autocast) change?", "Many operations run in 16-bit floats, cutting memory and time on GPUs with Tensor Cores", ["All weights are stored in 8-bit integers", "Training uses two GPUs", "The model gets more layers"],
          "Weights stay in FP32 for the updates; GradScaler prevents FP16 gradients from underflowing (bfloat16 does not need it)."),
        Q("What does early stopping watch?", "The validation loss, stopping after it fails to improve for `patience` epochs", ["The training loss reaching zero", "The learning rate", "The number of parameters"],
          "Restore the best checkpoint afterwards — the last epoch is usually past the best point."),
        Q("Your model cannot get the loss near zero on a single batch of 8 examples. What is most likely?", "A bug in the data, labels, loss or model", ["The dataset is too small", "You need more epochs on the full data", "The test set is too hard"],
          "Any reasonable network can memorise 8 examples. Failing this check means something is broken."),
        Q("What does label smoothing with ε = 0.1 do for 10 classes?", "The true class target becomes 0.91 and every other class 0.01", ["Adds 0.1 to every logit", "Drops 10% of the labels", "Multiplies the loss by 0.9"],
          "(1−ε)·1 + ε/K = 0.91 and ε/K = 0.01: the model is no longer pushed towards infinite confidence."),
        Q("OneCycleLR should be stepped…", "after every optimiser step (batch)", ["once per epoch", "only when the validation loss rises", "before the first forward pass only"],
          "It schedules over total_steps optimiser updates; stepping per epoch leaves it stuck in warm-up."),
    ],
    3: [
        Q("A 3×3 convolution with stride 1 and no padding on a 32×32 image gives…", "a 30×30 feature map", ["a 32×32 feature map", "a 16×16 feature map", "a 34×34 feature map"],
          "Output = (32 − 3)/1 + 1 = 30. With padding=1 it would stay 32×32."),
        Q("Why do CNNs need far fewer parameters than an MLP on pixels?", "Each small filter is shared across every position", ["They use 8-bit weights", "They only look at the centre of the image", "They have no biases"],
          "A 3×3×3 filter has 27 weights whatever the image size; a fully connected layer needs a weight per pixel per neuron."),
        Q("What does a residual (skip) connection add to a block's output?", "The block's input x", ["A copy of the loss", "Random noise", "The output of the first layer of the network"],
          "y = F(x) + x. The block only has to learn a correction, and gradients flow back through the shortcut."),
        Q("What did ResNet's authors observe about very deep plain networks?", "They had higher TRAINING error than shallower ones", ["They overfit more than shallow ones", "They could not be run on GPUs", "They needed no BatchNorm"],
          "This 'degradation' was an optimisation problem, not overfitting — residual connections fixed it."),
        Q("You have 800 labelled X-ray images. The best first approach is…", "freeze a pretrained backbone and train a new head", ["train a ResNet-50 from scratch", "train a ViT from scratch", "use k-NN on raw pixels"],
          "With little data, reuse pretrained features; unfreeze more only if you have more data."),
        Q("When fine-tuning, the backbone's learning rate should be…", "lower than the new head's", ["higher than the head's", "zero for the head", "the same as for training from scratch"],
          "Pretrained weights need small nudges; the randomly initialised head needs bigger steps."),
        Q("IoU of two boxes is…", "intersection area ÷ union area", ["intersection ÷ area of the larger box", "distance between their centres", "sum of the two areas"],
          "IoU = 1 for identical boxes, 0 for no overlap; detections usually count as correct at IoU ≥ 0.5."),
        Q("What does non-maximum suppression remove?", "Lower-confidence boxes that overlap a higher-confidence box of the same object", ["Boxes of rare classes", "All boxes below IoU 0.5 with the ground truth", "The background class"],
          "NMS keeps one box per object. YOLOv10 and YOLO26 are trained to skip this step."),
        Q("What do U-Net's skip connections carry?", "High-resolution encoder features to the matching decoder level", ["Gradients only, never features", "The final prediction back to the input", "Class labels"],
          "Pooling loses spatial detail; the skips give it back so the masks have sharp edges."),
        Q("Why add Dice loss for segmentation with 5% foreground?", "Cross-entropy can stay low while the small class is missed; Dice measures overlap per class", ["Dice is faster to compute", "Cross-entropy cannot handle images", "Dice needs no labels"],
          "Averaged over pixels, CE is dominated by the background; Dice for the foreground class drops to near zero when it is missed."),
    ],
    4: [
        Q("Why do plain RNNs struggle with long sequences?", "Gradients are multiplied by the same weights at every step and vanish or explode", ["They cannot process numbers", "They need a fixed-size input", "They have no hidden state"],
          "Backpropagation through time repeats the recurrent multiplication once per step."),
        Q("Which part of the LSTM lets information travel far back in time?", "The cell state, updated by element-wise scaling and addition", ["The output layer", "The embedding table", "The dropout layer"],
          "Cₜ = fₜ ⊙ Cₜ₋₁ + iₜ ⊙ C̃ₜ — with the forget gate near 1, gradients pass almost unchanged."),
        Q("A bidirectional LSTM is a poor choice for…", "forecasting the next value", ["sentiment classification", "named-entity recognition", "encoding a sentence"],
          "It reads the future; at forecast time the future does not exist yet."),
        Q("What problem did attention solve in seq2seq models?", "Squeezing the whole input into one fixed-size vector", ["Slow tokenisation", "Too many output classes", "Overfitting on short sentences"],
          "The decoder can look at every encoder state and weight them for each output token."),
        Q("Why divide QKᵀ by √dₖ?", "Large dot products push softmax into regions with tiny gradients", ["To make the output a probability", "To save memory", "To make attention causal"],
          "The variance of a dot product grows with dₖ; scaling keeps the scores in a range where softmax still learns."),
        Q("Why do transformers need positional encodings?", "Self-attention treats its input as a set and ignores order", ["To reduce the vocabulary size", "To mask padding", "To speed up training"],
          "Without them, 'dog bites man' and 'man bites dog' look the same to attention."),
        Q("What does multi-head attention give you?", "Several attention patterns in parallel, each in a smaller subspace", ["More layers at no cost", "A larger vocabulary", "Attention over images only"],
          "With d_model = 512 and 8 heads, each head works in 64 dimensions; their outputs are concatenated."),
        Q("BERT's main pre-training objective is…", "predicting randomly masked tokens from both sides", ["predicting the next token from the left only", "translating English to German", "classifying sentiment"],
          "Masked language modelling (15% of tokens) gives bidirectional context. GPT-style models predict the next token instead."),
        Q("A typical learning rate for fine-tuning BERT is…", "2e-5 to 5e-5", ["0.1", "1e-2", "1.0"],
          "Large learning rates destroy the pretrained weights in a few steps."),
        Q("What makes a convolution 'causal' in a TCN?", "Output at time t uses only inputs at t and earlier", ["It uses a 1×1 kernel", "It has no padding", "It runs backwards in time"],
          "Pad on the left only (or trim the right), so the model never peeks at the future."),
    ],
    5: [
        Q("How many tokens does ViT-B/16 see for a 224×224 image?", "197 — 196 patches plus a [CLS] token", ["224", "16", "50,176"],
          "(224/16)² = 14² = 196 patches, plus the classification token."),
        Q("When does a ViT beat a CNN most clearly?", "When pretrained on very large datasets", ["On tiny datasets trained from scratch", "On 28×28 greyscale images only", "When no GPU is available"],
          "ViT has fewer built-in assumptions (inductive biases); it needs lots of data to learn them."),
        Q("What is the reparameterisation trick in a VAE?", "Writing z = μ + σ·ε with ε ~ N(0, I) so gradients flow through μ and σ", ["Re-initialising the decoder each epoch", "Replacing the KL term with MSE", "Sampling z from the decoder"],
          "Sampling is moved into ε, which needs no gradient."),
        Q("In a GAN, what is mode collapse?", "The generator produces only a few kinds of output", ["The discriminator stops training", "The loss becomes negative", "Images become too sharp"],
          "The generator finds a few outputs that fool the critic and ignores the rest of the data."),
        Q("What does a DDPM learn to predict during training?", "The noise that was added to the image at step t", ["The class label", "The next pixel", "The text prompt"],
          "Loss = ‖ε − ε_θ(x_t, t)‖². Sampling removes the predicted noise step by step."),
        Q("Why does Stable Diffusion run in a latent space?", "A 64×64×4 latent has 48× fewer numbers than a 512×512×3 image, so each step is far cheaper", ["Latents have higher resolution", "It avoids needing a text encoder", "Diffusion cannot work on pixels"],
          "The VAE compresses the image once; the diffusion model works on the small latent."),
        Q("With classifier-free guidance, a guidance scale of 1 means…", "the plain conditional prediction, with no extra push towards the prompt", ["the prompt is ignored", "maximum prompt adherence", "the image is generated in one step"],
          "Scale 0 is unconditional; values around 7 strengthen the prompt; very high values over-saturate."),
        Q("In SimCLR, a positive pair is…", "two different augmentations of the same image", ["two images of the same class", "an image and its label", "an image and a random image"],
          "No labels are used; the model learns that two views of one image should have similar embeddings."),
        Q("How does CLIP do zero-shot classification?", "It compares the image embedding with text embeddings of 'a photo of a {label}' and picks the closest", ["It fine-tunes on each new label", "It runs an object detector first", "It looks the image up on the web"],
          "Image and text live in one embedding space, so any label you can write becomes a classifier."),
        Q("LLaVA connects a vision encoder to a language model with…", "a small projection layer", ["a second language model", "a decision tree", "an image generator"],
          "CLIP image features are projected into the LLM's token space and the model is instruction-tuned."),
    ],
    6: [
        Q("With 1% positives, which metric shows minority-class performance most honestly?", "PR-AUC (average precision)", ["Accuracy", "ROC-AUC alone", "Training loss"],
          "Accuracy is 99% for a model that predicts 'negative' always; PR-AUC's baseline is the positive rate (0.01)."),
        Q("WeightedRandomSampler handles imbalance by…", "drawing minority examples more often when building batches", ["deleting majority examples", "changing the loss function", "duplicating the test set"],
          "Weights of 1/class_count make each class appear about equally often per epoch."),
        Q("Grad-CAM weights each feature map by…", "the average gradient of the class score over that map", ["its maximum activation", "a random number", "the number of pixels"],
          "Weighted sum of feature maps, then ReLU, gives the heatmap."),
        Q("A Grad-CAM heatmap shows…", "where the model looked, not why it decided", ["the true cause of the label", "the training data that was used", "the model's confidence"],
          "Check by occluding the highlighted region and seeing whether the prediction changes."),
        Q("Dynamic INT8 quantisation in PyTorch mainly speeds up…", "Linear and LSTM layers on a CPU", ["Conv2d layers on a GPU", "data loading", "the backward pass"],
          "Weights are stored in INT8 and activations are quantised on the fly; convolutions need static quantisation."),
        Q("In knowledge distillation, why use a temperature T > 1?", "It softens the teacher's probabilities so the student learns how classes relate", ["It speeds up the teacher", "It removes the need for labels", "It makes the student bigger"],
          "Soft targets like 'mostly cat, a bit fox' carry more information than a one-hot label; the loss is scaled by T²."),
        Q("Which hyperparameter usually matters most?", "The learning rate", ["The random seed", "The number of print statements", "The batch-norm epsilon"],
          "Tune it first (an LR range test or a log-scale search), then regularisation, then architecture."),
        Q("What does Optuna's MedianPruner do?", "Stops a trial whose intermediate score is worse than the median of earlier trials at the same step", ["Deletes half the dataset", "Halves the learning rate", "Chooses the median hyperparameter values"],
          "It only works if the objective calls trial.report() and trial.should_prune()."),
        Q("Before torch.onnx.export you should…", "call model.eval()", ["call model.train()", "delete the optimiser state", "convert the model to INT8"],
          "Dropout and BatchNorm are exported in the mode the model is in."),
        Q("How do you check an ONNX export is correct?", "Run the same input through PyTorch and ONNX Runtime and compare with np.allclose", ["Check that the file is larger than 1 MB", "Open it in a text editor", "Train it for one more epoch"],
          "onnx.checker validates the graph; only comparing outputs proves the numbers match."),
    ],
    7: [
        Q("In DQN, why use a separate target network?", "It keeps the Bellman targets stable while the online network changes", ["It doubles the replay buffer", "It replaces the reward", "It explores more"],
          "Targets computed with the network being trained chase themselves; a slowly updated copy steadies learning."),
        Q("What is the experience replay buffer for?", "Sampling past transitions at random to break their correlation", ["Storing the final model", "Recording videos of the agent", "Holding the test set"],
          "Consecutive game frames are highly correlated; random batches make SGD behave."),
        Q("Gymnasium's step() returns terminated and truncated. Which one should stop the bootstrapped return?", "terminated", ["truncated", "both always", "neither"],
          "Truncation is an external time limit — the state still has a future value."),
        Q("What does PPO clip?", "The ratio between the new and old policy probabilities", ["The rewards", "The size of the replay buffer", "The number of actions"],
          "Clipping to [1−ε, 1+ε] keeps each policy update small and stable."),
        Q("After 2 GCN layers, a node's representation includes information from…", "nodes up to 2 hops away", ["only itself", "every node in the graph", "only nodes with the same label"],
          "Each layer passes messages one hop; too many layers over-smooth the representations."),
        Q("In PyTorch Geometric, an undirected edge between nodes 0 and 1 is stored as…", "two directed edges, 0→1 and 1→0", ["one edge 0–1", "a 2×2 adjacency matrix", "a node feature"],
          "edge_index lists directed edges; use to_undirected() when building graphs."),
        Q("With LoRA rank r = 8 on a 4096×4096 weight, how many trainable parameters replace 16.8 million?", "65,536", ["4,096", "8", "16.8 million"],
          "A (8×4096) + B (4096×8) = 2·4096·8 = 65,536."),
        Q("Why is LoRA's B matrix initialised to zeros?", "So the adapted model starts identical to the pretrained one", ["So training is faster on CPUs", "Because zeros use less memory", "So the rank stays at zero"],
          "ΔW = BA = 0 at step 0; training grows it from there."),
        Q("Equalised odds requires equal…", "true-positive and false-positive rates across groups", ["accuracy across groups", "group sizes", "prediction rates across groups"],
          "Demographic parity compares prediction rates; equal opportunity compares TPR only."),
        Q("Since July 2025, where does paperswithcode.com send you?", "Hugging Face Papers", ["arXiv", "Google Scholar", "It shows the old leaderboards unchanged"],
          "Papers with Code was shut down and redirects to huggingface.co/papers."),
    ],
    8: [
        Q("What should a capstone charter contain before any training?", "Problem, success metric, data split, baseline, compute budget and timeline", ["Only the model architecture", "The final accuracy", "A list of every paper read"],
          "Writing it first forces clear decisions and becomes the top of your README."),
        Q("Why split images by plant (or patient), not by image?", "Images of the same source in train and test inflate the score", ["It makes the dataset larger", "Kaggle requires it", "It speeds up data loading"],
          "The model can recognise the specific leaf rather than the disease; group-aware splits prevent this leakage."),
        Q("The PlantVillage dataset has about…", "54,000 images in 38 classes", ["5,400 images in 3 classes", "1.2 million images in 1,000 classes", "540 images in 14 classes"],
          "38 crop–disease classes over 14 species, photographed on plain backgrounds — real field photos are harder."),
        Q("In the capstone training loop, what is torch.save(model.state_dict(), ...) inside 'if va_acc > best_val_acc' for?", "Keeping the weights of the best epoch, not the last one", ["Saving disk space", "Making training faster", "Exporting to ONNX"],
          "Later epochs can overfit; you reload the best checkpoint for testing."),
        Q("For a multi-label aspect classifier, the output layer and loss are…", "one logit per label with BCEWithLogitsLoss", ["softmax with CrossEntropyLoss", "one logit with MSELoss", "argmax with NLLLoss"],
          "Each aspect is its own yes/no decision; several can be true at once."),
        Q("Why tune a separate threshold per label?", "The best cut-off for F1 differs between frequent and rare labels", ["Thresholds must add up to 1", "Sigmoid outputs are not probabilities", "It removes the need for a validation set"],
          "Sweep thresholds on the validation set for each label, then fix them before testing."),
        Q("The test set should be used…", "once, at the very end", ["after every epoch", "to choose the learning rate", "to pick the best checkpoint"],
          "Every decision made with the test set makes its score more optimistic."),
        Q("What makes a deep learning portfolio project credible?", "Honest evaluation against a baseline, with failure cases shown", ["The largest possible model", "Accuracy above 99%", "Many projects done quickly"],
          "Reviewers look for error analysis, limitations and reproducible code."),
        Q("Where can a Gradio demo be hosted for free?", "Hugging Face Spaces", ["Only on your own laptop", "Inside a PDF", "In the PyTorch Hub"],
          "Push app.py and requirements.txt to a Space; launch(share=True) only gives a temporary link."),
        Q("Your demo gives wrong answers, but the test score was 97%. The first thing to check is…", "that the demo preprocesses images exactly like validation", ["the GPU driver", "the number of epochs", "the size of the model file"],
          "A missing Normalize or a different resize changes every input the model sees."),
    ],
}
QUIZ_INTROS = {
    1: "Test your knowledge of perceptrons and MLPs, activation functions, backpropagation, losses and optimisers.",
    2: "Test your knowledge of initialisation, normalisation, regularisation, training loops, debugging and learning-rate schedules.",
    3: "Test your knowledge of convolutions, ResNets, transfer learning, object detection and segmentation.",
    4: "Test your knowledge of RNNs and LSTMs, attention, the transformer, BERT and time-series models.",
    5: "Test your knowledge of vision transformers, VAEs and GANs, diffusion, self-supervised learning and multimodal models.",
    6: "Test your knowledge of imbalanced data, interpretability, compression, hyperparameter tuning and deployment.",
    7: "Test your knowledge of deep RL, graph neural networks, LoRA, responsible AI and following research.",
    8: "Test your knowledge of capstone planning, end-to-end pipelines, multi-label NLP, demos and honest evaluation.",
}


# ── apply ───────────────────────────────────────────────────────────────────────────────────────────────────
def apply_content() -> list[str]:
    lf, log = LessonFile(FILE), []
    for key, src, alt, cap, pos in FIGURES:
        if not lf.has(key, src):
            obj = {"type": "figure", "src": src, "alt": alt, "caption": cap}
            lf.insert_before_exercise(key, obj) if pos == "ex" else lf.insert_after(key, pos, obj)
            log.append(f"figure   {key} ← {Path(src).stem}")
    for key, items in MISTAKES.items():
        if not (lf.has(key, "type:`mistakes`") or lf.has(key, "type:'mistakes'")):
            lf.insert_after(key, -1, {"type": "mistakes", "lang": "python", "items": items})
            log.append(f"mistakes {key} ({len(items)})")
    for key, items in RESOURCES.items():
        if not (lf.has(key, "type:`resources`") or lf.has(key, "type:'resources'")):
            lf.insert_after(key, -1, {"type": "resources", "items": items})
            log.append(f"deeper   {key} ({len(items)})")
    for k, wk in re.findall(rf"\nL\['({PREFIX}-w(\d)-l\d)'\]", lf.text):
        lf.set_top_field(k, "colab", f"assets/notebooks/{PREFIX}/week-{wk}.ipynb")
    lf.save()
    txt = lf.path.read_text(encoding="utf-8")
    txt = re.sub(r"\{ type:`(\w+)`", r"{ type:'\1'", txt)
    for wk, intro in QUIZ_INTROS.items():
        txt, n = re.subn(rf"(L\['{PREFIX}-w{wk}-quiz'\][\s\S]*?\{{ type: ?'text', body: ?'<h2>[^<]*</h2><p>)[^<]*(</p>)",
                         lambda m: m.group(1) + intro.replace("'", "\\'") + m.group(2), txt, count=1)
        if n:
            log.append(f"quiz intro w{wk}")
    lf.path.write_text(txt, encoding="utf-8", newline="\n")
    return log


def update_seed() -> list[str]:
    p = ROOT / f"admin/seed-{PREFIX}-course.html"
    s, log = p.read_text(encoding="utf-8"), []
    note = f"  // NOTE: quizzes for this course were replaced by docs/private/sql/{PREFIX}-course.sql (80 questions with explanations).\n"
    if "NOTE: quizzes" not in s:
        s2 = s.replace("<script>\nconst MODULES", "<script>\n" + note + "  // Re-seeding from this page would restore the old quizzes — run that SQL again afterwards.\nconst MODULES", 1)
        if s2 == s:
            raise SystemExit("seed page: could not find the MODULES script to annotate")
        s = s2
        log.append("seed note")
    p.write_text(s, encoding="utf-8", newline="\n")
    return log


WEEK_NAMES = {1: "Neural Network Foundations", 2: "Training Deep Networks", 3: "Convolutional Neural Networks",
              4: "Recurrent Networks & Sequence Modelling", 5: "Modern Architectures", 6: "Practical Deep Learning",
              7: "Advanced Topics", 8: "Capstone — End-to-End Deep Learning"}
INSTALLS = {   # Colab ships torch, torchvision, transformers, datasets, scikit-learn, seaborn and OpenCV
    3: "%pip install -q ultralytics",
    5: "# diffusers is only needed for the Stable Diffusion example (GPU runtime)\n%pip install -q diffusers",
    6: "%pip install -q optuna captum onnx onnxruntime onnxscript fastapi",
    7: "%pip install -q torch_geometric gymnasium peft",
    8: "%pip install -q gradio",
}
WEEK_NOTES = {
    1: "> **GPU:** *Runtime → Change runtime type → T4 GPU* makes the MNIST training cells run in seconds instead of minutes.",
    3: "> **GPU recommended** (*Runtime → Change runtime type → T4 GPU*). Cells that start with `%%writefile` save a script for your own data "
       "instead of running it.",
    5: "> **GPU recommended.** The Stable Diffusion cell is saved as `generate.py` — run it with `!python generate.py` on a GPU runtime.",
    8: "> The plant-disease pipeline is saved as `plant_disease.py` in four parts: download the PlantVillage dataset from Kaggle, split it into "
       "train/val/test folders, then combine the parts and run them on a GPU runtime.",
}
DB_TITLES = None


def lesson_title(key: str) -> str:
    global DB_TITLES
    if DB_TITLES is None:
        seed = (ROOT / f"admin/seed-{PREFIX}-course.html").read_text(encoding="utf-8")
        DB_TITLES = dict(re.findall(rf"\['({PREFIX}-w\d-(?:l\d|quiz))',\s*'((?:[^'\\]|\\.)*)'", seed))
    return DB_TITLES.get(key, key).replace("\\'", "'")


def js_value(s: str) -> str:
    """Decode a JS string literal ('…' or `…`)."""
    body = s[1:-1]
    return re.sub(r"\\(.)", lambda m: {"n": "\n", "t": "\t"}.get(m.group(1), m.group(1)), body)


def build_notebooks() -> list[str]:
    sys.path.insert(0, str(ROOT / "tools"))
    from lesson_runner import blocks  # noqa: E402
    text = (ROOT / "content/lessons" / FILE).read_text(encoding="utf-8")
    code_by_key: dict[str, list[str]] = {}
    for key, n, src, *_ in blocks(text):
        code_by_key.setdefault(key, []).append(src)
    STR = r"('(?:[^'\\]|\\.)*'|`(?:[^`\\]|\\.)*`)"
    ex_re = re.compile(r"\{\s*type:\s*'exercise',\s*title:\s*" + STR + r",\s*hint:\s*" + STR, re.S)
    out = []
    for wk in range(1, 9):
        keys = sorted(set(re.findall(rf"\nL\['({PREFIX}-w{wk}-l\d)'\]", text)))
        cells = [("markdown", f"# {COURSE} — Week {wk}: {WEEK_NAMES[wk]}\n"
                              "**Data Science Academia** · practice notebook\n\n"
                              "Run each cell with **Shift + Enter**, top to bottom — later cells reuse variables from earlier ones. "
                              "Datasets and pretrained models download automatically on first use.\n\n"
                              "> Tip: **File → Save a copy in Drive** first, so your edits are kept.")]
        if wk in WEEK_NOTES:
            cells.append(("markdown", WEEK_NOTES[wk]))
        if wk in INSTALLS:
            cells.append(("code", "# Run once per session\n" + INSTALLS[wk]))
        for key in keys:
            cells.append(("markdown", f"## {lesson_title(key)}\n*Lesson `{key}` in the student portal — read it alongside this notebook.*"))
            for src in code_by_key.get(key, []):
                fm = re.match(r"#\s*([\w-]+\.py)\b", src)   # a script to save, not a cell to run
                cells.append(("code", f"%%writefile {fm.group(1)}\n{src}" if fm else src))
            for et, hint in ex_re.findall(LessonFile(FILE).body(key)):
                cells.append(("markdown", f"### ✏️ Exercise: {js_value(et)}\n{js_value(hint)}\n\n*A full solution is in the portal lesson.*"))
                cells.append(("code", "# Your solution here\n"))
        path = ROOT / f"assets/notebooks/{PREFIX}" / f"week-{wk}.ipynb"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(notebook(cells, f"Week {wk}"), encoding="utf-8", newline="\n")
        out.append(f"{path.relative_to(ROOT)}  ({len(cells)} cells)")
    return out


def build_sql() -> str:
    L_ = [f"-- {COURSE} — portal update (generated by tools/course_enhancements/{PREFIX}_course.py)",
          "-- Paste into Supabase → SQL Editor → Run. Safe to re-run. Student progress is untouched (lessons keep their ids).",
          "begin;", "",
          "alter table public.quiz_questions add column if not exists explanation text;",
          "alter table public.quiz_questions add column if not exists code text;", "",
          "-- quizzes: 10 questions per week, balanced answer positions, with explanations",
          f"delete from public.quiz_questions where lesson_id in (select id from public.lessons where content_url like '{PREFIX}-w%-quiz');"]
    for wk, qs in QUIZZES.items():
        rows = []
        slots = [0, 1, 2, 3] * 3
        random.Random(f"{PREFIX}-w{wk}").shuffle(slots)
        for i, q in enumerate(qs):
            wrong, _ = shuffled_quiz(q["q"], q["wrong"][0], q["wrong"][1:], f"{PREFIX}-w{wk}-{i}")
            ci = slots[i]
            opts = wrong[:ci] + [q["right"]] + wrong[ci:]
            rows.append(f"  ({i}, {sql_text(q['q'])}, {sql_text(json.dumps(opts, ensure_ascii=False))}::jsonb, {ci}, {sql_text(q['why'])}, {sql_text(q['code'])})")
        L_.append("insert into public.quiz_questions (lesson_id, order_index, question, options, correct_index, explanation, code)")
        L_.append("select l.id, v.o, v.q, v.opts, v.ci, v.ex, v.code from public.lessons l, (values\n" + ",\n".join(rows) +
                  f"\n) as v(o, q, opts, ci, ex, code) where l.content_url = '{PREFIX}-w{wk}-quiz';")
    L_ += ["", "commit;", "",
           f"-- check: expect {sum(len(v) for v in QUIZZES.values())} questions, answers spread over positions 0–3",
           "select correct_index, count(*) from public.quiz_questions q join public.lessons l on l.id = q.lesson_id",
           f"where l.content_url like '{PREFIX}-w%-quiz' group by 1 order by 1;"]
    path = ROOT / f"docs/private/sql/{PREFIX}-course.sql"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(L_) + "\n", encoding="utf-8", newline="\n")
    return str(path.relative_to(ROOT))


if __name__ == "__main__":
    assert all(len(v) == 10 for v in QUIZZES.values()) and len(QUIZZES) == 8
    if "--sql-only" not in sys.argv:
        for line in apply_content() + update_seed():
            print(" ", line)
        if "--no-notebooks" not in sys.argv:
            for line in build_notebooks():
                print(" ", line)
    print("  SQL →", build_sql())
