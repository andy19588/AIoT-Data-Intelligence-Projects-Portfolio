# Development Log

### Phase 1: Planning and Setup
- Reviewed the CWA API endpoint documented (`F-A0010-001`) and the JSON format for 1-week agriculture weather forecasts.
- Created `requirements.txt` incorporating necessary data manipulation and fetching packages (`requests`, `streamlit`, `pandas`, `matplotlib`, `python-dotenv`).
- Utilized `.env` to shield the CWA API key to address security concerns discussed in HW1.

### Phase 2: API Fetch and Encoding/SSL Handling (HW2-1 & HW2-2)
- **Obstacle**: Initial calls triggered `[SSL: CERTIFICATE_VERIFY_FAILED]` issues from CWA's endpoint.
  - **Fix**: Adjusted the `.get()` request by passing `verify=False` and utilized `urllib3.disable_warnings` to mute terminal clutter.
- **Obstacle**: Received a `cp950` UnicodeEncodeError on Windows during terminal prints.
  - **Fix**: Placed `sys.stdout.reconfigure(encoding="utf-8")` at the entrance of scripts.
- **Obstacle**: API encountered a HTTP `404` with the standard REST URI format.
  - **Fix**: Conducted a probe using alternative API paths and successfully tracked down that the proper endpoint for `F-A0010-001` relies on `/fileapi/v1/opendataapi/` instead of `/api/v1/rest/datastore/`.
- Executed traversing the payload (`cwaopendata -> resources -> resource -> data -> weatherForecasts -> location`) to accurately pinpoint `MaxT` and `MinT` nested paths array items.

### Phase 3: SQLite Implementation (HW2-3)
- Constructed the routine ensuring `DROP TABLE IF EXISTS` avoids append duplications over recurring executes.
- Standardized the database fields mapping ID, localized strings (regionName), stringified dates, and absolute integer thresholds. 
- Integrated unit-test-like print functions to selectively display `中部地區` to directly satisfy assessment prerequisites.

### Phase 4: Streamlit Integration and UI Improvement (HW2-4)
- Imported `pandas` to interface via `pd.read_sql_query` directly hooking the SQLite bindings.
- Encountered chart rendering utilizing Streamlit’s native capabilities mapping improperly. 
  - **Fix**: Generated a customized `matplotlib` figure mimicking a dynamic layout supporting customized background styling (using Hex #0E1117 corresponding with standard dark-mode interfaces).
- **Styling**: Introduced CSS injection for fonts formatting, enabling Microsoft JhengHei ensuring no encoding glitches regarding Traditional Chinese letters inside Streamlit's canvas. Deployed a dark theme matching modern dashboard implementations via generating `.streamlit/config.toml`. 

### Phase 5: Testing and Deployment Checks
- Validated scripts ran end-to-end flawlessly generating outputs tracking appropriately across all sub-components.
- Pushed architecture to Github preparing for straightforward integration directly via Streamlit Cloud's automated pipelines.
