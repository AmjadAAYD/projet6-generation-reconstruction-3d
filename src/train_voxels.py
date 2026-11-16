"""Train and evaluate a class-conditional VAE over 16³ surface voxel grids."""
import argparse
import json
import time
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import torch
import trimesh
from torch import nn
from torch.nn import functional as F

CLASSES = ("chair", "table")
SIDE = 16
LATENT = 16


def voxelize(path, rng):
    mesh = trimesh.load_mesh(path, process=False)
    points, _ = trimesh.sample.sample_surface(mesh, 12000, seed=rng)
    minimum, maximum = mesh.bounds
    points = (points - (minimum + maximum) / 2) / np.max(maximum - minimum)
    coordinates = np.clip(((points * 0.90 + 0.5) * SIDE).astype(int), 0, SIDE - 1)
    voxels = np.zeros((SIDE, SIDE, SIDE), dtype=np.uint8)
    voxels[tuple(coordinates.T)] = 1
    return voxels.ravel()


def load_dataset(root):
    rng = np.random.default_rng(42)
    dataset = {}
    for split in ("train", "test"):
        arrays, labels, identifiers = [], [], []
        for index, label in enumerate(CLASSES):
            for path in sorted((root / label / split).glob("*.off")):
                arrays.append(voxelize(path, rng))
                labels.append(index)
                identifiers.append(path.stem)
        expected = 500 if split == "train" else 100
        assert len(arrays) == expected, f"Expected {expected} meshes for {split}, got {len(arrays)}"
        dataset[split] = np.stack(arrays), np.array(labels), identifiers
    return dataset


class VAE(nn.Module):
    def __init__(self):
        super().__init__()
        self.encoder = nn.Sequential(nn.Linear(SIDE**3 + 2, 384), nn.SiLU(),
                                     nn.Linear(384, 128), nn.SiLU())
        self.parameters_z = nn.Linear(128, LATENT * 2)
        self.decoder = nn.Sequential(nn.Linear(LATENT + 2, 128), nn.SiLU(),
                                     nn.Linear(128, 384), nn.SiLU(), nn.Linear(384, SIDE**3))

    def decode(self, latent, condition):
        return self.decoder(torch.cat((latent, condition), dim=1))

    def forward(self, data, condition):
        encoded = self.encoder(torch.cat((data, condition), dim=1))
        mu, logvar = self.parameters_z(encoded).chunk(2, dim=1)
        latent = mu + torch.randn_like(mu) * (logvar * 0.5).exp() if self.training else mu
        return self.decode(latent, condition), mu, logvar


def iou(first, second):
    return np.logical_and(first, second).sum(-1) / np.maximum(
        np.logical_or(first, second).sum(-1), 1
    )


def figure(rows, labels, destination):
    fig = plt.figure(figsize=(10, 5), constrained_layout=True)
    for i, (shape, label) in enumerate(zip(rows, labels)):
        ax = fig.add_subplot(2, 4, i + 1, projection="3d")
        x, depth, height = np.where(shape.reshape((SIDE,) * 3))
        ax.scatter(x, depth, height, s=7, c=height, cmap="viridis", vmin=0, vmax=SIDE)
        ax.set(xlim=(0, SIDE), ylim=(0, SIDE), zlim=(0, SIDE), title=label)
        ax.set_box_aspect((1, 1, 1))
        ax.view_init(22, -65)
        ax.set_axis_off()
    fig.savefig(destination, dpi=150)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("meshes", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--epochs", type=int, default=75)
    parser.add_argument("--device", default="cpu")
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    torch.manual_seed(42)
    torch.set_num_threads(4)
    device = torch.device(args.device)
    started = time.perf_counter()
    data = load_dataset(args.meshes)
    tr, ly, tr_names = data["train"]
    te, ty, te_names = data["test"]
    x = torch.as_tensor(tr, dtype=torch.float32, device=device)
    y = F.one_hot(torch.as_tensor(ly, device=device), 2).float()
    xt = torch.as_tensor(te, dtype=torch.float32, device=device)
    yt = F.one_hot(torch.as_tensor(ty, device=device), 2).float()
    model = VAE().to(device)
    optim = torch.optim.AdamW(model.parameters(), lr=0.001)
    weights = torch.tensor(3.0, device=device)
    history = []
    for epoch in range(args.epochs):
        model.train()
        running = 0.0
        for idx in torch.randperm(len(x), device=device).split(32):
            logits, mu, logvar = model(x[idx], y[idx])
            reconstruction = F.binary_cross_entropy_with_logits(logits, x[idx], pos_weight=weights)
            kl = (-0.5 * (1 + logvar - mu.square() - logvar.exp())).mean()
            loss = reconstruction + min(1, (epoch + 1) / 20) * 0.008 * kl
            optim.zero_grad(set_to_none=True)
            loss.backward()
            optim.step()
            running += loss.item() * len(idx)
        history.append(running / len(x))
        if (epoch + 1) % 15 == 0:
            print(f"epoch {epoch + 1}: {history[-1]:.4f}", flush=True)

    model.eval()
    count = 32
    gen_y = torch.arange(2, device=device).repeat_interleave(count)
    with torch.inference_mode():
        recon = model(xt, yt)[0].sigmoid().cpu().numpy() >= 0.5
        generated = model.decode(torch.randn(count * 2, LATENT, device=device),
                                 F.one_hot(gen_y, 2).float()).sigmoid().cpu().numpy() >= 0.5
    template = np.stack([tr[ly == label].mean(0) >= 0.27 for label in range(2)])
    statistics = {}
    for k, label in enumerate(CLASSES):
        examples = generated[k * count:(k + 1) * count]
        same_class_train = tr[ly == k].astype(bool)
        nearest = [iou(sample, same_class_train).max() for sample in examples]
        pairs = np.triu_indices(len(examples), 1)
        statistics[label] = {
            "heldout_vae_iou": float(iou(te[ty == k], recon[ty == k]).mean()),
            "heldout_template_iou": float(iou(te[ty == k], template[k]).mean()),
            "generated_mean_pairwise_iou": float(iou(examples[pairs[0]], examples[pairs[1]]).mean()),
            "generated_mean_nearest_train_iou": float(np.mean(nearest)),
            "generated_empty": int(np.count_nonzero(~examples.any(axis=1))),
        }
    torch.save({"model": model.state_dict(), "classes": CLASSES}, args.output / "voxel_vae.pt")
    np.savez_compressed(args.output / "shapes.npz", generated=generated,
                        reconstructions=recon, references=te, classes=gen_y.cpu().numpy())
    report = {"train_count": len(tr), "test_count": len(te), "device": str(device),
              "epochs": args.epochs, "seconds": time.perf_counter() - started,
              "statistics": statistics, "loss": history,
              "train_ids": tr_names, "test_ids": te_names}
    (args.output / "metrics.json").write_text(json.dumps(report, indent=2))
    selection = [0, 3, 6, 9, count, count + 3, count + 6, count + 9]
    figure(generated[selection], ["Chaises"] * 4 + ["Tables"] * 4, args.output / "generation.png")
    print(json.dumps(statistics, indent=2))


if __name__ == "__main__":
    main()
