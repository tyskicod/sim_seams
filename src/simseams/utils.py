import numpy as np, pandas as pd, math, re
def parse_bits_column(df: pd.DataFrame, col='bits', out_col='value'):
    vals = []; blen=[]
    for x in df[col].astype(str).values:
        s = x.strip().lower()
        if re.fullmatch(r'[0-9a-f]+', s):
            v = int(s, 16); nbits = len(s)*4
        elif re.fullmatch(r'[01]+', s):
            v = int(s, 2); nbits = len(s)
        else:
            try:
                v = int(s)
                nbits = max(32, v.bit_length())
            except:
                raise ValueError(f"Unrecognized bits format: {x}")
        vals.append(v); blen.append(nbits)
    df[out_col] = vals; df[out_col+'_nbits'] = blen
    return df
def ensure_time(df: pd.DataFrame, ts_col='timestamp'):
    if ts_col not in df.columns: return df.assign(timestamp=pd.NaT)
    ts = pd.to_datetime(df[ts_col], utc=True, errors='coerce')
    return df.assign(timestamp=ts)
def lz_complexity_ints(values, limit=2000):
    def to_bytes(v):
        bl = max(1, (int(v).bit_length()+7)//8)
        return int(v).to_bytes(bl, 'big')
    s = b''.join(to_bytes(v) for v in list(values)[:limit])
    # very rough: number of new bytes per length
    seen=set(); new=0
    for b in s:
        if b not in seen:
            seen.add(b); new+=1
    return new/max(1,len(s))
def fft_low_fraction(x):
    x = np.asarray(x, dtype=float)
    x = x - np.nanmean(x)
    if len(x) < 8: return np.nan
    F = np.fft.rfft(x)
    P = np.abs(F)**2
    kmax = max(2, int(0.05*len(P)))
    low = np.nansum(P[1:kmax]); tot = np.nansum(P[1:])
    return low/max(tot, 1e-12)
def runs_test(bits01):
    x = np.asarray(bits01, dtype=int)
    n1 = int(x.sum()); n0 = len(x)-n1
    if n0==0 or n1==0: return np.nan
    runs = 1 + int(np.sum(x[1:]!=x[:-1]))
    mu = 1 + 2*n1*n0/(n1+n0)
    var = (2*n1*n0*(2*n1*n0 - n1 - n0))/(((n1+n0)**2)*(n1+n0-1))
    return (runs - mu)/np.sqrt(var) if var>0 else np.nan
