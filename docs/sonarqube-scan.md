# SonarQube

SonarQube provides [static code analysis](https://en.wikipedia.org/wiki/Static_program_analysis) in GitHub Actions pipelines to detect code quality issues, vulnerabilities, and security flaws without executing the code.

!!! info
    Access SonarQube at [sonar.us-east.devhub-cloud.cisco.com](https://sonar.us-east.devhub-cloud.cisco.com/projects?sort=coverage) (delivered by [Cisco EngIT](https://runon.cisco.com/c/r/runon/Services/devops_sonarqube/ov/sonarqube_overview.html#devops_sonarqube-sonarqube))

📚 **For a quick overview of code coverage configuration and quality thresholds, see [README - Code Coverage & Quality](../README.md#code-coverage--quality)**

## Monorepo Application [Multi-Service]

We have integrated SonarQube/SonarCloud scanning into our monorepo to automate static code analysis across services written in Go, Node.js, Python, and Java. Developers must configure their build process to generate coverage files for each service, which are then collected by the pipeline and consolidated into a single SonarQube project for comprehensive analysis.

**Supported Pipelines:**

- `cxp-eks-service-deploy.yml`
- `cxp-os-service-deploy.yml`
- `cxp-sbx-eks-fast-track-deploy.yml`

### Service-config.yml is mandatory

The `service-config.yml` file is mandatory and must be set up as per the [service-config.yml](../service-config.yml). This file defines service-specific parameters including dockerfile paths, source code folders, Helm charts, target namespaces, and build languages for each service in your monorepo.

### Configuration Parameters

Configure the following parameters in `.github/params.yml` to control SonarQube analysis:

**Required Parameters:**

```yaml
parameters:
    sonar_exclusions: "folderB/**,folderA/**,**/folderC/**"  # Files/directories to exclude from analysis (glob pattern)
```

**Optional Parameters:**

```yaml
parameters:
    sonar_sources: "service-a,service-b"  # Comma-separated list of folders containing source code (defaults to '.' if not specified)
    sonar_test_inclusions: "**/*Test.java,**/*Tests.py"  # Wildcard patterns defining test files to include in analysis
    sonar_tests: "tests/**,test/**"  # Paths to test directories (for Python, Go, and Node.js only; not supported for Java)
    sonar_coverage_exclusions: "**/test/**,**/mock/**"  # Files/folders to exclude from coverage calculation
    sonar_quality_gate_wait: true  # Wait for quality gate results (default: true)
    java_binaries_path: "**/target/classes"  # Required for Java applications: path where .class files reside after build
    skip_sonar: false  # Completely skip Sonar analysis (default: false). Set to 'true' temporarily while setting up coverage
    exempted_sonar_services: "service1,service2"  # (Monorepo only) Services to skip in the Sonar scan, upload, and cache operations
```

!!! info
    If a service-level build file (`Makefile` for Go/Python, `pom.xml` for Java, `package.json` for Node.js) is present → coverage should be generated at the service level and mention the source in `sonar_sources` in params.yml. If a root-level build file is present → coverage should be generated at the root by default.

!!! info "Single-Service Monorepo with Root-Level Build"
    For monorepo configurations with only one service and a build file at the root level (not service level), the pipeline automatically skips the monorepo-specific Sonar scan job. The traditional build-stage sonar-scan handles the analysis and upload instead. This occurs because the pipeline defaults to root-level builds when service-level build files are not found.

!!! warning
    SonarQube calculates coverage by mapping the coverage report to the source files it analyzes. If the paths in the coverage report do not align with the files included/excluded in SonarQube analysis, the reported coverage will be incorrect. Passing these parameters ensures consistent scope between coverage generation and SonarQube analysis.

!!! warning "Required for Node.js and Go Applications"
    If your application is written in Go or Node.js, you **must** specify `go_version` and `node_version` respectively. These versions are critical for SonarQube analysis and coverage calculation

### Sonar Coverage Threshold (Optional)

In `.github/workflows/ci.yml`, configure coverage threshold and other optional parameters:

```yaml
name: CVI
jobs:
    CODE-CI:
        uses: CXEPI/cpx-code-ci/.github/workflows/<workflow-name>@<latesttag>
        with:
            sonar_coverage_threshold: "75"  # Default: 60 (minimum enforced)
        secrets: inherit
```

#### "Pipeline vs SonarQube Quality Gate Thresholds"

**Two separate thresholds must be met:**

1. **Pipeline Threshold (per-service)**: The `sonar_coverage_threshold` parameter enforces a minimum coverage per service in monorepo setups. Default is 60%, with a minimum enforced value of 60%. This validates each service individually during the pipeline execution.

2. **SonarQube Quality Gate (overall)**: The SonarQube portal enforces its own Quality Gate threshold based on your project's Quality Profile. As of today, the overall coverage threshold is **80%** to meet the Quality Gate requirements.

**Important**: Even if each service in your workflow meets the 60% (or higher) pipeline threshold, the **overall project coverage must reach 80%** as displayed in the SonarQube portal to pass the Quality Gate.

!!! infor "sonar_coverage_threshold by Default"
    The default `sonar_coverage_threshold` is `60%` if not mentioned. `sonar_coverage_threshold` cannot be set below 60%. If a value lower than 60% is specified, the pipeline will enforce a minimum of 60%. If a higher value is provided, the pipeline will use that value_

!!! info "Bypass Coverage Threshold [Not Recommended]"
    To bypass coverage threshold validation, configure it as a **repository action variable** in GitHub. Navigate to **Settings → Secrets and variables → Actions → Variables** and create variable `BYPASS_SONAR_COVERAGE_THRESHOLD` with value `true`. This allows temporary bypass without modifying workflow files. **Note:** This applies only to monorepo setups.

**Code coverage data** is captured for runtime files generated during the workflow execution. You can view this coverage information in the workflow step under Sonar Scan Publish as well.

- Code coverage set at 60%

![Sonar Scan](/assets/Images/GitHub-Actions/Sonar/sonarscan_monorepo_sample1.png)
![Sonar Scan](/assets/Images/GitHub-Actions/Sonar/sonarscan_monorepo_sample2.png)

- Code coverage set at less than 60%

![Sonar Scan](/assets/Images/GitHub-Actions/Sonar/sonarscan_monorepo_sample3.png)

- Code coverage set at more than 60%

![Sonar Scan](/assets/Images/GitHub-Actions/Sonar/sonarscan_monorepo_sample4.png)

## Cache Behavior

Coverage reports from default branch builds are cached using key `sonar-cache-<branch>-<commit-sha>`. This allows PR scans to compare against the baseline coverage and show only changes introduced in the PR.

!!! info "Exempted Services"
    Services listed in `exempted_sonar_services` are excluded from the Sonar scan, upload to SonarQube, and cache operations. This means coverage reports for exempted services will not be collected, uploaded, or cached.

---