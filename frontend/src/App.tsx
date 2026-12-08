import { storage } from "./storage";
import { useEffect, useState } from "react";
import {
  Activity,
  ArrowDownToLine,
  ArrowLeft,
  ArrowRight,
  BookOpen,
  Box,
  ChevronRight,
  CircleHelp,
  Database,
  Hexagon,
  Layers,
  LayoutDashboard,
  Menu,
  Moon,
  RefreshCw,
  Search,
  Settings,
  Shield,
  Sun,
  Swords,
  WifiOff,
  X,
} from "lucide-react";
import { api, date, Item, Status } from "./types";
type Page =
  | "Overview"
  | "Equipment"
  | "Mods"
  | "Arcanes"
  | "Build workspace"
  | "Mechanics Codex"
  | "Synchronization"
  | "Settings"
  | "Patch history";
const nav: { name: Page; icon: typeof Box; group?: string }[] = [
  { name: "Overview", icon: LayoutDashboard, group: "WORKSPACE" },
  { name: "Equipment", icon: Swords },
  { name: "Mods", icon: Layers },
  { name: "Arcanes", icon: Hexagon },
  { name: "Build workspace", icon: Box },
  { name: "Mechanics Codex", icon: BookOpen, group: "KNOWLEDGE" },
  { name: "Patch history", icon: Activity },
  { name: "Synchronization", icon: RefreshCw },
  { name: "Settings", icon: Settings },
];
function Art({ item }: { item: Item }) {
  const [failed, setFailed] = useState(false);
  return (
    <div className={"art " + (item.category === "Mods" ? "mod-art" : "")}>
      {item.structured.artwork.url && !failed ? (
        <img
          src={item.structured.artwork.url}
          alt={item.name}
          loading="lazy"
          referrerPolicy="no-referrer"
          onError={() => setFailed(true)}
        />
      ) : (
        <div className="placeholder">
          <Hexagon size={42} />
          <span>Artwork unavailable</span>
        </div>
      )}
    </div>
  );
}
function Stat({ label, value }: { label: string; value: unknown }) {
  return (
    <div className="stat-row">
      <span>{label}</span>
      <strong>
        {typeof value === "number"
          ? Number(value.toFixed(3)).toLocaleString()
          : String(value ?? "Unknown")}
      </strong>
    </div>
  );
}
function ItemDetail({ id, back }: { id: string; back: () => void }) {
  const [item, setItem] = useState<Item>();
  const [error, setError] = useState("");
  useEffect(() => {
    let active = true;
    api<Item>("/items/" + id)
      .then((x) => active && setItem(x))
      .catch((e) => active && setError(e.message));
    return () => {
      active = false;
    };
  }, [id]);
  if (error)
    return (
      <p role="alert" className="notice">
        {error}
      </p>
    );
  if (!item) return <p role="status">Loading equipment record…</p>;
  return (
    <>
      <button className="text-button" onClick={back}>
        <ArrowLeft size={16} /> Back to database
      </button>
      <div className="detail-heading">
        <div>
          <p className="eyebrow">{item.category} / SOURCE RECORD</p>
          <h1>{item.name}</h1>
          <p>{item.description || "No description supplied by this source."}</p>
        </div>
        <span className="badge">{item.verification}</span>
      </div>
      <div className="detail-grid">
        <section className="panel detail-art">
          <Art item={item} />
          <small>{item.structured.artwork.credit}</small>
        </section>
        <section className="panel">
          <h2>Source statistics</h2>
          <p className="muted">
            Reported values, not independently verified gameplay results.
          </p>
          {Object.entries(item.structured.stats)
            .filter(([, v]) => typeof v !== "object")
            .map(([k, v]) => (
              <Stat key={k} label={k} value={v} />
            ))}
          {item.structured.mod && (
            <>
              <Stat label="Maximum rank" value={item.structured.mod.max_rank} />
              <Stat label="Base drain" value={item.structured.mod.base_drain} />
              <Stat label="Polarity" value={item.structured.mod.polarity} />
              <Stat
                label="Compatibility (source label)"
                value={item.structured.mod.compatibility.equipment_types.join(
                  ", ",
                )}
              />
              <p className="muted">
                Equipment restrictions have not been independently resolved.
              </p>
            </>
          )}
        </section>
      </div>
      {item.structured.mod && (
        <section className="panel">
          <h2>Rank progression</h2>
          {item.structured.mod.ranks.map((r, i) => (
            <div className="stat-row" key={i}>
              <span>Rank {i}</span>
              <span>{r.stats.join(" · ")}</span>
            </div>
          ))}
        </section>
      )}
      <section className="panel">
        <h2>Attacks & source detail</h2>
        <p className="muted">
          Source fields retain their original units. For example, top-level
          criticalChance is a fraction; attacks may use percentages. No
          automatic equivalence is assumed.
        </p>
        <details>
          <summary>Inspect attacks and complete source fields</summary>
          <pre>
            {JSON.stringify(
              {
                attacks: item.structured.attacks,
                source: item.structured.extras,
              },
              null,
              2,
            )}
          </pre>
        </details>
      </section>
      <section className="panel">
        <h2>Provenance & revisions</h2>
        {item.sources?.map((s) => (
          <div className="source-reference" key={s.revision}>
            <a href={s.url} target="_blank" rel="noreferrer">
              {s.source} ↗
            </a>
            <span>{date(s.retrieved_at)}</span>
            <code title={s.revision}>{s.revision.slice(0, 16)}</code>
            <small>{s.license}</small>
          </div>
        ))}
        {typeof item.structured.extras.wikiaUrl === "string" && (
          <a
            href={item.structured.extras.wikiaUrl}
            target="_blank"
            rel="noreferrer"
          >
            Wiki reference ↗
          </a>
        )}
      </section>
      <section className="panel">
        <h2>Equipment patch history</h2>
        {item.structured.patch_history.length ? (
          <pre>{JSON.stringify(item.structured.patch_history, null, 2)}</pre>
        ) : (
          <p className="muted">
            No item-specific patch history was supplied. Global patch notes are
            available under Patch history.
          </p>
        )}
      </section>
    </>
  );
}
export default function App() {
  const [page, setPage] = useState<Page>("Overview");
  const [status, setStatus] = useState<Status>();
  const [records, setRecords] = useState<Item[]>([]);
  const [total, setTotal] = useState(0);
  const [q, setQ] = useState("");
  const [offset, setOffset] = useState(0);
  const [detail, setDetail] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);
  const [retry, setRetry] = useState(0);
  const [draftSaved, setDraftSaved] = useState(true);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");
  const [mobile, setMobile] = useState(false);
  const [theme, setTheme] = useState(() => storage.get("ff-theme") || "dark");
  const [offline, setOffline] = useState(!navigator.onLine);
  const [hours, setHours] = useState(6);
  const [token, setToken] = useState("");
  const [patches, setPatches] = useState<
    {
      name: string;
      date: string;
      url: string;
      changes?: string;
      fixes?: string;
      additions?: string;
    }[]
  >([]);
  const [domains, setDomains] = useState<string[]>([]);
  const go = (next: Page) => {
    setPage(next);
    setDetail(null);
    setOffset(0);
    setQ("");
    setError("");
    setMobile(false);
  };
  useEffect(() => {
    document.documentElement.dataset.theme = theme;
    storage.set("ff-theme", theme);
  }, [theme]);
  useEffect(() => {
    const online = () => setOffline(false),
      off = () => setOffline(true);
    window.addEventListener("online", online);
    window.addEventListener("offline", off);
    return () => {
      window.removeEventListener("online", online);
      window.removeEventListener("offline", off);
    };
  }, []);
  useEffect(() => {
    let active = true;
    const refresh = () =>
      api<Status>("/status")
        .then((s) => {
          if (active) setStatus(s);
        })
        .catch(() => {});
    refresh();
    const timer = setInterval(refresh, 4000);
    return () => {
      active = false;
      clearInterval(timer);
    };
  }, []);
  useEffect(() => {
    if (status) setHours(status.interval_hours);
  }, [status?.interval_hours]);
  const category =
    page === "Mods"
      ? "Mods"
      : page === "Arcanes"
        ? "Arcanes"
        : page === "Equipment"
          ? "Primary"
          : "";
  useEffect(() => {
    let active = true;
    setLoading(true);
    setError("");
    const timer = setTimeout(
      () =>
        api<{ items: Item[]; total: number }>(
          "/items?" +
            new URLSearchParams({
              q,
              offset: String(offset),
              limit: "24",
              ...(category ? { category } : {}),
            }),
        )
          .then((data) => {
            if (active) {
              setRecords(data.items);
              setTotal(data.total);
            }
          })
          .catch((e) => {
            if (active) setError(e.message);
          })
          .finally(() => {
            if (active) setLoading(false);
          }),
      180,
    );
    return () => {
      active = false;
      clearTimeout(timer);
    };
  }, [q, category, offset, page, retry, status?.run?.finished_at]);
  useEffect(() => {
    if (page === "Patch history")
      api<typeof patches>("/patches")
        .then(setPatches)
        .catch((e) => setError(e.message));
    if (page === "Mechanics Codex")
      api<{ domains: string[] }>("/mechanics")
        .then((r) => setDomains(r.domains))
        .catch((e) => setError(e.message));
  }, [page]);
  async function synchronize() {
    try {
      await api("/sync", {
        method: "POST",
        headers: { Authorization: "Bearer " + token },
      });
      setNotice("Synchronization started. Progress appears below.");
      setPage("Synchronization");
    } catch (e) {
      setNotice((e as Error).message);
    }
  }
  async function save() {
    try {
      await api("/settings/sync", {
        method: "PUT",
        headers: {
          "Content-Type": "application/json",
          Authorization: "Bearer " + token,
        },
        body: JSON.stringify({ hours }),
      });
      setNotice("Synchronization interval saved.");
    } catch (e) {
      setNotice((e as Error).message);
    }
  }
  const running = status?.run?.status === "running";
  const browser = ["Overview", "Equipment", "Mods", "Arcanes"].includes(page);
  const counts = status?.counts || {};
  return (
    <div className="app-shell">
      <aside className={mobile ? "sidebar open" : "sidebar"}>
        <a
          className="brand"
          href="#"
          onClick={(e) => {
            e.preventDefault();
            go("Overview");
          }}
        >
          <div className="brand-icon">
            <Hexagon />
            <span>F</span>
          </div>
          <div>
            FORMA<span>FORGE</span>
            <small>THE SCIENCE BEHIND THE ARSENAL</small>
          </div>
        </a>
        <button
          className="mobile-close icon-button"
          aria-label="Close navigation"
          onClick={() => setMobile(false)}
        >
          <X />
        </button>
        <nav aria-label="Main navigation">
          {nav.map((n) => (
            <div key={n.name}>
              {n.group && <p className="nav-label">{n.group}</p>}
              <button
                className={page === n.name ? "nav-item active" : "nav-item"}
                onClick={() => go(n.name)}
              >
                <n.icon size={18} />
                <span>{n.name}</span>
                {n.name === "Build workspace" && <small>LAB</small>}
              </button>
            </div>
          ))}
        </nav>
        <div className="sidebar-foot">
          <div>
            <span className="status-dot" /> LOCAL KNOWLEDGE ENGINE
          </div>
          <p>Self-hosted. Open source. Yours.</p>
          <small>
            FOUNDATION <span>v0.1.0</span>
          </small>
        </div>
      </aside>
      {mobile && (
        <button
          className="scrim"
          aria-label="Dismiss navigation"
          onClick={() => setMobile(false)}
        />
      )}
      <div className="main-shell">
        <header className="topbar">
          <button
            className="mobile-toggle icon-button"
            aria-label="Open navigation"
            onClick={() => setMobile(true)}
          >
            <Menu />
          </button>
          <div className="breadcrumb">
            Workspace <ChevronRight size={14} />
            <span>{page}</span>
          </div>
          <div className="global-search">
            <Search size={17} />
            <input
              aria-label="Global search"
              placeholder="Search the Arsenal…"
              value={q}
              onChange={(e) => {
                if (page !== "Overview") {
                  setPage("Overview");
                  setDetail(null);
                }
                setQ(e.target.value);
                setOffset(0);
              }}
            />
            <kbd>⌕</kbd>
          </div>
          <button
            className="icon-button"
            aria-label="Toggle theme"
            onClick={() => setTheme(theme === "dark" ? "light" : "dark")}
          >
            {theme === "dark" ? <Sun size={19} /> : <Moon size={19} />}
          </button>
          <span className="version-pill">LOCAL / 01</span>
        </header>
        <main>
          {offline && (
            <div className="notice">
              <WifiOff size={16} /> Offline — showing previously cached
              information. Source status may be stale.
            </div>
          )}
          {notice && (
            <div className="notice" role="status">
              {notice}
              <button
                aria-label="Dismiss notification"
                className="icon-button"
                onClick={() => setNotice("")}
              >
                <X size={15} />
              </button>
            </div>
          )}
          {detail ? (
            <ItemDetail id={detail} back={() => setDetail(null)} />
          ) : (
            <>
              <div className="page-heading">
                <div>
                  <p className="eyebrow">
                    {page === "Overview"
                      ? "YOUR ARSENAL, UNDERSTOOD"
                      : "FORMAFORGE / KNOWLEDGE ENGINE"}
                  </p>
                  <h1>
                    {page === "Overview"
                      ? "Knowledge is your strongest weapon."
                      : page}
                  </h1>
                  <p>
                    {page === "Overview"
                      ? "Explore your equipment. Trace every stat. Build on what is known."
                      : browser
                        ? "Source-backed records. Transparent provenance. Always local."
                        : "The science behind the Arsenal."}
                  </p>
                </div>
                <button
                  className="button primary"
                  disabled={running || offline}
                  onClick={synchronize}
                >
                  <RefreshCw size={16} className={running ? "spin" : ""} />
                  {running ? "Synchronizing…" : "Sync sources"}
                </button>
              </div>
              {page === "Overview" && (
                <>
                  <section className="hero">
                    <div className="hero-copy">
                      <span className="badge">FOUNDATION v0.1.0</span>
                      <h2>
                        Every great build
                        <br />
                        starts with <em>understanding.</em>
                      </h2>
                      <p>
                        Your local Warframe research station. Equipment, mods
                        and source knowledge in one connected Arsenal.
                      </p>
                      <button
                        className="button"
                        onClick={() => go("Equipment")}
                      >
                        Explore equipment <ArrowRight size={17} />
                      </button>
                    </div>
                    <div className="hero-geometry" aria-hidden="true">
                      <div />
                      <div />
                      <Hexagon />
                      <span>F / F</span>
                      <small>KNOWLEDGE → PRECISION</small>
                    </div>
                  </section>
                  <div className="metrics">
                    {[
                      {
                        label: "PRIMARY WEAPONS",
                        n: counts.Primary || 0,
                        icon: Swords,
                      },
                      {
                        label: "MODS INDEXED",
                        n: counts.Mods || 0,
                        icon: Layers,
                      },
                      {
                        label: "ARCANES INDEXED",
                        n: counts.Arcanes || 0,
                        icon: Hexagon,
                      },
                      {
                        label: "HEALTHY SOURCES",
                        n: `${status?.sources.filter((s) => s.status === "healthy").length || 0} / ${status?.total_sources || 8}`,
                        icon: Database,
                      },
                    ].map((m) => (
                      <div className="metric" key={m.label}>
                        <div>
                          <span>{m.label}</span>
                          <m.icon size={19} />
                        </div>
                        <strong>
                          {typeof m.n === "number" ? m.n.toLocaleString() : m.n}
                        </strong>
                        <small>
                          {m.label === "HEALTHY SOURCES"
                            ? "View provenance in Synchronization"
                            : "Available in your local database"}
                        </small>
                      </div>
                    ))}
                  </div>
                </>
              )}
              {browser && (
                <section>
                  <div className="section-heading">
                    <div>
                      <p className="eyebrow">
                        {page === "Overview"
                          ? "DISCOVER YOUR ARSENAL"
                          : "LOCAL DATABASE"}
                      </p>
                      <h2>
                        {q
                          ? `Results for “${q}”`
                          : page === "Overview"
                            ? "The equipment index"
                            : page === "Equipment"
                              ? "Primary weapons"
                              : page}{" "}
                        <span className="count">{total.toLocaleString()}</span>
                      </h2>
                    </div>
                    {page === "Overview" && (
                      <button
                        className="text-button"
                        onClick={() => go("Equipment")}
                      >
                        Browse equipment <ArrowRight size={16} />
                      </button>
                    )}
                  </div>
                  <div className="filterbar">
                    <div className="filter-tabs">
                      {(
                        ["Overview", "Equipment", "Mods", "Arcanes"] as Page[]
                      ).map((p) => (
                        <button
                          className={page === p ? "selected" : ""}
                          key={p}
                          onClick={() => go(p)}
                        >
                          {p === "Overview"
                            ? "All records"
                            : p === "Equipment"
                              ? "Primary weapons"
                              : p}
                        </button>
                      ))}
                    </div>
                    <span>
                      <Shield size={14} /> SOURCE DOCUMENTED
                    </span>
                  </div>
                  {error ? (
                    <div role="alert" className="empty">
                      <CircleHelp />
                      <h3>Database unavailable</h3>
                      <p>{error}</p>
                      <button
                        className="button"
                        onClick={() => setRetry((r) => r + 1)}
                      >
                        Retry
                      </button>
                    </div>
                  ) : loading ? (
                    <div
                      className="cards"
                      role="status"
                      aria-label="Loading equipment"
                    >
                      {Array.from({ length: 8 }, (_, i) => (
                        <div key={i} className="skeleton" />
                      ))}
                    </div>
                  ) : !records.length ? (
                    <div className="empty">
                      <Database size={36} />
                      <h3>
                        {q
                          ? "No matching records"
                          : "Your Arsenal is ready to be indexed"}
                      </h3>
                      <p>
                        {q
                          ? "Try another equipment name or keyword."
                          : "Synchronize sources to import real equipment, mods and arcanes."}
                      </p>
                      {!q && (
                        <button className="button" onClick={synchronize}>
                          Synchronize now
                        </button>
                      )}
                    </div>
                  ) : (
                    <>
                      <div className="cards">
                        {records.map((item) => (
                          <button
                            className="item-card"
                            key={item.id}
                            onClick={() => setDetail(item.id)}
                          >
                            <div className="card-top">
                              <span>
                                {item.category === "Primary"
                                  ? String(
                                      item.structured.extras.type || "Primary",
                                    )
                                  : item.category}
                              </span>
                              <span>
                                {item.structured.extras.isPrime ? "PRIME" : "◇"}
                              </span>
                            </div>
                            <Art item={item} />
                            <div className="card-bottom">
                              <h3>{item.name}</h3>
                              <div>
                                <span>
                                  {item.category === "Mods"
                                    ? item.structured.mod?.rarity || "Mod"
                                    : item.category === "Primary"
                                      ? `MR ${item.structured.stats.masteryReq ?? "—"}`
                                      : "Enhancement"}
                                </span>
                                <ArrowRight size={16} />
                              </div>
                            </div>
                          </button>
                        ))}
                      </div>
                      <div className="pagination">
                        <span>
                          {offset + 1}–
                          {Math.min(offset + records.length, total)} of{" "}
                          {total.toLocaleString()} records
                        </span>
                        <div>
                          <button
                            className="button"
                            disabled={!offset}
                            onClick={() => setOffset(Math.max(0, offset - 24))}
                          >
                            Previous
                          </button>
                          <button
                            className="button"
                            disabled={offset + 24 >= total}
                            onClick={() => setOffset(offset + 24)}
                          >
                            Next
                          </button>
                        </div>
                      </div>
                    </>
                  )}
                </section>
              )}
              {page === "Synchronization" && (
                <>
                  <div className="metrics">
                    {[
                      ["Changed records", status?.run?.changed ?? 0],
                      ["Failed sources", status?.run?.failed ?? 0],
                      ["Conflicting sources", status?.run?.conflicts ?? 0],
                      [
                        "Database size",
                        `${((status?.database_bytes || 0) / 1048576).toFixed(1)} MB`,
                      ],
                    ].map(([label, value]) => (
                      <div className="metric" key={label}>
                        <span>{label}</span>
                        <strong>{value}</strong>
                      </div>
                    ))}
                  </div>
                  <section className="panel">
                    <div className="section-heading">
                      <h2>Synchronization progress</h2>
                      <span className="badge">
                        {status?.run?.status || "Not started"}
                      </span>
                    </div>
                    <progress
                      value={status?.run?.progress || 0}
                      max={status?.total_sources || 8}
                    />
                    <p>
                      {status?.run?.progress || 0} of{" "}
                      {status?.total_sources || 8} sources processed · Interval:{" "}
                      {status?.interval_hours || 6} hours
                    </p>
                    <p className="muted">
                      Last fully successful run: {date(status?.last_success)}. A
                      partial run retains each successful provider’s data.
                    </p>
                    <p className="muted">
                      Cached images: {status?.cached_images || 0}. Artwork is
                      linked from the WFCD CDN; local caching awaits
                      redistribution review. Failed record counts are
                      unavailable when a whole source fails validation.
                    </p>
                  </section>
                  <section className="panel">
                    <h2>Individual source health</h2>
                    {status?.sources.map((s) => (
                      <div className="source-row" key={s.id}>
                        <div>
                          <h3>{s.id}</h3>
                          <p>{s.message}</p>
                          <small>Last success: {date(s.last_success)}</small>
                        </div>
                        <span className={"badge " + s.status}>{s.status}</span>
                      </div>
                    ))}
                  </section>
                  <section className="panel">
                    <h2>Latest known patch</h2>
                    {status?.game_version ? (
                      <>
                        <a
                          href={status.game_version.url}
                          target="_blank"
                          rel="noreferrer"
                        >
                          {status.game_version.name} ↗
                        </a>
                        <p>{date(status.game_version.date)}</p>
                        <small>
                          Reported by WFCD patchlogs; freshness depends on the
                          provider.
                        </small>
                      </>
                    ) : (
                      <p className="muted">
                        Unknown — patch data has not been synchronized.
                      </p>
                    )}
                  </section>
                </>
              )}
              {page === "Settings" && (
                <section className="panel settings-panel">
                  <h2>Local preferences</h2>
                  <label>
                    Synchronization interval (hours)
                    <input
                      type="number"
                      min="1"
                      max="168"
                      value={hours}
                      onChange={(e) => setHours(Number(e.target.value))}
                    />
                  </label>
                  <p className="muted">
                    Default: six hours. Automatic synchronization is{" "}
                    {status?.auto_sync ? "enabled" : "disabled"} by server
                    configuration.
                  </p>
                  <label>
                    Administrator token
                    <input
                      type="password"
                      autoComplete="off"
                      value={token}
                      onChange={(e) => setToken(e.target.value)}
                      placeholder={
                        status?.admin_token_required
                          ? "Required by this server"
                          : "Not required on this local server"
                      }
                    />
                  </label>
                  <p className="muted">
                    Held in memory only. Used for synchronization and settings
                    changes.
                  </p>
                  <button className="button primary" onClick={save}>
                    Save interval
                  </button>
                  <hr />
                  <h3>Appearance</h3>
                  <button
                    className="button"
                    onClick={() =>
                      setTheme(theme === "dark" ? "light" : "dark")
                    }
                  >
                    Switch to {theme === "dark" ? "light" : "dark"} theme
                  </button>
                </section>
              )}
              {page === "Build workspace" && (
                <section className="panel workspace">
                  <span className="badge">FOUNDATION / LOCAL DRAFT</span>
                  <h2>A place for your next configuration.</h2>
                  <p className="muted">
                    Save a research note while the calculation engine is being
                    built. Mod placement, capacity validation, Forma planning
                    and optimization are not implemented.
                  </p>
                  <label>
                    Build research notes
                    <textarea
                      aria-label="Build research notes"
                      defaultValue={storage.get("ff-draft") || ""}
                      onChange={(e) =>
                        setDraftSaved(storage.set("ff-draft", e.target.value))
                      }
                      placeholder="Equipment to investigate, conditions to verify, questions to test…"
                    />
                  </label>
                  <span className="muted">
                    <ArrowDownToLine size={14} />{" "}
                    {draftSaved
                      ? "Saved on this device"
                      : "Device storage unavailable — copy your notes before leaving."}
                  </span>
                </section>
              )}
              {page === "Mechanics Codex" && (
                <>
                  <section className="panel">
                    <h2>Evidence before equations.</h2>
                    <p>
                      No gameplay formulas have been independently verified or
                      registered in this release. All calculation domains
                      explicitly return unsupported. Wiki text is never
                      executed.
                    </p>
                    <div className="legend">
                      {[
                        "Verified",
                        "Documented",
                        "Experimental",
                        "Conflicting",
                        "Outdated",
                        "Unknown",
                      ].map((v) => (
                        <span className="badge" key={v}>
                          {v}
                        </span>
                      ))}
                    </div>
                  </section>
                  <div className="domain-grid">
                    {domains.map((d) => (
                      <div className="panel" key={d}>
                        <h3>{d.replaceAll("_", " ")}</h3>
                        <span className="muted">
                          Unsupported · awaiting validated rules
                        </span>
                      </div>
                    ))}
                  </div>
                </>
              )}
              {page === "Patch history" && (
                <section className="panel">
                  <h2>Source patch archive</h2>
                  {error && <p role="alert">{error}</p>}
                  {!patches.length ? (
                    <p className="muted">
                      No patch records available. Synchronize sources to
                      populate this archive.
                    </p>
                  ) : (
                    patches.map((p, i) => (
                      <details className="patch" key={p.url + i}>
                        <summary>
                          {p.name}
                          <small>{date(p.date)}</small>
                        </summary>
                        <a href={p.url} target="_blank" rel="noreferrer">
                          Read original source ↗
                        </a>
                        <p className="patch-text">
                          {[p.additions, p.changes, p.fixes]
                            .filter(Boolean)
                            .join("\n\n") ||
                            "Full text is available from the source."}
                        </p>
                      </details>
                    ))
                  )}
                </section>
              )}
            </>
          )}
          <footer>
            <span>
              <Hexagon size={14} /> FORMAFORGE{" "}
              <span className="muted">/ The science behind the Arsenal.</span>
            </span>
            <span>
              Independent community project · Not affiliated with Digital
              Extremes
            </span>
          </footer>
        </main>
      </div>
    </div>
  );
}
