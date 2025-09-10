import os, numpy as np, pandas as pd
from sklearn.preprocessing import PolynomialFeatures
def load_metrology(paths):
    dfs = [pd.read_csv(p).assign(__path=p) for p in paths]
    df = pd.concat(dfs, ignore_index=True)
    if not np.issubdtype(df['epoch'].dtype, np.number):
        df['epoch'] = pd.to_datetime(df['epoch'], errors='coerce').dt.year
    return df
def step_vs_smooth(df, out_prefix="reports/metrology"):
    os.makedirs(out_prefix, exist_ok=True)
    rows=[]
    for const, grp in df.groupby('constant'):
        grp = grp.dropna(subset=['epoch','value','sigma']).sort_values('epoch')
        if len(grp)<6: continue
        x = grp['epoch'].values.reshape(-1,1); y = grp['value'].values
        poly = PolynomialFeatures(2, include_bias=True)
        X = poly.fit_transform(x)
        beta = np.linalg.lstsq(X, y, rcond=None)[0]
        resid = y - X.dot(beta)
        # Simple step score: variance reduction by median split
        mid = np.median(x)
        r1 = resid[x[:,0]<=mid]; r2 = resid[x[:,0]>mid]
        sse_smooth = float(np.sum((resid/grp['sigma'])**2))
        sse_step = float(np.sum((r1/np.std(r1, ddof=1))**2) + np.sum((r2/np.std(r2, ddof=1))**2))
        better = "step" if sse_step < sse_smooth else "smooth"
        rows.append({"constant": const, "n": int(len(y)), "sse_smooth": sse_smooth, "sse_step": sse_step, "better": better})
    out = pd.DataFrame(rows)
    out.to_csv(f"{out_prefix}/metrology_bic.csv", index=False)
    with open(f"{out_prefix}/summary.html","w") as f:
        f.write("<h2>Metrology — Step vs Smooth (quick score)</h2>"+out.to_html(index=False))
    return out
