# Block 09 - Advanced LLMOps

## Objective

Improve the reproducibility, observability and deterministic
evaluation of SmartRecruit AI generative components without
changing the original scientific conclusions or authorizing
automated recruitment decisions.

## 1. Prompt versioning

The centralized prompt registry is implemented in:

- src/recruitment/prompts.py

The following operations use versioned base prompts:

- analyze_job
- generate_interview
- extract_job_description

Each prompt includes a semantic version, SHA256 fingerprint,
character count and generation configuration metadata.

The initial version is 1.0.0.

The original prompt text was preserved during migration.

The fingerprint identifies the registered base prompt, not
the complete effective prompt containing dynamic feedback.

## 2. LLM observability

Implementation:

- src/recruitment/llm_client.py
- src/recruitment/llm_telemetry.py
- src/monitoring/event_store.py
- src/monitoring/operational_metrics.py

Operational telemetry includes:

- Logical request identifier.
- Sequential provider attempt.
- Operation and model.
- Prompt version and base prompt fingerprint.
- Latency and execution status.
- Retry and fallback information.
- Input and output tokens.
- Thinking and cached tokens.
- Total reported tokens.
- Estimated token cost in USD.

The request identifier groups attempts within one invocation
of generate_content, including provider fallback.

It does not represent a complete recruitment session.

## 3. Cost estimation

Rates are explicitly configured in USD per million tokens.

Supported environment variables:

- GEMINI_FLASH_INPUT_USD_PER_MILLION
- GEMINI_FLASH_OUTPUT_USD_PER_MILLION
- GEMINI_FLASH_CACHED_USD_PER_MILLION
- GEMINI_FLASH_LITE_INPUT_USD_PER_MILLION
- GEMINI_FLASH_LITE_OUTPUT_USD_PER_MILLION
- GEMINI_FLASH_LITE_CACHED_USD_PER_MILLION

The estimate combines uncached input tokens, cached input
tokens, generated output tokens and thinking tokens.

Missing or invalid pricing and usage metadata produce
an unavailable estimate instead of an invented zero cost.

No actual provider tariffs are embedded in the implementation.

Estimates are not billing statements and do not account
for every possible provider charge.

## 4. Privacy and schema compatibility

The operational event schema was upgraded to version 1.1.0.

The monitoring reader supports versions 1.0.0 and 1.1.0.
Unknown schema versions remain unsupported.

The event sanitizer uses explicitly permitted fields.

Raw prompts, generated responses, CV contents and credentials
are not retained by the implemented telemetry fields.

This is a scoped privacy control, not a comprehensive
security or privacy certification.

## 5. Deterministic generative evaluation

Implementation:

- src/recruitment/llm_evaluation.py

Evaluation version: 1.0.0.

Controls:

| ID | Control |
|---|---|
| C01 | Job analysis structure |
| C02 | Literal source quotations |
| C03 | Expected requirement coverage |
| C04 | Interview structure |
| C05 | Curated documentary references |
| C06 | Interview requirement coverage |

Each operation receives a PASS only when all applicable
checks succeed.

Evaluation reports contain control results and aggregate
metrics instead of raw source documents.

The evaluation is independent from candidate scoring and
does not authorize automated recruitment decisions.

## 6. Automated validation

The two new test modules are included in both Python
and Docker CI jobs:

- tests/test_llm_telemetry.py
- tests/test_llm_evaluation.py

The global coverage threshold remains 63 percent.

Local validation:

- 1370 passed.
- 1 skipped.
- 0 failures.
- 3 non-blocking dependency warnings.
- 37 test files.
- Global statement coverage: 67.00 percent.
- Prompt registry coverage: 100 percent.
- LLM telemetry coverage: 100 percent.
- LLM evaluation coverage: 100 percent.
- 75 new deterministic LLMOps tests.

The full local suite was executed before the final
comment-only security annotations.

All 75 new tests passed again after those annotations.

## 7. Security validation

Four scanner findings were individually verified:

- Three public SHA256 prompt fingerprints.
- One synthetic credential marker used in a privacy test.

Only the corresponding lines received scoped allowlist
annotations.

The approved security baseline was not modified.

Final scanner results:

- New potential secrets: 0.
- Google API key matches: 0.
- Forbidden repository files: 0.
- Baseline integrity: PASS.

## 8. Scientific integrity

The existing MLflow database fingerprint was preserved.

No changes were detected in reports/metrics or
reports/figures relative to v2.1-pre-maturity.

The original scientific conclusions remain unchanged.

## 9. Limitations and responsible use

The evaluation uses synthetic, curated test cases.

It does not establish real-world Gemini accuracy, semantic
faithfulness, fairness or complete hallucination prevention.

Reference matching does not establish that every generated
claim is supported by its associated evidence.

The independent evaluator is not a mandatory runtime
quality gate for every generated response.

The 100 percent statement coverage of the new modules
does not imply complete behavioral or branch coverage.

No live provider benchmark was performed in this block.

Some existing application modules retain low or zero
statement coverage.

Human review remains mandatory.

Production deployment decision: NO-GO.

## 10. Evidence and CI status

Machine-readable local evidence:

- validation-summary.json

Remote Python and Docker CI validation remains pending
at the time this document is generated.


### Documentation fingerprint handling

Three additional scanner findings originated from duplicated
public prompt fingerprints in the JSON validation summary.

All three fingerprints were verified against the centralized
prompt registry before removing the redundant copies.

The JSON evidence references the original fingerprint source.

Seven false-positive findings were resolved in total.
The approved security baseline remains unchanged.
