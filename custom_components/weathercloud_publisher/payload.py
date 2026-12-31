from math import log
from datetime import datetime

def measurements(temp, hum, seen, now):
    if seen is not None:
        stamp = datetime.fromisoformat(seen.replace("Z","+00:00"))
        if not 0 <= (now-stamp).total_seconds() <= 900:
            raise ValueError
    t, h = float(temp), float(hum)
    if not (-40 <= t <= 60 and 0 <= h <= 100):
        raise ValueError
    result = dict(temp=round(t*10), hum=round(h))
    if h:
        gamma = log(h/100) + 17.62*t/(243.12+t)
        dew = round(2431.2*gamma/(17.62-gamma))
        if -400 <= dew <= 600:
            result["dew"] = dew
    return result

OPTIONAL = {
    "tempin": ("°C",10,-40,60),
    "humin": ("%",1,0,100),
    "bar": ("hPa",10,900,1100),
    "wspd": ("m/s",10,0,60),
    "wdir": ("°",1,0,359),
    "rain": ("mm",10,0,1000),
}

def collect(cfg, get, now):
    def read(name, unit=None):
        state = get(cfg[name])
        if not state or (unit and state.attributes.get("unit_of_measurement") != unit):
            raise ValueError
        return state.state
    values = measurements(read("temperature","°C"), read("humidity","%"),
        read("last_seen") if cfg.get("last_seen") else None, now)
    skipped = []
    for name,(unit,scale,low,high) in OPTIONAL.items():
        if cfg.get(name):
            try:
                value = float(read(name,unit))
                if not low <= value <= high:
                    raise ValueError
                values[name] = round(value*scale)
            except (TypeError,ValueError,OverflowError):
                skipped.append(name)
    return values, skipped
