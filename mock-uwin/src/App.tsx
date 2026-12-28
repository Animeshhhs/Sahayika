import { FormEvent, useMemo, useState } from "react";
import {
  FACILITIES,
  FakeBeneficiary,
  INITIAL_BENEFICIARIES,
  SEARCH_BY_OPTIONS,
  SESSION_SITES,
} from "./data";

type Screen = "dashboard" | "session";
type Tab = "Scheduled" | "Verified" | "Vaccinated" | "Allocate";

export default function App() {
  const [screen, setScreen] = useState<Screen>("session");
  const [facility, setFacility] = useState<string>(FACILITIES[0]);
  const [site, setSite] = useState<string>(SESSION_SITES[0]);
  const [sessionActive, setSessionActive] = useState(false);

  const [beneficiaries, setBeneficiaries] =
    useState<FakeBeneficiary[]>(INITIAL_BENEFICIARIES);
  const [activeTab, setActiveTab] = useState<Tab>("Allocate");

  const [filterOpen, setFilterOpen] = useState(false);
  const [searchBy, setSearchBy] = useState<string>("Mobile");
  const [searchQuery, setSearchQuery] = useState<string>("");
  const [appliedFilter, setAppliedFilter] = useState<{
    by: string;
    query: string;
  } | null>(null);
  const [toast, setToast] = useState<string | null>(null);

  function showToast(msg: string) {
    setToast(msg);
    setTimeout(() => setToast(null), 3000);
  }

  function handleApplyFilter(e: FormEvent) {
    e.preventDefault();
    setAppliedFilter({ by: searchBy, query: searchQuery.trim() });
    setActiveTab("Allocate");
    setFilterOpen(false);
  }

  function handleClearFilter() {
    setSearchQuery("");
    setAppliedFilter(null);
    setFilterOpen(false);
  }

  function handleAllocateToSession(id: string) {
    setBeneficiaries((prev) =>
      prev.map((b) => (b.id === id ? { ...b, status: "Scheduled" } : b))
    );
    showToast("Beneficiary allocated to session");
  }

  const filteredList = useMemo(() => {
    return beneficiaries.filter((b) => {
      if (b.status !== activeTab) return false;
      if (!appliedFilter || !appliedFilter.query) return true;
      const q = appliedFilter.query.toLowerCase();
      if (appliedFilter.by === "Mobile") return b.mobile.includes(q);
      if (appliedFilter.by === "Reference ID")
        return b.refId.toLowerCase().includes(q);
      if (appliedFilter.by === "Name") return b.name.toLowerCase().includes(q);
      return (
        b.name.toLowerCase().includes(q) ||
        b.mobile.includes(q) ||
        b.idNumberMasked.toLowerCase().includes(q)
      );
    });
  }, [beneficiaries, activeTab, appliedFilter]);

  const counts = useMemo(
    () => ({
      Scheduled: beneficiaries.filter((b) => b.status === "Scheduled").length,
      Verified: beneficiaries.filter((b) => b.status === "Verified").length,
      Vaccinated: beneficiaries.filter((b) => b.status === "Vaccinated").length,
      Allocate: beneficiaries.filter((b) => b.status === "Allocate").length,
    }),
    [beneficiaries]
  );

  return (
    <div className="app-shell">
      <header className="uwin-topbar">
        <div className="brand">
          <span className="badge">MOCK U-WIN</span>
          <strong>uwinvaccinator (Fake Data)</strong>
        </div>
        <div className="top-meta">Bihar | GAYA</div>
      </header>

      {screen === "dashboard" ? (
        <main className="page">
          <div className="grid-2">
            <label>
              Select Facility
              <select
                value={facility}
                onChange={(e) => setFacility(e.target.value)}
              >
                {FACILITIES.map((f) => (
                  <option key={f} value={f}>
                    {f}
                  </option>
                ))}
              </select>
            </label>
            <label>
              Session Sites
              <select value={site} onChange={(e) => setSite(e.target.value)}>
                {SESSION_SITES.map((s) => (
                  <option key={s} value={s}>
                    {s}
                  </option>
                ))}
              </select>
            </label>
          </div>

          <section className="session-card" onClick={() => setScreen("session")}>
            <div className="row-between">
              <span className="muted">SESSION NAME</span>
              <span className="pill">
                {sessionActive ? "LIVE" : "YET TO START"}
              </span>
            </div>
            <h3>{site} - RI - Children And Pregnant Women</h3>
            <p className="muted">Today (02:50 PM - 06:00 PM) · SLOTS LEFT: 40</p>
            <button type="button" className="btn-primary">
              Open Session
            </button>
          </section>
        </main>
      ) : (
        <main className="page">
          <div className="session-header">
            <button
              type="button"
              className="btn-link"
              onClick={() => setScreen("dashboard")}
            >
              ← Dashboard
            </button>
            <div>
              <h2>RI - Children And Pregnant Women</h2>
              <p className="muted">
                {facility} · {site} · Today (02:50 PM - 06:00 PM) | All Age
              </p>
            </div>
          </div>

          <div className="action-bar">
            <button
              type="button"
              className="btn-primary"
              data-uwin="filter-open"
              onClick={() => setFilterOpen(true)}
            >
              FILTER
            </button>
            <button
              type="button"
              className={sessionActive ? "btn-danger" : "btn-primary"}
              data-uwin="session-toggle"
              onClick={() => setSessionActive((v) => !v)}
            >
              {sessionActive ? "END SESSION" : "START SESSION"}
            </button>
          </div>

          <p className="slots">SLOTS AVAILABLE # {40 - counts.Vaccinated} / 40</p>

          <div className="tabs">
            {(["Scheduled", "Verified", "Vaccinated", "Allocate"] as Tab[]).map(
              (tab) => (
                <button
                  key={tab}
                  type="button"
                  data-uwin={`tab-${tab.toLowerCase()}`}
                  className={activeTab === tab ? "tab active" : "tab"}
                  onClick={() => setActiveTab(tab)}
                >
                  {tab} <span className="count">{counts[tab]}</span>
                </button>
              )
            )}
          </div>

          {appliedFilter?.query && (
            <div className="filter-chip" data-uwin="active-filter">
              <span>
                Filter: <strong>{appliedFilter.by}</strong> = "{appliedFilter.query}"
              </span>
              <button type="button" onClick={handleClearFilter}>
                Clear
              </button>
            </div>
          )}

          <section className="cards-list" data-uwin="beneficiary-list">
            {filteredList.length === 0 ? (
              <div className="empty-card">No record(s) found!</div>
            ) : (
              filteredList.map((b) => (
                <article
                  key={b.id}
                  className="member-card"
                  data-uwin="member-card"
                >
                  <div className="row-between">
                    <div>
                      <span className="label">NAME</span>
                      <strong className="member-name" data-uwin="member-name">
                        {b.name}
                      </strong>
                    </div>
                    {b.status === "Allocate" && (
                      <button
                        type="button"
                        className="btn-icon"
                        data-uwin="allocate-btn"
                        title="Add to Session"
                        onClick={() => handleAllocateToSession(b.id)}
                      >
                        + Session
                      </button>
                    )}
                  </div>
                  <div className="grid-2 small">
                    <div>
                      <span className="label">MOBILE</span>
                      <span data-uwin="member-mobile">{b.mobile}</span>
                    </div>
                    <div>
                      <span className="label">TYPE</span>
                      <span data-uwin="member-type">{b.type}</span>
                    </div>
                    <div>
                      <span className="label">ID PROOF</span>
                      <span>{b.idProof}</span>
                    </div>
                    <div>
                      <span className="label">ID NUMBER</span>
                      <span>{b.idNumberMasked}</span>
                    </div>
                  </div>
                </article>
              ))
            )}
          </section>
        </main>
      )}

      {filterOpen && (
        <div className="modal-backdrop">
          <form
            className="modal"
            data-uwin="filter-modal"
            onSubmit={handleApplyFilter}
          >
            <div className="row-between">
              <h3>Filter</h3>
              <button
                type="button"
                className="btn-link"
                onClick={() => setFilterOpen(false)}
              >
                Close
              </button>
            </div>
            <label>
              Search By
              <select
                data-uwin="search-by"
                value={searchBy}
                onChange={(e) => setSearchBy(e.target.value)}
              >
                {SEARCH_BY_OPTIONS.map((opt) => (
                  <option key={opt} value={opt}>
                    {opt}
                  </option>
                ))}
              </select>
            </label>
            <label>
              Search Members
              <input
                type="text"
                data-uwin="search-members"
                placeholder="Search Members"
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
              />
            </label>
            <button
              type="submit"
              className="btn-primary full"
              data-uwin="filter-apply"
            >
              Apply
            </button>
            <button
              type="button"
              className="btn-cancel full"
              onClick={handleClearFilter}
            >
              Cancel
            </button>
          </form>
        </div>
      )}

      {toast && <div className="toast">{toast}</div>}
    </div>
  );
}
