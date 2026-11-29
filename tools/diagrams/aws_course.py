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


# ── 9. three interfaces, one API ───────────────────────────────────────────────────────────────────────
def interfaces():
    W, H = 780, 280
    b = heading(W, "Console, CLI and SDK all make the same API calls", "Learn one service's API and you can drive it from any of the three")
    for i, (name, sub, ex) in enumerate([("Console", "click in a browser", "S3 → Create bucket"),
                                          ("AWS CLI", "type in a terminal", "aws s3 mb s3://my-bucket"),
                                          ("SDK (boto3)", "call from Python", "s3.create_bucket(Bucket=…)")]):
        y = 76 + i * 62
        b += card(30, y, 170, 50, name, sub, NAVY_BG if i else TEAL_BG, NAVY if i else TEAL, 12.5)
        b += t(214, y + 30, ex, 11.5, INK, anchor="start", mono=True)
        b += line(448, y + 25, 520, 150, GRID, 1.4)
    b += card(524, 116, 110, 68, "AWS API", "HTTPS request,\nsigned with keys", GOLD_BG, GOLD, 13)
    b += line(636, 150, 668, 150)
    b += card(672, 116, 90, 68, "S3", "bucket created", "#fff", NAVY, 13)
    b += t(W / 2, 266, "Every call is checked by IAM and recorded in CloudTrail — whichever interface made it.", 12, NAVY, 600)
    return svg(W, H, b, "The console, the AWS CLI and boto3 all send the same signed API request that creates an S3 bucket")


# ── 10. EC2 launch choices ─────────────────────────────────────────────────────────────────────────────
def ec2_launch():
    W, H = 780, 300
    b = heading(W, "What you choose when you launch an EC2 instance", "An instance = an image + a size + storage + a firewall + a way to log in")
    b += box(290, 92, 200, 120, TEAL_BG, TEAL, 12) + t(390, 140, "EC2 instance", 15, NAVY, 800) + t(390, 162, "a virtual machine", 11.5, INK)
    parts = [("AMI", "OS + software\n(e.g. Amazon Linux 2023)", 30, 70), ("Instance type", "CPU / RAM / GPU\n(t3.micro, g4dn.xlarge)", 30, 160),
             ("EBS volume", "the disk — root volume\ndeleted on terminate", 560, 70), ("Security group", "firewall: SSH 22\nfrom My IP only", 560, 160)]
    for name, sub, x, y in parts:
        b += card(x, y, 190, 66, name, sub, "#fff", NAVY, 12.5)
        b += line(x + 192 if x < 290 else x - 2, y + 33, 288 if x < 290 else 492, 152, NAVY, 1.4)
    b += card(290, 228, 200, 50, "Key pair (.pem)", "download once — SSH login", GOLD_BG, GOLD, 12)
    b += line(390, 226, 390, 214, GOLD, 1.6, gold=True)
    return svg(W, H, b, "An EC2 instance is built from an AMI, an instance type, an EBS volume, a security group and a key pair")


# ── 11. bucket / key / prefix ──────────────────────────────────────────────────────────────────────────
def s3_keys():
    W, H = 780, 270
    b = heading(W, "S3 has buckets and keys — the \"folders\" are just part of the key", "s3://dsa-datalake-yourname/raw/sales/sales.csv")
    parts = [("s3://", "#fff", GRID), ("dsa-datalake-yourname", GOLD_BG, GOLD), ("/", "#fff", GRID), ("raw/sales/", TEAL_BG, TEAL), ("sales.csv", NAVY_BG, NAVY)]
    x = 60
    for txt, bg, c in parts:
        w = len(txt) * 10.5 + 20
        b += box(x, 92, w, 40, bg, c, 6) + t(x + w / 2, 118, txt, 14, NAVY, 700, mono=True)
        x += w + 4
    b += t(165 + 60, 156, "bucket — globally unique name, one Region", 12, GOLD, 700)
    b += t(470, 182, "prefix (looks like folders)", 12, TEAL, 700)
    b += t(620, 156, "object name", 12, NAVY, 700)
    b += box(60, 200, 660, 46, "#fff", GRID, 8)
    b += t(390, 220, "Key = \"raw/sales/sales.csv\" — one flat string. Listing with a prefix and a \"/\" delimiter", 12, INK)
    b += t(390, 238, "is what makes the console show folders; partitions like year=2024/ are prefixes too.", 12, INK)
    return svg(W, H, b, "An S3 URI split into bucket name, prefix and object name, showing that folders are part of the key")


# ── 12. Multi-AZ vs read replicas ──────────────────────────────────────────────────────────────────────
def rds_ha():
    W, H = 780, 300
    b = heading(W, "RDS: Multi-AZ keeps you running; read replicas let you read more", "They solve different problems and are often used together")
    b += box(30, 80, 340, 190, "#fff", NAVY, 10) + t(200, 102, "Multi-AZ (availability)", 13.5, NAVY, 800)
    b += card(50, 120, 130, 60, "Primary", "AZ a — reads+writes", TEAL_BG, TEAL, 12)
    b += card(220, 120, 130, 60, "Standby", "AZ b — no traffic", "#fff", GRID, 12)
    b += line(182, 150, 218, 150, TEAL, 2) + t(200, 196, "synchronous copy", 11, TEAL, 700)
    b += t(200, 226, "primary fails → standby takes over", 11.5, INK) + t(200, 244, "automatically, same endpoint", 11.5, INK)
    b += box(410, 80, 340, 190, "#fff", GOLD, 10) + t(580, 102, "Read replicas (scale reads)", 13.5, NAVY, 800)
    b += card(430, 130, 110, 60, "Primary", "writes", TEAL_BG, TEAL, 12)
    for i in range(3):
        b += card(600, 116 + i * 46, 120, 38, f"Replica {i + 1}", "", GOLD_BG, GOLD, 11.5)
        b += line(542, 160, 598, 135 + i * 46, GOLD, 1.4, gold=True)
    b += t(580, 258, "asynchronous · own endpoints · up to 15", 11, MUTED, italic=True)
    return svg(W, H, b, "Multi-AZ keeps a synchronous standby in another AZ for failover; read replicas are asynchronous copies that serve extra reads")


# ── 13. DynamoDB keys ──────────────────────────────────────────────────────────────────────────────────
def dynamo_keys():
    W, H = 780, 300
    b = heading(W, "DynamoDB: the partition key picks the partition, the sort key orders items inside it",
                "Query = one partition key value (+ an optional sort-key range) — fast at any size")
    for i, (pk, rows) in enumerate([("churn-predictor", ["v1.0  staging", "v2.0  archived", "v2.1  production"]),
                                    ("fraud-model", ["v1.0  production", "v1.1  staging"])]):
        x = 40 + i * 370
        b += box(x, 82, 330, 150, NAVY_BG if i == 0 else "#fff", NAVY, 10)
        b += t(x + 14, 104, f"partition: model_name = \"{pk}\"", 12, NAVY, 800, anchor="start", mono=True)
        for j, r in enumerate(rows):
            b += box(x + 14, 116 + j * 36, 300, 30, "#fff", TEAL, 5) + t(x + 26, 136 + j * 36, "version " + r, 11.5, INK, anchor="start", mono=True)
    b += t(W / 2, 256, "table.query(KeyConditionExpression='model_name = :m') reads only one box", 11.5, TEAL, 700)
    b += t(W / 2, 282, "Need \"all production models\"? That is a different key — add a GSI on status rather than scanning the table.", 12, NAVY, 600)
    return svg(W, H, b, "Two DynamoDB partitions keyed by model name, each holding versions sorted by the sort key")


# ── 14. Redshift ───────────────────────────────────────────────────────────────────────────────────────
def redshift():
    W, H = 780, 340
    b = heading(W, "Redshift: a leader plans the query, compute nodes run it in parallel", "COPY loads files from S3 into every node at once")
    b += card(40, 80, 140, 56, "SQL client", "JDBC / ODBC", "#fff", NAVY, 12.5)
    b += line(182, 108, 266, 108)
    b += card(270, 80, 170, 56, "Leader node", "parses, plans, merges", GOLD_BG, GOLD, 12.5)
    for i in range(3):
        x = 160 + i * 150
        b += card(x, 168, 130, 56, f"Compute {i + 1}", "columns + slices", TEAL_BG, TEAL, 12)
        b += line(355, 138, x + 65, 166, NAVY, 1.4)
        b += line(x + 65, 268, x + 65, 228, GOLD, 1.6, gold=True)
    b += box(160, 268, 430, 40, NAVY_BG, NAVY, 8) + t(375, 293, "S3: sales/*.parquet — COPY reads the files in parallel", 12, NAVY, 700)
    b += t(690, 180, "Distribution key:", 11.5, NAVY, 700) + t(690, 196, "which node a row", 11.5, INK) + t(690, 212, "lives on", 11.5, INK)
    b += t(690, 240, "Sort key: skip", 11.5, NAVY, 700) + t(690, 256, "blocks not needed", 11.5, INK)
    return svg(W, H, b, "A Redshift leader node plans queries for three compute nodes, which load data from S3 in parallel with COPY")


# ── 15. Glue: crawler, catalog, job ────────────────────────────────────────────────────────────────────
def glue_flow():
    W, H = 780, 290
    b = heading(W, "Glue: a crawler describes the data, a job transforms it", "Both read and write the Data Catalog — the shared table definitions")
    b += card(30, 110, 130, 70, "S3 raw/", "sales.csv", NAVY_BG, NAVY, 12.5)
    b += line(162, 128, 214, 98)
    b += card(218, 70, 140, 56, "Crawler", "samples, infers schema", "#fff", TEAL, 12.5)
    b += line(360, 98, 412, 134, TEAL, 1.6)
    b += card(416, 110, 160, 70, "Data Catalog", "database · table ·\ncolumns · partitions", GOLD_BG, GOLD, 12.5)
    b += line(162, 162, 214, 196)
    b += card(218, 172, 140, 56, "ETL job (PySpark)", "filter, dedupe, type", "#fff", TEAL, 12)
    b += path("M360 200 C 400 200, 430 190, 440 182", TEAL, 1.4)
    b += line(360, 214, 612, 214, NAVY, 1.6)
    b += card(616, 176, 140, 70, "S3 processed/", "Parquet,\nyear=/month=/", TEAL_BG, TEAL, 12.5)
    b += line(578, 145, 612, 120, GOLD, 1.4, gold=True) + t(690, 100, "Athena, EMR,", 11.5, MUTED) + t(690, 116, "Spectrum query it", 11.5, MUTED)
    b += t(W / 2, 274, "Job bookmarks remember which files were processed, so the next run handles only new ones.", 12, NAVY, 600)
    return svg(W, H, b, "A Glue crawler reads raw files in S3 and writes a table to the Data Catalog; a Glue job transforms the data into Parquet in the processed zone")


# ── 16. EMR nodes ──────────────────────────────────────────────────────────────────────────────────────
def emr_nodes():
    W, H = 780, 280
    b = heading(W, "EMR cluster roles: primary coordinates, core stores and computes, task only computes",
                "Keep the data in S3 and the cluster can be thrown away after each job")
    b += card(310, 76, 160, 56, "Primary node", "YARN, Spark driver", GOLD_BG, GOLD, 12.5)
    for i in range(2):
        b += card(120 + i * 150, 170, 130, 56, f"Core {i + 1}", "HDFS + compute", TEAL_BG, TEAL, 12)
        b += line(390, 134, 185 + i * 150, 168, NAVY, 1.3)
    for i in range(3):
        b += card(440 + i * 110, 170, 100, 56, f"Task {i + 1}", "Spot OK", "#fff", NAVY, 12)
        b += line(390, 134, 490 + i * 110, 168, NAVY, 1.3)
    b += t(W / 2, 252, "Losing a task node only reschedules work; losing a core node can lose HDFS blocks — so Spot belongs on task nodes.", 12, NAVY, 600)
    return svg(W, H, b, "An EMR cluster with one primary node, two core nodes that store HDFS data and three task nodes that can run on Spot")


# ── 17. S3-triggered Lambda ────────────────────────────────────────────────────────────────────────────
def lambda_s3():
    W, H = 780, 270
    b = heading(W, "Event-driven ETL: a file lands, Lambda runs, a clean file appears", "Nothing runs — or bills — until an object is created")
    b += card(30, 96, 150, 66, "S3 raw/", "sales.csv uploaded", NAVY_BG, NAVY, 12.5)
    b += line(182, 129, 236, 129) + t(209, 118, "event", 11, MUTED)
    b += card(240, 86, 200, 86, "Lambda function", "decode key (unquote_plus)\nvalidate · clean · to Parquet", TEAL_BG, TEAL, 12.5)
    b += line(442, 129, 496, 129)
    b += card(500, 96, 150, 66, "S3 processed/", "sales.parquet", TEAL_BG, TEAL, 12.5)
    b += line(340, 174, 340, 206, GRID, 1.2) + card(270, 208, 140, 40, "CloudWatch Logs", "", "#fff", GRID, 11.5)
    b += t(715, 120, "trigger only on", 11, RED, 700) + t(715, 136, "raw/ — output in", 11, RED, 700) + t(715, 152, "raw/ would loop", 11, RED, 700)
    return svg(W, H, b, "An object created in the raw prefix triggers a Lambda function that writes a cleaned Parquet file to the processed prefix")


# ── 18. deployment options ─────────────────────────────────────────────────────────────────────────────
def deploy_options():
    W, H = 780, 300
    b = heading(W, "Four ways to serve a SageMaker model", "Choose by how quickly answers are needed and how steady the traffic is")
    opts = [("Real-time endpoint", "milliseconds", "steady traffic, user-facing", "always on — billed per hour", TEAL_BG, TEAL),
            ("Serverless Inference", "ms + cold starts", "spiky / low traffic", "scales to zero", GOLD_BG, GOLD),
            ("Asynchronous", "seconds – minutes", "big payloads (up to 1 GB)", "queue, results to S3", NAVY_BG, NAVY),
            ("Batch Transform", "minutes – hours", "whole datasets in S3", "runs, then stops", "#fff", NAVY)]
    for i, (n, lat, use, cost, bg, c) in enumerate(opts):
        x = 24 + i * 186
        b += box(x, 80, 172, 170, bg, c, 10) + t(x + 86, 106, n, 13, NAVY, 800)
        for j, (k, v) in enumerate((("latency", lat), ("best for", use), ("cost", cost))):
            b += t(x + 12, 136 + j * 36, k, 10.5, MUTED, anchor="start") + t(x + 12, 152 + j * 36, v, 11.5, INK, 600, anchor="start")
    b += t(W / 2, 282, "Test endpoints: deploy → predict → delete_endpoint() in the same notebook.", 12, NAVY, 600)
    return svg(W, H, b, "Real-time, serverless, asynchronous and batch transform deployment options compared by latency, use and cost")


# ── 19. feature store ──────────────────────────────────────────────────────────────────────────────────
def feature_store():
    W, H = 780, 290
    b = heading(W, "Feature Store: one set of features, two stores", "Online for the model at request time · offline for building training data")
    b += card(30, 110, 150, 66, "Feature pipeline", "Glue / Processing job", "#fff", NAVY, 12.5)
    b += line(182, 143, 236, 143)
    b += card(240, 104, 150, 78, "Feature group", "customer-features\nid + event_time", GOLD_BG, GOLD, 12.5)
    b += line(392, 130, 470, 98) + line(392, 156, 470, 194)
    b += card(474, 70, 140, 56, "Online store", "latest value per id", TEAL_BG, TEAL, 12.5)
    b += card(474, 170, 140, 56, "Offline store", "full history, S3", NAVY_BG, NAVY, 12.5)
    b += line(616, 98, 652, 98) + card(656, 70, 104, 56, "Endpoint", "get_record()", "#fff", TEAL, 12)
    b += line(616, 198, 652, 198) + card(656, 170, 104, 56, "Training", "Athena query", "#fff", NAVY, 12)
    b += t(W / 2, 266, "event_time lets you rebuild the features as they were at any past moment — no leakage from the future.", 12, NAVY, 600)
    return svg(W, H, b, "A feature pipeline writes to a feature group with an online store for endpoints and an offline store in S3 for training")


# ── 20. Step Functions pipeline ────────────────────────────────────────────────────────────────────────
def step_functions():
    W, H = 780, 300
    b = heading(W, "A Step Functions ML pipeline", "Each box is a state; .sync tasks wait for the job to finish before moving on")
    states = [("Glue ETL", "startJobRun.sync", 30), ("Train", "createTrainingJob.sync", 196), ("Evaluate", "lambda:invoke", 362)]
    for n, sub, x in states:
        b += card(x, 90, 150, 56, n, sub, TEAL_BG, TEAL, 12.5)
    b += line(182, 118, 194, 118) + line(348, 118, 360, 118)
    b += f'<polygon points="590,90 650,118 590,146 530,118" fill="{GOLD_BG}" stroke="{GOLD}" stroke-width="1.8"/>' + t(590, 116, "val_auc", 11.5, NAVY, 700) + t(590, 131, "> 0.85?", 11.5, NAVY, 700)
    b += line(514, 118, 528, 118)
    b += card(610, 190, 150, 52, "Deploy", "createEndpoint", NAVY_BG, NAVY, 12.5)
    b += card(410, 190, 150, 52, "Notify", "sns:publish", "#fff", RED, 12.5)
    b += path("M630 140 L 685 186", NAVY, 1.6) + t(672, 158, "yes", 11.5, NAVY, 700)
    b += path("M560 136 L 500 186", RED, 1.6) + t(512, 158, "no", 11.5, RED, 700)
    b += t(437, 168, "$.Payload.val_auc", 11, MUTED, mono=True)
    b += t(W / 2, 276, "Retry and Catch on each task turn a fragile script into a pipeline that recovers or alerts.", 12, NAVY, 600)
    return svg(W, H, b, "A state machine runs a Glue job, a training job and an evaluation Lambda, then deploys or sends a notification depending on the score")


# ── 21. Model Monitor ──────────────────────────────────────────────────────────────────────────────────
def model_monitor():
    W, H = 780, 300
    b = heading(W, "Model Monitor: compare live inputs with the training baseline, every hour", "Violations become CloudWatch metrics you can alarm on")
    b += card(30, 84, 150, 60, "Training data", "val.csv", NAVY_BG, NAVY, 12.5)
    b += line(182, 114, 228, 114)
    b += card(232, 80, 170, 68, "Baseline job", "statistics.json\nconstraints.json", GOLD_BG, GOLD, 12)
    b += card(30, 186, 150, 60, "Endpoint", "data capture on", TEAL_BG, TEAL, 12.5)
    b += line(182, 216, 228, 216)
    b += card(232, 186, 170, 60, "S3 captured", "requests + responses", "#fff", TEAL, 12)
    b += line(404, 114, 458, 150) + line(404, 216, 458, 180)
    b += card(462, 130, 150, 70, "Monitoring job", "hourly schedule", TEAL_BG, TEAL, 12.5)
    b += line(614, 150, 650, 120) + line(614, 180, 650, 210)
    b += card(654, 90, 110, 56, "Report", "violations", "#fff", NAVY, 12)
    b += card(654, 184, 110, 56, "CloudWatch", "→ alarm → SNS", "#fff", RED, 12)
    b += t(W / 2, 280, "The baseline must use the same columns the endpoint receives — no label column.", 12, NAVY, 600)
    return svg(W, H, b, "A baseline from training data and captured endpoint traffic feed an hourly monitoring job that reports violations to CloudWatch")


DIAGRAMS = {"global-infra": global_infra, "iam": iam, "storage-classes": storage_classes, "data-lake": data_lake,
            "athena-partitions": athena_pruning, "sagemaker-flow": sagemaker_flow, "kinesis": kinesis, "mlops-loop": mlops_loop}

DIAGRAMS.update({"interfaces": interfaces, "ec2-launch": ec2_launch, "s3-keys": s3_keys, "rds-ha": rds_ha, "dynamo-keys": dynamo_keys,
                 "redshift": redshift, "glue-flow": glue_flow, "emr-nodes": emr_nodes, "lambda-s3": lambda_s3,
                 "deploy-options": deploy_options, "feature-store": feature_store, "step-functions": step_functions,
                 "model-monitor": model_monitor})

if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for name, fn in DIAGRAMS.items():
        (OUT / f"{name}.svg").write_text(fn(), encoding="utf-8")
        print("wrote", name)


# ── charts measured on the practice data (assets/data/aws/sales.csv) ───────────────────────────────────
def charts():
    import gzip
    import io
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import pandas as pd
    out = OUT.parent / "charts"
    out.mkdir(parents=True, exist_ok=True)
    src = OUT.parents[2] / "data" / "aws" / "sales.csv"
    raw = src.read_bytes()
    df = pd.read_csv(src)
    df["order_date"] = pd.to_datetime(df["order_date"])
    df["year"], df["month"] = df.order_date.dt.year, df.order_date.dt.month
    plt.rcParams.update({"font.family": ["Segoe UI", "DejaVu Sans"], "font.size": 10, "axes.spines.top": False, "axes.spines.right": False,
                         "axes.edgecolor": "#C9CED4", "axes.titleweight": "bold", "axes.titlecolor": NAVY})

    def pq(frame):
        b = io.BytesIO()
        frame.to_parquet(b, index=False, compression="snappy")
        return len(b.getvalue())
    month = df[(df.year == 2024) & (df.month == 3)]
    sizes = [("CSV, whole table", len(raw)), ("gzipped CSV", len(gzip.compress(raw))),
             ("Parquet, whole table", pq(df.drop(columns=["year", "month"]))), ("Parquet, sales column only", pq(df[["sales"]])),
             ("Partitioned Parquet:\nMarch 2024, sales column", pq(month[["sales"]]))]
    fig, ax = plt.subplots(figsize=(9.5, 4), dpi=110)
    labels, vals = zip(*sizes)
    ax.barh(labels[::-1], [v / 1024 for v in vals[::-1]], color=[TEAL, TEAL, NAVY, GOLD, "#8A9BA8"][::-1])
    for i, v in enumerate(vals[::-1]):
        ax.text(v / 1024 + 1.5, i, f"{v / 1024:,.1f} KB  ({v / vals[0]:.1%})", va="center", fontsize=9.5)
    ax.set_xlabel("bytes Athena would read (KB)")
    ax.set_xlim(0, vals[0] / 1024 * 1.25)
    ax.set_title(f"SUM(sales) for March 2024 on sales.csv ({len(df):,} rows): what each layout makes Athena scan", loc="left", fontsize=11.5)
    fig.tight_layout()
    fig.savefig(out / "athena-scan.png")
    plt.close(fig)

    vc = df.region.map(repr).value_counts()
    clean = df.region.str.strip().str.title().value_counts()
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(10.5, 4.2), dpi=110, gridspec_kw={"width_ratios": [1.6, 1]})
    a1.barh(vc.index[::-1], vc.values[::-1], color=["#B3261E" if v.strip("'") not in clean.index else TEAL for v in vc.index[::-1]])
    a1.set_title(f"region as loaded: {len(vc)} distinct values", loc="left", fontsize=11)
    a1.tick_params(axis="y", labelsize=8.5)
    a2.barh(clean.index[::-1], clean.values[::-1], color=TEAL)
    for i, v in enumerate(clean.values[::-1]):
        a2.text(v + 5, i, str(v), va="center", fontsize=9.5)
    a2.set_title("after trim + capital case: 4", loc="left", fontsize=11)
    fig.suptitle("DataBrew profile of sales.csv — why the region column needs cleaning (red = variants)", x=0.01, ha="left", color=NAVY, fontweight="bold")
    fig.tight_layout()
    fig.savefig(out / "region-cleaning.png")
    plt.close(fig)
    print("charts:", sizes)


if __name__ == "__main__" and "--charts" in __import__("sys").argv:
    charts()
