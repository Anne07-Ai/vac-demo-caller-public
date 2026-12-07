<div align="center">
  <img src="docs/vac-mark.png" alt="VAC logo" width="104" height="104">
  <h1>Visual Access Contract</h1>
  <p><strong>Check who can see what before a pull request merges.</strong></p>
  <p>
    <a href="https://github.com/Anne07-Ai/vac-demo-caller-public/actions/workflows/vac.yml"><img src="https://github.com/Anne07-Ai/vac-demo-caller-public/actions/workflows/vac.yml/badge.svg?branch=main&amp;event=push" alt="VAC demo workflow status on main"></a>
  </p>
  <p>
    <a href=".vac/contract.yaml">Read the contract</a> ·
    <a href="https://pypi.org/project/visual-access-contract/">Install from PyPI</a> ·
    <a href="https://vac-security.com/">Visit VAC</a>
  </p>
</div>

## Demo

[Watch the 75-second VAC demo](https://youtu.be/HrMZhV9VUTM) to see a role-based visibility contract run locally and in GitHub Actions.

## What this demo checks

An admin can see revenue in a synthetic quarterly report. A viewer sees **Revenue withheld**. This repo verifies that rule across three surfaces, since text hidden on screen can still be present in an API response or in the page's markup.

| Surface | Contract input | Admin | Viewer |
| --- | --- | --- | --- |
| **API response** | JSON path `$.revenue` | Field present | Field absent |
| **Page DOM** | CSS selector `[data-testid='revenue']` | Element present | Element absent |
| **Rendered page** | OCR text `Revenue 42000` in a defined screenshot region | Text present | Text absent |

## How it runs in CI

```mermaid
flowchart LR
    contract["YAML visibility contract"] --> runner["VAC in GitHub Actions"]
    runner --> api["API response"]
    runner --> dom["Page DOM"]
    runner --> visual["Screenshot OCR"]
    api --> result["CI result"]
    dom --> result
    visual --> result

    classDef input fill:#0B615A,color:#FFFFFF,stroke:#138178
    classDef worker fill:#204E89,color:#FFFFFF,stroke:#3874B4
    classDef surface fill:#5A3B82,color:#FFFFFF,stroke:#8061A7
    classDef output fill:#145842,color:#FFFFFF,stroke:#237A61
    class contract input
    class runner worker
    class api,dom,visual surface
    class result output
```

[The Schema 1.1 contract](.vac/contract.yaml) defines both roles and their expectations. The [caller workflow](.github/workflows/vac.yml) invokes the [reusable workflow](.github/workflows/vac-check.yml) on pull requests and pushes to `main`. It installs VAC, starts the fixture on the runner's loopback address, and runs the checks with temporary fixture credentials. Playwright renders the page and Tesseract reads the selected screenshot region.

**Expected result** is **6 passed, 0 failed, 0 inconclusive**. A failed or inconclusive check fails the job in this demo. The demo runs with `--local-only` and prints the summary in the Actions log.

## Try it locally

You'll need **Python 3.12** and **Tesseract with the English language data**. The demo uses synthetic data and local-only scanning.

```bash
git clone https://github.com/Anne07-Ai/vac-demo-caller-public.git
cd vac-demo-caller-public
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install visual-access-contract==0.3.1
python -m playwright install chromium
```

Run the fixture and scan in the same shell:

```bash
(
  export APP_DEMO_ADMIN=local-demo-admin APP_DEMO_VIEWER=local-demo-viewer
  python demo_server.py &
  fixture_pid=$!
  trap 'kill "$fixture_pid" 2>/dev/null || true' EXIT
  curl -fsS --retry 6 --retry-connrefused http://127.0.0.1:8001/health &&
    vac scan --local-only --contract .vac/contract.yaml --fail-on inconclusive
)
```

Open the [Actions runs](https://github.com/Anne07-Ai/vac-demo-caller-public/actions/workflows/vac.yml) to see the same check in CI, or read the [VAC docs](https://vac-security.com/docs/) to define a contract for your team's test environment.
