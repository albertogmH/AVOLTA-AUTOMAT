# AVOLTA AUTOMAT

## Espanol

Coleccion de scripts de automatizacion y una aplicacion web para consultar y gestionar tiendas.

### Requisitos

- Python 3.10 o superior
- `pip`

### Instalacion

Desde la raiz del repositorio:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
playwright install
```

`playwright install` descarga los navegadores necesarios para los scripts que usan Playwright.

### Configuracion local

Copie `.env.example` como `.env` y complete las credenciales locales necesarias antes de ejecutar los scripts que requieren autenticacion:

```bash
cp .env.example .env
```

El archivo `.env` esta excluido de Git y no debe subirse al repositorio.

### Ejecutar scripts

Con el entorno virtual activado, ejecuta cualquier script con este formato:

```bash
python3 [carpetaDelScript]/main.py
```

Por ejemplo:

```bash
python3 getStoreIDByURL/main.py
```

Algunos scripts requieren archivos de entrada en `utils/` o solicitan datos por consola.

`magentoBlockInventory/main.py` (inventario de solo lectura de bloques Magento para el modo B de Topsort) no pide datos: se autentica con las credenciales de `.env` y recibe todo por argumentos (`--div`, `--environment`, `--mode`, `--ids`, `--output`; ver su docstring). Usa el helper `utils/magento_session.py` (login automatico compartido con el guardado de bloques; prueba rapida: `python3 utils/magento_session.py --div div5`). Sus pruebas: `python3 -B -m unittest discover -s magentoBlockInventory -p 'test_*.py'`. El agente `magento` (`.github/agents/magento.agent.md`) trabaja en el navegador integrado de Copilot: el login y el ritmo global de peticiones pasan por `utils/magento_host_bridge.py` (carga `.env` por si mismo; pruebas: `python3 -B -m unittest discover -s utils -p 'test_*.py'`) y guarda lo aprendido en `agent-system/knowledge/magento.md`.

El agente `umbraco` (`.github/agents/umbraco.agent.md`) gestiona el CMS Umbraco de Club Avolta y Avolta GO con las skills `crear-benefit`, `traducciones`, `banners-home-shop`, `avolta-go` y `umbraco-tecnico`. Usa el navegador integrado (alternativa: Playwright MCP en `.vscode/mcp.json`), el login lo hace el usuario a mano su conocimiento de base está en `agent-system/knowledge/umbraco/` y guarda lo aprendido en `agent-system/knowledge/umbraco.md`.

### Base de datos de tiendas

La base de datos `storesDB/stores.db` no se incluye en el repositorio. Para crearla, asegurese de tener `utils/stores.xlsx` y `utils/websites.xlsx`, y ejecute:

```bash
python3 storesDB/build_db.py
```

Para iniciar la aplicacion web de tiendas:

```bash
python3 storesDB/app.py
```

Abra la URL mostrada en la terminal, normalmente `http://127.0.0.1:5000`.

### Seguridad

No publique credenciales, tokens ni datos confidenciales. Configure los valores locales necesarios antes de ejecutar los scripts y mantengalos fuera del repositorio.

## English

Collection of automation scripts and a web application to browse and manage stores.

### Requirements

- Python 3.10 or later
- `pip`

### Installation

From the repository root:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
playwright install
```

`playwright install` downloads the browsers required by scripts that use Playwright.

### Local configuration

Copy `.env.example` to `.env` and complete the local credentials needed before running scripts that require authentication:

```bash
cp .env.example .env
```

The `.env` file is excluded from Git and must not be committed to the repository.

### Running scripts

With the virtual environment activated, run any script using this format:

```bash
python3 [scriptFolder]/main.py
```

For example:

```bash
python3 getStoreIDByURL/main.py
```

Some scripts require input files in `utils/` or prompt for values in the terminal.

`magentoBlockInventory/main.py` (read-only inventory of Magento blocks for Topsort mode B) does not prompt: it signs in with the credentials from `.env` and takes everything as arguments (`--div`, `--environment`, `--mode`, `--ids`, `--output`; see its docstring). It uses the `utils/magento_session.py` helper (automatic login shared with block saving; quick check: `python3 utils/magento_session.py --div div5`). Its tests: `python3 -B -m unittest discover -s magentoBlockInventory -p 'test_*.py'`. The `magento` agent (`.github/agents/magento.agent.md`) works in Copilot's integrated browser: login and the global request pacing go through `utils/magento_host_bridge.py` (loads `.env` itself; tests: `python3 -B -m unittest discover -s utils -p 'test_*.py'`) and it stores what it learns in `agent-system/knowledge/magento.md`.

### Stores database

The `storesDB/stores.db` database is not included in the repository. To build it, ensure `utils/stores.xlsx` and `utils/websites.xlsx` are available, then run:

```bash
python3 storesDB/build_db.py
```

To start the stores web application:

```bash
python3 storesDB/app.py
```

Open the URL printed in the terminal, normally `http://127.0.0.1:5000`.

### Security

Do not publish credentials, tokens, or confidential data. Configure required local values before running the scripts and keep them out of the repository.