# Setup and bootstraps

Use a fresh checkout. Run commands from its root unless a step changes directory. Install dependencies once with network access. The bundled photo workflow needs no API key.

### 1  /  Python 3.12

Windows PowerShell

~~~powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
~~~

macOS or Linux

~~~sh
python3.12 -m venv .venv
source .venv/bin/activate
~~~

With the environment active

~~~sh
python -m pip install -r requirements.txt
python -m pytest -q
python bootstrap.py
~~~

Open **outputs/spring_refresh_2027/index.html**. Look for three products, two locales and three sizes per product. Use the adjacent manifest to match labels and sources. The [bootstrap](../../bootstrap.py) invokes the collection CLI in mock mode. Unexpected synthetic images mean the supplied files need attention.

### 2  /  Interactive Studio

Use Node 22.12+ or 24 with npm. The next commands rebuild both snapshots. Use a separate checkout if you have custom work in the same folders.

~~~sh
cd frontend
npm ci
cd ..
python bootstrap.py --studio
cd frontend
npm run preview -- --host 127.0.0.1 --port 5267 --strictPort
~~~

Open the [local Studio](http://127.0.0.1:5267/) and take the [tour](tour.md). Stop the preview with Ctrl+C. For the individual build commands and browser checks see [Start here](../../START_HERE.md).

| Symptom | First check |
|---|---|
| Preview has missing images | Run both Python snapshots before building Vite. Serve over HTTP. |
| Port occupied | Choose a free loopback port. Set QA_URL to its full address including the trailing slash for browser tests. |
| Copy wraps differently | Compare installed fonts and inspect the actual PNG. |
| Custom brief does not appear in Studio | Open its own outputs folder. Studio rebuilds the bundled collection. |
| CLI rejects an export path | Use outputs or hub. Change campaign_id to separate runs. |

[CAS Wiki](README.md) · [Project overview](../../README.md) · [Start here](../../START_HERE.md)
