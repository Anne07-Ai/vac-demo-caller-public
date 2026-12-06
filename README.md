# VAC CI demo

This public example runs Visual Access Contract (VAC) against a synthetic quarterly report in GitHub Actions. The admin can see the revenue amount and the viewer sees “Revenue withheld”.

[The Schema 1.1 contract](.vac/contract.yaml) checks both roles in three places. It checks the JSON response, the HTML element and the text in a browser screenshot. [The workflow](.github/workflows/vac.yml) calls a reusable workflow in this repository and installs the published VAC CLI. It generates two fixture credentials on the runner and scans a loopback server without uploading results. The Actions log shows six expected passes. A failure or inconclusive result fails the job.

## Run it locally

Use Python 3.12 in a virtual environment and install Tesseract with English language data. Run the following from the repository root:

```sh
python -m pip install visual-access-contract==0.3.1
python -m playwright install chromium
export APP_DEMO_ADMIN=local-demo-admin APP_DEMO_VIEWER=local-demo-viewer
python demo_server.py &
fixture_pid=$!
trap 'kill "$fixture_pid" 2>/dev/null || true' EXIT
curl -fsS --retry 6 --retry-connrefused http://127.0.0.1:8001/health
vac scan --local-only --contract .vac/contract.yaml --fail-on inconclusive
```

[Learn more about VAC](https://vac-security.com/)
