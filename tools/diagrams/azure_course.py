"""Teaching diagrams for the Azure portal course → assets/lessons/azure/diagrams/*.svg

    python tools/diagrams/azure_course.py
(Real-data charts — list prices, fairness, anomaly — come from tools/diagrams/azure_charts.py.)
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from python_course import (GOLD, GOLD_BG, INK, MUTED, NAVY, NAVY_BG, RED, TEAL, TEAL_BG,  # noqa: E402
                           box, heading, line, path, svg, t)
from powerbi_course import pill  # noqa: E402
from aws_course import card  # noqa: E402

OUT = Path(__file__).resolve().parents[2] / "assets" / "lessons" / "azure" / "diagrams"
GRID = "#C9CED4"


# 1. geography → region pair → availability zones
def global_infra():
    W, H = 800, 360
    b = heading(W, "Geography, region pair, availability zones", "Example: the India geography")
    b += box(20, 72, 760, 240, "#FBFAF7", GOLD, 12, 2, dash=True) + t(40, 96, "Geography: India — data residency boundary", 13, GOLD, 700, anchor="start")
    for i, (name, city) in enumerate([("Central India", "Pune"), ("South India", "Chennai")]):
        x = 50 + i * 380
        b += box(x, 110, 320, 180, NAVY_BG, NAVY, 10) + t(x + 160, 134, f"{name}  ({city})", 14, NAVY, 800)
        for z in range(3):
            zx = x + 14 + z * 102
            b += box(zx, 150, 90, 96, TEAL_BG, TEAL, 8) + t(zx + 45, 176, f"Zone {z + 1}", 12.5, NAVY, 700)
            b += t(zx + 45, 198, "own power,", 10.5, INK) + t(zx + 45, 214, "cooling,", 10.5, INK) + t(zx + 45, 230, "network", 10.5, INK)
        b += t(x + 160, 272, "spread VMs over zones → 99.99% SLA", 11.5, TEAL, 700)
    b += path("M372,200 L428,200", GOLD, 2.5, arrow=False) + t(400, 190, "pair", 11, GOLD, 700)
    b += t(400, 216, "GRS", 10, MUTED) + t(400, 229, "copy", 10, MUTED)
    b += t(W / 2, 338, "Zones protect against a data-centre failure; the pair protects against losing a whole region. Some newer regions have no pair.", 12, NAVY, 600)
    return svg(W, H, b, "The India geography with Central India and South India as a region pair, each region containing three availability zones")


# 2. RBAC role assignment
def rbac():
    W, H = 800, 330
    b = heading(W, "A role assignment = who + what + where", "Security principal + role definition + scope")
    parts = [("WHO", "security principal", ["user · group", "service principal", "managed identity"], GOLD_BG, GOLD),
             ("WHAT", "role definition", ["Reader · Contributor", "Storage Blob Data Reader", "AzureML Data Scientist"], TEAL_BG, TEAL),
             ("WHERE", "scope", ["management group", "subscription", "resource group · resource"], NAVY_BG, NAVY)]
    for i, (h, sub, items, bg, c) in enumerate(parts):
        x = 24 + i * 260
        b += box(x, 76, 230, 170, bg, c, 10) + t(x + 115, 102, h, 16, NAVY, 800) + t(x + 115, 122, sub, 12, MUTED)
        for j, it in enumerate(items):
            b += pill(x + 16, 136 + j * 34, 198, 28, it, "#fff", c, 11.5, weight=500, color=INK)
        if i < 2:
            b += t(x + 245, 166, "+", 24, NAVY, 700)
    b += box(24, 262, 750, 50, "#fff", GRID, 8)
    b += t(400, 283, "Roles assigned at a higher scope are inherited below it — grant the narrowest scope that works.", 12.5, NAVY, 600)
    b += t(400, 302, "Data roles (…Blob Data…) open the data; Owner/Contributor manage the resource but can't read blobs with Entra ID.", 11, MUTED)
    return svg(W, H, b, "An Azure role assignment combines a security principal, a role definition and a scope; roles are inherited down the scope hierarchy")


# 3. storage redundancy
def redundancy():
    W, H = 800, 330
    b = heading(W, "How many copies, and where?", "Storage redundancy options — each dot is one copy of your data")
    opts = [("LRS", "one data centre", [(0, 3)]), ("ZRS", "three zones, one region", [(0, 1), (1, 1), (2, 1)]),
            ("GRS", "LRS + LRS in the paired region", [(0, 3), (4, 3)]), ("GZRS", "ZRS + LRS in the paired region", [(0, 1), (1, 1), (2, 1), (4, 3)])]
    for i, (name, desc, cells) in enumerate(opts):
        y = 88 + i * 56
        b += t(40, y + 30, name, 15, NAVY, 800, anchor="start") + t(110, y + 30, desc, 11.5, INK, anchor="start")
        for slot in range(5):
            if slot == 3:
                continue
            x = 360 + slot * 82
            fill = TEAL_BG if slot < 3 else GOLD_BG
            b += box(x, y + 6, 72, 40, fill, TEAL if slot < 3 else GOLD, 6, 1.2)
            for cslot, cnt in cells:
                if cslot == slot:
                    for k in range(cnt):
                        b += f'<circle cx="{x + 18 + k * 18}" cy="{y + 26}" r="6" fill="{NAVY}"/>'
    b += t(442, 84, "primary region — zone 1 · 2 · 3", 11, TEAL, 700) + t(724, 84, "paired region", 11, GOLD, 700)
    b += t(W / 2, 318, "The secondary copy is readable only after a failover — or any time with RA-GRS / RA-GZRS.", 12, NAVY, 600)
    return svg(W, H, b, "LRS keeps three copies in one data centre, ZRS one in each of three zones, GRS and GZRS add three more in the paired region")


# 4. Cosmos DB consistency
def cosmos_consistency():
    W, H = 800, 300
    b = heading(W, "Cosmos DB consistency levels", "Stronger guarantees cost latency and RUs; weaker ones are faster and cheaper")
    lv = [("Strong", "always the latest write"), ("Bounded staleness", "at most K versions / T seconds behind"),
          ("Session", "you always read your own writes (default)"), ("Consistent prefix", "never out of order"), ("Eventual", "converges eventually")]
    for i, (n, d) in enumerate(lv):
        x = 24 + i * 152
        c = GOLD if n == "Session" else NAVY
        b += box(x, 96, 140, 110, GOLD_BG if n == "Session" else NAVY_BG, c, 10) + t(x + 70, 126, n, 13, NAVY, 800)
        words, lines, cur = d.split(), [], ""
        for w in words:
            if len(cur) + len(w) > 18:
                lines.append(cur)
                cur = w
            else:
                cur = (cur + " " + w).strip()
        lines.append(cur)
        for j, ln in enumerate(lines):
            b += t(x + 70, 152 + j * 16, ln, 11, INK)
    b += line(40, 236, 760, 236, NAVY, 2)
    b += t(40, 260, "← more consistent, higher latency, more RUs", 12, NAVY, 600, anchor="start")
    b += t(760, 260, "faster, cheaper, more available →", 12, TEAL, 600, anchor="end")
    return svg(W, H, b, "Five Cosmos DB consistency levels from Strong to Eventual, with Session as the default")


# 5. medallion lakehouse
def lakehouse():
    W, H = 800, 320
    b = heading(W, "Raw → processed → curated on ADLS Gen2", "Bronze, silver and gold zones, stored as Delta tables")
    zones = [("raw  (bronze)", "as received, never edited", "CSV · JSON · Avro", NAVY_BG, NAVY),
             ("processed  (silver)", "cleaned, typed, de-duplicated", "Delta", TEAL_BG, TEAL),
             ("curated  (gold)", "aggregated, ML-ready features", "Delta", GOLD_BG, GOLD)]
    b += card(20, 120, 130, 90, "Sources", "CRM · Event Hubs\nfiles · APIs", "#fff", GRID)
    for i, (n, d, f, bg, c) in enumerate(zones):
        x = 190 + i * 200
        b += box(x, 96, 180, 140, bg, c, 10) + t(x + 90, 124, n, 13.5, NAVY, 800)
        b += t(x + 90, 154, d, 11, INK) + pill(x + 40, 176, 100, 26, f, "#fff", c, 11, weight=500, color=INK)
        b += line(x - 38 if i == 0 else x - 18, 166, x - 2, 166)
    b += t(W / 2, 268, "ADF / Databricks jobs move data right; Azure ML, Synapse and Power BI read from gold.", 12.5, NAVY, 600)
    b += t(W / 2, 290, "Because raw is never edited, every later zone can be rebuilt when the logic changes — and Delta time travel shows past versions.", 11.5, MUTED)
    return svg(W, H, b, "Data flows from sources into raw, processed and curated zones in ADLS Gen2; curated Delta tables feed ML and BI")


# 6. ADF building blocks
def adf():
    W, H = 800, 330
    b = heading(W, "Azure Data Factory building blocks", "A trigger starts a pipeline; activities use datasets that point through linked services")
    b += card(24, 92, 140, 70, "Trigger", "schedule · window\nstorage event", GOLD_BG, GOLD)
    b += line(166, 127, 200, 127)
    b += box(204, 78, 360, 100, NAVY_BG, NAVY, 10) + t(384, 98, "Pipeline", 14, NAVY, 800)
    for i, a in enumerate(["Copy data", "Notebook", "Web (Azure ML)"]):
        b += pill(216 + i * 116, 116, 106, 34, a, "#fff", NAVY, 11.5, weight=600, color=NAVY)
        if i < 2:
            b += line(322 + i * 116, 133, 332 + i * 116, 133)
    b += card(604, 92, 172, 70, "Integration runtime", "where it runs:\nAzure · self-hosted", TEAL_BG, TEAL)
    b += line(566, 127, 602, 127)
    b += card(204, 214, 170, 70, "Dataset", "raw-data/sales/*.csv\nformat · schema", TEAL_BG, TEAL)
    b += card(394, 214, 170, 70, "Linked service", "connection to ADLS,\nSQL… (Key Vault secret)", TEAL_BG, TEAL)
    b += line(274, 152, 274, 212) + line(376, 249, 392, 249)
    b += card(604, 214, 172, 70, "Storage / DB", "the actual data", "#fff", GRID)
    b += line(566, 249, 602, 249)
    b += t(W / 2, 314, "Credentials live only in the linked service (better: Key Vault or the factory's managed identity) — never in the pipeline.", 11.5, NAVY, 600)
    return svg(W, H, b, "An ADF trigger starts a pipeline of activities that run on an integration runtime and read datasets through linked services")


# 7. stream windows
def windows():
    W, H = 800, 350
    b = heading(W, "Stream Analytics windows", "Events on a time line, and the groups each window makes")
    import random
    r = random.Random(3)
    ev = sorted(r.uniform(0, 60) for _ in range(22))
    x0, sc = 150, 10

    def axis(y):
        o = line(x0, y, x0 + 600, y, GRID, 1.2, arrow=False)
        for e in ev:
            o += f'<circle cx="{x0 + e * sc:.0f}" cy="{y}" r="4" fill="{NAVY}"/>'
        return o
    rows = [("Tumbling", "fixed, no overlap", [(0, 20), (20, 40), (40, 60)], 0),
            ("Hopping", "size 20, hop 10", [(0, 20), (10, 30), (20, 40), (30, 50), (40, 60)], 1),
            ("Sliding", "ends at each event", [(e - 20, e) for e in ev[8:12]], 2)]
    for i, (n, d, wins, k) in enumerate(rows):
        y = 104 + i * 80
        b += t(24, y - 4, n, 14, NAVY, 800, anchor="start") + t(24, y + 14, d, 11, MUTED, anchor="start")
        for j, (a, z) in enumerate(wins):
            a = max(a, 0)
            off = (j % 2) * 9 if k else 0
            b += box(x0 + a * sc, y - 22 + off - (9 if k else 0), (z - a) * sc, 14, [TEAL_BG, GOLD_BG][j % 2], [TEAL, GOLD][j % 2], 3, 1)
        b += axis(y + 14)
    b += t(x0, 336, "0 s", 11, MUTED) + t(x0 + 600, 336, "60 s", 11, MUTED)
    b += t(470, 336, "GROUP BY user_id, TumblingWindow(second, 20)", 11.5, NAVY, 600, mono=True)
    return svg(W, H, b, "Tumbling windows split time into fixed blocks, hopping windows overlap by a hop, sliding windows end at each event")


# 8. Azure ML workspace
def aml_workspace():
    W, H = 800, 340
    b = heading(W, "What lives in an Azure ML workspace", "The workspace holds the assets; companion resources hold the bytes and secrets")
    b += box(220, 74, 360, 200, NAVY_BG, NAVY, 12) + t(400, 98, "Azure ML workspace", 15, NAVY, 800)
    assets = ["Data assets", "Environments", "Compute", "Jobs (experiments)", "Models", "Endpoints"]
    for i, a in enumerate(assets):
        x, y = 236 + (i % 2) * 168, 116 + (i // 2) * 48
        b += pill(x, y, 160, 36, a, "#fff", NAVY, 12.5, weight=600, color=NAVY)
    comp = [(24, 86, "Storage account", "datasets, outputs"), (24, 190, "Key Vault", "secrets, keys"),
            (604, 86, "Application Insights", "endpoint telemetry"), (604, 190, "Container Registry", "created at first image build")]
    for x, y, n, d in comp:
        b += card(x, y, 172, 70, n, d, TEAL_BG, TEAL, 12.5)
        b += line(x + 174 if x < 400 else x - 2, y + 35, 218 if x < 400 else 582, y + 35, arrow=False, dash=True)
    b += t(W / 2, 306, "ml.azure.com (Studio), the Python SDK v2 (azure-ai-ml) and 'az ml' all work on the same workspace.", 12.5, NAVY, 600)
    return svg(W, H, b, "An Azure ML workspace holds data assets, environments, compute, jobs, models and endpoints, backed by storage, Key Vault, Application Insights and a container registry")


# 9. blue/green endpoint
def blue_green():
    W, H = 800, 320
    b = heading(W, "One endpoint, two deployments", "Shift traffic gradually; roll back by changing one number")
    b += card(24, 120, 150, 80, "Clients", "POST /score\n+ key or token", "#fff", GRID)
    b += box(214, 110, 170, 100, GOLD_BG, GOLD, 10) + t(299, 140, "churn-endpoint", 13, NAVY, 800, mono=True)
    b += t(299, 164, "HTTPS · TLS · auth", 11, INK) + t(299, 184, "traffic split", 11, INK)
    b += line(176, 160, 212, 160)
    b += card(470, 80, 200, 80, "blue  ·  v3", "90% of requests\n2 × DS3 v2", NAVY_BG, NAVY)
    b += card(470, 180, 200, 80, "green  ·  v4", "10% of requests\n1 × DS3 v2", TEAL_BG, TEAL)
    b += path("M386,150 C430,150 430,120 468,120") + path("M386,170 C430,170 430,220 468,220")
    b += t(430, 110, "90", 12, NAVY, 700) + t(430, 238, "10", 12, TEAL, 700)
    b += box(690, 110, 96, 100, "#fff", GRID, 8) + t(738, 140, "Watch", 12, NAVY, 700) + t(738, 160, "latency", 11, INK) + t(738, 176, "errors", 11, INK) + t(738, 192, "accuracy", 11, INK)
    b += t(W / 2, 296, 'endpoint.traffic = {"blue": 90, "green": 10}  →  50/50  →  {"green": 100}, then delete blue', 12.5, NAVY, 600, mono=True)
    return svg(W, H, b, "A managed online endpoint routes 90 percent of traffic to the blue deployment and 10 percent to the green one")


# 10. pipeline DAG
def aml_pipeline():
    W, H = 800, 300
    b = heading(W, "An Azure ML pipeline is a graph of components", "Each step runs as its own job; unchanged steps are reused from cache")
    steps = [("prep_data", "raw → train / val"), ("train_model", "train → model"), ("evaluate", "model + val → metrics"), ("register_if_good", "AUC ≥ 0.85 → register")]
    for i, (n, d) in enumerate(steps):
        x = 24 + i * 194
        reused = i == 0
        b += box(x, 100, 170, 84, GOLD_BG if reused else TEAL_BG, GOLD if reused else TEAL, 10)
        b += t(x + 85, 130, n, 12.5, NAVY, 800, mono=True) + t(x + 85, 154, d, 11, INK)
        if reused:
            b += t(x + 85, 174, "♻ reused (inputs unchanged)", 10, GOLD, 700)
        if i < 3:
            b += line(x + 172, 142, x + 192, 142)
    b += path("M279,186 C279,226 640,226 640,186")
    b += t(460, 244, "val data also goes straight to evaluate", 11, MUTED)
    b += t(W / 2, 278, "Inputs, outputs and parameters are typed, so Azure ML can pass data between steps on different compute.", 12, NAVY, 600)
    return svg(W, H, b, "Four pipeline components — prep, train, evaluate, register — where an unchanged step is reused from cache")


# 11. RAG with hybrid search
def rag():
    W, H = 800, 330
    b = heading(W, "RAG on Azure: retrieve, then generate", "Azure AI Search finds the passages; the chat model answers from them")
    b += card(20, 110, 140, 80, "Question", "“Why is my\nendpoint costly?”", GOLD_BG, GOLD)
    b += box(200, 76, 250, 168, NAVY_BG, NAVY, 10) + t(325, 98, "Azure AI Search", 14, NAVY, 800)
    b += pill(214, 112, 108, 32, "BM25 keywords", "#fff", NAVY, 11, weight=500, color=INK)
    b += pill(330, 112, 108, 32, "vector (HNSW)", "#fff", NAVY, 11, weight=500, color=INK)
    b += line(268, 146, 310, 168) + line(384, 146, 342, 168)
    b += pill(256, 170, 138, 30, "RRF fusion", TEAL_BG, TEAL, 11.5, weight=600, color=NAVY)
    b += pill(256, 206, 138, 30, "semantic ranker", TEAL_BG, TEAL, 11.5, weight=600, color=NAVY)
    b += line(162, 150, 198, 150)
    b += card(490, 110, 130, 80, "Top passages", "k = 3–5\nwith sources", TEAL_BG, TEAL)
    b += line(452, 150, 488, 150)
    b += card(656, 110, 130, 80, "Chat model", "answer ONLY\nfrom context", NAVY_BG, NAVY)
    b += line(622, 150, 654, 150)
    b += t(W / 2, 278, "Index time: chunk documents, embed each chunk (text-embedding-3-small), store text + vector.", 12, NAVY, 600)
    b += t(W / 2, 300, "Integrated vectorisation can do the embedding for you at index and query time.", 11.5, MUTED)
    return svg(W, H, b, "A question goes to Azure AI Search, which fuses keyword and vector results and re-ranks them; the top passages go to the chat model")


# 12. CI/CD
def cicd():
    W, H = 800, 300
    b = heading(W, "ML CI/CD with GitHub Actions", "Every merge to main runs the same gated path to production")
    st = [("push / PR", "", "#fff", GRID), ("CI", "tests · lint", NAVY_BG, NAVY), ("Train", "Azure ML pipeline", TEAL_BG, TEAL),
          ("Staging", "deploy + tests", TEAL_BG, TEAL), ("Approval", "required reviewer", GOLD_BG, GOLD), ("Production", "blue/green", NAVY_BG, NAVY)]
    for i, (n, d, bg, c) in enumerate(st):
        x = 16 + i * 130
        b += card(x, 100, 116, 76, n, d, bg, c, 13)
        if i < 5:
            b += line(x + 118, 138, x + 128, 138)
    b += box(150, 206, 500, 50, "#fff", GRID, 8)
    b += t(400, 227, "azure/login with OpenID Connect — a federated credential, no stored secret", 12, NAVY, 600)
    b += t(400, 246, "the approval gate = a GitHub environment with required reviewers", 11, MUTED)
    return svg(W, H, b, "A GitHub Actions path from push through CI, training, staging and an approval gate to production")


# 13. capstone architecture
def capstone():
    W, H = 800, 380
    b = heading(W, "Capstone architecture", "Customer churn prediction, end to end on Azure")
    cols = [("Ingest", [("Azure SQL (CRM)", NAVY_BG, NAVY), ("Event Hubs|+ Capture", NAVY_BG, NAVY), ("Data Factory", NAVY_BG, NAVY)]),
            ("Store / process", [("ADLS Gen2|raw · processed · curated", TEAL_BG, TEAL), ("Databricks|Delta features", TEAL_BG, TEAL)]),
            ("ML", [("Azure ML pipeline", GOLD_BG, GOLD), ("Model registry", GOLD_BG, GOLD)]),
            ("Serve", [("Managed online|endpoint", NAVY_BG, NAVY), ("App Insights", NAVY_BG, NAVY)])]
    for i, (h, items) in enumerate(cols):
        x = 16 + i * 196
        b += t(x + 88, 84, h, 13, MUTED, 700)
        for j, (n, bg, c) in enumerate(items):
            y = 98 + j * 66
            b += box(x, y, 176, 52, bg, c, 8)
            l1, _, l2 = n.partition("|")
            b += t(x + 88, y + (24 if l2 else 31), l1, 12, NAVY, 700) + (t(x + 88, y + 41, l2, 11, INK) if l2 else "")
        if i < 3:
            b += line(x + 178, 150, x + 194, 150)
    b += box(16, 312, 372, 44, "#fff", GRID, 8) + t(202, 339, "Purview: catalogue, PII scans, pipeline lineage", 12, NAVY, 600)
    b += box(412, 312, 372, 44, "#fff", GRID, 8) + t(598, 339, "Azure Monitor: alerts · budget $300/month at 80%", 12, NAVY, 600)
    return svg(W, H, b, "Capstone: CRM and clickstream data ingested by Data Factory and Event Hubs into ADLS, features in Databricks, training in Azure ML, serving on a managed endpoint, governed by Purview and Azure Monitor")


DIAGRAMS = {"global-infra": global_infra, "rbac": rbac, "redundancy": redundancy, "cosmos-consistency": cosmos_consistency,
            "lakehouse": lakehouse, "adf": adf, "stream-windows": windows, "aml-workspace": aml_workspace, "blue-green": blue_green,
            "aml-pipeline": aml_pipeline, "rag-search": rag, "cicd": cicd, "capstone": capstone}

if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for name, fn in DIAGRAMS.items():
        (OUT / f"{name}.svg").write_text(fn(), encoding="utf-8")
        print("wrote", name)
