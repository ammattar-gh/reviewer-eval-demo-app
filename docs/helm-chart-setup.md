# Helm Charts Setup

This guide provides comprehensive instructions for configuring Helm charts in your repository. Helm charts are used to deploy your application services to Kubernetes, and the pipeline manages these charts automatically, including version tagging and environment-specific configurations.

## Custom Application Helm Charts

Custom Helm charts are used to deploy your application services to Kubernetes. The pipeline manages these charts automatically, including version tagging and environment-specific configurations.

### File Structure

```text
.
├── .github/
│   ├── workflows/
│   │   └── ci.yml
│   ├── params.yml
│   └── CODEOWNERS
├── service/                    # Service Folder
│   ├── src/
│   ├── tests/
│   ├── helm/
│   │   ├── Chart.yaml          # Helm chart metadata and version info
│   │   ├── values.yaml         # Default values for all environments (includes image tag)
│   │   ├── cluster-values/     # Environment and region-specific value overrides
│   │   │   ├── dev/            # Dev environment (us-west-2 only)
│   │   │   │   └── usw2-eks01/
│   │   │   │       └── values.yaml
│   │   │   ├── nprd/           # Non-production environment (multi-region)
│   │   │   │   ├── usw2-eks01/
│   │   │   │   │   └── values.yaml
│   │   │   │   ├── apse2-eks01/
│   │   │   │   │   └── values.yaml
│   │   │   │   └── euc1-eks01/
│   │   │   │       └── values.yaml
│   │   │   ├── prod/           # Production environment (multi-region)
│   │   │   │   ├── usw2-eks01/
│   │   │   │   │   └── values.yaml
│   │   │   │   ├── apse2-eks01/
│   │   │   │   │   └── values.yaml
│   │   │   │   └── euc1-eks01/
│   │   │   │       └── values.yaml
│   │   │   ├── sandbox/        # Sandbox environment (us-west-2 only, for SBX repos)
│   │   │   │   └── usw2-eks01/
│   │   │   │       └── values.yaml
│   │   │   └── onprem/         # Coming Soon - On-Premise deployment support
│   │   │       └── values.yaml
│   │   └── templates/          # Kubernetes resource templates
│   │       ├── _helpers.tpl    # Template helper functions
│   │       ├── deployment.yaml # Deployment configuration
│   │       ├── service.yaml    # Service configuration
│   │       ├── NOTES.txt       # Post-installation notes
│   │       └── pvc.yaml        # Persistent Volume Claims (optional)
│   ├── Dockerfile
│   └── Build-File              # Makefile (Python/Go), pom.xml (Java), or package.json (Node.js)
├── public-helm/                # Public Helm Chart (Optional)
│   ├── apisix/
│   │   └── values.yaml
│   └── external-dns/
│       └── values.yaml
├── service-config.yml
├── public-helm-config.yml
└── README.md
```

**Configuration Requirements:**

- **MANDATORY:** The helm chart folder must be located inside one of the service's `source_code_folders` as defined in `service-config.yml`. This ensures proper change detection and deployment triggers.
- The `values.yaml` file is mandatory inside each service folder's **helm/** folder and contains default values for all environments. This can be called as by default values file
- To override values for specific environments, create environment-specific values files in the `cluster-values/<env>/<cluster>/values.yaml` structure (e.g., `cluster-values/nprd/usw2-eks01/values.yaml`)
- Chart name in `Chart.yaml` must match both the Docker repository name in JFrog Artifactory and the service name defined in [`service-config`](../service-config.yml)
- The pipeline automatically updates image tags in by default `values.yaml` inside service's helm/values.yaml file during CI/CD execution

**Multi-Region Support:**

Supported AWS regions and their cluster names:
- `us-west-2` (Oregon) - **usw2-eks01**
- `ap-southeast-2` (Sydney) - **apse2-eks01**
- `eu-central-1` (Frankfurt) - **euc1-eks01**

**Environment-Specific Region Support:**
- **dev** and **sandbox** environments: Only `us-west-2` region (usw2-eks01) is supported
- **nprd** and **prod** environments: All three regions are supported (usw2-eks01, apse2-eks01, euc1-eks01)

!!! info "Missing Cluster Values Impact"
    **IMPORTANT:** If a `cluster-values/<env>/<cluster>/values.yaml` file is missing for a specific environment and region combination, CDRO will **skip deployment** to that environment and region. The deployment stage will appear as skipped in the pipeline (see screenshot below).
    
    To enable deployment to specific regions, create cluster-specific values files:
    - For **nprd** environment: Create values files for all three regions (usw2-eks01, apse2-eks01, euc1-eks01)
    - For **prod** environment: Create values files for all three regions (usw2-eks01, apse2-eks01, euc1-eks01)
    - For **dev** environment: Create values file only for usw2-eks01
    - For **sandbox** environment: Create values file only for usw2-eks01
    
    ![Skipped Deployment Stage](path/to/screenshot.png)

!!! warning "Image Tag Management"
    **CRITICAL:** The `tag` field should **ONLY** be defined in the base `helm/values.yaml` file. **DO NOT** include the `tag` field in any `cluster-values/<env>/<cluster>/values.yaml` files. The pipeline manages image tags centrally, and including tags in cluster-specific files will cause deployment issues.

!!! info "Image Repository Configuration"
    Update the common `values.yaml` file in your **helm/** folder with the Docker image repository path: `058264500729.dkr.ecr.us-west-2.amazonaws.com/cxp-docker/<path_of_image>`.

!!! warning "Helm Chart Location Requirement"
    The helm chart directory **MUST** be placed inside one of the service's `source_code_folders` defined in `service-config.yml`. For example, if your service is defined as:
    ```yaml
    service-a:
      source_code_folders:
        - "service-a"
      helm_chart: "service-a/helm"
    ```
    The helm chart path `service-a/helm` must be within the `service-a` folder structure.

!!! info "Environment-Specific Requirements"
    - **Dev environment:** Override only deployment settings (replicas, resources). Image repository path is inherited from base `values.yaml`.
    - **nprd/Prod environments:** Must explicitly specify the image repository path in addition to any deployment setting overrides.

**Example: Base values.yaml Structure**

The base `helm/values.yaml` file should contain default values for all environments, including the image tag:

```yaml
image:
  repository: 058264500729.dkr.ecr.us-west-2.amazonaws.com/cxp-docker/my-service
  tag: "1.0.0"  # Tag is ONLY defined here, not in cluster-values files
  pullPolicy: IfNotPresent
replicaCount: 1
service:
  type: ClusterIP
  port: 8090
resources:
  limits:
    cpu: "500m"
    memory: "2Gi"
  requests:
    cpu: "500m"
    memory: "1Gi"
```

**Environment and Region-Specific Overrides:**

Environment-specific values are merged with the base `values.yaml`. **IMPORTANT:** Each region requires its own cluster-values file with the region-specific ECR repository URL.

!!! info "Region-Specific ECR Repositories"
    Each cluster-values file must specify the ECR repository URL matching its AWS region:
    - **usw2-eks01**: `058264500729.dkr.ecr.us-west-2.amazonaws.com/cxp-docker/<path>`
    - **apse2-eks01**: `058264500729.dkr.ecr.ap-southeast-2.amazonaws.com/cxp-docker/<path>`
    - **euc1-eks01**: `058264500729.dkr.ecr.eu-central-1.amazonaws.com/cxp-docker/<path>`

**Dev Environment** (us-west-2 only):

```yaml
# cluster-values/dev/usw2-eks01/values.yaml
---
# Cluster-specific values for dev environment in usw2-eks01
replicaCount: 1
image:
  repository: 058264500729.dkr.ecr.us-west-2.amazonaws.com/cxp-docker/pilot-cx-testing/my-service
  pullPolicy: IfNotPresent
  # Note: No 'tag' field here - managed in base values.yaml
service:
  type: ClusterIP
  port: 8090
resources:
  limits:
    cpu: 500m
    memory: 2Gi
  requests:
    cpu: 500m
    memory: 1Gi
```

**Nprd Environment** (multi-region support):

```yaml
# cluster-values/nprd/usw2-eks01/values.yaml
---
# Cluster-specific values for nprd environment in usw2-eks01
replicaCount: 1
image:
  repository: 058264500729.dkr.ecr.us-west-2.amazonaws.com/cxp-docker/pilot-cx-testing/my-service
  pullPolicy: IfNotPresent
service:
  type: ClusterIP
  port: 8090
resources:
  limits:
    cpu: 500m
    memory: 2Gi
  requests:
    cpu: 500m
    memory: 1Gi
```

```yaml
# cluster-values/nprd/apse2-eks01/values.yaml
---
# Cluster-specific values for nprd environment in apse2-eks01
replicaCount: 1
image:
  repository: 058264500729.dkr.ecr.ap-southeast-2.amazonaws.com/cxp-docker/pilot-cx-testing/my-service
  pullPolicy: IfNotPresent
service:
  type: ClusterIP
  port: 8090
resources:
  limits:
    cpu: 500m
    memory: 2Gi
  requests:
    cpu: 500m
    memory: 1Gi
```

```yaml
# cluster-values/nprd/euc1-eks01/values.yaml
---
# Cluster-specific values for nprd environment in euc1-eks01
replicaCount: 1
image:
  repository: 058264500729.dkr.ecr.eu-central-1.amazonaws.com/cxp-docker/pilot-cx-testing/my-service
  pullPolicy: IfNotPresent
service:
  type: ClusterIP
  port: 8090
resources:
  limits:
    cpu: 500m
    memory: 2Gi
  requests:
    cpu: 500m
    memory: 1Gi
```

**Prod Environment** (multi-region support):

```yaml
# cluster-values/prod/usw2-eks01/values.yaml
---
# Cluster-specific values for prod environment in usw2-eks01
replicaCount: 1
image:
  repository: 058264500729.dkr.ecr.us-west-2.amazonaws.com/cxp-docker/pilot-cx-testing/my-service
  pullPolicy: IfNotPresent
service:
  type: ClusterIP
  port: 8090
resources:
  limits:
    cpu: 500m
    memory: 2Gi
  requests:
    cpu: 500m
    memory: 1Gi
```

```yaml
# cluster-values/prod/apse2-eks01/values.yaml
---
# Cluster-specific values for prod environment in apse2-eks01
replicaCount: 1
image:
  repository: 058264500729.dkr.ecr.ap-southeast-2.amazonaws.com/cxp-docker/pilot-cx-testing/my-service
  pullPolicy: IfNotPresent
service:
  type: ClusterIP
  port: 8090
resources:
  limits:
    cpu: 500m
    memory: 2Gi
  requests:
    cpu: 500m
    memory: 1Gi
```

```yaml
# cluster-values/prod/euc1-eks01/values.yaml
---
# Cluster-specific values for prod environment in euc1-eks01
replicaCount: 1
image:
  repository: 058264500729.dkr.ecr.eu-central-1.amazonaws.com/cxp-docker/pilot-cx-testing/my-service
  pullPolicy: IfNotPresent
service:
  type: ClusterIP
  port: 8090
resources:
  limits:
    cpu: 500m
    memory: 2Gi
  requests:
    cpu: 500m
    memory: 1Gi
```

### Sandbox Environment

The **sandbox** environment is specifically designed for sandbox-type repositories (e.g., `ciq-sbx-*` repos) and provides an isolated testing environment.

**Key Characteristics:**
- Only available in sandbox-specific repositories (SBX repos)
- Supports **us-west-2 region only** (usw2-eks01 cluster)
- SAAS repositories (`ciq-saas-*`) should **NOT** include a sandbox folder
- SBX repositories should **ONLY** have the sandbox environment folder (no dev/nprd/prod)

**Sandbox Environment Configuration:**

```yaml
# cluster-values/sandbox/usw2-eks01/values.yaml
---
# Cluster-specific values for sandbox environment in usw2-eks01
replicaCount: 1
image:
  repository: 058264500729.dkr.ecr.us-west-2.amazonaws.com/cxp-docker/pilot-cx-testing/my-service
  pullPolicy: IfNotPresent
service:
  type: ClusterIP
  port: 8090
resources:
  limits:
    cpu: 500m
    memory: 2Gi
  requests:
    cpu: 500m
    memory: 1Gi
```

!!! warning "Repository Type and Environment Structure"
    - **SAAS Repositories** (ciq-saas-multi-service, ciq-saas-service-*): Include dev, nprd, and prod folders only
    - **SBX Repositories** (ciq-sbx-multi-service): uses sandbox folder only

!!! info "Future Enhancement: On-Premise Support"
    In future releases, support for on-premise JFrog configurations will be available. For on-premise deployments, environment-specific values should be placed in `helm/cluster-values/onprem/values.yaml`.

### Public Helm Charts

Public Helm charts are third-party or community Helm charts that your application depends on. These are managed separately using `public-helm-config.yml`.

**Configuration File: public-helm-config.yml**

This configuration file defines third-party Helm charts required by your application, specifying the chart name, version, source repository, target namespace, and optional value overrides.

**Example Configuration:**

- To override any metadata of public helm charts, you can create a folder for the service under `public-helm` and add a `values.yaml`. Refer this [example](https://github.com/CXEPI/cxp-infra-k8s-deployment/)

```yaml
public_helm:
  apisix:
    chart: "apisix"
    version: "2.10.0"
    source: "oci://058264500729.dkr.ecr.us-west-2.amazonaws.com/cxp-public-helm"
    namespace: apisix
    override_values: public_helm/apisix
  external-dns:
    chart: "external-dns"
    version: "8.7.4"
    source: "https://artifactory.devhub-cloud.cisco.com/artifactory/cx-platform-public-helm"
    namespace: external-dns
```

!!! note "Public Helm Prerequisites"
    Pull public helm and push to JFrog via [cx-public-helm-hub](https://github.com/CXEPI/cx-public-helm-hub) repository pipeline is a prerequisite step for public helm deployment. Refer to [public-helm-release-to-jfrog](../../GitHub-Actions/Pipeline-flavors/CX-Platform-Pipelines/public-helm-release-to-jfrog.md) for instructions on how to pull helm from public sources and push to internal JFrog.
