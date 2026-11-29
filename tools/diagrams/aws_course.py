"""Teaching diagrams for the AWS portal course → assets/lessons/aws/diagrams/*.svg

    python tools/diagrams/aws_course.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from python_course import (GOLD, GOLD_BG, INK, MUTED, NAVY, NAVY_BG, RED, TEAL, TEAL_BG,  # noqa: E402
                           box, heading, line, path, svg, t)
from powerbi_course import pill  # noqa: E402

OUT = Path(__file__).resolve().parents[2] / "assets" / "lessons" / "aws" / "diagrams"
GRID = "#C9CED4"


def card(x, y, w, h, title, sub="", fill=NAVY_BG, stroke=NAVY, size=13.5):
    o = box(x, y, w, h, fill, stroke, 10) + t(x + w / 2, y + (h / 2 if not sub else h / 2 - 4) + 5, title, size, NAVY, 800)
    if sub:
        for i, s in enumerate(sub.split("\n")):
            o += t(x + w / 2, y + h / 2 + 15 + i * 15, s, 11.5, INK)
    return o


# ── 1. regions, AZs, edge ──────────────────────────────────────────────────────────────────────────────
def global_infra():
    W, H = 780, 320
    b = heading(W, "Regions contain Availability Zones; edge locations sit close to users",
                "Pick a Region for latency and data residency · spread across AZs for fault tolerance")
    for k, (rx, name) in enumerate([(30, "ap-south-1 (Mumbai)"), (400, "us-east-1 (N. Virginia)")]):
        b += box(rx, 78, 340, 170, "#fff", NAVY, 12, 1.8) + t(rx + 14, 100, "Region  " + name, 13, NAVY, 800, anchor="start")
        for i in range(3):
            x = rx + 16 + i * 108
            b += box(x, 116, 96, 84, TEAL_BG, TEAL, 8) + t(x + 48, 140, f"AZ {chr(97 + i)}", 13, NAVY, 800)
            b += t(x + 48, 160, "data centre(s)", 11, INK) + t(x + 48, 176, "own power,", 11, MUTED) + t(x + 48, 190, "network", 11, MUTED)
        b += t(rx + 170, 228, "low-latency private links between AZs", 11.5, MUTED, italic=True)
    for i, x in enumerate((60, 110, 670, 720)):
        b += f'<circle cx="{x}" cy="282" r="9" fill="{GOLD_BG}" stroke="{GOLD}" stroke-width="1.8"/>'
    b += t(W / 2, 286, "edge locations (CloudFront CDN, Route 53) — hundreds of cities", 12, GOLD, 700)
    b += t(W / 2, 310, "A Region failing does not affect another; an AZ failing should not take down a multi-AZ app.", 12, NAVY, 600)
    return svg(W, H, b, "Two AWS Regions each containing three Availability Zones, with edge locations shown below")


# ── 2. IAM ─────────────────────────────────────────────────────────────────────────────────────────────
def iam():
    W, H = 780, 330
    b = heading(W, "IAM: identities get permissions from policies; services borrow roles",
                "Nothing is allowed until a policy allows it · an explicit Deny always wins")
    b += card(30, 84, 150, 56, "User", "a person or app", NAVY_BG, NAVY)
    b += card(30, 164, 150, 56, "Group", "DataScientists", NAVY_BG, NAVY)
    b += line(105, 142, 105, 162)
    b += card(300, 120, 180, 70, "Policy (JSON)", "Allow s3:GetObject\non arn:aws:s3:::bucket/*", GOLD_BG, GOLD)
    b += line(182, 112, 298, 140, GOLD, 1.8, gold=True) + line(182, 192, 298, 170, GOLD, 1.8, gold=True)
    b += card(600, 120, 150, 70, "Role", "no password,\nno keys", TEAL_BG, TEAL)
    b += line(482, 155, 598, 155, GOLD, 1.8, gold=True)
    b += card(600, 236, 150, 56, "SageMaker job", "trusted by the role", "#fff", TEAL)
    b += path("M675 234 L675 192", TEAL, 2)
    b += t(690, 218, "assumes", 11.5, TEAL, 700, anchor="start")
    b += box(30, 246, 520, 56, "#fff", GRID, 8)
    b += t(44, 268, "Role = permission policy (what it can do) + trust policy (who may assume it).", 12, INK, anchor="start")
    b += t(44, 288, "Assuming a role gives short-lived credentials from STS — nothing to leak in your code.", 12, INK, anchor="start")
    return svg(W, H, b, "Users and groups get permissions from JSON policies; a SageMaker job assumes a role to get temporary permissions")


# ── 3. S3 storage classes ──────────────────────────────────────────────────────────────────────────────
def storage_classes():
    W, H = 780, 330
    b = heading(W, "S3 storage classes: cheaper to store, slower or costlier to read",
                "Lifecycle rules move objects down the ladder as they age")
    classes = [("Standard", "frequent access", "milliseconds"), ("Intelligent-Tiering", "unknown pattern — moves itself", "milliseconds"),
               ("Standard-IA", "monthly access, 30-day min", "ms + retrieval fee"), ("Glacier Instant Retrieval", "a few times a year", "milliseconds"),
               ("Glacier Flexible Retrieval", "archives", "minutes – hours"), ("Glacier Deep Archive", "compliance, 7–10 years", "up to 12 h (48 h bulk)")]
    for i, (name, use, speed) in enumerate(classes):
        y = 78 + i * 38
        shade = [TEAL_BG, TEAL_BG, NAVY_BG, NAVY_BG, GOLD_BG, GOLD_BG][i]
        stroke = [TEAL, TEAL, NAVY, NAVY, GOLD, GOLD][i]
        b += box(40 + i * 18, y, 290, 30, shade, stroke, 6) + t(54 + i * 18, y + 20, name, 12.5, NAVY, 700, anchor="start")
        b += t(360 + i * 18, y + 20, use, 11.5, INK, anchor="start") + t(740, y + 20, speed, 11.5, MUTED, anchor="end", italic=True)
    b += line(20, 80, 20, 300, NAVY, 1.6) + t(14, 318, "storage cost ↓", 11.5, NAVY, 700, anchor="start")
    return svg(W, H, b, "Six S3 storage classes from Standard to Glacier Deep Archive, each cheaper to store but slower or costlier to retrieve")


# ── 4. data lake zones ─────────────────────────────────────────────────────────────────────────────────
def data_lake():
    W, H = 780, 320
    b = heading(W, "A data lake on S3: land raw, clean once, serve many", "Each zone is a prefix in S3; the Glue Data Catalog makes every zone queryable")
    b += card(24, 110, 130, 90, "Sources", "apps, CSV exports,\ndatabases, streams", "#fff", NAVY)
    zones = [("raw/", "as received,\nnever edited", NAVY_BG, NAVY), ("processed/", "clean Parquet,\ntyped, deduped", TEAL_BG, TEAL), ("curated/", "joined, aggregated,\nML features", GOLD_BG, GOLD)]
    for i, (z, s, bg, c) in enumerate(zones):
        x = 190 + i * 160
        b += card(x, 110, 130, 90, z, s, bg, c)
        b += line(x - 34 if i == 0 else x - 28, 155, x - 2, 155)
    b += t(255 + 80, 228, "Glue ETL / EMR / Lambda", 11.5, MUTED, italic=True)
    b += card(660, 84, 100, 44, "Athena", "", "#fff", TEAL, 12.5) + card(660, 136, 100, 44, "SageMaker", "", "#fff", TEAL, 12.5) + card(660, 188, 100, 44, "QuickSight", "", "#fff", TEAL, 12.5)
    for y in (106, 158, 210):
        b += line(622, 155, 656, y, TEAL, 1.4)
    b += box(190, 250, 450, 40, "#fff", GOLD, 8, 1.4, dash=True) + t(415, 275, "Glue Data Catalog: databases · tables · partitions (year=2024/month=05)", 12, NAVY, 700)
    return svg(W, H, b, "Sources land in the raw zone, are cleaned into processed and curated zones, and are queried by Athena, SageMaker and QuickSight through the Glue Data Catalog")


# ── 5. Athena partition pruning ────────────────────────────────────────────────────────────────────────
def athena_pruning():
    W, H = 780, 300
    b = heading(W, "Athena bills by data scanned — partitions and Parquet cut the scan",
                "SELECT SUM(sales) FROM sales WHERE year = 2024 AND month = 3")
    for i, yr in enumerate(("2023", "2024")):
        for m in range(12):
            x = 104 + m * 52
            y = 90 + i * 64
            hit = yr == "2024" and m == 2
            b += box(x, y, 46, 44, GOLD_BG if hit else "#F1F3F5", GOLD if hit else GRID, 5, 1.6 if hit else 1)
            b += t(x + 23, y + 20, f"m={m + 1}", 10.5, NAVY if hit else MUTED, 700 if hit else 400, mono=True)
            b += t(x + 23, y + 35, "read" if hit else "skip", 10, GOLD if hit else MUTED, 700 if hit else 400)
        b += t(96, 90 + i * 64 + 27, f"year={yr}", 11.5, NAVY, 700, anchor="end", mono=True)
    b += box(60, 228, 660, 50, "#fff", GRID, 8)
    b += t(76, 249, "CSV, no partitions: every byte of every file is read.", 12, RED, 600, anchor="start")
    b += t(76, 268, "Partitioned Parquet: one month's folder, and only the sales column inside it — often 100× less.", 12, TEAL, 600, anchor="start")
    return svg(W, H, b, "Twenty-four monthly partition folders; a query filtered to March 2024 reads only that one folder")


# ── 6. SageMaker training and hosting ──────────────────────────────────────────────────────────────────
def sagemaker_flow():
    W, H = 780, 300
    b = heading(W, "A SageMaker training job: data and model both live in S3", "Instances exist only while the job runs · the endpoint is what you keep paying for")
    b += card(20, 100, 140, 80, "S3", "train/ and\nvalidation/ CSVs", NAVY_BG, NAVY)
    b += line(162, 140, 196, 140)
    b += box(200, 84, 200, 112, TEAL_BG, TEAL, 10) + t(300, 106, "Training job", 13.5, NAVY, 800)
    b += t(300, 128, "container image (XGBoost)", 11.5, INK) + t(300, 145, "on ml.m5.xlarge × N", 11.5, INK) + t(300, 162, "your hyperparameters", 11.5, INK)
    b += t(300, 184, "billed per second", 11, MUTED, italic=True)
    b += line(402, 140, 436, 140)
    b += card(440, 100, 140, 80, "S3", "model.tar.gz", NAVY_BG, NAVY)
    b += line(582, 120, 616, 104) + line(582, 160, 616, 186)
    b += card(620, 74, 140, 60, "Real-time endpoint", "always on — delete it!", GOLD_BG, GOLD, 12.5)
    b += card(620, 160, 140, 60, "Batch transform", "runs, then stops", "#fff", TEAL, 12.5)
    b += t(W / 2, 266, "Spot training: add use_spot_instances + checkpoint_s3_uri to pay much less for interruptible jobs.", 12, NAVY, 600)
    return svg(W, H, b, "Training data in S3 feeds a training job, which writes model.tar.gz to S3, which is deployed to an endpoint or used by batch transform")


# ── 7. Kinesis ─────────────────────────────────────────────────────────────────────────────────────────
def kinesis():
    W, H = 780, 300
    b = heading(W, "Streaming on AWS: a stream of shards, read by consumers or delivered by Firehose",
                "Records with the same partition key go to the same shard, so their order is kept")
    for i, s in enumerate(("app / website", "IoT device", "server logs")):
        b += card(20, 82 + i * 62, 130, 48, s, "", "#fff", NAVY, 12)
        b += line(152, 106 + i * 62, 206, 106 + i * 62 + (i - 1) * 8, NAVY, 1.4)
    b += box(210, 80, 210, 170, NAVY_BG, NAVY, 10) + t(315, 100, "Kinesis Data Stream", 13, NAVY, 800)
    for i in range(3):
        b += box(226, 112 + i * 42, 178, 30, "#fff", TEAL, 6) + t(315, 132 + i * 42, f"shard {i + 1}: 1 MB/s in, 2 MB/s out", 11, INK)
    b += line(422, 130, 486, 110) + line(422, 200, 486, 216)
    b += card(490, 84, 130, 52, "Lambda / app", "custom processing", TEAL_BG, TEAL, 12)
    b += card(490, 192, 130, 52, "Data Firehose", "buffer → deliver", GOLD_BG, GOLD, 12)
    b += line(622, 218, 656, 218)
    b += card(660, 192, 100, 52, "S3", "JSON / Parquet", NAVY_BG, NAVY, 12)
    b += t(W / 2, 282, "Firehose concatenates records as-is — end each JSON record with a newline so Athena can read the files.", 12, NAVY, 600)
    return svg(W, H, b, "Producers write to a Kinesis stream with three shards; Lambda consumes it and Firehose delivers it to S3")


# ── 8. MLOps loop ──────────────────────────────────────────────────────────────────────────────────────
def mlops_loop():
    W, H = 780, 330
    b = heading(W, "MLOps on AWS: every model goes through the same loop", "Pipelines make it repeatable · the registry makes it auditable · monitoring closes the loop")
    nodes = [("SageMaker Pipeline", "process → train → evaluate", 300, 72, TEAL_BG, TEAL),
             ("Model Registry", "PendingManualApproval", 560, 150, GOLD_BG, GOLD),
             ("Endpoint", "blue/green update", 470, 250, NAVY_BG, NAVY),
             ("Model Monitor", "drift vs baseline", 130, 250, NAVY_BG, NAVY),
             ("EventBridge", "alarm / schedule", 40, 150, "#fff", TEAL)]
    for name, sub, x, y, bg, c in nodes:
        b += card(x, y, 180, 58, name, sub, bg, c, 12.5)
    b += path("M482 100 C 560 100, 640 110, 650 148", NAVY, 1.8)
    b += line(640, 210, 604, 248, NAVY, 1.8)
    b += t(630, 238, "approve", 11.5, GOLD, 700, anchor="start")
    b += line(468, 279, 312, 279, NAVY, 1.8)
    b += path("M150 248 C 110 230, 110 214, 120 210", RED, 1.8)
    b += t(92, 236, "violations", 11.5, RED, 700, anchor="end")
    b += path("M130 148 C 160 100, 240 100, 298 100", NAVY, 1.8)
    b += t(200, 92, "retrain", 11.5, NAVY, 700)
    return svg(W, H, b, "A loop from SageMaker Pipelines to the Model Registry, approval, the endpoint, Model Monitor, EventBridge and back to retraining")


DIAGRAMS = {"global-infra": global_infra, "iam": iam, "storage-classes": storage_classes, "data-lake": data_lake,
            "athena-partitions": athena_pruning, "sagemaker-flow": sagemaker_flow, "kinesis": kinesis, "mlops-loop": mlops_loop}

if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for name, fn in DIAGRAMS.items():
        (OUT / f"{name}.svg").write_text(fn(), encoding="utf-8")
        print("wrote", name)
