# MLflow Incident and Controlled Recovery

## 1. Incident description

During development of the baseline registry tests, an
incompletely mocked MLflow logging operation created
an unintended run in the original tracking database.

The affected operation was the singular log_metric
function, while the initial mocking configuration
covered log_metrics.

The incident was detected through the database checksum
verification and historical run count.

## 2. Impact

The expected historical run count was 59.

The unintended run increased the count to 60.

The incident affected tracking metadata. It did not
require retraining the scientific models or changing
the original evaluation results.

The accidental records were identified before proceeding
with the remaining registry validation.

## 3. Recovery procedure

A backup of the affected database was preserved.

A separate SQLite recovery copy was prepared.

The recovery removed only the records associated with
the identified unintended run.

The recovery validation checked:

- 37 removed records.
- 71 database tables.
- No unexpected additions.
- No unexpected deletions.
- Unchanged database schema.
- SQLite integrity.
- Foreign key consistency.
- Preservation of 59 historical runs.
- Preservation of the registered Random Forest.
- Preservation of its academic alias.

The validated recovered database subsequently became
the protected local tracking database.

The preparation and recovery JSON files describe their
respective stages. Flags referring to the original
database replacement reflect the stage at which those
reports were generated.

## 4. Byte-level integrity limitation

The exact historical pre-incident database checksum
was not restored.

Logical recovery and byte-for-byte restoration are
different guarantees.

The historical scientific records and registry state
were preserved according to the recovery audit.

The recovered database has a new SHA256 checksum.
Subsequent registry, full-project, independent and
Docker validations confirmed its stability.

## 5. Recorded checksums

| Stage | SHA256 |
|---|---|
| Historical expected | cba891c6d0273415aca297d77562a280e3f63fbc83f1e58caf9a58c8a92b3d13 |
| Before recovery | 3dc1d1e8ca9a90e55ae79d9a0ce729c983f3b35198b865eb262455b741bc918d |
| Recovered database | 197b65a378dd7c50e3c813e40089317ef4cb3f790fc6b6f475fe06a7e2b58e28 |

## 6. Corrective and preventive measures

The test isolation and mocking configuration were
corrected before repeating the registry tests.

Subsequent validation included:

- Temporary isolated test databases.
- Explicit tracking and registry configuration.
- Synthetic model integration.
- Database checksum checks before and after execution.
- Scientific artifact integrity verification.
- Repeated combined test execution.
- Independent Linux Docker execution.

The final registry suite passed all 336 tests.

The full project passed 1219 tests with one expected
platform-specific omission.

## 7. Evidence

- [Recovery preparation](recovery_preparation.json)
- [Recovery validation](recovery_validation.json)
- [Final registry tests](pytest-registry-final.xml)
- [Full project tests](pytest-full.xml)
- [Validation summary](validation_summary.json)

## 8. Residual limitations

The original historical byte-level database state cannot
be claimed to have been restored.

The recovery evidence supports logical preservation
within the scope of the recorded audit.

Production-grade backup scheduling, disaster recovery
automation and concurrent database recovery are outside
the scope of this academic demonstration.

The scientific deployment decision remains NO-GO.
