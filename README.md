# Robot Arm Kinematics

[![Tests](https://github.com/Ykpern/robot-arm-kinematics/actions/workflows/tests.yml/badge.svg)](https://github.com/Ykpern/robot-arm-kinematics/actions/workflows/tests.yml)

A planar two-link arm is a useful geometric example because forward and inverse kinematics can check one another. The Jacobian adds information about local motion and singularity.

## How it works

The core calculates endpoint coordinates from joint angles and solves reachable targets by inverse geometry. The scenario verifies reconstructed positions and joint travel. The independent module evaluates a two-by-two Jacobian at reachable configurations and uses absolute determinant as an illustrative manipulability measure.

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

## Getting started

**Requirements:** Python 3.12 (CI version). The repository has no third-party package installation step.

```sh
git clone https://github.com/Ykpern/robot-arm-kinematics.git
cd robot-arm-kinematics
```

Run the complete example without starting a server:

```sh
python report_cli.py --input examples/scenario.json --output report.json
```

For the interactive workbench, start the local service:

```sh
python server.py --port 8000
```

Visit <http://127.0.0.1:8000>. The page loads a sample scenario, lets you edit its JSON, sends it to the local workflow and displays the returned report. Use the export feature to save a JSON result.

## Input and sample results

`links` supplies two positive link lengths; `targets` contains planar coordinate pairs.

| Field | Shape in the fixture |
| --- | --- |
| `links` | array (2 items; integer) |
| `targets` | array (3 items; array) |

The shipped input in `examples/scenario.json` is reproduced below.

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

### What to look for in the report

The values below come from an actual local run of the shipped fixture. Arrays and long objects are summarized where necessary; the full command output contains every field. Timings, random IDs or platform-dependent measurements can vary.

| Result field | Meaning | Sample result |
| --- | --- | --- |
| `reachable_count` | Core reachable target count | `2` |
| `max_error` | Core reconstruction error | `3.1401849173675503e-16` |
| `engineering_analysis.targets` | Jacobian and reachability per target | 3 items (see full report) |

The `engineering_analysis` section comes from `jacobian_analysis.py`. It uses the assumptions described in the implementation notes above.

### Experiment

Move one target beyond the arm's combined length and another close to full extension; inspect reachability and singularity.

## Repository map

| File or directory | Responsibility |
| --- | --- |
| [`arm_geometry.py`](arm_geometry.py) | Solve inverse and forward geometry. |
| [`kinematics_report.py`](kinematics_report.py) | Parse the current scenario and assemble the primary and independent reports. |
| [`jacobian_analysis.py`](jacobian_analysis.py) | Calculate Jacobian and determinant. |
| [`examples/scenario.json`](examples/scenario.json) | Reproducible input used by the report and tests. |
| `report_cli.py` | Offline JSON entry point, validation and optional atomic report output. |
| `server.py` | Loopback HTTP API and static workbench assets. |
| `client.py` | Local HTTP client with JSON responses and structured errors. |
| `batch_runner.py` / `examples/batch.json` | Bounded concurrent execution and its runnable input. |
| `dashboard/` | HTML, CSS and JavaScript for the scenario editor and report view. |
| `test_*` | Standalone core tests plus scenario, analysis and integration verification. |
| `.github/workflows/tests.yml` | CI commands for the repository. |

## Local API and batch execution

The service listens on loopback; it is for development rather than public deployment. While the server is running, the Python client can execute the same scenario through HTTP:

```sh
python client.py --port 8000 --input examples/scenario.json --output report.json
```

| Method | Endpoint | Behavior |
| --- | --- | --- |
| `GET` | `/api/info` | Project title and request-size metadata. |
| `GET` | `/api/scenario` | Complete sample scenario. |
| `POST` | `/api/run` | Accept one JSON scenario and return its report. |
| `POST` | `/api/batch` | Accept `{ "items": [...], "workers": 2 }` and return ordered per-scenario results. |

Example of an equivalent request in PowerShell (with the server running):

```powershell
curl.exe -s -H "Content-Type: application/json" --data-binary "@examples/scenario.json" http://127.0.0.1:8000/api/run
```

Run several scenarios locally without HTTP:

```sh
python batch_runner.py examples/batch.json --workers 2
```

Each batch entry includes a unique ID and a scenario object. The batch runner accepts up to sixteen scenarios and four workers, preserves input order, isolates invalid entries and includes a SHA-256 fingerprint of each successful input. No report is written unless an output path is explicitly requested.

## Tests

The scenario and `jacobian_analysis.py` tests check sample-specific behavior, the merged report and preservation of the input. Server and client tests make real loopback HTTP requests; the batch tests cover bounded execution, order and failure isolation.

A regression check from [`test_jacobian_analysis.py`](test_jacobian_analysis.py) pins the following sample expectations (excerpt):

```python
self.assertFalse(report['targets'][-1]['reachable'])
self.assertTrue(report['targets'][0]['reachable'])
```

Run the same standalone test scripts configured in GitHub Actions:

```sh
python test_arm_geometry.py
python test_kinematics_report.py
python test_server.py
python test_jacobian_analysis.py
python test_client.py
python test_batch_runner.py
```

## Scope and trade-offs

The model ignores dynamics, joint limits, alternate inverse configurations, collision avoidance and real arm control.
