import argparse, json, os, pandas as pd, numpy as np
from src.simseams.rng_audit import load_rng_files, audit_rng
from src.simseams.uhe_aniso import load_sky_csv, run_sky_tests
from src.simseams.metrology_audit import load_metrology, step_vs_smooth
from src.simseams.glitch_cluster import load_glitches, fit_calendar_poisson

def main():
    ap = argparse.ArgumentParser(description="sim_seams audit runner")
    ap.add_argument("module", choices=["rng","sky","metrology","glitches"], help="Which audit to run")
    ap.add_argument("--config", required=True, help="Path to JSON config")
    args = ap.parse_args()

    with open(args.config, "r") as f:
        cfg = json.load(f)

    os.makedirs("reports", exist_ok=True)

    if args.module == "rng":
        df = load_rng_files(cfg["paths"])
        audit_rng(df, out_prefix=cfg.get("out_prefix","reports/rng"))
    elif args.module == "sky":
        df = load_sky_csv(cfg["paths"])
        run_sky_tests(df, out_prefix=cfg.get("out_prefix","reports/sky"))
    elif args.module == "metrology":
        df = load_metrology(cfg["paths"])
        step_vs_smooth(df, out_prefix=cfg.get("out_prefix","reports/metrology"))
    elif args.module == "glitches":
        df = load_glitches(cfg["paths"])
        fit_calendar_poisson(df, out_prefix=cfg.get("out_prefix","reports/glitches"))

if __name__ == "__main__":
    main()
