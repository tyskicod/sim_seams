# sim_seams — Practical "Simulation Seams" Audit Kit

Run four falsifiable analyses on public data:
1) **RNG Audit** — bias/correlation checks and cross-source linkage.
2) **High‑Energy Sky Grid Test** — angular spacing periodicities that could hint at discretization.
3) **Metrology Residuals** — stepwise vs smooth drift across historical constant measurements.
4) **Glitch Clustering** — burstiness after calendar controls.

## Quick Start
```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```
Put files under `data/` (see schemas in this README and configs), then:
```bash
python run_audit.py rng       --config configs/rng_config.json
python run_audit.py sky       --config configs/sky_config.json
python run_audit.py metrology --config configs/metrology_config.json
python run_audit.py glitches  --config configs/glitch_config.json
```
Outputs: `reports/<module>/**` (CSV + HTML).

---

## Data Schemas
### RNG
CSV/JSONL with columns: `timestamp` (ISO/UNIX), `source`, and `bits` **or** `value`.  
Example CSV row: `2025-01-01T00:00:00Z,nist,2f7a1c...`

### Sky
CSV with `ra_deg, dec_deg [,weight] [,instrument]`

### Metrology
CSV with `constant, epoch, value, sigma`

### Glitches
CSV with `timestamp, system, severity [,duration_min]`

---

## Make targets
```bash
make setup
make run-all
make clean
```
