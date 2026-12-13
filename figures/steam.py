"""Water and steam from the IAPWS-95 tables (CoolProp). Units: t [°C], p [MPa], s [kJ/(kg K)], v [m3/kg], h [kJ/kg]."""
import numpy as np
from CoolProp.CoolProp import PropsSI

from style import COLD, GREY, INK

K0 = 273.15
TC, PC = PropsSI("Tcrit", "Water") - K0, PropsSI("pcrit", "Water") / 1e6
TT, PT = .01, 611.657e-6                                            # triple point
SI = {"t": ("T", 1, K0), "p": ("P", 1e6, 0), "s": ("S", 1e3, 0), "h": ("H", 1e3, 0), "x": ("Q", 1, 0)}


def w(out, **kw):
    """One property from two others: w("s", p=5, t=500). Arrays are fine."""
    (a, x), (b, y) = kw.items()
    (ka, fa, oa), (kb, fb, ob) = SI[a], SI[b]
    x, y = np.asarray(x, float) * fa + oa, np.asarray(y, float) * fb + ob
    if out == "v":
        return 1 / PropsSI("D", ka, x, kb, y, "Water")
    k, f, o = SI[out]
    return (PropsSI(k, ka, x, kb, y, "Water") - o) / f


SC, VC = w("s", t=TC - 1e-4, x=0), 1 / PropsSI("rhocrit", "Water")
T_SAT = TC - (TC - TT) * np.linspace(0, 1, 150)[::-1]**2 * .99999 - 1e-3


def dome_ts(a, fill=True):
    """Saturation curves in a t-s diagram, with the liquid / wet steam / steam regions tinted."""
    l, g = w("s", t=T_SAT, x=0), w("s", t=T_SAT, x=1)
    if fill:
        a.fill_between([*l, *g[::-1]], [*T_SAT, *T_SAT[::-1]], color=COLD, alpha=.09, lw=0)
    a.plot([*l, *g[::-1]], [*T_SAT, *T_SAT[::-1]], color=GREY, lw=2, zorder=2)


def isobar(p, t0, t1, n=250):
    """(s, t) along p from t0 to t1; the boiling part is a straight line by itself."""
    t = np.linspace(t0, t1, n)
    if p < PC:
        ts = float(w("t", p=p, x=0))
        if t0 < ts < t1:
            lo, hi = np.linspace(t0, ts - 1e-3, n), np.linspace(ts + 1e-3, t1, n)
            mid = np.linspace(0, 1, 40)
            return (np.r_[w("s", p=p, t=lo), w("s", p=p, x=mid), w("s", p=p, t=hi)], np.r_[lo, np.full(40, ts), hi])
    return w("s", p=p, t=t), t


class Rankine:
    """Ideal Rankine cycle: boiler pressure p, condenser pressure pk, turbine inlet t3 (None = saturated
    steam), reheat = (pressure, temperature) or None.

    The pump warms water by about 0.1 °C, so 1 and 2 would be one dot. The drawing lifts 2 by `lift` and lets
    the heating line come back to its true place at the start of boiling. Say so in the figure.
    """
    def __init__(self, p, pk, t3=None, reheat=None, lift=50):
        self.p, self.pk = p, pk
        self.t1 = float(w("t", p=pk, x=0))
        self.s1, h1 = float(w("s", p=pk, x=0)), float(w("h", p=pk, x=0))
        h2, self.t2 = float(w("h", p=p, s=self.s1)), float(w("t", p=p, s=self.s1))
        sat = dict(p=p, x=1) if t3 is None else dict(p=p, t=t3)
        self.t3 = float(w("t", p=p, x=1)) if t3 is None else t3
        self.s3, h3 = float(w("s", **sat)), float(w("h", **sat))
        self.q_in, self.s4, work = h3 - h2, self.s3, 0
        self.reheat = None
        if reheat:
            pr, tr = reheat
            hr, t_out = float(w("h", p=pr, s=self.s3)), float(w("t", p=pr, s=self.s3))
            h3r, self.s4 = float(w("h", p=pr, t=tr)), float(w("s", p=pr, t=tr))
            self.q_in += h3r - hr; work += h3 - hr; h3 = h3r
            self.reheat = isobar(pr, t_out + 1e-3, tr)
        h4 = float(w("h", p=pk, s=self.s4)); self.x4 = float(w("x", p=pk, s=self.s4))
        self.w_t, self.w_p = work + h3 - h4, h2 - h1
        self.eta = 1 - (h4 - h1) / self.q_in

        if t3 is None:
            s, t = isobar(p, self.t2 + 1e-3, self.t3 - 2e-3)
            s, t = np.r_[s, self.s3], np.r_[t, self.t3]
        else:
            s, t = isobar(p, self.t2 + 1e-3, t3)
        s_boil = float(w("s", p=p, x=0)) if p < PC else SC
        self.heat = s, t + lift * np.clip((s_boil - s) / (s_boil - self.s1), 0, 1)
        self.t2_drawn = self.heat[1][0]
        self.outline = [*s], [*self.heat[1]]
        if self.reheat:
            self.outline[0].extend(self.reheat[0]); self.outline[1].extend(self.reheat[1])
        self.outline[0].extend([self.s4, self.s1]); self.outline[1].extend([self.t1, self.t1])
