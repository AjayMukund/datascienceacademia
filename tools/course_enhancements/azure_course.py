"""Azure for Data Science — portal course enhancement (Nov 2026 review).

    python tools/course_enhancements/azure_course.py

Idempotent. Writes:
  content/lessons/azure-content.js   diagrams, real-data charts, common-mistake boxes, "Go deeper" links
  admin/seed-azure-course.html       lesson titles + a note that the quizzes now come from SQL
  docs/private/sql/azure-course.sql  2 lesson titles + 60 quiz questions with explanations, for the owner to paste
Azure code needs an Azure subscription, so there are no Colab notebooks. The code was syntax-checked, every SDK call
that was in doubt was checked against the installed SDKs (azure-ai-ml 1.35, mldesigner, azure-search-documents 12.1,
azure-mgmt-datafactory 10, azure-cosmos 4.17, openai, azure-purview-datamap), facts against Microsoft Learn, and
prices against the Azure Retail Prices API (tools/diagrams/azure_charts.py).
"""
from __future__ import annotations

import json
import random
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lessonkit import ROOT, LessonFile, shuffled_quiz, sql_text  # noqa: E402

FILE = "azure-content.js"
COURSE = "Azure for Data Science"
PREFIX = "azure"
D = "assets/lessons/azure/diagrams/"
C = "assets/lessons/azure/charts/"
# the content file already carries the current names; the database and seed page still have the old ones
LESSON_TITLES = {"azure-w5-l1": "Azure AI Services — The Foundry Tools Portfolio",
                 "azure-w5-l2": "Azure OpenAI — GPT, Embeddings & Image Models on Azure"}

# (lesson, src, alt, caption, position) — position = section index to insert after, or "ex" (just before the exercise).
# Within a lesson list later positions first.
FIGURES = [
    ("azure-w1-l1", C + "vm-pricing.webp", "Hourly price of a D4s v5 and an NC24ads A100 v4 VM in Central India: pay-as-you-go, 1-year and 3-year reservation, and Spot",
     "Real list prices from the Azure Retail Prices API: reservations save about 35–60%, Spot about 82% — but Spot VMs can be evicted.", 1),
    ("azure-w1-l1", D + "global-infra.svg", "The India geography with Central India and South India as a region pair, each with three availability zones",
     "Zones protect against losing a data centre; the region pair protects against losing a region.", 0),
    ("azure-w1-l3", D + "rbac.svg", "A role assignment combines a security principal, a role definition and a scope",
     "Who + what + where. Grant the narrowest scope that does the job.", 0),
    ("azure-w1-l4", C + "vm-monthly.webp", "Monthly cost of five VM sizes left running 730 hours, from $74 for a D2s v5 to $3,754 for an NC24ads A100 v4",
     "Central India pay-as-you-go list prices (Nov 2026). Deallocate — don't just shut down from inside the OS.", 1),
    ("azure-w1-l5", D + "redundancy.svg", "LRS, ZRS, GRS and GZRS shown as copies of data across zones and a paired region",
     "More copies in more places means more resilience — and a higher price per GB.", 1),
    ("azure-w2-l1", C + "blob-tiers.webp", "Cost of storing 1 TB for a month and of reading it back once in the Hot, Cool, Cold and Archive tiers",
     "Archive is a tenth of Hot to keep but far dearer to read. Central India LRS list prices, Nov 2026.", 0),
    ("azure-w2-l3", D + "cosmos-consistency.svg", "Five Cosmos DB consistency levels from Strong to Eventual, Session in the middle as the default",
     "Session is the default and the right choice for most apps.", 0),
    ("azure-w2-l5", D + "lakehouse.svg", "Data flows from sources into raw, processed and curated zones on ADLS Gen2",
     "Never edit raw; rebuild everything downstream from it.", 0),
    ("azure-w3-l1", D + "adf.svg", "Trigger, pipeline, activities, datasets, linked services and integration runtime in Azure Data Factory",
     "Six words to learn — every ADF screen is built from them.", 0),
    ("azure-w3-l3", D + "stream-windows.svg", "Tumbling, hopping and sliding windows drawn over the same stream of events",
     "Tumbling for reports, hopping for rolling totals, sliding for alerts.", 1),
    ("azure-w4-l1", D + "aml-workspace.svg", "An Azure ML workspace with its assets and companion resources",
     "The workspace organises; storage, Key Vault and the registry hold the bytes and secrets.", 0),
    ("azure-w4-l4", D + "blue-green.svg", "A managed online endpoint sending 90% of traffic to deployment blue and 10% to green",
     "Roll out gradually; roll back by changing one number.", 1),
    ("azure-w4-l5", D + "aml-pipeline.svg", "A four-step Azure ML pipeline with the first step reused from cache",
     "Change the evaluation step and rerun: unchanged steps are reused.", 1),
    ("azure-w5-l3", D + "rag-search.svg", "A question goes through Azure AI Search keyword and vector retrieval, fusion and the semantic ranker, then to the chat model",
     "Retrieval quality decides answer quality.", 0),
    ("azure-w5-l4", C + "anomaly-zscore.webp", "An 11-day series with a spike of 50 on 9 January circled as an anomaly, and the mean ± 3 standard deviations band",
     "The rolling z-score from the code above — z = 35 on 2026-01-09.", "ex"),
    ("azure-w5-l5", C + "fairness-by-group.webp", "Accuracy, false positive rate and selection rate for age groups 18-30, 31-50 and 50+",
     "From the exercise's model (fairlearn): the 50+ group gets accuracy 0.64 and a false positive rate of 0.25.", "ex"),
    ("azure-w6-l1", D + "cicd.svg", "Push, CI, train, staging, approval and production stages of a GitHub Actions ML workflow",
     "OpenID Connect for the login, a GitHub environment for the approval gate.", 0),
    ("azure-w6-l4", C + "capstone-cost.webp", "Monthly cost of the capstone: the managed endpoint $247 (93%), Databricks $13, training $3, storage $2",
     "Real list prices: the always-on endpoint is almost the whole bill.", 0),
    ("azure-w6-l5", C + "capstone-cost.webp", "Monthly cost of the capstone by component, dominated by the always-on endpoint",
     "The Phase 4 estimate, computed from Central India list prices (Nov 2026).", "ex"),
    ("azure-w6-l5", D + "capstone.svg", "Capstone architecture from ingestion through storage, ML and serving, with Purview and Azure Monitor",
     "Every service from the course, in one system.", 0),
]
ASCII_CAPSTONE = re.compile(r"\n<h3>Architecture</h3>\n<pre>\n\[Sources\].*?</pre>", re.S)

# ── Common mistakes ─────────────────────────────────────────────────────────────────────────────────────────
M = lambda title, wrong, right, why: {"title": title, "wrong": wrong, "right": right, "why": why}
MISTAKES = {
    "azure-w1-l2": ("text", [M("A comment after a line-continuation backslash",
                               "az vm create \\\n  --size Standard_D4s_v5 \\   # 4 vCPUs\n  --name dsa-dev-vm",
                               "# Standard_D4s_v5 = 4 vCPUs\naz vm create \\\n  --size Standard_D4s_v5 \\\n  --name dsa-dev-vm",
                               "The backslash must be the last character on the line. With a comment after it, the command ends early and the next line runs as a separate (broken) command.")]),
    "azure-w1-l3": ("python", [M("Blob SDK pointed at the dfs endpoint",
                                 'BlobServiceClient("https://acct.dfs.core.windows.net", credential)',
                                 'BlobServiceClient("https://acct.blob.core.windows.net", credential)\n# or: DataLakeServiceClient("https://acct.dfs.core.windows.net", credential)',
                                 "Each SDK talks to its own endpoint. The data is the same; the client must match the URL.")]),
    "azure-w1-l4": ("text", [M("Shutting down from inside the VM",
                               "ssh azureuser@vm 'sudo shutdown now'   # state: Stopped — still billed",
                               "az vm deallocate --name dsa-dev-vm --resource-group dsa-ml-rg   # Stopped (deallocated)",
                               "Only deallocation releases the hardware. An NC24ads A100 v4 'stopped' from inside keeps costing $5.14 an hour.")]),
    "azure-w1-l5": ("text", [M("Expecting to read the GRS copy",
                               "--sku Standard_GRS   # 'we can read from the secondary if East US is slow'",
                               "--sku Standard_RAGRS   # read-access to the secondary at any time",
                               "With plain GRS the secondary is only reachable after a failover.")]),
    "azure-w2-l1": ("python", [M("Account-key SAS for sharing",
                                 "generate_blob_sas(..., account_key=ACCOUNT_KEY, expiry=now + timedelta(days=365))",
                                 "key = bsc.get_user_delegation_key(now, now + timedelta(hours=24))\ngenerate_blob_sas(..., user_delegation_key=key, expiry=now + timedelta(hours=24))",
                                 "An account-key SAS can only be revoked by rotating the key. A user delegation SAS is tied to an Entra identity and lasts at most 7 days.")]),
    "azure-w2-l2": ("python", [M("Single Server user name on Flexible Server",
                                 'psycopg2.connect(host="dsa-postgres.postgres.database.azure.com", user="pgadmin@dsa-postgres", ...)',
                                 'psycopg2.connect(host="dsa-postgres.postgres.database.azure.com", user="pgadmin", sslmode="require", ...)',
                                 "The user@server form belonged to the retired Single Server. Flexible Server takes the plain user name.")]),
    "azure-w2-l3": ("python", [M("Creating containers with Entra ID credentials",
                                 'client = CosmosClient(ENDPOINT, DefaultAzureCredential())\nclient.create_database_if_not_exists("mldb")   # 403 Forbidden',
                                 '# create once with the CLI / portal / Bicep (control plane):\n#   az cosmosdb sql database create -a dsa-cosmos -g dsa-ml-rg -n mldb\ndb = client.get_database_client("mldb")',
                                 "Entra ID data-plane roles read and write items. Creating databases and containers needs control-plane access.")]),
    "azure-w2-l4": ("python", [M("Reading the training AUC as the test AUC",
                                 'model = rf.fit(train)\nprint("Test AUC:", model.summary.areaUnderROC)',
                                 'auc = BinaryClassificationEvaluator(labelCol="label").evaluate(model.transform(test))',
                                 "A Spark ML model's summary describes the data it was fitted on.")]),
    "azure-w2-l5": ("python", [M("Spark with an https:// URL",
                                 'spark.read.parquet("https://acct.blob.core.windows.net/processed/sales/")',
                                 'spark.read.parquet("abfss://processed@acct.dfs.core.windows.net/sales/")',
                                 "Spark's Azure storage driver understands abfss:// (ADLS Gen2) and wasbs:// paths, not web URLs.")]),
    "azure-w3-l1": ("python", [M("Trigger created but never started",
                                 'adf_client.triggers.create_or_update(rg, factory, "DailyIngestTrigger", trigger)\n# … the pipeline never runs',
                                 'adf_client.triggers.create_or_update(rg, factory, "DailyIngestTrigger", trigger)\nadf_client.triggers.begin_start(rg, factory, "DailyIngestTrigger").result()',
                                 "Data Factory triggers are created in the Stopped state.")]),
    "azure-w3-l2": ("python", [M("Summing window results after a groupBy",
                                 '.withColumn("cnt_30d", count("order_id").over(window_30d))\n.groupBy("customer_id").agg(sum("cnt_30d"))   # counts each order many times',
                                 'recent = orders.filter(col("order_date") >= date_sub(current_date(), 30))\nrecent.groupBy("customer_id").agg(count("order_id"))',
                                 "Each row's window already holds up to 30 days of orders; adding those up multiplies the count. Filter first, then aggregate once.")]),
    "azure-w3-l4": ("text", [M("New apps on the legacy Consumption plan",
                               "az functionapp create --consumption-plan-location centralindia --runtime python ...",
                               "az functionapp create --flexconsumption-location centralindia --runtime python --runtime-version 3.12 ...",
                               "The Linux Consumption plan gets no new features or Python versions and is being retired; Flex Consumption is its replacement.")]),
    "azure-w4-l2": ("python", [M("Giving AutoML a plain file",
                                 'automl.classification(training_data=Input(type=AssetTypes.URI_FILE, path="azureml:churn-csv:1"), ...)',
                                 'automl.classification(training_data=Input(type=AssetTypes.MLTABLE, path="azureml:churn-mltable:1"), ...)\njob.set_limits(timeout_minutes=60, max_trials=20)',
                                 "AutoML in SDK v2 reads tabular data as an MLTable. Time and trial limits go in set_limits(), not in classification().")]),
    "azure-w4-l3": ("python", [M("No azureml-mlflow in the environment",
                                 "# conda.yml\n#   - mlflow\n# metrics never appear in Studio",
                                 "# conda.yml\n#   - mlflow\n#   - azureml-mlflow",
                                 "azureml-mlflow is the plug-in that sends MLflow's logging to the Azure ML workspace.")]),
    "azure-w4-l4": ("python", [M("Passing a JSON string to invoke()",
                                 'ml_client.online_endpoints.invoke("churn-endpoint", request_body=\'{"input_data": …}\')',
                                 'json.dump(request, open("request.json", "w"))\nml_client.online_endpoints.invoke("churn-endpoint", request_file="request.json")',
                                 "invoke() takes a request_file. For a plain HTTP call use the scoring URI and key with requests.post.")]),
    "azure-w4-l5": ("python", [M("Looking for command_component in azure.ai.ml",
                                 "from azure.ai.ml import command_component   # ImportError",
                                 "from mldesigner import command_component, Input, Output   # pip install mldesigner",
                                 "The decorator ships in the separate mldesigner package; inputs and outputs are declared with type annotations.")]),
    "azure-w5-l2": ("python", [M("Old client, old API version, fixed model name",
                                 'AzureOpenAI(azure_endpoint=EP, api_key=KEY, api_version="2024-02-01")\nclient.chat.completions.create(model="gpt-4o", temperature=0.3, ...)',
                                 'OpenAI(base_url=EP + "openai/v1/", api_key=KEY)\nclient.chat.completions.create(model="my-deployment", ...)',
                                 "model= is your deployment name. The v1 API needs no api_version; reasoning models reject temperature.")]),
    "azure-w5-l3": ("python", [M("Positional arguments to index field classes",
                                 'SimpleField("id", SearchFieldDataType.String, key=True)   # TypeError',
                                 'SimpleField(name="id", type=SearchFieldDataType.String, key=True)',
                                 "SimpleField, HnswAlgorithmConfiguration and VectorSearchProfile take keyword arguments only.")]),
    "azure-w6-l1": ("text", [M("A long-lived client secret in GitHub",
                               "az ad sp create-for-rbac --role Contributor --json-auth > azure_credentials.json   # secret in a repo setting",
                               "az ad app federated-credential create --id $APP_ID --parameters …   # azure/login with client-id, tenant-id, subscription-id",
                               "OpenID Connect gives the workflow a short-lived token; there is nothing to leak or rotate.")]),
    "azure-w6-l2": ("text", [M("Alerting on a metric that doesn't exist",
                               '--condition "avg ModelLatency > 500"',
                               '--condition "avg RequestLatency_P99 > 500"',
                               "Managed online endpoints emit RequestLatency (and _P50…_P99) and RequestsPerMinute; check the metrics reference for exact names.")]),
    "azure-w6-l4": ("python", [M("A cluster that never scales to zero",
                                 'AmlCompute(name="gpu-cluster", size="Standard_NC4as_T4_v3", min_instances=1, max_instances=2)',
                                 'AmlCompute(name="gpu-cluster", size="Standard_NC4as_T4_v3", min_instances=0, max_instances=2,\n           idle_time_before_scale_down=600)',
                                 "With min_instances=1 one node bills around the clock — $423 a month for a T4 node in Central India.")]),
}

# ── Go deeper ───────────────────────────────────────────────────────────────────────────────────────────────
R = lambda title, url, kind, note=None: {k: v for k, v in {"title": title, "url": url, "kind": kind, "note": note}.items() if v}
L = "https://learn.microsoft.com/en-us/"
AML = L + "azure/machine-learning/"
RESOURCES = {
    "azure-w1-l1": [R("Azure region pairs and nonpaired regions", L + "azure/reliability/regions-paired", "Docs"),
                    R("What are availability zones?", L + "azure/reliability/availability-zones-overview", "Docs"),
                    R("Azure Retail Prices API", L + "rest/api/cost-management/retail-prices/azure-retail-prices", "Docs", "the public price list behind this course's charts")],
    "azure-w1-l2": [R("Install the Azure CLI", L + "cli/azure/install-azure-cli", "Docs"),
                    R("Credential chains in the Azure Identity library for Python", L + "azure/developer/python/sdk/authentication/credential-chains", "Docs", "what DefaultAzureCredential tries, in order")],
    "azure-w1-l3": [R("What is Azure role-based access control?", L + "azure/role-based-access-control/overview", "Docs"),
                    R("Managed identities for Azure resources", L + "entra/identity/managed-identities-azure-resources/overview", "Docs")],
    "azure-w1-l4": [R("Data Science Virtual Machine overview", AML + "data-science-virtual-machine/overview", "Docs"),
                    R("States and billing of Azure VMs", L + "azure/virtual-machines/states-billing", "Docs", "stopped vs deallocated")],
    "azure-w1-l5": [R("Introduction to Azure Blob Storage", L + "azure/storage/blobs/storage-blobs-introduction", "Docs"),
                    R("Azure Storage redundancy", L + "azure/storage/common/storage-redundancy", "Docs")],
    "azure-w2-l1": [R("Access tiers for blob data", L + "azure/storage/blobs/access-tiers-overview", "Docs"),
                    R("Create a user delegation SAS (Python)", L + "azure/storage/blobs/storage-blob-user-delegation-sas-create-python", "Docs"),
                    R("Lifecycle management policies", L + "azure/storage/blobs/lifecycle-management-overview", "Docs")],
    "azure-w2-l2": [R("Azure SQL Database serverless", L + "azure/azure-sql/database/serverless-tier-overview", "Docs"),
                    R("Connect to PostgreSQL Flexible Server with Python", L + "azure/postgresql/connectivity/connect-python", "Docs"),
                    R("Use pgvector on Azure Database for PostgreSQL", L + "azure/postgresql/extensions/how-to-use-pgvector", "Docs")],
    "azure-w2-l3": [R("Consistency levels in Azure Cosmos DB", L + "azure/cosmos-db/consistency-levels", "Docs"),
                    R("Connect with role-based access control and Microsoft Entra ID", L + "azure/cosmos-db/how-to-connect-role-based-access-control", "Docs", "data plane vs control plane")],
    "azure-w2-l4": [R("What is Azure Synapse Analytics?", L + "azure/synapse-analytics/overview-what-is", "Docs"),
                    R("Serverless SQL pool: query files with OPENROWSET", L + "azure/synapse-analytics/sql/develop-openrowset", "Docs")],
    "azure-w2-l5": [R("Introduction to Azure Data Lake Storage", L + "azure/storage/blobs/data-lake-storage-introduction", "Docs"),
                    R("What is Delta Lake? (Azure Databricks)", L + "azure/databricks/delta/", "Docs")],
    "azure-w3-l1": [R("What is Azure Data Factory?", L + "azure/data-factory/introduction", "Docs"),
                    R("Quickstart: create a data factory with Python", L + "azure/data-factory/quickstart-create-data-factory-python", "Tutorial")],
    "azure-w3-l2": [R("Azure Databricks documentation", L + "azure/databricks/", "Docs"),
                    R("Lakeflow Spark Declarative Pipelines", L + "azure/databricks/ldp/", "Docs", "formerly Delta Live Tables"),
                    R("Databricks Git folders", L + "azure/databricks/repos/", "Docs")],
    "azure-w3-l3": [R("Stream Analytics windowing functions", L + "azure/stream-analytics/stream-analytics-window-functions", "Docs"),
                    R("Azure Event Hubs overview", L + "azure/event-hubs/event-hubs-about", "Docs")],
    "azure-w3-l4": [R("Flex Consumption plan", L + "azure/azure-functions/flex-consumption-plan", "Docs"),
                    R("Blob storage trigger for Azure Functions", L + "azure/azure-functions/functions-bindings-storage-blob-trigger", "Docs", "polling vs Event Grid")],
    "azure-w3-l5": [R("HDInsight 5.x component versions", L + "azure/hdinsight/hdinsight-5x-component-versioning", "Docs"),
                    R("Submit Spark jobs with Apache Livy", L + "azure/hdinsight/spark/apache-spark-livy-rest-interface", "Docs")],
    "azure-w4-l1": [R("What is an Azure Machine Learning workspace?", AML + "concept-workspace", "Docs"),
                    R("Datastores", AML + "concept-data", "Docs", "identity-based access")],
    "azure-w4-l2": [R("Set up AutoML training with the Python SDK v2", AML + "how-to-configure-auto-train", "Docs", "MLTable input, limits"),
                    R("Working with tables (MLTable)", AML + "how-to-mltable", "Docs")],
    "azure-w4-l3": [R("Create a compute cluster", AML + "how-to-create-attach-compute-cluster", "Docs"),
                    R("Manage environments", AML + "how-to-manage-environments-v2", "Docs"),
                    R("Track experiments with MLflow", AML + "how-to-use-mlflow-cli-runs", "Docs")],
    "azure-w4-l4": [R("Deploy MLflow models to online endpoints", AML + "how-to-deploy-mlflow-models-online-endpoints", "Docs"),
                    R("Safe rollout for online endpoints", AML + "how-to-safely-rollout-online-endpoints", "Docs", "blue/green traffic")],
    "azure-w4-l5": [R("Create and run pipelines with components (Python SDK)", AML + "how-to-create-component-pipeline-python", "Docs")],
    "azure-w5-l1": [R("Create a Microsoft Foundry resource", L + "azure/ai-services/multi-service-resource", "Docs"),
                    R("What is Azure AI Language?", L + "azure/ai-services/language-service/overview", "Docs")],
    "azure-w5-l2": [R("Azure OpenAI v1 API and versioning", L + "azure/foundry/openai/api-version-lifecycle", "Docs", "OpenAI client with base_url"),
                    R("Model deprecations and retirements", L + "azure/foundry/openai/concepts/model-retirements", "Docs")],
    "azure-w5-l3": [R("Hybrid search", L + "azure/search/hybrid-search-overview", "Docs"),
                    R("Integrated vectorisation", L + "azure/search/vector-search-integrated-vectorization", "Docs"),
                    R("Semantic ranking", L + "azure/search/semantic-search-overview", "Docs")],
    "azure-w5-l4": [R("Document Intelligence models", L + "azure/ai-services/document-intelligence/model-overview", "Docs"),
                    R("Content Understanding", L + "azure/ai-services/content-understanding/overview", "Docs")],
    "azure-w5-l5": [R("Responsible AI dashboard", AML + "concept-responsible-ai-dashboard", "Docs"),
                    R("Responsible AI scorecard", AML + "concept-responsible-ai-scorecard", "Docs"),
                    R("Fairlearn user guide", "https://fairlearn.org/main/user_guide/index.html", "Docs")],
    "azure-w6-l1": [R("Use GitHub Actions with Azure ML", AML + "how-to-github-actions-machine-learning", "Docs"),
                    R("Authenticate to Azure from GitHub Actions by OpenID Connect", L + "azure/developer/github/connect-from-azure-openid-connect", "Docs"),
                    R("MLOps maturity model", L + "azure/architecture/ai-ml/guide/mlops-maturity-model", "Docs")],
    "azure-w6-l2": [R("Monitor online endpoints", AML + "how-to-monitor-online-endpoints", "Docs"),
                    R("Azure ML monitoring data reference", AML + "monitor-azure-machine-learning-reference", "Docs", "exact metric names"),
                    R("Enable Azure Monitor OpenTelemetry", L + "azure/azure-monitor/app/opentelemetry-enable", "Docs")],
    "azure-w6-l3": [R("Microsoft Purview overview", L + "purview/purview", "Docs"),
                    R("Data Map: Discovery – Query (REST)", L + "rest/api/purview/datamapdataplane/discovery/query", "Docs")],
    "azure-w6-l4": [R("Plan to manage costs for Azure Machine Learning", AML + "concept-plan-manage-cost", "Docs"),
                    R("Use low-priority VMs", AML + "how-to-use-low-priority-batch", "Docs"),
                    R("Create budgets", L + "azure/cost-management-billing/costs/tutorial-acm-create-budgets", "Tutorial")],
    "azure-w6-l5": [R("Model monitoring in Azure ML", AML + "concept-model-monitoring", "Docs"),
                    R("Azure Architecture Center: MLOps", L + "azure/architecture/ai-ml/guide/machine-learning-operations-v2", "Docs")],
}

# ── Quizzes ─────────────────────────────────────────────────────────────────────────────────────────────────
Q = lambda q, right, wrong, why, code=None: {"q": q, "right": right, "wrong": wrong, "why": why, "code": code}
QUIZZES = {
    1: [
        Q("What does deploying VMs across availability zones protect against?", "Losing one data centre in a region", ["Losing the whole region", "Accidental deletion of a VM", "A bad software release"],
          "Zones are separate data centres with their own power, cooling and network inside one region."),
        Q("Which statement about region pairs is true today?", "Many regions are paired, but some newer regions have no pair", ["Every region is paired", "Pairs are always in different countries", "Pairs replicate all data automatically"],
          "Central India pairs with South India; some new regions rely on zones instead of a pair."),
        Q("A role assignment is made of…", "A security principal, a role definition and a scope", ["A user, a password and a resource", "A subscription, a tenant and a key", "A group, a policy and a region"],
          "Who + what + where; roles assigned higher up are inherited below."),
        Q("Which role lets a data scientist run jobs but not create compute?", "AzureML Data Scientist", ["Owner", "AzureML Compute Operator", "Storage Blob Data Reader"],
          "It allows everything in the workspace except creating/deleting compute and changing the workspace."),
        Q("Your code uses DefaultAzureCredential. On your laptop, which credential usually succeeds?", "Your Azure CLI login", ["A managed identity", "The storage account key", "A hard-coded password"],
          "Environment variables and managed identity aren't there locally, so the chain reaches the Azure CLI (or VS Code) sign-in."),
        Q("What stops a VM's compute charges?", "Deallocating it (az vm deallocate or the portal's Stop)", ["Shutting down from inside the OS", "Closing the SSH session", "Removing its public IP"],
          "A VM shut down from inside the OS is 'Stopped' but still allocated — and still billed."),
        Q("A Spot VM is…", "Spare capacity at a large discount that can be evicted", ["A reserved VM for 3 years", "A VM with a GPU", "A VM that never restarts"],
          "In Central India a D4s v5 Spot price was about 82% below pay-as-you-go (Nov 2026)."),
        Q("Which redundancy keeps copies in three availability zones of one region?", "ZRS", ["LRS", "GRS", "RA-GRS"],
          "LRS = one data centre; GRS adds a paired region; ZRS spreads across zones."),
        Q("When can you read the secondary copy of GRS data?", "Only after a failover (or any time with RA-GRS)", ["Any time", "Never", "Only from the portal"],
          "Read access to the secondary is the RA- variant."),
        Q("What is wrong with this command?", "The backslash isn't the last character, so the command ends at that line",
          ["--size needs quotes", "az vm create has no --size flag", "Comments are not allowed in bash"],
          "Move the comment to its own line.", "az vm create \\\n  --size Standard_D4s_v5 \\   # 4 vCPUs\n  --name dsa-dev-vm"),
    ],
    2: [
        Q("Which blob tier is cheapest to store but must be rehydrated before reading?", "Archive", ["Cold", "Cool", "Hot"],
          "Rehydration takes up to 15 hours at standard priority."),
        Q("Moving a blob to Cool after 10 days and deleting it on day 20 means…", "You pay an early-deletion charge for the rest of Cool's 30-day minimum", ["Nothing extra", "The deletion fails", "It moves to Archive instead"],
          "Cool has a 30-day minimum, Cold 90 and Archive 180."),
        Q("Why prefer a user delegation SAS?", "It is signed with an Entra ID key and lasts at most 7 days", ["It never expires", "It needs no permissions", "It works without HTTPS"],
          "An account-key SAS can only be revoked by rotating the account key."),
        Q("Which Azure SQL option pauses itself when idle?", "Serverless (General Purpose auto-pause from 15 minutes)", ["Hyperscale provisioned", "Business Critical", "Elastic pool"],
          "You pay only storage while paused."),
        Q("Connecting to PostgreSQL Flexible Server, the user name is…", "Plain, e.g. pgadmin", ["pgadmin@servername", "The Entra tenant ID", "postgres@azure"],
          "user@server was the retired Single Server format."),
        Q("How many APIs can one Cosmos DB account use?", "One — chosen when the account is created", ["All five at once", "Two", "Any, switchable at runtime"],
          "NoSQL, MongoDB, Cassandra, Gremlin and Table each need their own account."),
        Q("Which consistency level is the default and lets you read your own writes?", "Session", ["Strong", "Eventual", "Consistent prefix"],
          "It is the usual choice; Strong costs more latency and RUs."),
        Q("With DefaultAzureCredential, create_database_if_not_exists() fails with 403. Why?", "Creating databases is a control-plane action, not allowed by data-plane roles", ["The SDK is outdated", "Serverless accounts have no databases", "The partition key is missing"],
          "Create databases and containers with the CLI, portal or Bicep."),
        Q("A Synapse dedicated SQL pool spreads each table over…", "60 distributions", ["3 availability zones", "One node per table", "As many files as rows"],
          "Each query becomes 60 smaller parallel queries."),
        Q("Spark should read ADLS Gen2 data with which path?", "abfss://container@account.dfs.core.windows.net/path", ["https://account.blob.core.windows.net/container/path", "C:\\data\\path", "s3://container/path"],
          "abfss is the ADLS Gen2 driver; Spark doesn't read https URLs."),
    ],
    3: [
        Q("In Data Factory, where do connection details live?", "In a linked service (ideally pointing to Key Vault or a managed identity)", ["In each activity", "In the trigger", "In the pipeline JSON as plain text"],
          "Datasets and activities refer to the linked service by name."),
        Q("You created a schedule trigger but the pipeline never runs. Likely cause?", "Triggers are created stopped — it was never started", ["Pipelines can't be scheduled", "The factory has no region", "Datasets need a trigger each"],
          "Start it with triggers.begin_start(...) or Publish/Start in ADF Studio."),
        Q("Which Event Hubs CLI option sets how long events are kept?", "--retention-time (hours)", ["--message-retention", "--ttl-days", "--keep"],
          "Standard tier keeps events for up to 7 days."),
        Q("A tumbling window of 5 minutes…", "Splits time into fixed, non-overlapping 5-minute blocks", ["Overlaps every minute", "Fires on every event", "Has no end"],
          "Hopping windows overlap; sliding windows end at events."),
        Q("Which Stream Analytics window suits '10-minute revenue, updated every minute'?", "HoppingWindow(minute, 10, 1)", ["TumblingWindow(minute, 10)", "SlidingWindow(minute, 1)", "SessionWindow(minute, 10)"],
          "Size 10, hop 1."),
        Q("Which Functions plan should new event-driven Python apps use?", "Flex Consumption", ["Linux Consumption (legacy)", "A dedicated VM", "HDInsight"],
          "The Linux Consumption plan gets no new language versions and is being retired."),
        Q("Why can a blob-triggered function start minutes after the upload?", "The default trigger polls the container; Event Grid triggers are near-instant", ["Blob writes are queued for 10 minutes", "Functions sleep for 5 minutes", "Parquet files are scanned first"],
          "Use source=EventGrid with an Event Grid subscription for low latency."),
        Q("What did Delta Live Tables become?", "Lakeflow Spark Declarative Pipelines", ["Unity Catalog", "Databricks Git folders", "Photon"],
          "Same declarative idea, new name."),
        Q("What is wrong with this feature code?", "Each row's window already covers 30 days, so summing after groupBy over-counts",
          ["count() can't be used with windows", "groupBy must come first in Spark", "Nothing"],
          "Filter to the last 30 days, then aggregate once per customer.",
          '.withColumn("cnt_30d", count("order_id").over(window_30d))\n.groupBy("customer_id").agg(sum("cnt_30d"))'),
        Q("HDInsight compared with Databricks: which is true?", "HDInsight bills every node until you delete the cluster — there is no pause", ["HDInsight scales to zero workers", "HDInsight includes Storm in 5.1", "HDInsight on AKS is the newest option"],
          "HDInsight on AKS was retired in January 2025; 5.1 has no Storm."),
    ],
    4: [
        Q("Which companion resource is created only when the first custom image is built?", "Azure Container Registry", ["Storage account", "Key Vault", "Application Insights"],
          "Storage, Key Vault and App Insights come with the workspace."),
        Q("A compute cluster with min_instances=0…", "Has no idle cost; nodes start when a job is queued", ["Can't run jobs", "Bills one node always", "Uses Spot VMs only"],
          "Jobs wait a few minutes for nodes to start — a fair trade for zero idle cost."),
        Q("tier='low_priority' on a cluster means…", "Spot-priced nodes that can be preempted", ["Jobs run last in the queue", "A cheaper storage tier", "Lower GPU memory"],
          "Azure ML requeues preempted jobs; checkpointing is your script's job."),
        Q("AutoML training data in SDK v2 must be…", "An MLTable", ["A uri_file CSV", "A pandas DataFrame", "A SQL table name"],
          "An MLTable folder holds the data plus an MLTable file describing how to read it."),
        Q("Where do AutoML's timeout and max_trials go?", "job.set_limits(...)", ["automl.classification(timeout_minutes=…)", "ml_client.jobs.limits", "The environment"],
          "classification() raises a TypeError for these arguments."),
        Q("Training metrics never appear in Studio. Most likely missing package?", "azureml-mlflow", ["azure-identity", "mldesigner", "azure-storage-blob"],
          "It connects MLflow logging to the workspace."),
        Q("What does a managed online endpoint cost with no traffic?", "Its instances still bill around the clock", ["Nothing — it scales to zero", "Only storage", "Only per request"],
          "For occasional scoring use a batch endpoint."),
        Q("How do you roll back a bad green deployment?", "Set endpoint.traffic back to {'blue': 100}", ["Delete the endpoint", "Retrain the model", "Re-register blue"],
          "Traffic weights change instantly; blue is still running."),
        Q("command_component comes from which package?", "mldesigner", ["azure.ai.ml", "azure-identity", "mlflow"],
          "Inputs and outputs are declared as type annotations."),
        Q("Why did this pipeline step run again although nothing changed?", "Its component was marked is_deterministic=False", ["Caching is off by default", "Pipelines never reuse steps", "The compute was low-priority"],
          "Reuse is on by default for deterministic components."),
    ],
    5: [
        Q("What is the current umbrella resource for Azure AI services?", "A Microsoft Foundry resource (API kind AIServices)", ["A Cognitive Services account per API", "An Azure ML workspace", "A Bot Service"],
          "One endpoint covers Language, Vision, Speech, Translator and Azure OpenAI."),
        Q("With the Azure OpenAI v1 API, how is the client created?", "OpenAI(base_url='https://RESOURCE.openai.azure.com/openai/v1/', api_key=…)", ["AzureOpenAI(api_version='2024-02-01')", "openai.api_type='azure'", "requests.post to /deployments only"],
          "No api_version to manage; older AzureOpenAI code still works."),
        Q("In client.chat.completions.create(model='…'), the model value is…", "Your deployment name", ["Always 'gpt-4o'", "The model's version date", "The resource name"],
          "You choose the deployment name when you deploy a model."),
        Q("Which parameter do reasoning models (gpt-5, o-series) reject?", "temperature", ["messages", "model", "max_completion_tokens"],
          "They also use max_completion_tokens instead of max_tokens."),
        Q("Hybrid search in Azure AI Search combines…", "Keyword (BM25) and vector results with Reciprocal Rank Fusion", ["Two vector indexes", "SQL and NoSQL", "OCR and translation"],
          "The semantic ranker can then re-rank the fused results."),
        Q("query_type='semantic' fails on your index. What is missing?", "A semantic configuration on the index", ["A vector field", "An admin key", "A filterable field"],
          "Add SemanticSearch(configurations=[...]) when creating the index."),
        Q("Which Document Intelligence model replaces General Document?", "Layout with the key-value pairs feature", ["Business card", "Read", "Receipt"],
          "Business card is deprecated in v4."),
        Q("Azure AI Anomaly Detector was retired on 1 October 2026. What does the course suggest instead?", "Your own detection (e.g. a rolling z-score) or Microsoft Fabric", ["Azure OpenAI", "Document Intelligence", "Personalizer"],
          "Anomaly Detector and Personalizer were retired on 1 October 2026."),
        Q("In the course's fairness exercise, which group had the lowest accuracy?", "50+ (0.64)", ["18-30", "31-50", "All equal"],
          "Its false positive rate was also highest (0.25) — a gap worth investigating."),
        Q("Which of Microsoft's six Responsible AI principles covers explaining decisions?", "Transparency", ["Inclusiveness", "Reliability and safety", "Privacy and security"],
          "The others: fairness, reliability & safety, privacy & security, inclusiveness, accountability."),
    ],
    6: [
        Q("How should GitHub Actions sign in to Azure?", "OpenID Connect with a federated credential (client-id, tenant-id, subscription-id)", ["A client secret in AZURE_CREDENTIALS", "A personal password", "A storage account key"],
          "Short-lived tokens; nothing to leak or rotate."),
        Q("How do you make a human approve production deployments in GitHub Actions?", "Run the job in an environment with required reviewers", ["Add sleep 3600", "Email the team", "Use a manual Azure ML stage"],
          "The job waits until a reviewer approves."),
        Q("Microsoft's MLOps maturity model has how many levels?", "Five (0–4)", ["Three", "Two", "Ten"],
          "Google's popular view uses three (0–2)."),
        Q("Which metric shows a managed online endpoint's tail latency?", "RequestLatency_P99", ["ModelLatency", "InvocationTime", "CpuTime"],
          "Errors show up in RequestsPerMinute split by statusCodeClass."),
        Q("Which column holds a run's new status in AmlRunStatusChangedEvent?", "Status", ["RunStatus", "ErrorCode", "State"],
          "Check the table reference before writing KQL."),
        Q("How should a scoring script send custom telemetry to Application Insights now?", "OpenTelemetry (Microsoft's distro) with a connection string", ["The applicationinsights package with an instrumentation key", "print() only", "Event Hubs"],
          "The old SDK and instrumentation keys are no longer supported."),
        Q("Which Python package searches the Purview Data Map?", "azure-purview-datamap", ["azure-purview-catalog", "azure-search-documents", "azure-mgmt-purview"],
          "client.discovery.query({...}); the catalog package is retired."),
        Q("In the capstone estimate, which item is over 90% of the monthly cost?", "The always-on managed endpoint", ["Training compute", "ADLS storage", "Databricks"],
          "2 × DS2 v2 around the clock ≈ $247 of ≈ $265 a month (Central India list prices)."),
        Q("A compute cluster has min_instances=1 on a T4 GPU node. Roughly what does idling cost in Central India?", "About $420 a month", ["Nothing", "About $4 a month", "About $42,000 a month"],
          "$0.579 an hour × 730 hours."),
        Q("Azure ML's model registry has no approval status. Where does approval live?", "In your CI/CD — e.g. a GitHub environment gate before deploying", ["In model tags only", "In Purview", "Azure ML asks automatically"],
          "Register candidates with tags; promotion is a deployment decision."),
    ],
}
QUIZ_INTROS = {
    1: "Test your knowledge of regions, zones and pairs, the CLI and SDK, Microsoft Entra ID and RBAC, virtual machines and Blob Storage basics.",
    2: "Test your knowledge of blob tiers and SAS, Azure SQL and PostgreSQL, Cosmos DB, Synapse Analytics and ADLS Gen2 with Delta Lake.",
    3: "Test your knowledge of Data Factory, Databricks, Event Hubs and Stream Analytics, Azure Functions and HDInsight.",
    4: "Test your knowledge of the Azure ML workspace, AutoML, compute and environments, endpoints and pipelines.",
    5: "Test your knowledge of Foundry Tools, Azure OpenAI, Azure AI Search, Document Intelligence and Responsible AI.",
    6: "Test your knowledge of CI/CD with GitHub Actions, Azure Monitor, Purview, cost management and the capstone.",
}
FAIRNESS_OUT = """
# Output (run with fairlearn 0.14, scikit-learn 1.7):
#              accuracy    FPR  selection_rate
# 18-30           0.817  0.095           0.099
# 31-50           0.800  0.011           0.009
# 50+             0.640  0.250           0.377
# Max accuracy disparity: 0.177 · Max FPR disparity: 0.239"""


def apply_content() -> list[str]:
    lf, log = LessonFile(FILE), []
    if ASCII_CAPSTONE.search(lf.text):
        lf.text = ASCII_CAPSTONE.sub("", lf.text, count=1)
        log.append("removed ASCII capstone architecture (replaced by the diagram)")
    for key, src, alt, cap, pos in FIGURES:
        if not lf.has(key, src):
            obj = {"type": "figure", "src": src, "alt": alt, "caption": cap}
            lf.insert_before_exercise(key, obj) if pos == "ex" else lf.insert_after(key, pos, obj)
            log.append(f"figure   {key} ← {Path(src).stem}")
    for key, (lang, items) in MISTAKES.items():
        if not (lf.has(key, "type:`mistakes`") or lf.has(key, "type:'mistakes'")):
            lf.insert_after(key, -1, {"type": "mistakes", "lang": lang, "items": items})
            log.append(f"mistakes {key} ({len(items)})")
    for key, items in RESOURCES.items():
        if not (lf.has(key, "type:`resources`") or lf.has(key, "type:'resources'")):
            lf.insert_after(key, -1, {"type": "resources", "items": items})
            log.append(f"deeper   {key} ({len(items)})")
    lf.save()
    txt = lf.path.read_text(encoding="utf-8")
    txt = re.sub(r"\{ type:`(\w+)`", r"{ type:'\1'", txt)
    anchor = '# High disparity → consider reweighting or Fairlearn\'s reductions (ExponentiatedGradient)'
    if "# Output (run with fairlearn" not in txt and txt.count(anchor) == 1:
        txt = txt.replace(anchor, anchor + FAIRNESS_OUT)
        log.append("fairness exercise: real output added")

    def ex_lang(m):
        start = m.end()
        sol = txt[start:txt.find("` }", start)]
        lang = "python" if re.search(r"^\s*(import |from \w+ import )", sol, re.M) else "text"
        return m.group(0).replace("{ type: 'exercise',", "{ type: 'exercise', lang: '" + lang + "',")
    txt = re.sub(r"\{ type: 'exercise', (?!lang:)title:", ex_lang, txt)
    for wk, intro in QUIZ_INTROS.items():
        txt = re.sub(rf"(L\['{PREFIX}-w{wk}-quiz'\][^\n]*\n  \{{ type:'text', body:`<h2>[^<]*</h2><p>)[^<]*(</p>)", lambda m: m.group(1) + intro + m.group(2), txt)
    lf.path.write_text(txt, encoding="utf-8", newline="\n")
    return log


def update_seed() -> list[str]:
    p = ROOT / f"admin/seed-{PREFIX}-course.html"
    s, log = p.read_text(encoding="utf-8"), []
    for key, title in LESSON_TITLES.items():
        s2 = re.sub(rf"(\['{key}',\s*')(?:[^'\\]|\\.)*(')", lambda m: m.group(1) + title.replace("'", "\\'") + m.group(2), s, count=1)
        if s2 != s:
            log.append(f"seed title {key}")
        s = s2
    note = f"  // NOTE: quizzes for this course were replaced by docs/private/sql/{PREFIX}-course.sql (60 questions with explanations).\n"
    if "NOTE: quizzes" not in s:
        s = s.replace("<script>\nconst MODULES", "<script>\n" + note + "  // Re-seeding from this page would restore the old quizzes — run that SQL again afterwards.\nconst MODULES", 1)
        log.append("seed note")
    p.write_text(s, encoding="utf-8", newline="\n")
    return log


def build_sql() -> str:
    L_ = [f"-- {COURSE} — portal update (generated by tools/course_enhancements/{PREFIX}_course.py)",
          "-- Paste into Supabase → SQL Editor → Run. Safe to re-run. Student progress is untouched (lessons keep their ids).",
          "begin;", "",
          "alter table public.quiz_questions add column if not exists explanation text;",
          "alter table public.quiz_questions add column if not exists code text;", "",
          "-- lesson titles that match the lesson content"]
    for key, title in LESSON_TITLES.items():
        L_.append(f"update public.lessons set title = {sql_text(title)} where content_url = {sql_text(key)};")
    L_ += ["", "-- quizzes: 10 questions per week, balanced answer positions, with explanations",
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
    assert all(len(v) == 10 for v in QUIZZES.values())
    if "--sql-only" not in sys.argv:
        for line in apply_content() + update_seed():
            print(" ", line)
    print("  SQL →", build_sql())
