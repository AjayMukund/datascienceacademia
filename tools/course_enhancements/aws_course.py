"""AWS for Data Science — portal course enhancement (Nov 2026 review).

    python tools/course_enhancements/aws_course.py

Idempotent. Writes:
  content/lessons/aws-content.js   diagrams, common-mistake boxes, "Go deeper" links, practice-file links
  docs/private/sql/aws-course.sql  60 new quiz questions with explanations, for the owner to paste into Supabase
AWS code needs an AWS account and credentials, so there are no Colab notebooks; the code was syntax-checked and
reviewed against current APIs (boto3, SageMaker Python SDK v2 — lessons pin "sagemaker>=2.200,<3").
Practice data: tools/course_enhancements/aws_data.py → assets/data/aws/.
"""
from __future__ import annotations

import json
import random
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lessonkit import ROOT, LessonFile, shuffled_quiz, sql_text  # noqa: E402

FILE = "aws-content.js"
COURSE = "AWS for Data Science"
PREFIX = "aws"
D = "assets/lessons/aws/diagrams/"
SALES, WORDS = "assets/data/aws/sales.csv", "assets/data/aws/words.txt"
PRACTICE = {k: SALES for k in ("aws-w1-l5", "aws-w2-l2", "aws-w2-l4", "aws-w2-l5", "aws-w3-l1", "aws-w3-l2", "aws-w3-l4", "aws-w3-l5")}
PRACTICE["aws-w3-l3"] = WORDS
LESSON_TITLES = {"aws-w4-l3": "SageMaker Experiments & Debugger"}   # the lesson has no notebooks section

FIGURES = {
    "aws-w1-l1": (D + "global-infra.svg", "Two AWS Regions, each with three Availability Zones, and edge locations below",
                  "Regions are independent; Availability Zones inside a Region are separate data centres linked by fast private networks.", 0),
    "aws-w1-l2": (D + "iam.svg", "Users and groups receive permissions from JSON policies; a SageMaker job assumes a role to get temporary permissions",
                  "People get policies through groups; services get them through roles they assume.", 1),
    "aws-w2-l1": (D + "storage-classes.svg", "Six S3 storage classes from Standard to Glacier Deep Archive, each cheaper to store but slower or costlier to read",
                  "Lifecycle rules move objects down this ladder automatically as they age.", 1),
    "aws-w2-l5": (D + "data-lake.svg", "Sources flow into raw, processed and curated zones in S3, queried by Athena, SageMaker and QuickSight through the Glue Data Catalog",
                  "Land raw data once, never edit it, and rebuild the other zones from it whenever the logic changes.", 0),
    "aws-w3-l2": (D + "athena-partitions.svg", "Twenty-four monthly partition folders; a query for March 2024 reads only one of them",
                  "Partition on the columns you filter by, store as Parquet, and Athena reads (and bills) far less.", 0),
    "aws-w4-l2": (D + "sagemaker-flow.svg", "Training data in S3 feeds a training job that writes model.tar.gz to S3, which then serves an endpoint or a batch transform",
                  "Training instances disappear when the job ends; an endpoint keeps running — and billing — until you delete it.", 0),
    "aws-w5-l1": (D + "kinesis.svg", "Producers write to a Kinesis stream with three shards; Lambda consumes it and Firehose delivers it to S3",
                  "Shards set the throughput; partition keys keep each key's records in order.", 0),
    "aws-w6-l1": (D + "mlops-loop.svg", "A loop from SageMaker Pipelines to the Model Registry, approval, the endpoint, Model Monitor, EventBridge and back to retraining",
                  "The pieces of Weeks 4–6 joined into one loop.", 0),
}


# More figures (Nov 2026 second pass): diagrams after the first section, measured charts before the exercise
CH = "assets/lessons/aws/charts/"
MORE_FIGURES = [
    ("aws-w1-l3", D + "interfaces.svg", "Console, CLI and boto3 each send the same signed API request that creates an S3 bucket", "Three interfaces, one API — every call is checked by IAM and logged in CloudTrail.", 0),
    ("aws-w1-l4", D + "ec2-launch.svg", "An EC2 instance built from an AMI, an instance type, an EBS volume, a security group and a key pair", "The five choices on the Launch instance page.", 0),
    ("aws-w1-l5", D + "s3-keys.svg", "An S3 URI split into bucket name, prefix and object name", "S3 is flat: \"folders\" are just the part of the key before the last slash.", 0),
    ("aws-w2-l2", D + "rds-ha.svg", "Multi-AZ with a synchronous standby compared with asynchronous read replicas", "Multi-AZ is for staying up; read replicas are for reading more.", 0),
    ("aws-w2-l3", D + "dynamo-keys.svg", "Two DynamoDB partitions keyed by model name with versions sorted by the sort key", "Design keys around the queries you will run.", 0),
    ("aws-w2-l4", D + "redshift.svg", "A Redshift leader node planning work for three compute nodes that load from S3 in parallel", "Leader plans, compute nodes work in parallel, COPY loads from S3 into all of them.", 0),
    ("aws-w3-l1", D + "glue-flow.svg", "A Glue crawler writing table definitions to the Data Catalog and a Glue job writing Parquet to the processed zone", "Crawlers describe data; jobs change it; the Catalog connects both to Athena, EMR and Spectrum.", 0),
    ("aws-w3-l2", CH + "athena-scan.png", "Bar chart of bytes read for the same query: CSV 150 KB, gzipped CSV 17.7 KB, Parquet 33 KB, Parquet sales column 3.9 KB, partitioned Parquet 1.5 KB",
     "Measured on the practice sales.csv. Gzip shrinks the file, but Athena must still decompress and read every column; partitioned Parquet reads one month of one column — 1% of the CSV.", "ex"),
    ("aws-w3-l3", D + "emr-nodes.svg", "An EMR cluster with a primary node, two core nodes and three task nodes", "Put Spot on task nodes; keep data in S3 so clusters can be temporary.", 0),
    ("aws-w3-l4", D + "lambda-s3.svg", "An object created in raw triggers a Lambda function that writes a Parquet file to processed", "Event-driven ETL — and why the trigger must not match the output.", 0),
    ("aws-w3-l5", CH + "region-cleaning.png", "Before and after counts of region values: 14 distinct spellings before cleaning, 4 after trimming and capitalising",
     "Measured on the practice sales.csv: the profile shows 14 spellings of four regions — exactly what the recipe's first step fixes.", "ex"),
    ("aws-w4-l4", D + "deploy-options.svg", "Real-time, serverless, asynchronous and batch transform options compared by latency, use and cost", "Pick by latency need and traffic pattern.", 0),
    ("aws-w4-l5", D + "feature-store.svg", "A feature group with an online store for endpoints and an offline store in S3 for training", "One definition of each feature, served two ways.", 0),
    ("aws-w5-l2", D + "step-functions.svg", "A state machine running Glue, training and evaluation, then deploying or notifying", "The pipeline from this lesson's JSON, drawn as states.", 0),
    ("aws-w6-l2", D + "model-monitor.svg", "Baseline statistics and captured endpoint traffic feeding an hourly monitoring job that reports to CloudWatch", "How data-quality monitoring fits together.", 0),
]

M = lambda title, wrong, right, why: {"title": title, "wrong": wrong, "right": right, "why": why}
MISTAKES = {
    "aws-w1-l2": ("text", [M("Giving a service role AdministratorAccess",
                             "SageMakerExecutionRole\n  + AdministratorAccess",
                             "SageMakerExecutionRole\n  + AmazonSageMakerFullAccess\n  + read/write on your one bucket",
                             "If the job, a notebook or a library it loads is compromised, an admin role can do anything in the account. Give each role only what its job needs.")]),
    "aws-w1-l3": ("python", [M("Access keys in code",
                               "s3 = boto3.client('s3',\n    aws_access_key_id='AKIA…',\n    aws_secret_access_key='…')",
                               "s3 = boto3.client('s3')\n# keys from `aws configure` locally,\n# from the attached role on AWS",
                               "Keys in a notebook end up in Git, screenshots and shared drives. boto3 finds credentials by itself — from your profile on a laptop and from the role on EC2, Lambda or SageMaker.")]),
    "aws-w1-l5": ("python", [M("Creating a bucket outside us-east-1 without a location",
                               "s3 = boto3.client('s3', region_name='ap-south-1')\ns3.create_bucket(Bucket='dsa-demo-bucket')\n# IllegalLocationConstraintException",
                               "s3.create_bucket(Bucket='dsa-demo-bucket',\n    CreateBucketConfiguration={\n        'LocationConstraint': 'ap-south-1'})",
                               "Outside us-east-1 the API needs the Region in CreateBucketConfiguration as well as on the client.")]),
    "aws-w2-l1": ("text", [M("Expiring objects but not their old versions",
                             "Versioning: Enabled\nLifecycle: Expiration after 90 days\n→ old versions stay, and stay billed",
                             "Versioning: Enabled\nLifecycle: Expiration after 90 days\n         + NoncurrentVersionExpiration 30 days",
                             "With versioning on, an expiration only adds a delete marker; the previous versions remain. Add a noncurrent-version rule to actually delete them.")]),
    "aws-w2-l2": ("text", [M("Opening the database to the whole internet",
                             "Security group inbound:\n  PostgreSQL 5432 from 0.0.0.0/0",
                             "Security group inbound:\n  PostgreSQL 5432 from My IP (for a lab)\n  or from the app's security group",
                             "0.0.0.0/0 lets every scanner on the internet try your password. Allow only the addresses or security groups that need the database — and switch public access off for anything real.")]),
    "aws-w2-l3": ("python", [M("Writing Python floats to DynamoDB",
                               "table.put_item(Item={'model_name': 'churn',\n    'version': 'v3', 'accuracy': 0.923})\n# TypeError: Float types are not supported",
                               "from decimal import Decimal\ntable.put_item(Item={'model_name': 'churn',\n    'version': 'v3', 'accuracy': Decimal('0.923')})",
                               "boto3's DynamoDB resource stores numbers as Decimal to avoid rounding errors and rejects float. Convert with Decimal(str(x)) — or store the number as a string, as the lesson does.")]),
    "aws-w2-l4": ("python", [M("A Parquet file whose columns don't match the table",
                               "df.to_parquet('sales.parquet')   # 8 columns\n# COPY sales_fact … FORMAT AS PARQUET\n# → error: 6 columns in the table",
                               "cols = ['order_id', 'order_date', 'region',\n        'category', 'sales', 'profit']\ndf[cols].to_parquet('sales.parquet', index=False)",
                               "COPY from Parquet maps columns by position, so the file must have the table's columns in the table's order.")]),
    "aws-w3-l1": ("python", [M("Partitioning by columns that don't exist",
                               "df.write.partitionBy('year', 'month') \\\n  .parquet('s3://my-lake/processed/sales/')\n# AnalysisException: year not found",
                               "df = (df.withColumn('year', year('order_date'))\n        .withColumn('month', month('order_date')))\ndf.write.partitionBy('year', 'month').parquet(…)",
                               "partitionBy needs real columns. Derive them from the date first; Spark then writes year=2024/month=3/ folders that Athena can prune.")]),
    "aws-w3-l2": ("sql", [M("Scanning the whole lake for one month",
                            "SELECT * FROM datalake_db.sales;",
                            "SELECT region, SUM(sales) AS total\nFROM datalake_db.sales\nWHERE year = 2024 AND month = 3\nGROUP BY region;",
                            "Athena charges for bytes scanned. Filter on partition columns and name only the columns you need — with Parquet, unread columns are not scanned.")]),
    "aws-w3-l4": ("python", [M("Using the S3 event key as-is",
                               "key = event['Records'][0]['s3']['object']['key']\n# 'raw/may+sales.csv' → NoSuchKey",
                               "from urllib.parse import unquote_plus\nkey = unquote_plus(\n    event['Records'][0]['s3']['object']['key'])",
                               "S3 URL-encodes keys in event notifications (a space arrives as +). Decode before calling get_object."),
                            M("A trigger that fires on its own output",
                              "Trigger: s3:ObjectCreated:* on the whole bucket\nFunction writes processed/… to the same bucket\n→ endless invocations",
                              "Trigger: prefix raw/ (and suffix .csv)\nFunction writes to processed/",
                              "If the function's output matches the trigger, every write invokes it again — a loop that runs up a bill. Filter the trigger by prefix, or write to another bucket.")]),
    "aws-w4-l2": ("python", [M("CSV in the wrong shape for built-in XGBoost",
                               "train_df.to_csv('train.csv', index=False)\n# header row, label in the last column",
                               "train_df = train_df[['target'] + features]\ntrain_df.to_csv('train.csv', index=False,\n                header=False)",
                               "SageMaker's built-in XGBoost reads CSV with no header and the label in the first column. A header row becomes a training row of text and the job fails or learns nonsense.")]),
    "aws-w4-l4": ("python", [M("Leaving a test endpoint running",
                               "predictor = xgb.deploy(1, 'ml.m5.large')\npredictor.predict(row)\n# …close the notebook",
                               "predictor = xgb.deploy(1, 'ml.m5.large')\npredictor.predict(row)\npredictor.delete_endpoint()",
                               "An endpoint bills every hour it exists, whether or not anyone calls it. Delete test endpoints in the same notebook; for occasional traffic use Serverless Inference.")]),
    "aws-w4-l5": ("python", [M("A datetime column for event_time",
                               "df['event_time'] = pd.Timestamp.now()\nfg.load_feature_definitions(data_frame=df)\n# ValueError: Failed to infer Feature type\n#   based on dtype datetime64[ns]",
                               "df['event_time'] = time.time()          # float seconds\n# or an ISO-8601 string: pd.Timestamp.now(tz='UTC').isoformat()\nfg.load_feature_definitions(data_frame=df)",
                               "load_feature_definitions maps only integer, float and text (object/string) columns. Datetime and boolean columns raise this error — store event_time as Unix seconds (float) or an ISO-8601 string.")]),
    "aws-w5-l1": ("python", [M("JSON records without line breaks",
                               "Data=json.dumps(record).encode()\n# S3 file: {...}{...}{...}",
                               "Data=(json.dumps(record) + '\\n').encode()\n# S3 file: one JSON object per line",
                               "Firehose concatenates records exactly as sent. Without a newline the objects run together and Athena's JSON SerDe cannot split them.")]),
    "aws-w5-l2": ("text", [M("Reading a Lambda result at the wrong path",
                             '"Resource": "arn:aws:states:::lambda:invoke",\n…\n"Variable": "$.val_auc"',
                             '"Resource": "arn:aws:states:::lambda:invoke",\n…\n"Variable": "$.Payload.val_auc"',
                             "The optimised lambda:invoke integration wraps the function's return value in Payload (next to StatusCode and headers). Read $.Payload… or reshape it with ResultSelector.")]),
    "aws-w6-l1": ("python", [M("Reading evaluation.json from a training step",
                               "JsonGet(step_name=train_step.name,\n        property_file='evaluation.json',\n        json_path='val_auc')",
                               "report = PropertyFile(name='EvaluationReport',\n    output_name='evaluation', path='evaluation.json')\n# eval_step = ProcessingStep(…, property_files=[report])\nJsonGet(step_name=eval_step.name,\n        property_file=report, json_path='val_auc')",
                               "Property files belong to processing steps. Add an evaluation step that writes the metrics file, declare it as a PropertyFile, and point JsonGet at that step.")]),
    "aws-w6-l4": ("python", [M("Percentiles in Statistic",
                               "cw.put_metric_alarm(…, Statistic='p99', …)\n# ValidationError",
                               "cw.put_metric_alarm(…, ExtendedStatistic='p99', …)",
                               "Statistic accepts only SampleCount, Average, Sum, Minimum and Maximum. Percentiles such as p90 or p99 go in ExtendedStatistic.")]),
}

R = lambda title, url, kind, note=None: {k: v for k, v in {"title": title, "url": url, "kind": kind, "note": note}.items() if v}
DOC = "https://docs.aws.amazon.com/"
RESOURCES = {
    "aws-w1-l1": [R("Regions and Availability Zones", "https://aws.amazon.com/about-aws/global-infrastructure/regions_az/", "Official"),
                  R("AWS Free Tier — current terms", "https://aws.amazon.com/free/", "Official")],
    "aws-w1-l2": [R("Security best practices in IAM", DOC + "IAM/latest/UserGuide/best-practices.html", "Docs"),
                  R("Policy evaluation logic", DOC + "IAM/latest/UserGuide/reference_policies_evaluation-logic.html", "Docs")],
    "aws-w1-l3": [R("Install the AWS CLI", DOC + "cli/latest/userguide/getting-started-install.html", "Docs"),
                  R("boto3 quickstart", DOC + "boto3/latest/guide/quickstart.html", "Docs")],
    "aws-w1-l4": [R("Amazon EC2 instance types", DOC + "ec2/latest/instancetypes/instance-types.html", "Docs"),
                  R("Spot Instances", DOC + "AWSEC2/latest/UserGuide/using-spot-instances.html", "Docs")],
    "aws-w1-l5": [R("What is Amazon S3?", DOC + "AmazonS3/latest/userguide/Welcome.html", "Docs"),
                  R("Blocking public access to S3", DOC + "AmazonS3/latest/userguide/access-control-block-public-access.html", "Docs")],
    "aws-w2-l1": [R("S3 storage classes", DOC + "AmazonS3/latest/userguide/storage-class-intro.html", "Docs"),
                  R("Managing the lifecycle of objects", DOC + "AmazonS3/latest/userguide/object-lifecycle-mgmt.html", "Docs")],
    "aws-w2-l2": [R("What is Amazon RDS?", DOC + "AmazonRDS/latest/UserGuide/Welcome.html", "Docs"),
                  R("Working with read replicas", DOC + "AmazonRDS/latest/UserGuide/USER_ReadRepl.html", "Docs")],
    "aws-w2-l3": [R("DynamoDB core components", DOC + "amazondynamodb/latest/developerguide/HowItWorks.CoreComponents.html", "Docs"),
                  R("NoSQL design for DynamoDB", DOC + "amazondynamodb/latest/developerguide/bp-general-nosql-design.html", "Guide")],
    "aws-w2-l4": [R("Loading data into Redshift — best practices", DOC + "redshift/latest/dg/c_loading-data-best-practices.html", "Guide"),
                  R("COPY command", DOC + "redshift/latest/dg/r_COPY.html", "Reference")],
    "aws-w2-l5": [R("What is AWS Lake Formation?", DOC + "lake-formation/latest/dg/what-is-lake-formation.html", "Docs")],
    "aws-w3-l1": [R("Glue crawlers", DOC + "glue/latest/dg/add-crawler.html", "Docs"),
                  R("Job bookmarks", DOC + "glue/latest/dg/monitor-continuations.html", "Docs")],
    "aws-w3-l2": [R("Partitioning data in Athena", DOC + "athena/latest/ug/partitions.html", "Docs"),
                  R("Athena performance tuning", DOC + "athena/latest/ug/performance-tuning.html", "Guide"),
                  R("Using machine learning with Athena", DOC + "athena/latest/ug/querying-mlmodel.html", "Docs")],
    "aws-w3-l3": [R("What is EMR Serverless?", DOC + "emr/latest/EMR-Serverless-UserGuide/emr-serverless.html", "Docs")],
    "aws-w3-l4": [R("Tutorial: using an S3 trigger to invoke a Lambda function", DOC + "lambda/latest/dg/with-s3-example.html", "Tutorial"),
                  R("AWS SDK for pandas (awswrangler)", "https://aws-sdk-pandas.readthedocs.io/en/stable/", "Docs")],
    "aws-w3-l5": [R("What is AWS Glue DataBrew?", DOC + "databrew/latest/dg/what-is.html", "Docs")],
    "aws-w4-l1": [R("Amazon SageMaker Studio", DOC + "sagemaker/latest/dg/studio-updated.html", "Docs"),
                  R("SageMaker Python SDK v2 documentation", "https://sagemaker.readthedocs.io/en/v2.232.2/", "Docs", "the version these lessons use")],
    "aws-w4-l2": [R("XGBoost algorithm in SageMaker", DOC + "sagemaker/latest/dg/xgboost.html", "Docs"),
                  R("Managed Spot Training", DOC + "sagemaker/latest/dg/model-managed-spot-training.html", "Docs")],
    "aws-w4-l3": [R("Managed MLflow on SageMaker", DOC + "sagemaker/latest/dg/mlflow.html", "Docs"),
                  R("SageMaker Debugger", DOC + "sagemaker/latest/dg/train-debugger.html", "Docs")],
    "aws-w4-l4": [R("Deploy models for inference", DOC + "sagemaker/latest/dg/deploy-model.html", "Docs"),
                  R("Serverless Inference", DOC + "sagemaker/latest/dg/serverless-endpoints.html", "Docs")],
    "aws-w4-l5": [R("SageMaker Feature Store", DOC + "sagemaker/latest/dg/feature-store.html", "Docs")],
    "aws-w5-l1": [R("What is Kinesis Data Streams?", DOC + "streams/latest/dev/introduction.html", "Docs"),
                  R("What is Amazon Data Firehose?", DOC + "firehose/latest/dev/what-is-this-service.html", "Docs")],
    "aws-w5-l2": [R("Choosing Standard or Express workflows", DOC + "step-functions/latest/dg/choosing-workflow-type.html", "Guide"),
                  R("Step Functions with SageMaker", DOC + "step-functions/latest/dg/connect-sagemaker.html", "Docs")],
    "aws-w5-l3": [R("What is Amazon MWAA?", DOC + "mwaa/latest/userguide/what-is-mwaa.html", "Docs")],
    "aws-w5-l4": [R("What is Amazon EventBridge?", DOC + "eventbridge/latest/userguide/eb-what-is.html", "Docs"),
                  R("Using EventBridge with S3", DOC + "AmazonS3/latest/userguide/EventBridge.html", "Docs")],
    "aws-w5-l5": [R("Array jobs in AWS Batch", DOC + "batch/latest/userguide/array_jobs.html", "Docs")],
    "aws-w6-l1": [R("SageMaker Pipelines", DOC + "sagemaker/latest/dg/pipelines.html", "Docs"),
                  R("Model Registry", DOC + "sagemaker/latest/dg/model-registry.html", "Docs")],
    "aws-w6-l2": [R("SageMaker Model Monitor", DOC + "sagemaker/latest/dg/model-monitor.html", "Docs")],
    "aws-w6-l3": [R("What is AWS Quick? (Quick Sight is its BI part)", DOC + "quick/latest/userguide/what-is.html", "Docs")],
    "aws-w6-l4": [R("SageMaker metrics in CloudWatch", DOC + "sagemaker/latest/dg/monitoring-cloudwatch.html", "Docs"),
                  R("Managing costs with AWS Budgets", DOC + "cost-management/latest/userguide/budgets-managing-costs.html", "Docs")],
    "aws-w6-l5": [R("Machine Learning Lens — AWS Well-Architected", DOC + "wellarchitected/latest/machine-learning-lens/machine-learning-lens.html", "Guide")],
}

Q = lambda q, right, wrong, why, code=None: {"q": q, "right": right, "wrong": wrong, "why": why, "code": code}
QUIZZES = {
    1: [Q("What is an Availability Zone?", "One or more separate data centres inside a Region, with independent power and networking",
          ["Another name for a Region", "A CDN cache in a city", "A billing account"],
          "Deploying across AZs keeps an application running if one AZ fails."),
        Q("Why choose ap-south-1 (Mumbai) for an Indian customer database?", "Lower latency for Indian users and keeping data in India",
          ["It is always the cheapest Region", "Only Mumbai supports S3", "IAM works only there"],
          "Pick a Region for latency, data residency rules and which services it offers."),
        Q("What should you do with the root user after creating your account?", "Turn on MFA and use it only for account-level tasks such as billing",
          ["Use it daily — it has every permission", "Delete it", "Share it with your team"],
          "Daily work happens as a less-privileged identity; root is kept for the few tasks only it can do."),
        Q("How does a SageMaker training job get permission to read your S3 bucket?", "It assumes an IAM role you pass to the job",
          ["You embed access keys in the training script", "S3 buckets are readable by all AWS services", "Through the root user's password"],
          "Roles give short-lived credentials from STS; nothing secret is stored in code."),
        Q("A user's group policy allows s3:GetObject, but another attached policy explicitly denies it. What happens?", "The request is denied — an explicit Deny always wins",
          ["It is allowed — Allow wins", "The newest policy wins", "The user is asked to choose"],
          "IAM evaluation: explicit Deny > Allow > implicit deny (the default)."),
        Q("Which code is the safe way to create an S3 client on your laptop?", "boto3.client('s3') after running aws configure",
          ["boto3.client('s3', aws_access_key_id='AKIA…', aws_secret_access_key='…')", "Putting the keys in a notebook cell", "Emailing the keys to yourself"],
          "boto3 reads credentials from your profile, environment or attached role — keep keys out of code."),
        Q("You stop (not terminate) an EC2 instance. What are you still charged for?", "Its EBS storage",
          ["Compute hours", "Nothing at all", "Data transfer for the time it is stopped"],
          "Stopped instances don't bill compute, but their volumes (and any idle Elastic IP) still cost money."),
        Q("What are Spot Instances best for?", "Interruptible work that can checkpoint, like training jobs and batch processing",
          ["A database that must never stop", "A live inference endpoint", "The root user's laptop"],
          "Spot capacity is much cheaper but AWS can reclaim it with a two-minute warning."),
        Q("Which S3 protection should normally stay switched on?", "Block Public Access", ["Requester Pays", "Static website hosting", "Transfer Acceleration"],
          "It overrides any policy that would make objects public by accident."),
        Q("What does a pre-signed URL do?", "Gives temporary access to one object without making it public",
          ["Makes the bucket public for an hour", "Encrypts the object", "Moves the object to Glacier"],
          "The URL carries a signature and an expiry; after that it stops working."),
        ],
    2: [Q("Versioning is on and you delete an object. What happens?", "S3 adds a delete marker; earlier versions remain and can be restored",
          ["The object and all versions are erased", "Nothing — deletes are blocked", "The object moves to Glacier"],
          "Remove the delete marker (or copy an older version back) to restore it."),
        Q("Which storage class suits data you rarely read but must keep for seven years at the lowest cost?", "S3 Glacier Deep Archive",
          ["S3 Standard", "S3 Intelligent-Tiering", "S3 Express One Zone"],
          "Deep Archive is the cheapest to store; retrieval takes hours."),
        Q("What does RDS Multi-AZ give you?", "A synchronous standby in another AZ with automatic failover",
          ["Faster reads for analytics", "A copy in another Region", "Free storage"],
          "Multi-AZ is for availability; read replicas are for scaling reads."),
        Q("Why use AWS Secrets Manager for database credentials?", "Code fetches them at run time, so passwords never live in the code or notebook",
          ["It makes queries faster", "It is required to connect to RDS", "It replaces IAM"],
          "Secrets can also be rotated without changing code."),
        Q("This line fails with \"Float types are not supported\". What is the fix?", "Pass the number as Decimal (or a string)",
          ["Use a bigger table", "Switch to provisioned capacity", "Use put_items instead"],
          "boto3's DynamoDB resource uses Decimal for numbers to avoid floating-point rounding.",
          "table.put_item(Item={'model_name': 'churn', 'version': 'v3', 'accuracy': 0.923})"),
        Q("When designing a DynamoDB table, what comes first?", "The access patterns — how the application will query the data",
          ["The entity-relationship diagram", "The number of columns", "The SQL joins"],
          "Keys and indexes are chosen to make those queries direct lookups."),
        Q("Why is Redshift fast for analytical queries?", "Columnar storage and parallel processing across nodes",
          ["It keeps every table in Excel", "It caches every row in DynamoDB", "It has no indexes"],
          "A SUM over one column reads only that column, spread across many nodes at once."),
        Q("A COPY from Parquet into a 6-column table fails. The file has 8 columns. Why?", "COPY maps Parquet columns by position, so they must match the table exactly",
          ["Parquet cannot be loaded into Redshift", "The table needs a sort key", "COPY only accepts CSV"],
          "Write the file with exactly the table's columns in the table's order."),
        Q("What does schema-on-read mean in a data lake?", "Data is stored as it arrives and a schema is applied when it is queried",
          ["Every file must match a schema before it can be stored", "The schema is stored in each row", "Only CSV files are allowed"],
          "A warehouse is schema-on-write: data must fit the table before loading."),
        Q("Which zone holds data exactly as it arrived, never edited?", "raw (bronze)", ["curated (gold)", "processed (silver)", "models/"],
          "Keeping the raw zone untouched lets you rebuild everything else when logic changes."),
        ],
    3: [Q("What does a Glue crawler do?", "Reads data in S3 (or a database), infers its schema and adds tables to the Glue Data Catalog",
          ["Moves files between buckets", "Trains a model", "Deletes duplicate rows"],
          "After a crawl, Athena, EMR and Redshift Spectrum can query the table."),
        Q("What do Glue job bookmarks do?", "Remember what was already processed so the next run handles only new data",
          ["Save the script to S3", "Bookmark the Glue console page", "Speed up crawlers"],
          "They turn a full reload into an incremental ETL job."),
        Q("Athena charges mainly for…", "The amount of data each query scans", ["The number of rows returned", "The time the console is open", "Each table created"],
          "About US$5 per TB scanned, so less scanning means a smaller bill."),
        Q("Which change cuts an Athena query's scan the most?", "Partitioned Parquet files plus a WHERE filter on the partition columns",
          ["SELECT * with LIMIT 10", "More columns in GROUP BY", "Gzipped CSV without partitions"],
          "Partitions skip whole folders; Parquet skips unread columns."),
        Q("Why use EMR Serverless instead of a long-running EMR cluster for a nightly Spark job?", "You pay only while the job runs — no idle cluster",
          ["It supports more Spark versions", "It has no limits", "It needs no IAM role"],
          "Transient or serverless compute avoids paying for idle nodes."),
        Q("What is the longest a single Lambda invocation can run (standard functions, 2026)?", "30 minutes", ["1 minute", "5 minutes", "Unlimited"],
          "AWS raised the limit from 15 to 30 minutes. Longer jobs belong in Glue, EMR, Batch or Step Functions."),
        Q("An S3-triggered Lambda gets NoSuchKey for a file named \"may sales.csv\". Why?", "Keys in S3 events are URL-encoded; decode them with unquote_plus",
          ["The file is still uploading", "Lambda cannot read spaces", "The bucket is in another Region"],
          "A space arrives as +, so the raw key does not match the object's name."),
        Q("How do you use pandas in a Lambda function?", "Add the AWS SDK for pandas layer (or deploy a container image)",
          ["It is pre-installed", "pip install inside the handler on each call", "Lambda cannot run pandas"],
          "Layers package libraries once for many functions; container images allow up to 10 GB."),
        Q("What is DataBrew best for?", "Visual, no-code profiling and cleaning of datasets",
          ["Training deep learning models", "Streaming data in real time", "Running SQL warehouses"],
          "For complex joins or custom logic, move to Glue ETL."),
        Q("What does this Athena statement do?", "Calls a SageMaker endpoint from SQL to score each customer",
          ["Trains a model inside Athena", "Creates a Lambda function", "Exports the table to SageMaker"],
          "USING EXTERNAL FUNCTION … SAGEMAKER declares a function backed by an endpoint (Athena ML).",
          "USING EXTERNAL FUNCTION predict_churn(age INTEGER, spend DOUBLE)\n  RETURNS DOUBLE SAGEMAKER 'churn-endpoint-v2'\nSELECT customer_id, predict_churn(age, spend) FROM customers;"),
        ],
    4: [Q("Which SageMaker Python SDK version do this course's examples use?", "v2 — install with pip install \"sagemaker>=2.200,<3\"",
          ["v3 — the classes are identical", "v1", "Any version works"],
          "SDK v3 (2025) split the library into new packages and moved classes such as Estimator; pin v2 to run v2 code."),
        Q("Where do a SageMaker training job's input data and output model live?", "In S3 — the job reads its channels from S3 and writes model.tar.gz back",
          ["On your laptop", "Inside the endpoint", "In DynamoDB"],
          "The training instances exist only while the job runs."),
        Q("How must CSV training data be laid out for SageMaker's built-in XGBoost?", "No header row, label in the first column",
          ["Header row, label in the last column", "JSON lines only", "Label in a separate file"],
          "A header would be read as a data row."),
        Q("What does Managed Spot Training need to resume after an interruption?", "A checkpoint_s3_uri where training saves checkpoints",
          ["Nothing — it always resumes", "A bigger instance", "A second training job"],
          "Without checkpoints an interrupted job starts again from scratch."),
        Q("What happens when a Debugger rule such as overfit detects a problem?", "It reports the issue; it stops the job only if you add the StopTraining action",
          ["The job is always stopped", "The model is deleted", "Nothing is recorded"],
          "Rules are monitors; actions decide what to do."),
        Q("Which deployment option scales to zero when there is no traffic?", "Serverless Inference", ["Real-time endpoint", "Multi-model endpoint", "EMR"],
          "Real-time endpoints keep at least one instance running — and billing."),
        Q("You need predictions for 5 million rows once a night. Which option fits best?", "Batch Transform", ["A real-time endpoint", "Serverless Inference", "Lambda calling one row at a time"],
          "Batch Transform starts instances, scores the S3 data, writes results to S3 and stops."),
        Q("What is the most important clean-up step after testing a real-time endpoint?", "Delete the endpoint", ["Delete the training job", "Stop the notebook kernel only", "Empty the S3 bucket"],
          "Endpoints bill by the hour until they are deleted."),
        Q("What do Feature Store's online and offline stores each do?", "Online: millisecond lookups for inference; offline: full history in S3 for training",
          ["Online: training; offline: inference", "They are two copies of the same API", "Offline stores only labels"],
          "The offline store keeps every record with its timestamp, enabling point-in-time-correct training sets."),
        Q("load_feature_definitions fails with \"Failed to infer Feature type based on dtype datetime64[ns]\". What fixes it?", "Store event_time as Unix seconds (float) or an ISO-8601 string",
          ["Drop the event_time column", "Cast every column to float32", "Create the feature group in the console"],
          "Feature Store infers integer, float and text columns; datetime and boolean columns are not mapped. A feature group also needs an event-time feature, so convert it rather than dropping it."),
        ],
    5: [Q("What sets the throughput of a provisioned Kinesis Data Stream?", "The number of shards (each 1 MB/s in, 2 MB/s out)",
          ["The number of consumers", "The record size limit", "The retention period"],
          "On-demand mode scales shards for you instead."),
        Q("Why do records with the same partition key stay in order?", "They always go to the same shard",
          ["Kinesis sorts all records by time", "Consumers sort them", "They are written to S3 first"],
          "Order is guaranteed within a shard, not across shards."),
        Q("Firehose delivers JSON to S3 but Athena reads only one row per file. What is the likely cause?", "The records were sent without a newline at the end of each",
          ["Firehose compresses JSON", "Athena cannot read JSON", "The bucket is versioned"],
          "Firehose concatenates records as sent; add '\\n' after each JSON object."),
        Q("What is the old name of Amazon Managed Service for Apache Flink?", "Kinesis Data Analytics", ["Kinesis Video Streams", "Data Firehose", "AWS Glue Streaming"],
          "It runs Flink applications on streaming data without managing the cluster."),
        Q("A Choice state reads $.val_auc after a lambda:invoke task and never matches. Why?", "The function's result is under $.Payload",
          ["Choice states cannot compare numbers", "Lambda results are discarded", "val_auc must be a string"],
          "Use $.Payload.val_auc or reshape the output with ResultSelector."),
        Q("When should you choose a Standard workflow over an Express workflow?", "Long-running pipelines that need exactly-once steps and full history",
          ["High-volume, sub-5-minute event processing", "When you want the lowest price per execution", "Never — Express replaced Standard"],
          "Express suits short, high-volume work; Standard suits long ML pipelines."),
        Q("How do you deploy a new DAG to MWAA?", "Upload the .py file to the environment's S3 dags/ folder",
          ["SSH into the scheduler", "Paste it into the Airflow UI", "Email it to AWS"],
          "MWAA syncs the folder and the DAG appears in the UI shortly after."),
        Q("What does {{ ds }} render to in an Airflow task?", "The run's logical date, e.g. 2024-05-23", ["The DAG's name", "The current time", "The task's retry count"],
          "Date templates make each run process its own partition — rerunnable and idempotent."),
        Q("What must you switch on before EventBridge can see S3 object-created events?", "The bucket's \"Send notifications to Amazon EventBridge\" setting",
          ["Versioning", "Requester Pays", "Glacier transitions"], "Without it, S3 events reach only classic S3 notifications."),
        Q("What does an AWS Batch array job give each child job?", "An AWS_BATCH_JOB_ARRAY_INDEX environment variable to pick its slice of work",
          ["A separate queue", "A different Docker image", "Its own AWS account"],
          "Submit one array job of size N and Batch runs N copies in parallel."),
        ],
    6: [Q("What is a SageMaker Pipeline?", "A repeatable, versioned ML workflow of steps (processing, training, evaluation, registration)",
          ["A Kinesis stream", "A notebook", "A CloudWatch dashboard"],
          "Each execution is tracked with its parameters, inputs and outputs."),
        Q("How does a ConditionStep read a metric such as val_auc?", "With JsonGet on a PropertyFile written by a processing (evaluation) step",
          ["From the training step's logs", "From CloudWatch", "From the endpoint"],
          "Declare the evaluation file as a PropertyFile on the step that writes it."),
        Q("What does the Model Registry add?", "Versioned model packages with an approval status, giving an audit trail before deployment",
          ["Faster training", "Free endpoints", "Automatic feature engineering"],
          "Approval events can trigger deployment automatically."),
        Q("What does Model Monitor's data quality monitor compare?", "Captured endpoint inputs against baseline statistics from the training data",
          ["Model accuracy against labels", "Cost against budget", "Two endpoints' latency"],
          "Model quality monitoring (accuracy, AUC) needs ground-truth labels that arrive later."),
        Q("What must be enabled on an endpoint before Model Monitor can check it?", "Data capture", ["Auto Scaling", "Multi-model hosting", "Serverless mode"],
          "Data capture writes request (and response) payloads to S3 for the monitoring jobs to read."),
        Q("What is SPICE in QuickSight?", "Its in-memory engine for imported data", ["A visual type", "A security group", "An Athena workgroup"],
          "Imported data in SPICE makes dashboards fast without querying the source each time."),
        Q("Which put_metric_alarm argument takes a percentile like p99?", "ExtendedStatistic", ["Statistic", "Threshold", "Period"],
          "Statistic accepts only SampleCount, Average, Sum, Minimum and Maximum."),
        Q("In what unit does SageMaker report ModelLatency?", "Microseconds", ["Milliseconds", "Seconds", "Minutes"],
          "A 500 ms alarm threshold is therefore 500000."),
        Q("Why tag every resource with project and team?", "Cost Explorer and Budgets can then split the bill by project",
          ["Tags make resources faster", "Untagged resources are deleted", "Tags are required by IAM"],
          "Without tags, one large bill cannot be traced to the work that caused it."),
        Q("A model was approved in the registry. What is the safest way to put it live?", "An automated deployment (e.g. EventBridge → Lambda) that updates the endpoint with a blue/green traffic shift",
          ["Deploy from a notebook cell", "Overwrite model.tar.gz in S3", "Restart the endpoint instance"],
          "Automated, gradual deployment from the registry keeps lineage and lets you roll back."),
        ],
}
QUIZ_INTROS = {
    1: "Test your knowledge of AWS global infrastructure, IAM users, roles and policies, the CLI and boto3, EC2 and Spot Instances, and S3 basics.",
    2: "Test your knowledge of S3 versioning, storage classes and lifecycle rules, RDS, DynamoDB, Redshift, and data lake design.",
    3: "Test your knowledge of Glue crawlers and ETL, Athena, EMR, Lambda and Glue DataBrew.",
    4: "Test your knowledge of SageMaker Studio and the Python SDK, training jobs, experiments and Debugger, deployment options, and Feature Store.",
    5: "Test your knowledge of Kinesis and Data Firehose, Step Functions, MWAA, EventBridge and SNS, and AWS Batch.",
    6: "Test your knowledge of SageMaker Pipelines and the Model Registry, Model Monitor, QuickSight, CloudWatch and cost control.",
}


def apply_content() -> list[str]:
    lf, log = LessonFile(FILE), []
    for key, (src, alt, cap, *pos) in FIGURES.items():
        if not lf.has(key, src):
            lf.insert_after(key, pos[0] if pos else 0, {"type": "figure", "src": src, "alt": alt, "caption": cap})
            log.append(f"figure   {key} ← {Path(src).stem}")
    for key, src, alt, cap, pos in MORE_FIGURES:
        if not lf.has(key, src):
            obj = {"type": "figure", "src": src, "alt": alt, "caption": cap}
            lf.insert_before_exercise(key, obj) if pos == "ex" else lf.insert_after(key, pos, obj)
            log.append(f"figure+  {key} ← {Path(src).stem}")
    for key, (lang, items) in MISTAKES.items():
        if not (lf.has(key, "type:`mistakes`") or lf.has(key, "type:'mistakes'")):
            lf.insert_after(key, -1, {"type": "mistakes", "lang": lang, "items": items})
            log.append(f"mistakes {key} ({len(items)})")
    for key, items in RESOURCES.items():
        if not (lf.has(key, "type:`resources`") or lf.has(key, "type:'resources'")):
            lf.insert_after(key, -1, {"type": "resources", "items": items})
            log.append(f"deeper   {key} ({len(items)})")
    for key, path in PRACTICE.items():
        lf.set_top_field(key, "practice", path)
    lf.save()
    txt = lf.path.read_text(encoding="utf-8")
    txt = re.sub(r"\{ type:`(\w+)`", r"{ type:'\1'", txt)

    def ex_lang(m):      # Python solutions coloured as Python, click-steps as plain text
        start = m.end()
        sol = txt[start:txt.find("` }", start)]
        lang = "python" if re.search(r"^\s*(import |from \w+ import )", sol, re.M) else "text"
        return m.group(0).replace("{ type: 'exercise',", "{ type: 'exercise', lang: '" + lang + "',")
    txt = re.sub(r"\{ type: 'exercise', (?!lang:)title:", ex_lang, txt)
    for wk, intro in QUIZ_INTROS.items():
        txt = re.sub(rf"(L\['{PREFIX}-w{wk}-quiz'\][^\n]*\n  \{{ type:'text', body:`<h2>[^<]*</h2><p>)[^<]*(</p>)", lambda m: m.group(1) + intro + m.group(2), txt)
    lf.path.write_text(txt, encoding="utf-8", newline="\n")
    return log


def build_sql() -> str:
    L = [f"-- {COURSE} — portal update (generated by tools/course_enhancements/{PREFIX}_course.py)",
         "-- Paste into Supabase → SQL Editor → Run. Safe to re-run. Student progress is untouched (lessons keep their ids).",
         "begin;", "",
         "-- 1) quiz explanation + code columns (harmless if they already exist)",
         "alter table public.quiz_questions add column if not exists explanation text;",
         "alter table public.quiz_questions add column if not exists code text;", ""]
    for key, title in LESSON_TITLES.items():
        L.append(f"update public.lessons set title = {sql_text(title)} where content_url = {sql_text(key)};")
    L += ["", "-- quizzes: 10 questions per week, balanced answer positions, with explanations",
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
        L.append("insert into public.quiz_questions (lesson_id, order_index, question, options, correct_index, explanation, code)")
        L.append("select l.id, v.o, v.q, v.opts, v.ci, v.ex, v.code from public.lessons l, (values\n" + ",\n".join(rows) +
                 f"\n) as v(o, q, opts, ci, ex, code) where l.content_url = '{PREFIX}-w{wk}-quiz';")
    L += ["", "commit;", "",
          f"-- check: expect {sum(len(v) for v in QUIZZES.values())} questions, answers spread over positions 0–3",
          "select correct_index, count(*) from public.quiz_questions q join public.lessons l on l.id = q.lesson_id",
          f"where l.content_url like '{PREFIX}-w%-quiz' group by 1 order by 1;"]
    path = ROOT / f"docs/private/sql/{PREFIX}-course.sql"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(L) + "\n", encoding="utf-8", newline="\n")
    return str(path.relative_to(ROOT))


if __name__ == "__main__":
    assert all(len(v) == 10 for v in QUIZZES.values())
    if "--sql-only" not in sys.argv:
        for line in apply_content():
            print(" ", line)
    print("  SQL →", build_sql())
