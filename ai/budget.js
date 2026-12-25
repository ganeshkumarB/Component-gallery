/* The one counter every request passes: how many each address has sent, and how much has been spent. It lives in a
   single Durable Object, so requests that arrive together can't both take the last of the budget.

   An address is kept only as a hash made with a random key that is thrown away the next day. */

export const LIMITS = { perMinute: 4, perDay: 15, dayUsd: 1, monthUsd: 5 };

export class Budget {
  constructor(state, env) { this.state = state; this.limits = readLimits(env || {}); this.now = () => Date.now(); }

  async fetch(request) { return Response.json(await this.handle(await request.json())); }

  handle(ask) {  /* one at a time: each waits for the one before */
    const run = (this.queue || Promise.resolve()).then(() => (ask.settle ? this.settle(ask) : ask.reserve ? this.reserve(ask) : this.enter(ask)));
    this.queue = run.catch(() => {});
    return run;
  }

  async today() {
    const t = new Date(this.now()), day = t.toISOString().slice(0, 10), month = day.slice(0, 7), store = this.state.storage;
    let d = await store.get("day"), m = await store.get("month");
    if (!d || d.day !== day) { d = { day, salt: crypto.randomUUID(), usd: 0, who: {} }; await store.put("day", d); }
    if (!m || m.month !== month) { m = { month, usd: 0 }; await store.put("month", m); }
    return { d, m };
  }

  /* may this address ask at all? */
  async enter({ who }) {
    const { d } = await this.today(), L = this.limits;
    const bytes = new Uint8Array(await crypto.subtle.digest("SHA-256", new TextEncoder().encode(d.salt + who)));
    const id = Array.from(bytes.slice(0, 9), (b) => b.toString(16).padStart(2, "0")).join(""), now = this.now(), min = now - 60000;
    const mine = d.who[id] || { n: 0, at: [] };
    mine.at = mine.at.filter((x) => x > min);
    if (mine.n >= L.perDay) return { ok: false, why: "day" };
    if (mine.at.length >= L.perMinute) return { ok: false, why: "minute", wait: Math.ceil((mine.at[0] + 60000 - now) / 1000) };
    if (!d.who[id] && Object.keys(d.who).length >= 3000) return { ok: false, why: "budget" };  /* a flood of addresses */
    mine.n++; mine.at.push(now); d.who[id] = mine;
    await this.state.storage.put("day", d);
    return { ok: true, left: L.perDay - mine.n };
  }

  /* hold the most a call could cost before it is made */
  async reserve({ usd }) {
    const { d, m } = await this.today(), L = this.limits;
    if (d.usd + usd > L.dayUsd || m.usd + usd > L.monthUsd) return { ok: false, why: "budget" };
    d.usd += usd; m.usd += usd;
    await this.state.storage.put("day", d); await this.state.storage.put("month", m);
    return { ok: true };
  }

  /* then count what it did cost; a call that never reports back stays counted in full */
  async settle({ held, usd }) {
    const { d, m } = await this.today(), back = held - usd;
    d.usd = Math.max(0, d.usd - back); m.usd = Math.max(0, m.usd - back);
    await this.state.storage.put("day", d); await this.state.storage.put("month", m);
    return { ok: true, dayUsd: d.usd, monthUsd: m.usd };
  }
}

export function readLimits(env) {
  const num = (v, or) => (v !== undefined && v !== "" && isFinite(+v) && +v >= 0 ? +v : or);
  return { perMinute: num(env.PER_MINUTE, LIMITS.perMinute), perDay: num(env.PER_DAY, LIMITS.perDay), dayUsd: num(env.DAY_USD, LIMITS.dayUsd), monthUsd: num(env.MONTH_USD, LIMITS.monthUsd) };
}
