import os, numpy as np, pandas as pd
from .utils import parse_bits_column, ensure_time, lz_complexity_ints, fft_low_fraction, runs_test

def load_rng_files(paths):
    dfs = []
    for p in paths:
        if p.endswith(".json") or p.endswith(".jsonl"):
            df = pd.read_json(p, lines=True)
        else:
            df = pd.read_csv(p)
        df['__path'] = p
        dfs.append(df)
    if not dfs: raise ValueError("No RNG files provided")
    df = pd.concat(dfs, ignore_index=True)
    if 'source' not in df.columns:
        df['source'] = df['__path'].apply(lambda s: s.split('/')[-1].split('.')[0])
    if 'value' not in df.columns:
        df = parse_bits_column(df, col='bits', out_col='value')
    df = ensure_time(df, ts_col='timestamp')
    return df

def basic_bits(values, nbits=16):
    out=[]
    mask = (1<<nbits)-1
    for v in values:
        w = int(v) & mask
        for i in range(nbits):
            out.append((w>>i)&1)
    return np.array(out, dtype=int)

def audit_rng(df: pd.DataFrame, out_prefix="reports/rng"):
    os.makedirs(out_prefix, exist_ok=True)
    per_source=[]
    for src, grp in df.groupby('source'):
        vals = grp['value'].astype(int).values
        bits01 = basic_bits(vals, 16)
        p1 = float(np.mean(bits01))
        z_runs = float(runs_test(bits01))
        x = vals.astype(float)
        rho = float(np.corrcoef(x[:-1], x[1:])[0,1]) if len(x)>3 else float('nan')
        lz = float(lz_complexity_ints(vals))
        fftlow = float(fft_low_fraction(x[:4096] if len(x)>=4096 else x))
        per_source.append(dict(source=src, n=len(vals), p_one=p1, z_runs=z_runs,
                               rho_lag1=rho, lz_complexity=lz, fft_low_frac=fftlow))
    ps = pd.DataFrame(per_source)
    ps.to_csv(f"{out_prefix}/rng_per_source.csv", index=False)

    # Cross-source naive correlation (aligned by index)
    pairs=[]
    sources = sorted(df['source'].unique())
    series = {s: df[df['source']==s]['value'].astype(int).reset_index(drop=True) for s in sources}
    for i in range(len(sources)):
        for j in range(i+1, len(sources)):
            a = series[sources[i]]; b = series[sources[j]]
            n = int(min(len(a), len(b)))
            if n<100: continue
            r = float(np.corrcoef(a[:n], b[:n])[0,1])
            pairs.append(dict(src_a=sources[i], src_b=sources[j], n=n, rho=r))
    pd.DataFrame(pairs).to_csv(f"{out_prefix}/rng_cross_correlation.csv", index=False)

    with open(f"{out_prefix}/summary.html","w") as f:
        f.write("<h2>RNG Audit — Per Source</h2>"+ps.to_html(index=False))
    return ps
