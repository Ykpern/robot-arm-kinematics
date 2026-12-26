# Robot Arm Kinematics

A planar two-link arm is a useful geometric example because forward and inverse kinematics can check one another. The Jacobian adds information about local motion and singularity.

[![Tests](https://github.com/Ykpern/robot-arm-kinematics/actions/workflows/tests.yml/badge.svg)](https://github.com/Ykpern/robot-arm-kinematics/actions/workflows/tests.yml)

## Reachability and singularity are different

The core calculates endpoint coordinates from joint angles and solves reachable targets by inverse geometry. The scenario verifies reconstructed positions and joint travel. The independent module evaluates a two-by-two Jacobian at reachable configurations and uses absolute determinant as an illustrative manipulability measure.

Inverse geometry may yield a valid target configuration while its Jacobian has poor local mobility. The determinant is a compact diagnostic for this planar two-joint model, not a physical motion-safety guarantee.

### Reachability and Jacobian analysis

The model first resolves inverse geometry for each target. The independent branch evaluates the Jacobian determinant only for reachable configurations.

```mermaid
flowchart TD
    A["Link lengths and planar target"] --> B["Calculate inverse-kinematics cosine"]
    B --> C{"Reachable configuration?"}
    C -->|No| D["Record unreachable target"]
    C -->|Yes| E["Solve shoulder and elbow angles"]
    E --> F["Reconstruct endpoint with forward kinematics"]
    E --> G["Construct two-by-two Jacobian"]
    G --> H["Calculate determinant magnitude"]
    H --> I{"Determinant near zero?"}
    I -->|Yes| J["Mark singular configuration"]
    I -->|No| K["Mark nonsingular configuration"]
    F --> L["Endpoint and reconstruction error"]
    J --> M["Jacobian and manipulability"]
    K --> M
    D --> N["Per-target report"]
    L --> N
    M --> N
```

### Source paths

| Module | Responsibility | Code entry points |
| --- | --- | --- |
| [`arm_geometry.py`](arm_geometry.py) | Solve inverse and forward geometry | `forward`, `inverse` |
| [`kinematics_report.py`](kinematics_report.py) | Reachability and singularity report (scenario orchestration) | `base_run`, `run` |
| [`jacobian_analysis.py`](jacobian_analysis.py) | Calculate Jacobian and determinant | `jacobian`, `analyze` |

## Two reachable targets and an unreachable one

A two-link arm of lengths two and one evaluates three points. Two are reachable and forward reconstruction error is near floating-point precision. The Jacobian analysis records the local geometry of those reachable configurations.

`links` supplies two positive link lengths; `targets` contains planar coordinate pairs.

Input from [`examples/scenario.json`](examples/scenario.json):

```json
{
  "links": [
    2,
    1
  ],
  "targets": [
    [
      2,
      1
    ],
    [
      1,
      1
    ],
    [
      5,
      0
    ]
  ]
}
```

| Measurement | Result | Report field |
| --- | --- | --- |
| Core reachable target count | `2` | `reachable_count` |
| Core reconstruction error | `3.1401849173675503e-16` | `max_error` |
| Jacobian and reachability per target | 3 items (see full report) | `engineering_analysis.targets` |

## Reproduce the simulation

**Runtime:** Python 3.12; no external Python packages required.

```sh
git clone https://github.com/Ykpern/robot-arm-kinematics.git
cd robot-arm-kinematics
python report_cli.py --input examples/scenario.json --output report.json
```

The report prints UTF-8 JSON; `--output` also saves it.

## Explore a different input

Move one target beyond the arm's combined length and another close to full extension; inspect reachability and singularity.

## Model assumptions and limits

The model ignores dynamics, joint limits, alternate inverse configurations, collision avoidance and real arm control.

## Algorithm verification

[`test_jacobian_analysis.py`](test_jacobian_analysis.py) checks the sample invariants, including:

```python
self.assertFalse(report['targets'][-1]['reachable'])
self.assertTrue(report['targets'][0]['reachable'])
```

Commands in [GitHub Actions](.github/workflows/tests.yml):

```sh
python test_arm_geometry.py
python test_kinematics_report.py
python test_server.py
python test_jacobian_analysis.py
python test_client.py
python test_batch_runner.py
```

<details>
<summary>Interactive replay — optional local interfaces</summary>

[`server.py`](server.py) and [`dashboard/`](dashboard/) provide the local editor:

```sh
python server.py --port 8000
```

Open <http://127.0.0.1:8000>; edit, run and export JSON.

In another terminal, run the [client](client.py) or [batch runner](batch_runner.py):

```sh
python client.py --port 8000 --input examples/scenario.json --output report.json
python batch_runner.py examples/batch.json --workers 2
```

- Read: `GET /api/info`, `GET /api/scenario`
- Execute: `POST /api/run`, `POST /api/batch` (body: `{"items": [...], "workers": 2}`). POST request bodies are limited to 256 KiB, with a five-second socket read timeout.
- Batch: ID + scenario per entry; 16 items, 4 workers maximum. Ordered results, isolated failures, successful-input SHA-256 fingerprints.

Raw HTTP request in PowerShell:

```powershell
curl.exe -s -H "Content-Type: application/json" --data-binary "@examples/scenario.json" http://127.0.0.1:8000/api/run
```

These interfaces bind to loopback for local experimentation.

</details>
