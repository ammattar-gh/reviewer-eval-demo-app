# CIQ SaaS Python Template

A production-ready Python microservice template for deploying containerized applications to Amazon EKS (Elastic Kubernetes Service) using CI/CD automation with CDRO (CloudBees Delivery and Release Orchestration).

> **📝 Template Repository:** This is a template repository. Service names like `service-p1` used throughout this repository are **examples only**. When using this template, replace them with your own unique service names following the naming conventions.

## Overview

Production-ready Python microservice template with Docker, Helm, GitHub Actions CI/CD, and automated EKS deployments. Includes security scanning, code quality enforcement, and a sample FastAPI application.

### Current Services

This repository contains one example service:
- **service-p1**: Python-based FastAPI application

📚 **For service naming conventions and guidelines, see [Repository Structure Guide - Service Naming Conventions](docs/repository-structure.md#service-naming-conventions)**

## Repository Structure

📚 **For comprehensive repository structure guidelines and examples, see [Repository Structure Guide](docs/repository-structure.md)**

> **Configuration Files:**
> - **[`service-config.yml`](service-config.yml)**: Required for CI/CD pipeline configuration
> - **[`public-helm-config.yml`](public-helm-config.yml)**: Configure [public Helm settings](docs/helm-chart-setup.md#public-helm-charts)

## Code Coverage & Quality

📚 **For detailed SonarQube configuration, coverage settings, and quality gate information, see [SonarQube Scan Guide](docs/sonarqube-scan.md)**

## Getting Started

### Prerequisites

📚 **For complete onboarding steps, see [CPX Onboarding Guide](https://cpx-cicd-docs.cxepi.docs.us.csco.cloud/Onboarding/overview)** 

### Configuration Files to Update

#### 1. **`.github/workflows/ci.yml`** (CI/CD Workflow)
Configure your CI/CD workflow settings in [`.github/workflows/ci.yml`](.github/workflows/ci.yml). Update workflow name, classification, profile-name, and other deployment parameters as needed.

> ⚠️ **Important:** Replace `@main` in [`.github/workflows/ci.yml`](.github/workflows/ci.yml) with the latest version tag from [CPX-CODE-CI Releases](https://github.com/CXEPI/CPX-CODE-CI/releases) (e.g., `@v3.1.3`) for production stability.

#### 2. **`.github/params.yml`** (CI/CD Parameters)
Update [`.github/params.yml`](.github/params.yml#L5) with:
- track_name, lead_developer, lint_tool
- Corona security settings and Webex notification room IDs
- Python version override (if needed): `python_version`
- CDRO approval groups for dev, nprd, and prod environments

📚 **For language version configuration, see [Repository Structure Guide - Multi-Language Support](docs/repository-structure.md#multi-language-support---language-version-overrides)**

#### 3. **`.github/CODEOWNERS`** (Code Review Ownership)
Update team ownership in [`.github/CODEOWNERS`](.github/CODEOWNERS) with your GitHub organization and team name.

#### 4. **[`service-config.yml`](service-config.yml)** ⚠️ **MANDATORY - DO NOT REMOVE**

This file is **MANDATORY** in the repository root and defines all service configurations for the CI/CD pipeline.

**Required Fields:**
- `dockerfile`: Path to the Dockerfile for building the service image
- `source_code_folders`: List of folders containing source code (first path should contain the build file, e.g., Makefile)
- `helm_chart`: Path to the Helm chart directory for deployment
- `build_language`: Programming language (python)
- `target_namespace`: Kubernetes namespace for deployment (e.g., production, staging, dev, cicd-demo)

**Optional Fields:**
- `skip_helm_chart`: Boolean to skip Helm chart deployment for this service (default: false)
- `docker_platform`: Target platform architecture for build (e.g., arm64, amd64, multi-arch) - defaults to amd64

**Important Notes:**
1. File structure must be preserved exactly as shown in the example
2. Multiple services can be defined under the `services:` key
3. First entry in `source_code_folders` should contain the build file (e.g., Makefile)

#### 5. **Helm Chart Configuration**

📚 **For detailed Helm chart configuration, values overrides, and public Helm charts setup, see [Helm Charts Setup Guide](docs/helm-chart-setup.md)**

## Deployment Workflow

1. **Code Push** triggers **GitHub Actions** workflow automatically
2. **Build & Test**: Dependencies installed, **linting** (ruff/black), unit tests, **security scans** (**TruffleHog**, **ClamAV**, **Corona**, **Wiz**, **SonarQube** - auto-enabled on **main branch**, disabled on PRs by default)
3. **Docker Image**: Application packaged and pushed to **AWS ECR** (and Edge/Artifactory if enabled)
4. **Helm Deployment**: Services deployed to **EKS clusters** - automatic for **Dev/Stage**, requires **CDRO approval** for **Production**
5. **Post-Deployment**: Notifications sent to configured **Webex rooms**

## Published Image Paths

The following table shows where Docker images and Helm charts are published based on workflow type and target environment:

| Workflow Type | Image Type | Target Env | Path |
|---------------|------------|------------|------|
| Standard | Helm | On-Prem | https://engci-maven.cisco.com/artifactory/cx-edge-cxue-generic/charts |
| Standard | Helm | On-Prem | oci://058264500729.dkr.ecr.us-west-2.amazonaws.com/cxp-helm |
| Standard | Docker | On-Prem | https://engci-maven.cisco.com/artifactory/cx-edge-cxue-generic/images |
| Standard | Docker | SAAS | oci://058264500729.dkr.ecr.us-west-2.amazonaws.com/cxp-docker |
| Standard | Public Helm | SAAS | 058264500729.dkr.ecr.us-west-2.amazonaws.com/cxp-public-helm |

| Workflow Type | Image Type | Target Env | Path |
|---------------|------------|------------|------|
| Sandbox | Docker | SAAS | 011528256890.dkr.ecr.us-west-2.amazonaws.com/ecr/sandbox |
| Sandbox | Helm | SAAS | 058264500729.dkr.ecr.us-west-2.amazonaws.com/cxp-helm |
| Sandbox | Public Helm | SAAS | 058264500729.dkr.ecr.us-west-2.amazonaws.com/cxp-public-helm |

## Optional: Sandbox Fast Track Deployment

!!! info "Sandbox deployment only applicable for CPX Platform services and not for application teams"
    This sandbox deployment workflow is exclusively available for CPX Platform services. Application teams should use the standard CI/CD workflow.

For quick testing and development without validation or security scans, refer to the sandbox deployment workflow in the multi-service repository:

**Reference File**: [ciq-saas-multi-service/.github/workflows/sbx.yml](https://github.com/CXEPI/ciq-saas-multi-service/blob/main/.github/workflows/sbx.yml)

⚠️ **Note**: This workflow is for sandbox/development environments only. Production deployments should always use the standard `ci.yml` workflow with full validation.

📚 **Reference**: [Sandbox EKS Deployment Documentation](https://cpx-cicd-docs.cxepi.docs.us.csco.cloud/GitHub-Actions/Pipeline-flavors/CX-Platform-Pipelines/sbx-eks-service-deployment/)

## Support

For issues or questions:
- Contact the lead developer specified in `params.yml`
- Check GitHub Issues in this repository
- Refer to internal [Official Documentation](https://cpx-cicd-docs.cxepi.docs.us.csco.cloud/GitHub-Actions/Pipeline-flavors/CX-Platform-Pipelines/eks-service-deployment/#repository-structure).

## License

Internal Cisco project - All rights reserved.

