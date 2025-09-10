import os, numpy as np, pandas as pd, math
def load_sky_csv(paths):
    dfs = [pd.read_csv(p).assign(__path=p) for p in paths]
    df = pd.concat(dfs, ignore_index=True)
    if 'weight' not in df.columns: df['weight']=1.0
    if 'instrument' not in df.columns:
        df['instrument'] = df['__path'].str.replace(r'.*/','', regex=True)
    return df
import numpy as np
def sph_to_cart(ra_deg, dec_deg):
    ra = np.deg2rad(ra_deg); dec = np.deg2rad(dec_deg)
    x = np.cos(dec)*np.cos(ra); y = np.cos(dec)*np.sin(ra); z = np.sin(dec)
    return np.vstack([x,y,z]).T
def angular_spacing_matrix(vecs):
    dots = np.clip(vecs @ vecs.T, -1, 1)
    n = len(vecs); out=[]
    for i in range(n):
        for j in range(i+1,n):
            out.append(np.degrees(np.arccos(dots[i,j])))
    return np.array(out)
def periodicity_test(angles_deg, period_deg=5.0, bandwidth=0.5):
    angles = np.asarray(angles_deg)
    maxk = int(180/period_deg)
    mask = np.zeros_like(angles, dtype=bool)
    for k in range(1, maxk+1):
        target = k*period_deg
        mask |= (np.abs(angles-target) <= bandwidth)
    hits = int(mask.sum())
    expected = float(len(angles) * (2*bandwidth) / 180.0 * maxk)
    z = (hits - expected)/np.sqrt(expected+1e-9)
    return z, hits, expected
def run_sky_tests(df, out_prefix="reports/sky"):
    os.makedirs(out_prefix, exist_ok=True)
    vecs = sph_to_cart(df['ra_deg'], df['dec_deg'])
    angles = angular_spacing_matrix(vecs)
    periods = np.linspace(2.5, 30.0, 57)
    rows=[]
    for P in periods:
        z,h,e = periodicity_test(angles, period_deg=P, bandwidth=0.5)
        rows.append({"period_deg": float(P), "z": float(z), "hits": int(h), "expected": float(e)})
    res = pd.DataFrame(rows)
    res.to_csv(f"{out_prefix}/periodicity_scan.csv", index=False)
    with open(f"{out_prefix}/summary.html","w") as f:
        f.write("<h2>Sky Periodicity Scan</h2>"+res.sort_values('z', ascending=False).head(10).to_html(index=False))
    return res
