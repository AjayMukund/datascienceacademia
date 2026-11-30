"""Offline checks of Azure SDK calls used in the Azure course (no Azure account needed)."""
import inspect
import warnings

warnings.filterwarnings("ignore")


def chk(name, fn):
    try:
        r = fn()
        print(f"[{name}] -> {str(r)[:300]}")
    except Exception as e:  # noqa
        print(f"[{name}] {type(e).__name__}: {str(e)[:300]}")


def sig(f):
    return str(inspect.signature(f))[:400]


import azure.ai.ml as aml
from azure.ai.ml import automl, Input, Output, command, dsl
from azure.ai.ml.constants import AssetTypes, TabularTrainingMode
from azure.ai.ml.entities import AmlCompute, Data, Workspace

chk("aml version", lambda: aml.__version__)
chk("command_component in azure.ai.ml", lambda: hasattr(aml, "command_component"))
chk("mldesigner command_component", lambda: __import__("mldesigner").command_component)
chk("TabularTrainingMode", lambda: [m.name for m in TabularTrainingMode])
chk("automl.classification sig", lambda: sig(automl.classification))
chk("automl.forecasting sig", lambda: sig(automl.forecasting))
chk("ForecastingSettings", lambda: hasattr(automl, "ForecastingSettings") and sig(automl.ForecastingSettings))
chk("ClassificationJob.set_training sig", lambda: sig(automl.ClassificationJob.set_training))
chk("ClassificationJob.set_limits sig", lambda: sig(automl.ClassificationJob.set_limits))


def automl_urifile():
    j = automl.classification(compute="cpu-cluster", experiment_name="x", training_data=Input(type=AssetTypes.URI_FILE, path="azureml:x:1"),
                              target_column_name="churned", primary_metric="AUC_weighted")
    return j._to_rest_object() and "built"
chk("automl with URI_FILE input", automl_urifile)


def automl_mltable():
    j = automl.classification(compute="cpu-cluster", experiment_name="x", training_data=Input(type=AssetTypes.MLTABLE, path="azureml:x:1"),
                              target_column_name="churned", primary_metric="AUC_weighted", n_cross_validations=5,
                              enable_model_explainability=True)
    j.set_limits(timeout_minutes=60, trial_timeout_minutes=15, max_trials=20)
    j.set_training(allowed_training_algorithms=["LightGBM", "XGBoostClassifier", "RandomForest", "LogisticRegression", "GradientBoosting"])
    return j._to_rest_object() and "built ok"
chk("automl with MLTABLE + set_limits", automl_mltable)
chk("automl kwargs timeout in factory", lambda: automl.classification(compute="c", training_data=Input(type=AssetTypes.MLTABLE, path="azureml:x:1"),
                                                                       target_column_name="y", timeout_minutes=60, max_trials=20, trial_timeout_minutes=15).limits)
chk("AmlCompute sig", lambda: sig(AmlCompute.__init__))
chk("AmlCompute LowPriority", lambda: AmlCompute(name="g", size="Standard_NC4as_T4_v3", tier="LowPriority")._to_rest_object().properties.properties.vm_priority)
chk("AmlCompute low_priority", lambda: AmlCompute(name="g", size="Standard_NC4as_T4_v3", tier="low_priority")._to_rest_object().properties.properties.vm_priority)
from azure.ai.ml.operations import OnlineEndpointOperations, ComputeOperations, JobOperations
chk("online_endpoints.invoke sig", lambda: sig(OnlineEndpointOperations.invoke))
chk("compute.begin_update", lambda: hasattr(ComputeOperations, "begin_update") and sig(ComputeOperations.begin_update))
chk("dsl.pipeline sig", lambda: sig(dsl.pipeline))
from azure.ai.ml import entities as E
chk("AzureDataLakeGen2Datastore", lambda: sig(E.AzureDataLakeGen2Datastore.__init__))
chk("ResponsibleAIInsights in entities", lambda: hasattr(E, "ResponsibleAIInsights"))
chk("ManagedOnlineEndpoint sig", lambda: sig(E.ManagedOnlineEndpoint.__init__)[:200])
chk("load_job", lambda: hasattr(aml, "load_job"))


def pipe():
    prep = command(name="prep", code=".", command="python prep.py --raw ${{inputs.raw_data}} --train ${{outputs.train}}",
                   inputs={"raw_data": Input(type=AssetTypes.URI_FOLDER)}, outputs={"train": Output(type=AssetTypes.URI_FOLDER)},
                   environment="azureml://registries/azureml/environments/sklearn-1.5/labels/latest")

    @dsl.pipeline(compute="cpu-cluster", experiment_name="demo")
    def p(raw_data):
        s = prep(raw_data=raw_data)
        return {"out": s.outputs.train}
    j = p(raw_data=Input(path="azureml:x:1", type=AssetTypes.URI_FOLDER))
    return f"settings.default_compute={j.settings.default_compute} experiment={j.experiment_name}"
chk("dsl.pipeline compute=, experiment_name=", pipe)

# ── AI Search
from azure.search.documents.indexes.models import (SimpleField, SearchableField, SearchField, SearchFieldDataType, HnswAlgorithmConfiguration,
                                                   VectorSearchProfile, VectorSearch, SearchIndex, HnswParameters)
chk("SimpleField positional", lambda: SimpleField("id", SearchFieldDataType.String, key=True))
chk("HnswAlgorithmConfiguration positional", lambda: HnswAlgorithmConfiguration("hnsw"))
chk("VectorSearchProfile positional", lambda: VectorSearchProfile("p", "hnsw"))


def hnsw_dict():
    ix = SearchIndex(name="x", fields=[SimpleField(name="id", type=SearchFieldDataType.String, key=True)],
                     vector_search=VectorSearch(algorithms=[HnswAlgorithmConfiguration(name="hnsw", parameters={"m": 4, "efConstruction": 400})],
                                                profiles=[VectorSearchProfile(name="p", algorithm_configuration_name="hnsw")]))
    return ix._to_generated().vector_search.algorithms[0].parameters
chk("HNSW parameters as dict", hnsw_dict)
chk("HnswParameters", lambda: HnswParameters(m=4, ef_construction=400))
from azure.search.documents.models import VectorizedQuery
chk("VectorizedQuery sig", lambda: sig(VectorizedQuery.__init__))
from azure.search.documents import SearchClient
chk("SearchClient.search params", lambda: [p for p in inspect.signature(SearchClient.search).parameters][:40])

# ── Data Factory
import azure.mgmt.datafactory.models as M
chk("DatasetReference sig", lambda: sig(M.DatasetReference.__init__))
chk("PipelineReference sig", lambda: sig(M.PipelineReference.__init__))
chk("DatasetReference no type", lambda: M.DatasetReference(reference_name="X").type)
chk("Factory identity param", lambda: "identity" in inspect.signature(M.Factory.__init__).parameters)
from azure.mgmt.datafactory.operations import TriggersOperations
chk("triggers.begin_start", lambda: hasattr(TriggersOperations, "begin_start"))
chk("JsonSource exists", lambda: hasattr(M, "JsonSource"))

# ── Cosmos
from azure.cosmos import ContainerProxy
chk("query_items params", lambda: [p for p in inspect.signature(ContainerProxy.query_items).parameters])
chk("query_items_change_feed", lambda: hasattr(ContainerProxy, "query_items_change_feed"))

# ── pandas to_dict types
import pandas as pd
df = pd.DataFrame({"customer_id": ["C1"], "age": [34], "spend": [1.5]})
chk("iterrows to_dict types", lambda: {k: type(v).__name__ for k, v in next(df.iterrows())[1].to_dict().items()})
chk("records to_dict types", lambda: {k: type(v).__name__ for k, v in df.to_dict("records")[0].items()})
import json
chk("json dumps iterrows row", lambda: json.dumps(next(df.iterrows())[1].to_dict()))

# ── Functions
import azure.functions as func
chk("blob_trigger sig", lambda: sig(func.FunctionApp.blob_trigger))
chk("BlobSource", lambda: list(func.BlobSource))

# ── openai
import openai
chk("openai version / AzureOpenAI", lambda: (openai.__version__, hasattr(openai, "AzureOpenAI")))

# ── monitor query / cost / purview
import azure.monitor.query as mq
chk("monitor.query exports", lambda: [x for x in dir(mq) if "Client" in x])
from azure.monitor.query import LogsQueryClient
chk("query_workspace sig", lambda: sig(LogsQueryClient.query_workspace))
import azure.purview.datamap as pdm
chk("purview datamap exports", lambda: [x for x in dir(pdm) if not x.startswith("_")])
from azure.purview.datamap import DataMapClient
chk("DataMapClient ops", lambda: [x for x in dir(DataMapClient(endpoint="https://x.purview.azure.com", credential=None)) if not x.startswith("_")])
chk("purview.catalog importable", lambda: __import__("azure.purview.catalog"))
chk("applicationinsights importable", lambda: __import__("applicationinsights"))
chk("interpret.ext.blackbox", lambda: __import__("interpret.ext.blackbox"))
from azure.ai.documentintelligence import DocumentIntelligenceClient
chk("DI begin_analyze_document sig", lambda: sig(DocumentIntelligenceClient.begin_analyze_document))
