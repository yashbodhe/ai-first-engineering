# order stuff. DONT touch calc(), finance reports depend on the numbers
import json, os, time

DB = {}
F = os.environ.get("ORD_FILE", "orders.json")
cfg = {"t1": 0.1, "t2": 0.05, "lim": 100, "cp": {"SAVE10": 10, "BIG20": 20}}
R = {"CA": 0.0725, "NY": 0.04, "TX": 0.0625}
cnt = 0


def ld():
    global DB, cnt
    if os.path.exists(F):
        DB = json.load(open(F))
        cnt = len(DB)


def sv():
    json.dump(DB, open(F, "w"))


def calc(r):
    s = 0
    for i in r.get("items", []):
        x = i["q"] * i["p"]
        if i["q"] >= 10:
            x = x * 0.97  # bulk
        s += x
    # tier
    if r.get("tier") == "g" and s > cfg["lim"]:
        s = s - s * cfg["t1"]
    elif r.get("tier") == "s":
        s = s - s * cfg["t2"]
    c = r.get("coupon")
    if c:
        if c in cfg["cp"]:
            if s >= 50:
                s = s - cfg["cp"][c]
        else:
            pass  # ignore bad coupon?? (finance said ok)
    if s < 0:
        s = 0
    t = R.get(r.get("region"), 0.05)
    s = s + s * t
    return round(s, 2)


def proc(r):
    global cnt
    if not r.get("items"):
        return {"ok": False, "e": "no items"}
    for i in r["items"]:
        if i.get("q", 0) <= 0 or i.get("p", 0) < 0:
            return {"ok": False, "e": "bad item"}
    if r.get("region") and len(r["region"]) != 2:
        return {"ok": False, "e": "bad region"}
    if r.get("t") == "q":
        return {"ok": True, "total": calc(r)}
    elif r.get("t") == "o":
        tot = calc(r)
        cnt = cnt + 1
        oid = "o" + str(cnt)
        DB[oid] = {"items": r["items"], "total": tot, "ts": time.time(), "cust": r.get("cust")}
        if r.get("persist", True):
            sv()
        return {"ok": True, "id": oid, "total": tot}
    elif r.get("t") == "g":
        o = DB.get(r.get("id"))
        if not o:
            return {"ok": False, "e": "nf"}
        return {"ok": True, "order": o}
    return {"ok": False, "e": "?"}


if __name__ == "__main__":
    ld()
    print(proc({"t": "q", "items": [{"q": 2, "p": 30}], "tier": "g", "region": "CA"}))
