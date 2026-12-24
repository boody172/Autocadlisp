"""Check a payment certificate before delivery.

Usage: python check_certificate.py new.json [previous.json]

JSON format (one file per certificate):
{
  "currency": "SAR",
  "vat_rate": 0.15,             # 0 if no VAT
  "items": [
    {"id": "1", "desc": "...", "rate": 1000, "pct": 0.7,
     "prev_qty": 5, "curr_qty": 2,
     "prev_value": 3500, "cum_value": 4900, "curr_value": 1400}   # the values as shown in the certificate (optional)
  ],
  "deductions": [{"desc": "retention 5%", "amount": 245}],   # deductions of THIS certificate only
  "shown": {"gross_cum": 4900, "prev_total": 3500, "net_due": 1155, "vat": 173.25, "total_due": 1328.25}   # optional
}
Every figure is recomputed. If a "shown" value is present, it is compared with the recomputed one.
If previous.json is given, the carry-forward rule is checked: new prev_qty = old cum qty and new prev_value = old cum_value,
per item and in total (gross, before deductions and VAT).
"""
import json, sys

TOL = 0.005

def calc(c):
    out = {}
    for it in c['items']:
        pct = it.get('pct', 1.0)
        cq = it['prev_qty'] + it['curr_qty']
        out[it['id']] = dict(cum_qty=cq, prev_value=it['prev_qty'] * it['rate'] * pct,
                             cum_value=cq * it['rate'] * pct, curr_value=it['curr_qty'] * it['rate'] * pct)
    return out

def main():
    new = json.load(open(sys.argv[1])); old = json.load(open(sys.argv[2])) if len(sys.argv) > 2 else None
    errs = []; r = calc(new)
    for it in new['items']:
        for k in ('prev_value', 'cum_value', 'curr_value'):
            if k in it and abs(it[k] - r[it['id']][k]) > TOL:
                errs.append(f"item {it['id']}: {k} shown {it[k]} but recomputes to {round(r[it['id']][k], 2)}")
    gross = sum(v['cum_value'] for v in r.values()); prev_t = sum(v['prev_value'] for v in r.values())
    ded = sum(d['amount'] for d in new.get('deductions', []))
    net = gross - prev_t - ded; vat = net * new.get('vat_rate', 0); total = net + vat
    calc_tot = dict(gross_cum=gross, prev_total=prev_t, net_due=net, vat=vat, total_due=total)
    for k, v in new.get('shown', {}).items():
        if k in calc_tot and abs(v - calc_tot[k]) > TOL:
            errs.append(f"total {k}: shown {v} but recomputes to {round(calc_tot[k], 2)}")
    if old:
        ro = calc(old); ids_old = {i['id'] for i in old['items']}
        for it in new['items']:
            i = it['id']
            if i not in ids_old:
                if it['prev_qty']: errs.append(f"item {i}: new item but prev_qty={it['prev_qty']}")
                continue
            if abs(it['prev_qty'] - ro[i]['cum_qty']) > TOL:
                errs.append(f"item {i}: prev_qty {it['prev_qty']} != previous certificate cumulative qty {ro[i]['cum_qty']}")
            if abs(r[i]['prev_value'] - ro[i]['cum_value']) > TOL:
                errs.append(f"item {i}: prev value {round(r[i]['prev_value'], 2)} != previous cumulative value {round(ro[i]['cum_value'], 2)} (rate or % changed?)")
        for i in ids_old - {it['id'] for it in new['items']}:
            errs.append(f"item {i}: in previous certificate but missing from new one")
        og = sum(v['cum_value'] for v in ro.values())
        if abs(prev_t - og) > TOL:
            errs.append(f"TOTAL: new previous {round(prev_t, 2)} != previous gross cumulative {round(og, 2)} (compare gross, before deductions/VAT)")
    cur = new.get('currency', '')
    print('recomputed:', {k: round(v, 2) for k, v in calc_tot.items()}, cur)
    print('PROBLEMS:', len(errs))
    for e in errs: print(' -', e)
    sys.exit(1 if errs else 0)

if __name__ == '__main__':
    main()
