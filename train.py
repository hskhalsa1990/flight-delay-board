"""Download 12 recent months of US flight data (BTS) and matching weather (Open-Meteo),
train the delay model and write app.html.  Run: python train.py
"""
import datetime as dt, http.client, io, json, math, time, urllib.error, urllib.request, zipfile
from pathlib import Path
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.metrics import brier_score_loss, roc_auc_score

HERE = Path(__file__).resolve().parent
BTS = ("https://transtats.bts.gov/PREZIP/On_Time_Reporting_Carrier_On_Time_Performance"
       "_1987_present_{}_{}.zip")
AIRPORTS = {  # busy US airports: latitude, longitude
    "ATL": (33.64, -84.43), "DFW": (32.90, -97.04), "DEN": (39.86, -104.67), "ORD": (41.97, -87.91),
    "LAX": (33.94, -118.41), "CLT": (35.21, -80.94), "LAS": (36.08, -115.15), "PHX": (33.43, -112.01),
    "MCO": (28.43, -81.31), "SEA": (47.45, -122.31), "MIA": (25.79, -80.29), "IAH": (29.98, -95.34),
    "JFK": (40.64, -73.78), "EWR": (40.69, -74.17), "SFO": (37.62, -122.38), "BOS": (42.37, -71.01),
    "MSP": (44.88, -93.22), "DTW": (42.21, -83.35), "FLL": (26.07, -80.15), "LGA": (40.78, -73.87),
    "PHL": (39.87, -75.24), "SLC": (40.79, -111.98), "BWI": (39.18, -76.67), "DCA": (38.85, -77.04),
    "SAN": (32.73, -117.19), "IAD": (38.95, -77.46), "TPA": (27.98, -82.53), "BNA": (36.12, -86.68),
    "AUS": (30.19, -97.67), "MDW": (41.79, -87.75)}
WX = ["temperature_2m", "precipitation", "snowfall", "cloud_cover", "wind_speed_10m", "wind_gusts_10m"]
RATES = {"Reporting_Airline": "airline_rate", "Origin": "origin_rate", "Dest": "dest_rate"}
COLS = (["Month", "DayOfWeek", "CRSDepTime", "CRSArrTime", "Distance", *RATES.values()]
        + [f"o_{w}" for w in WX] + [f"d_{w}" for w in WX])
USE = ["FlightDate", "Month", "DayOfWeek", "CRSDepTime", "CRSArrTime", "Distance", "ArrDelay", *RATES]

def get(url, tries=6):
    """Download with retries: slow or busy servers often work on a later try."""
    for i in range(tries):
        try:
            with urllib.request.urlopen(url, timeout=120) as r:
                return r.read()
        except (OSError, http.client.HTTPException) as e:  # timeouts, resets, HTTP errors
            code = getattr(e, "code", None)
            if i == tries - 1 or (code and code != 429 and code < 500):
                raise
            wait = 65 if code == 429 else 15 * (i + 1)
            print(f"retry {i + 1} in {wait}s: {e}", flush=True)
            time.sleep(wait)

def flights(months=12):
    frames, day = [], dt.date.today().replace(day=1)
    for _ in range(months + 8):
        day = (day - dt.timedelta(days=1)).replace(day=1)
        try:
            raw = get(BTS.format(day.year, day.month))
            z = zipfile.ZipFile(io.BytesIO(raw))
        except (urllib.error.HTTPError, zipfile.BadZipFile):
            print("not available:", day.strftime("%Y-%m"))
            continue
        name = next(n for n in z.namelist() if n.endswith(".csv"))
        df = pd.read_csv(z.open(name), usecols=USE).dropna()
        df = df[df.Origin.isin(AIRPORTS) & df.Dest.isin(AIRPORTS)]
        frames.append(df.sample(min(20000, len(df)), random_state=0))
        print("loaded", day.strftime("%Y-%m"), flush=True)
        if len(frames) == months:
            return pd.concat(frames, ignore_index=True)
    raise SystemExit(f"Only {len(frames)} months downloaded from BTS; need {months}.")

def weather(start, end):
    frames = []
    for code, (lat, lon) in AIRPORTS.items():
        url = ("https://archive-api.open-meteo.com/v1/archive?"
               f"latitude={lat}&longitude={lon}&start_date={start}&end_date={end}"
               f"&hourly={','.join(WX)}&timezone=auto")
        frames.append(pd.DataFrame(json.loads(get(url))["hourly"]).assign(airport=code))
        print("weather", code, flush=True)
        time.sleep(6)
    return pd.concat(frames, ignore_index=True)

def join(df, wx):
    for side, place, clock in [("o", "Origin", "CRSDepTime"), ("d", "Dest", "CRSArrTime")]:
        date = pd.to_datetime(df.FlightDate)
        if side == "d":  # overnight flights land the next day
            date = date + pd.to_timedelta((df.CRSArrTime < df.CRSDepTime).astype(int), unit="D")
        hour = (df[clock].astype(int) // 100) % 24
        key = date.dt.strftime("%Y-%m-%d") + "T" + hour.map("{:02d}:00".format)
        table = wx.rename(columns={w: f"{side}_{w}" for w in WX})
        df = df.assign(time=key).merge(table, how="left", left_on=[place, "time"],
                                       right_on=["airport", "time"]).drop(columns=["airport", "time"])
    return df

def train(df):
    """Test on the newest two months, then refit on everything."""
    month = df.FlightDate.astype(str).str[:7]
    test = month.isin(sorted(month.unique())[-2:])
    y = (df.ArrDelay > 15).astype(int)

    def fit(mask):
        base = float(y[mask].mean())
        rates = {c: y[mask].groupby(df[c][mask]).mean().round(4).to_dict() for c in RATES}
        X = df.assign(**{n: df[c].map(rates[c]).fillna(base) for c, n in RATES.items()})[COLS]
        model = HistGradientBoostingClassifier(learning_rate=0.05, max_iter=150, random_state=0)
        return model.fit(X[mask].fillna(0), y[mask]), X.fillna(0), rates, base

    model, X, _, base = fit(~test)
    p = model.predict_proba(X[test])[:, 1]
    info = {"auc": round(float(roc_auc_score(y[test], p)), 3),
            "brier": round(float(brier_score_loss(y[test], p)), 4),
            "brier_baseline": round(float(((y[test] - base) ** 2).mean()), 4),
            "from": str(df.FlightDate.min())[:7], "to": str(df.FlightDate.max())[:7]}
    model, X, rates, base = fit(pd.Series(True, index=df.index))
    trees = [[[round(float(n["value"]), 7)] if n["is_leaf"] else
              [int(n["feature_idx"]), float(n["num_threshold"]), int(n["left"]), int(n["right"])]
              for n in t[0].nodes] for t in model._predictors]
    data = {"base": float(model._baseline_prediction[0][0]), "trees": trees, "rates": rates,
            "average": base, "airports": AIRPORTS, "wx": WX, "info": info}
    return data, model, X

def write_app(data):
    html = (HERE / "ui.html").read_text(encoding="utf-8")
    (HERE / "app.html").write_text(html.replace("/*MODEL*/null", json.dumps(data, separators=(",", ":"))),
                                   encoding="utf-8")

if __name__ == "__main__":
    df = flights()
    df = join(df, weather(df.FlightDate.min(), (pd.to_datetime(df.FlightDate.max())
                                                + pd.Timedelta(days=1)).strftime("%Y-%m-%d")))
    data = train(df)[0]
    write_app(data)
    print(data["info"])
