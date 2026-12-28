import { MatchedBeneficiary, runUwinSearch } from "./uwinDom";

const API_BASE = "http://localhost:8000";

interface StoredAuth {
  token: string;
  userName: string;
  role: string;
}

const STYLES = `
  .mascot {
    position: fixed;
    right: 22px;
    bottom: 22px;
    width: 56px;
    height: 56px;
    border-radius: 999px;
    border: none;
    background: #2563eb;
    color: #fff;
    font-weight: 800;
    font-size: 20px;
    cursor: pointer;
    box-shadow: 0 6px 18px rgba(37, 99, 235, 0.35);
    z-index: 999999;
  }
  .panel {
    position: fixed;
    right: 22px;
    bottom: 88px;
    width: 340px;
    max-height: 480px;
    background: #fff;
    border: 1px solid #cbd5e1;
    border-radius: 12px;
    box-shadow: 0 12px 32px rgba(15, 23, 42, 0.18);
    display: flex;
    flex-direction: column;
    overflow: hidden;
    font-family: system-ui, -apple-system, sans-serif;
    color: #1e293b;
    z-index: 999999;
  }
  .header {
    background: #1e3a8a;
    color: #fff;
    padding: 12px 14px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    font-size: 14px;
    font-weight: 700;
  }
  .body {
    padding: 12px;
    overflow-y: auto;
    display: flex;
    flex-direction: column;
    gap: 10px;
    font-size: 13px;
  }
  input {
    width: 100%;
    box-sizing: border-box;
    padding: 8px 10px;
    border: 1px solid #cbd5e1;
    border-radius: 6px;
    font-size: 13px;
  }
  button.primary {
    background: #2563eb;
    color: #fff;
    border: none;
    border-radius: 6px;
    padding: 8px 12px;
    font-weight: 600;
    cursor: pointer;
  }
  button.secondary {
    background: #e2e8f0;
    color: #1e293b;
    border: none;
    border-radius: 6px;
    padding: 6px 10px;
    font-weight: 600;
    cursor: pointer;
  }
  .msg {
    background: #f1f5f9;
    padding: 8px 10px;
    border-radius: 8px;
  }
  .msg.user {
    background: #dbeafe;
    align-self: flex-end;
  }
  .match-card {
    border: 1px solid #cbd5e1;
    border-radius: 8px;
    padding: 8px;
    display: flex;
    justify-content: space-between;
    align-items: center;
  }
  .err { color: #dc2626; font-size: 12px; }
  .hidden { display: none; }
`;

function initMascot(): void {
  if (document.getElementById("sahayika-extension-root")) return;

  const host = document.createElement("div");
  host.id = "sahayika-extension-root";
  document.body.appendChild(host);

  const shadow = host.attachShadow({ mode: "open" });
  const styleEl = document.createElement("style");
  styleEl.textContent = STYLES;
  shadow.appendChild(styleEl);

  const mascotBtn = document.createElement("button");
  mascotBtn.className = "mascot";
  mascotBtn.title = "Sahayika Assistant";
  mascotBtn.textContent = "S";

  const panel = document.createElement("div");
  panel.className = "panel hidden";

  shadow.appendChild(panel);
  shadow.appendChild(mascotBtn);

  let auth: StoredAuth | null = null;

  mascotBtn.addEventListener("click", () => {
    panel.classList.toggle("hidden");
  });

  chrome.storage.local.get(["sahayikaAuth"], (res) => {
    if (res.sahayikaAuth) {
      auth = res.sahayikaAuth as StoredAuth;
    }
    render();
  });

  function render(): void {
    panel.innerHTML = "";
    const header = document.createElement("div");
    header.className = "header";
    header.innerHTML = `<span>Sahayika ANM</span>`;
    if (auth) {
      const outBtn = document.createElement("button");
      outBtn.className = "secondary";
      outBtn.textContent = "Logout";
      outBtn.onclick = () => {
        auth = null;
        chrome.storage.local.remove("sahayikaAuth", render);
      };
      header.appendChild(outBtn);
    }
    panel.appendChild(header);

    const body = document.createElement("div");
    body.className = "body";
    panel.appendChild(body);

    if (!auth) {
      renderLogin(body);
    } else {
      renderChat(body, auth);
    }
  }

  function renderLogin(container: HTMLElement): void {
    const info = document.createElement("div");
    info.textContent = "Log in to Sahayika backend (U-WIN passwords are never read).";
    const phoneInput = document.createElement("input");
    phoneInput.placeholder = "Phone (e.g. 9000000001)";
    const passInput = document.createElement("input");
    passInput.type = "password";
    passInput.placeholder = "Password";
    const errEl = document.createElement("div");
    errEl.className = "err";

    const loginBtn = document.createElement("button");
    loginBtn.className = "primary";
    loginBtn.textContent = "Sign In";

    const demoBtn = document.createElement("button");
    demoBtn.className = "secondary";
    demoBtn.textContent = "Fill Demo ANM";
    demoBtn.onclick = () => {
      phoneInput.value = "9000000001";
      passInput.value = "demo-anm-password";
    };

    loginBtn.onclick = async () => {
      errEl.textContent = "";
      try {
        const resp = await fetch(`${API_BASE}/auth/login`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            phone: phoneInput.value.trim(),
            password: passInput.value,
          }),
        });
        const data = await resp.json();
        if (!resp.ok) {
          errEl.textContent = data.detail || "Login failed";
          return;
        }
        if (data.user.role !== "anm") {
          errEl.textContent = "Only ANM accounts can use the U-WIN extension.";
          return;
        }
        auth = {
          token: data.access_token,
          userName: data.user.name,
          role: data.user.role,
        };
        chrome.storage.local.set({ sahayikaAuth: auth }, render);
      } catch {
        errEl.textContent = "Cannot reach backend at localhost:8000";
      }
    };

    container.append(info, phoneInput, passInput, errEl, loginBtn, demoBtn);
  }

  function renderChat(container: HTMLElement, activeAuth: StoredAuth): void {
    const log = document.createElement("div");
    log.style.display = "flex";
    log.style.flexDirection = "column";
    log.style.gap = "8px";

    const welcome = document.createElement("div");
    welcome.className = "msg";
    welcome.textContent = `Hi ${activeAuth.userName}. Type e.g. "find Akriti" or "search 7004064280".`;
    log.appendChild(welcome);

    const form = document.createElement("form");
    form.style.display = "flex";
    form.style.gap = "6px";

    const input = document.createElement("input");
    input.placeholder = "Type search order...";
    const sendBtn = document.createElement("button");
    sendBtn.className = "primary";
    sendBtn.type = "submit";
    sendBtn.textContent = "Go";

    form.append(input, sendBtn);
    container.append(log, form);

    form.onsubmit = async (e) => {
      e.preventDefault();
      const text = input.value.trim();
      if (!text) return;
      input.value = "";

      const userBubble = document.createElement("div");
      userBubble.className = "msg user";
      userBubble.textContent = text;
      log.appendChild(userBubble);

      try {
        const resp = await fetch(`${API_BASE}/extension/interpret`, {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
            Authorization: `Bearer ${activeAuth.token}`,
          },
          body: JSON.stringify({ message: text }),
        });
        const agent = await resp.json();
        if (!resp.ok) {
          throw new Error(agent.detail || "Backend error");
        }

        const botBubble = document.createElement("div");
        botBubble.className = "msg";
        botBubble.textContent = agent.reply;
        log.appendChild(botBubble);

        if (agent.data?.action === "uwin_search") {
          const matches: MatchedBeneficiary[] = await runUwinSearch(
            agent.data.searchBy,
            agent.data.query
          );
          if (matches.length === 0) {
            const none = document.createElement("div");
            none.className = "msg";
            none.textContent = "No matching patients found on Mock U-WIN.";
            log.appendChild(none);
          } else {
            matches.forEach((m) => {
              const card = document.createElement("div");
              card.className = "match-card";
              card.innerHTML = `<div><strong>${m.name}</strong><br/><span>${m.type} · ${m.mobile}</span></div>`;
              const confirmBtn = document.createElement("button");
              confirmBtn.className = "secondary";
              confirmBtn.textContent = "Confirm";
              confirmBtn.onclick = () => {
                const picked = document.createElement("div");
                picked.className = "msg";
                picked.textContent = `Confirmed: ${m.name} (${m.mobile}). Form-fill & queue come in Phase 4.`;
                log.appendChild(picked);
              };
              card.appendChild(confirmBtn);
              log.appendChild(card);
            });
          }
        }
      } catch (err) {
        const errBubble = document.createElement("div");
        errBubble.className = "msg err";
        errBubble.textContent =
          err instanceof Error ? err.message : "Failed to run search";
        log.appendChild(errBubble);
      }
    };
  }
}

initMascot();
