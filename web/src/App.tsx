import { FormEvent, useState } from "react";

interface User {
  id: number;
  name: string;
  phone: string;
  role: "anm" | "asha";
  area: string;
}

const API_BASE = import.meta.env.VITE_API_URL || "http://localhost:8000";

export default function App() {
  const [phone, setPhone] = useState("");
  const [password, setPassword] = useState("");
  const [user, setUser] = useState<User | null>(null);
  const [token, setToken] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  async function handleLogin(e: FormEvent) {
    e.preventDefault();
    setError(null);
    setLoading(true);
    try {
      const res = await fetch(`${API_BASE}/auth/login`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ phone, password }),
      });
      const data = await res.json();
      if (!res.ok) {
        setError(data.detail || "Login failed");
        return;
      }
      setToken(data.access_token);
      setUser(data.user);
    } catch {
      setError("Could not reach backend API. Is FastAPI running?");
    } finally {
      setLoading(false);
    }
  }

  function handleLogout() {
    setUser(null);
    setToken(null);
    setPassword("");
  }

  function fillDemo(demoPhone: string, demoPassword: string) {
    setPhone(demoPhone);
    setPassword(demoPassword);
  }

  if (user && token) {
    return (
      <main className="container">
        <header className="topbar">
          <div>
            <h1>Sahayika</h1>
            <p className="muted">
              {user.name} · Role: <strong>{user.role.toUpperCase()}</strong> · {user.area}
            </p>
          </div>
          <button onClick={handleLogout} className="btn-secondary">
            Logout
          </button>
        </header>

        {user.role === "anm" ? (
          <section className="card">
            <h2>ANM Workspace (Phase 1 Placeholder)</h2>
            <ul>
              <li>Phase 3: Upload vaccine card photo &amp; review extracted fields</li>
              <li>Phase 2–4: Chrome extension mascot on Mock U-WIN / U-WIN</li>
              <li>Phase 5: Agent chat &amp; verification queue</li>
            </ul>
          </section>
        ) : (
          <section className="card">
            <h2>ASHA Workspace (Phase 1 Placeholder)</h2>
            <ul>
              <li>Phase 6: My families &amp; due/missed vaccine list</li>
              <li>Phase 6: Approve SMS drafts &amp; mark home visits</li>
              <li>Phase 6: Incentive payment summary for ANM verification</li>
            </ul>
          </section>
        )}
      </main>
    );
  }

  return (
    <main className="container narrow">
      <section className="card">
        <h1>Sahayika Login</h1>
        <p className="muted">Demo portal for ANM and ASHA health workers (fake data only).</p>

        <form onSubmit={handleLogin} className="form">
          <label>
            Phone Number
            <input
              type="text"
              value={phone}
              onChange={(e) => setPhone(e.target.value)}
              placeholder="9000000001"
              required
            />
          </label>
          <label>
            Password
            <input
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              placeholder="Enter password"
              required
            />
          </label>
          {error && <p className="error">{error}</p>}
          <button type="submit" disabled={loading}>
            {loading ? "Signing in..." : "Sign In"}
          </button>
        </form>

        <div className="demo-box">
          <p className="muted">Quick-fill demo accounts:</p>
          <div className="row">
            <button
              type="button"
              className="btn-secondary"
              onClick={() => fillDemo("9000000001", "demo-anm-password")}
            >
              Demo ANM
            </button>
            <button
              type="button"
              className="btn-secondary"
              onClick={() => fillDemo("9000000002", "demo-asha-password")}
            >
              Demo ASHA
            </button>
          </div>
        </div>
      </section>
    </main>
  );
}
