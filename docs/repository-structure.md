# Repository Structure Guide

This guide explains the repository structure for multiservice deployments containing multiple services or applications.

## Multi-Service Application Structure

Monorepo repositories contain multiple services or applications in a single repository. This structure is ideal for related microservices that share common dependencies and need coordinated deployments.

### Structure Overview

```text
.
├── .github/
│   ├── workflows/
│   │   └── ci.yml              # GitHub Actions CI/CD workflow
│   ├── params.yml              # CI/CD configuration parameters
│   └── CODEOWNERS              # Code review ownership configuration
├── service-a/                  # First service (e.g., API Gateway)
│   ├── src/                    # Application source code
│   │   ├── __init__.py
│   │   ├── __main__.py
│   │   └── main.py
│   ├── tests/                  # Unit and integration tests
│   │   ├── __init__.py
│   │   └── test_main.py
│   ├── helm/                   # Helm chart for service-a
│   │   ├── Chart.yaml
│   │   ├── values.yaml
│   │   ├── cluster-values/
│   │   │   ├── dev/
│   │   │   ├── nprd/
│   │   │   └── prd/
│   │   └── templates/
│   │       ├── deployment.yaml
│   │       └── service.yaml
│   ├── Dockerfile              # Container definition for service-a
│   └── Makefile                # Build file for service-a
├── service-b/                  # Second service (e.g., Auth Service)
│   ├── src/
│   │   └── main/
│   │       ├── java/
│   │       │   └── com/
│   │       │       └── example/
│   │       │           └── Application.java
│   │       └── resources/
│   │           └── application.yml
│   ├── src/test/
│   ├── helm/                   # Helm chart for service-b
│   │   ├── Chart.yaml
│   │   ├── values.yaml
│   │   ├── cluster-values/
│   │   └── templates/
│   ├── Dockerfile              # Container definition for service-b
│   └── pom.xml                 # Build file for service-b (Java)
├── service-c/                  # Third service (e.g., UI Service)
│   ├── src/
│   ├── public/
│   ├── tests/
│   ├── helm/                   # Helm chart for service-c
│   │   ├── Chart.yaml
│   │   ├── values.yaml
│   │   ├── cluster-values/
│   │   └── templates/
│   ├── Dockerfile              # Container definition for service-c
│   └── package.json            # Build file for service-c (Node.js)
├── shared/                     # Shared libraries and utilities
│   ├── common/
│   └── utils/
├── public-helm/                # Public Helm chart value overrides (Optional)
│   ├── apisix/
│   │   └── values.yaml
│   └── external-dns/
│       └── values.yaml
├── service-config.yml          # Service deployment configuration (MANDATORY)
├── public-helm-config.yml      # Public Helm configuration (Optional)
└── README.md
```

### Multi-Service Key Principles

#### Service Naming Conventions

⚠️ Rules: Use lowercase letters (a-z), numbers (0-9), and hyphens (-) only. Start with a letter, separate words with hyphens, keep names concise (2-4 words). Service names must be unique within your organization.

✅ Valid: user-service, payment-api, auth-service-v2 | ❌ Invalid: UserService, payment_gateway, auth service, 1st-service

#### Per-Service Build Files

Each service MUST have its own build file with language-specific configurations:

- **Python/Go**: `Makefile` in service directory (e.g., `service-a/Makefile`)
- **Java**: `pom.xml` or `build.gradle` in service directory (e.g., `service-b/pom.xml`)
- **Node.js**: `package.json` in service directory (e.g., `service-c/package.json`)

If a per-service build file is missing, the pipeline will look for it in the root directory as a fallback.

#### Separate Helm Charts

Each service MUST have its own Helm chart for independent deployment and configuration:

- **MANDATORY:** Helm chart directory must be located inside one of the service's `source_code_folders` (e.g., `{service-name}/helm/`)
- **MANDATORY:** The helm chart path must be specified in `service-config.yml` using the `helm_chart` field
- Each chart has its own `Chart.yaml`, `values.yaml`, and environment-specific overrides
- This ensures proper change detection and deployment triggers in the CI/CD pipeline

#### Dockerfile Placement

Each service MUST have its Dockerfile properly configured:

- **MANDATORY:** Dockerfile must be located inside one of the service's `source_code_folders` (e.g., `service-a/Dockerfile`)
- **MANDATORY:** The Dockerfile path must be specified in `service-config.yml` using the `dockerfile` field
- Each service should have its own Dockerfile for independent build configuration
- This ensures proper change detection and build triggers in the CI/CD pipeline

### Example: Multi-Language Monorepo

```text
.
├── .github/
│   ├── workflows/
│   │   └── ci.yml
│   ├── params.yml
│   └── CODEOWNERS
├── api-gateway/                # Python FastAPI
│   ├── src/
│   ├── tests/
│   ├── helm/
│   ├── Dockerfile
│   ├── Makefile
│   └── requirements.txt
├── auth-service/               # Java Spring Boot
│   ├── src/
│   │   ├── main/
│   │   └── test/
│   ├── helm/
│   ├── Dockerfile
│   └── pom.xml
├── user-service/               # Go
│   ├── cmd/
│   ├── internal/
│   ├── tests/
│   ├── helm/
│   ├── Dockerfile
│   ├── Makefile
│   └── go.mod
├── web-ui/                     # Node.js React
│   ├── src/
│   ├── public/
│   ├── tests/
│   ├── helm/
│   ├── Dockerfile
│   └── package.json
├── shared/
│   ├── proto/                  # Shared Protocol Buffers
│   ├── configs/                # Shared configurations
│   └── scripts/                # Shared build scripts
├── public-helm/                # Public Helm chart value (Optional)
│   ├── apisix/
│   │   └── values.yaml
│   └── external-dns/
│       └── values.yaml
├── service-config.yml
├── public-helm-config.yml
└── README.md
```

### Multi-Language Support - Language Version Overrides

For multi-service repositories with different programming languages, you can specify language-specific versions to install in the build environment. This is useful when the base Docker image doesn't include the required language version:

```yaml
parameters:
  # Language version overrides (optional)
  go_version: "1.25"          # Specify Go version (e.g., 1.22, 1.23, 1.25)
  java_version: "21"          # Specify Java version (e.g., 17, 21)
  node_version: "22"          # Specify Node.js version (e.g., 18, 20, 22)
  python_version: "3.13"      # Specify Python version (e.g., 3.10, 3.11, 3.13)
```

**How it works:**
- The CI/CD pipeline uses a base Docker image for builds
- If a service requires a language version not present in the base image, specify the version in `params.yml`
- The pipeline will automatically install the specified version during the build process
- This applies to all services using that language in the repository

### service-config.yml for Monorepo

The `service-config.yml` file is crucial for monorepo deployments. It defines each service with its specific paths including dockerfile, helm chart location, source code folders, build language, and target namespace.

For detailed configuration options, field definitions, and complete examples, see the [Service Configuration Guide](https://cpx-cicd-docs.cxepi.docs.us.csco.cloud/GitHub-Actions/References/Service-Config.md).

### Change Detection in Monorepo

The CI/CD pipeline intelligently detects changes in monorepo:

- Analyzes `service-config.yml` to identify modified services
- Builds and deploys only services with changes to:
    - Source code
    - Dockerfiles
    - Helm charts
    - Configuration files
- Skips services with no changes, reducing build time and deployment risk
