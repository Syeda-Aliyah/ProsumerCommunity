"""Member A - Prosumer model with optional battery and self-balancing."""
from dataclasses import dataclass
import numpy as np
from data import generate_community_data


@dataclass
class Battery:
    capacity: float = 10.0   # kWh
    p_max: float = 3.0       # kW (= kWh per 1 h step)
    eta_c: float = 0.95      # charge efficiency
    eta_d: float = 0.95      # discharge efficiency
    soc_min: float = 0.1     # fraction of capacity
    soc: float = 0.5         # state of charge, fraction

    def charge(self, e_in):
        """Charge with up to e_in kWh from the bus; returns kWh actually taken."""
        room = (1.0 - self.soc) * self.capacity / self.eta_c
        taken = max(0.0, min(e_in, self.p_max, room))
        self.soc += taken * self.eta_c / self.capacity
        return taken

    def discharge(self, e_req):
        """Deliver up to e_req kWh to the bus; returns kWh actually delivered."""
        avail = (self.soc - self.soc_min) * self.capacity * self.eta_d
        out = max(0.0, min(e_req, self.p_max, avail))
        self.soc -= out / self.eta_d / self.capacity
        return out


@dataclass
class Balance:
    """Result of self-balancing for one prosumer at one step (all kWh)."""
    prosumer_id: int
    step: int
    pv: float
    load: float
    self_consumed: float
    battery_charge: float
    battery_discharge: float
    soc: float
    surplus: float   # energy to sell (>= 0)
    deficit: float   # energy to buy (>= 0)

    @property
    def net(self):
        """>0 seller, <0 buyer."""
        return self.surplus - self.deficit


class Prosumer:
    def __init__(self, pid, pv, load, battery=None):
        self.id = pid
        self.pv = np.asarray(pv, float)
        self.load = np.asarray(load, float)
        self.battery = battery
        self.history = []

    def self_balance(self, t):
        """Step 2 of the workflow: PV feeds load first, then battery, rest is surplus/deficit."""
        pv, load = float(self.pv[t]), float(self.load[t])
        direct = min(pv, load)
        excess, missing = pv - direct, load - direct
        ch = dis = 0.0
        if self.battery:
            if excess > 0:
                ch = self.battery.charge(excess)
            elif missing > 0:
                dis = self.battery.discharge(missing)
        b = Balance(self.id, t, pv, load, direct, ch, dis,
                    self.battery.soc if self.battery else 0.0,
                    surplus=excess - ch, deficit=missing - dis)
        self.history.append(b)
        return b


def build_community(n_prosumers=100, n_steps=24, pv_share=0.7, battery_share=0.3, seed=42):
    """Returns (list[Prosumer], prices dict). Batteries only go to PV owners."""
    pv, load, prices = generate_community_data(n_prosumers, n_steps, pv_share, seed)
    rng = np.random.default_rng(seed + 1)
    members = []
    for i in range(n_prosumers):
        bat = None
        if pv[i].any() and rng.random() < battery_share:
            bat = Battery(capacity=float(rng.choice([5.0, 10.0, 13.5])))
        members.append(Prosumer(i, pv[i], load[i], bat))
    return members, prices


if __name__ == "__main__":
    members, prices = build_community()
    for t in range(24):
        bs = [p.self_balance(t) for p in members]
        print(f"h{t:02d} surplus={sum(b.surplus for b in bs):6.1f} "
              f"deficit={sum(b.deficit for b in bs):6.1f} retail={prices['retail'][t]:.2f}")
