"""Pull real list prices from the public Azure Retail Prices API (no login) → JSON for the course charts."""
import json
import sys
import urllib.parse
import urllib.request

API = "https://prices.azure.com/api/retail/prices?api-version=2023-01-01-preview&$filter="


def q(flt):
    url, items = API + urllib.parse.quote(flt), []
    while url:
        d = json.load(urllib.request.urlopen(url, timeout=60))
        items += d["Items"]
        url = d.get("NextPageLink")
    return items


out = {}
REGIONS = ["centralindia", "eastus"]
VMS = ["Standard_D2s_v5", "Standard_D4s_v5", "Standard_D4s_v3", "Standard_DS2_v2", "Standard_DS3_v2", "Standard_E4s_v5",
       "Standard_NC4as_T4_v3", "Standard_NC24ads_A100_v4", "Standard_D4_v3"]
for reg in REGIONS:
    for vm in VMS:
        rows = q(f"serviceName eq 'Virtual Machines' and armRegionName eq '{reg}' and armSkuName eq '{vm}' and priceType ne 'DevTestConsumption'")
        keep = []
        for r in rows:
            if "Windows" in r["productName"] or "Low Priority" in r["skuName"]:
                continue
            keep.append({k: r.get(k) for k in ("skuName", "productName", "retailPrice", "unitOfMeasure", "type", "reservationTerm", "meterName")})
        out[f"vm|{reg}|{vm}"] = keep
        print(reg, vm, [(k["type"], k["reservationTerm"], k["skuName"], k["retailPrice"]) for k in keep][:6], file=sys.stderr)

for reg in REGIONS:
    rows = q(f"serviceName eq 'Storage' and armRegionName eq '{reg}' and productName eq 'General Block Blob v2' and type eq 'Consumption'")
    out[f"blob|{reg}"] = [{k: r.get(k) for k in ("skuName", "meterName", "retailPrice", "unitOfMeasure", "tierMinimumUnits")} for r in rows]
    rows = q(f"serviceName eq 'Storage' and armRegionName eq '{reg}' and productName eq 'Azure Data Lake Storage Gen2 Hierarchical Namespace' and type eq 'Consumption'")
    out[f"adls|{reg}"] = [{k: r.get(k) for k in ("skuName", "meterName", "retailPrice", "unitOfMeasure", "tierMinimumUnits")} for r in rows]
    rows = q(f"serviceName eq 'Azure Cosmos DB' and armRegionName eq '{reg}' and type eq 'Consumption'")
    out[f"cosmos|{reg}"] = [{k: r.get(k) for k in ("skuName", "meterName", "productName", "retailPrice", "unitOfMeasure")} for r in rows]
    rows = q(f"serviceName eq 'Azure Synapse Analytics' and armRegionName eq '{reg}' and type eq 'Consumption'")
    out[f"synapse|{reg}"] = [{k: r.get(k) for k in ("skuName", "meterName", "productName", "retailPrice", "unitOfMeasure")} for r in rows if "Serverless" in r["productName"] or "Serverless" in r["meterName"]]
    rows = q(f"serviceName eq 'Azure Databricks' and armRegionName eq '{reg}' and type eq 'Consumption'")
    out[f"dbx|{reg}"] = [{k: r.get(k) for k in ("skuName", "meterName", "productName", "retailPrice", "unitOfMeasure")} for r in rows]
json.dump(out, open(sys.argv[1], "w"), indent=1)
print("saved", sum(len(v) for v in out.values()), "rows", file=sys.stderr)
