# Sample failure logs — realistic examples from AKS/Azure/Databricks environments

SAMPLE_LOGS = [
    {
        "context": "GitLab CI - AKS Deployment Pipeline - Production",
        "log_text": """
Running pipeline: deploy-to-aks-prod
Stage: deploy
Runner: gitlab-runner-aks-7ep-01

$ kubectl apply -f k8s/deployment.yaml --namespace edp-data
Error from server (ServiceUnavailable): error when applying patch:
{"metadata":{"annotations":{"kubectl.kubernetes.io/last-applied-configuration":...}}
to:
Resource: "apps/v1, Resource=deployments", GroupVersionKind: "apps/v1, Kind=Deployment"
Name: "dsar-api-prod", Namespace: "edp-data"
Patch: Strategic merge patch
The request is invalid: spec.template.spec.containers[0].image: 
  Invalid value: "edpregistry.azurecr.io/dsar-api:latest": 
  Failed to pull image: rpc error: code = Unknown 
  desc = failed to pull and unpack image: 
  failed to resolve reference "edpregistry.azurecr.io/dsar-api:latest": 
  unexpected status code 401 Unauthorized

Error: Job failed: exit code 1
Pipeline duration: 00:02:14
"""
    },
    {
        "context": "Azure DevOps - Databricks Job Validation - UAT",
        "log_text": """
Task: DatabricksJobCloner_v2
Environment: UAT
Job: DBKS_POS_PUMP_TEST_STREAM_INGESTION

Cloning job ID 97603156533044 to UAT...
Fetching source job configuration... OK
Validating tags...

ERROR: Tag validation failed
  Field: creation_method
  Value provided: "ingestion_pipeline,manual"
  Allowed values: ["iac", "ingestion_pipeline", "manual", "spark", "sql"]
  Error: Multi-value tags not permitted. Field accepts single value only.

Job clone aborted.
Rolling back changes...
Rollback complete.

Exit code: 1
Duration: 00:00:45
Triggered by: mpat3292
"""
    },
    {
        "context": "Kubernetes Pod - OpenTelemetry Export - DEV Cluster aksd-apic-002",
        "log_text": """
[2026-03-15 14:23:11] INFO  Starting OpenTelemetry collector...
[2026-03-15 14:23:11] INFO  Exporter configured: endpoint=http://otel-collector:4318
[2026-03-15 14:23:12] INFO  Attempting to export telemetry batch (245 spans)
[2026-03-15 14:23:42] ERROR Export failed after 30s timeout
  error: Post "http://172.18.146.55:4318/v1/traces": 
  dial tcp 172.18.146.55:4318: connect: connection timed out
[2026-03-15 14:23:42] WARN  Retrying export (attempt 2/3)...
[2026-03-15 14:24:12] ERROR Export failed after 30s timeout
[2026-03-15 14:24:12] WARN  Retrying export (attempt 3/3)...
[2026-03-15 14:24:42] ERROR All retry attempts exhausted. Dropping 245 spans.
  Possible cause: Network policy blocking egress to port 4318
  Source VNET: VNET-AKS-DEV (172.18.146.0/23)
  Target: Databricks workspace dde-dev-dbks-w1
  Required: VNet peering or firewall rule for port 4318
"""
    },
    {
        "context": "GitLab CI - Docker Build - fuel-api - AKS-7EP-DEV-02",
        "log_text": """
Stage: build
Image: python:3.11-alpine

Step 4/12 : RUN pip install -r requirements.txt
 ---> Running in a3f9b2c1d4e5
Collecting lz4==4.3.2
  Downloading lz4-4.3.2.tar.gz (171 kB)
  Installing build dependencies... done
  Getting requirements to build wheel... done
  Installing backend dependencies... done
error: command 'gcc' failed: No such file or directory

ERROR: Failed building wheel for lz4
  The lz4 package requires C compilation tools.
  Alpine Linux requires: gcc musl-dev python3-dev

Hint: Add to Dockerfile before pip install:
  RUN apk add --no-cache gcc musl-dev python3-dev

Build failed at step 4/12
Exit code: 1
Duration: 00:03:22
"""
    },
    {
        "context": "Azure Pipeline - Log4j Vulnerability Patch Validation - MSDW-ERWIN-A01",
        "log_text": """
Running: post-patch validation scan
Target: MSDW-ERWIN-A01
Patch applied: KB 4383332 (Quest erwin Log4j patch)

Scanning for vulnerable Log4j versions...

FOUND: C:\Program Files\erwin\Mart Portal\MartApp\ER360.jar
  BOOT-INF/lib/log4j-core-2.24.3.jar
  Status: VULNERABLE (CVE-2026-34480 requires >= 2.24.4)

FOUND: C:\Program Files\erwin\Mart Portal\MartApp\MartJobScheduler.jar  
  BOOT-INF/lib/log4j-core-2.20.0.jar
  Status: VULNERABLE

FOUND: C:\Program Files\erwin\Mart Portal\MartApp\MartPortal.jar
  BOOT-INF/lib/log4j-core-2.20.0.jar  
  Status: VULNERABLE

Patch validation: FAILED
Components remediated: 1/4
Compliance deadline: 2026-06-13
Vendor case: #03110242
"""
    }
]
