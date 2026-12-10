# SmartRecruit AI V2 - Security Policy

## 1. Project scope

SmartRecruit AI V2 is an academic research project
combining Data Science, Machine Learning, Generative AI,
MLOps and LLMOps.

The project is not certified for production recruitment
or autonomous employment decisions.

## 2. Supported versions

| Version | Scope | Maintenance status |
|---|---|---|
| 2.1.x | MLOps maturity development | Active development |
| 2.0.x | Original academic baseline | Archived baseline |
| Earlier versions | Historical development | Not actively maintained |

Security maintenance is provided on a best-effort basis.

No commercial support or guaranteed service level is offered.

## 3. Reporting a vulnerability

Report suspected vulnerabilities privately through
GitHub private vulnerability reporting, if enabled.

Repository security page:

https://github.com/cesarrodriguezpablos-23/master-data-science-project-tfm/security

If private reporting is unavailable, request a private
communication channel from the project maintainer.

Do not publish exploitable details in public issues.

A vulnerability report should include:

- Affected component and version.
- Description of the security issue.
- Potential impact.
- Reproduction steps using synthetic information.
- Suggested mitigation, if available.

Never include active credentials or real candidate data.

## 4. Vulnerability handling

The proposed response process is:

1. Receive and acknowledge the report.
2. Assess severity and affected components.
3. Reproduce the issue in an isolated environment.
4. Implement an appropriate mitigation.
5. Add regression tests where practical.
6. Validate the fix through automated quality checks.
7. Coordinate disclosure when appropriate.

Response times depend on maintainer availability.

## 5. Credential management

API keys and authentication credentials must remain
outside the version-controlled repository.

Required practices:

- Store local credentials in an excluded .env file.
- Never hardcode API keys.
- Never include secrets in screenshots or evidence.
- Avoid exposing credentials in application logs.
- Rotate credentials immediately after suspected exposure.
- Use separate credentials for development and testing.
- Apply minimum necessary permissions.

## 6. Data protection

Recruitment information may contain personal data.

Development and demonstrations should use synthetic
candidate profiles wherever possible.

Do not commit:

- Real candidate CVs.
- Personal contact information.
- Recruitment databases.
- Restricted datasets.
- Unreviewed application logs.
- Authentication credentials.

Pseudonymised information must not be assumed
to be completely anonymous.

Dataset usage must respect the original license
and documented privacy restrictions.

## 7. Generative AI security

External AI services introduce additional risks:

- Prompt injection.
- Unsupported or fabricated claims.
- Sensitive information disclosure.
- Malicious document content.
- Unexpected model behavior.
- External service failures.

Uploaded documents and generated responses must
be treated as untrusted information.

Human review remains necessary.

Existing retries, fallback mechanisms and structured
operational logging improve reliability but do not
guarantee protection against every AI security risk.

## 8. Model artifact security

Serialized model artifacts must only be loaded
from trusted and verified sources.

Joblib and pickle-based formats may execute code
during deserialization.

Model integrity checks must be preserved.

Do not load unknown or unverified model binaries.

Academic model registration does not authorize
production deployment.

The original scientific decision remains NO-GO.

## 9. Container security

The existing Docker configuration implements:

- A dedicated non-root runtime user.
- Restricted Linux capabilities in Docker Compose.
- No-new-privileges configuration.
- Separation of read-only and writable resources.
- Container health checks.
- Exclusion of local credentials from the build context.

These controls reduce risk but do not constitute
a complete container security certification.

## 10. Dependency security

Dependencies should be reviewed regularly.

Required development practices include:

- Reproducible dependency installation.
- Dependency compatibility checks.
- Automated testing.
- Vulnerability assessment.
- Review of dependency updates before merging.

Automated dependency vulnerability scanning and
secret detection are planned maturity improvements.

## 11. Logging and monitoring

Operational logs should contain only information
required for technical monitoring.

Do not intentionally log:

- Raw candidate documents.
- Full prompts containing personal information.
- Authentication credentials.
- Sensitive generated responses.

Existing monitoring controls provide operational
visibility but do not replace security monitoring
or incident response systems.

## 12. Security incident response

If credential exposure or a data incident is suspected:

1. Stop the affected operation where appropriate.
2. Revoke or rotate exposed credentials.
3. Restrict access to affected resources.
4. Preserve relevant evidence securely.
5. Assess the scope and potential impact.
6. Apply and validate corrective measures.
7. Document the incident without exposing sensitive data.

Any applicable legal notification requirements
must be assessed by the responsible parties.

## 13. Security validation

Security-related changes should include appropriate
tests and documented validation evidence.

Existing technical validation does not constitute
an independent penetration test, privacy audit,
fairness certification or regulatory assessment.

## 14. Responsible disclosure

Security research must respect applicable law,
third-party service conditions and data protection.

Testing should be limited to authorized environments
and synthetic or appropriately authorized data.

## 15. Deployment limitations

SmartRecruit AI V2 remains an academic system.

Production deployment would require additional
security assessment, access controls, privacy review,
scientific validation and appropriate governance.

The MIT software license does not constitute
approval for production recruitment.

See LICENSE, NOTICE.md and CONTRIBUTING.md
for additional project governance information.
