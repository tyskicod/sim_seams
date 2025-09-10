import os, numpy as np, pandas as pd
from sklearn.linear_model import PoissonRegressor
def load_glitches(paths):
    dfs = [pd.read_csv(p).assign(__path=p) for p in paths]
    df = pd.concat(dfs, ignore_index=True)
    ts = pd.to_datetime(df['timestamp'], utc=True, errors='coerce')
    df = df.assign(timestamp=ts, dow=ts.dt.dayofweek, hour=ts.dt.hour, qtr=(ts.dt.minute//15))
    return df
def fit_calendar_poisson(df, out_prefix="reports/glitches"):
    os.makedirs(out_prefix, exist_ok=True)
    s = df.set_index('timestamp').assign(count=1).resample('15min')['count'].sum().fillna(0.0)
    # One-hot calendars
    X = pd.DataFrame(index=s.index)
    for i in range(7): X[f"dow_{i}"] = (s.index.dayofweek==i).astype(int)
    for h in range(24): X[f"hour_{h}"] = (s.index.hour==h).astype(int)
    for q in range(4): X[f"qtr_{q}"] = ((s.index.minute//15)==q).astype(int)
    y = s.values
    model = PoissonRegressor(alpha=0.0, max_iter=1000)
    model.fit(X, y)
    mu = model.predict(X)
    resid = y - mu
    pos = resid[resid>0]
    vmr = float(np.var(pos)/max(np.mean(pos),1e-9)) if len(pos)>10 else float('nan')
    pd.DataFrame({"time": s.index, "count": y, "mu": mu, "resid": resid}).to_csv(f"{out_prefix}/calendar_poisson_residuals.csv", index=False)
    with open(f"{out_prefix}/summary.html","w") as f:
        f.write(f"<h2>Glitches — Calendar Poisson</h2><p>Residual burstiness VMR: {vmr:.3f}</p>")
    return vmr
