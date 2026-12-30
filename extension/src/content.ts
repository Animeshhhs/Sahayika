import {
  MatchedBeneficiary,
  allocateMemberByName,
  fillVaccinationForm,
  readBackSavedRecord,
  runUwinSearch,
} from "./uwinDom";

const API_BASE = "http://localhost:8000";

interface StoredAuth {
  token: string;
  userName: string;
  role: string;
}

interface QueueCard {
  card_id: number;
  child_name: string;
  phone: string;
  dob: string;
  doses: { vaccine_name: string; date_given: string }[];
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
    width: 360px;
    max-height: 520px;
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
    gap: 8px;
  }
  .toolbar {
    display: flex;
    gap: 6px;
    flex-wrap: wrap;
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
  let activeQueueCard: QueueCard | null = null;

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
        activeQueueCard = null;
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
    info.textContent =
      "Log in to Sahayika backend (U-WIN passwords are never read).";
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

    const addMsg = (text: string, cls = "msg") => {
      const div = document.createElement("div");
      div.className = cls;
      div.textContent = text;
      log.appendChild(div);
      container.scrollTop = container.scrollHeight;
    };

    addMsg(
      `Hi ${activeAuth.userName}. Search a patient, load the next queued card, fill vaccines, or read back saved records.`
    );

    const toolbar = document.createElement("div");
    toolbar.className = "toolbar";

    const nextBtn = document.createElement("button");
    nextBtn.className = "secondary";
    nextBtn.textContent = "Next in Queue";
    nextBtn.onclick = async () => {
      try {
        const resp = await fetch(`${API_BASE}/queue/next`, {
          headers: { Authorization: `Bearer ${activeAuth.token}` },
        });
        const data = await resp.json();
        if (!resp.ok) throw new Error(data.detail || "Queue error");
        if (!data.next_card) {
          activeQueueCard = null;
          addMsg("Queue is empty! Upload and review a card on the web portal.");
          return;
        }
        activeQueueCard = data.next_card as QueueCard;
        const doseList = activeQueueCard.doses
          .map((d) => d.vaccine_name)
          .join(", ");
        addMsg(
          `Queued (${data.remaining} left): ${activeQueueCard.child_name} (${activeQueueCard.phone}) — ${doseList}`
        );
      } catch (err) {
        addMsg(
          err instanceof Error ? err.message : "Failed to load queue",
          "msg err"
        );
      }
    };

    const fillBtn = document.createElement("button");
    fillBtn.className = "secondary";
    fillBtn.textContent = "Fill Form";
    fillBtn.onclick = () => {
      try {
        const vaccines = activeQueueCard
          ? activeQueueCard.doses.map((d) => d.vaccine_name)
          : ["BCG", "OPV-0"];
        const dateGiven = activeQueueCard?.doses[0]?.date_given || "29/12/2026";
        const checked = fillVaccinationForm(vaccines, dateGiven);
        addMsg(
          `Filled: ${checked.join(", ") || "none matched"} (${dateGiven}). Please review and press 'Vaccinate Member' yourself.`
        );
      } catch (err) {
        addMsg(err instanceof Error ? err.message : "Fill failed", "msg err");
      }
    };

    const readbackBtn = document.createElement("button");
    readbackBtn.className = "secondary";
    readbackBtn.textContent = "Read Back Saved";
    readbackBtn.onclick = async () => {
      try {
        const rb = readBackSavedRecord();
        if (activeQueueCard) {
          const resp = await fetch(
            `${API_BASE}/queue/${activeQueueCard.card_id}/confirm-saved`,
            {
              method: "POST",
              headers: {
                "Content-Type": "application/json",
                Authorization: `Bearer ${activeAuth.token}`,
              },
              body: JSON.stringify({
                saved_name: rb.savedName,
                saved_vaccines: rb.savedVaccines,
                saved_date: rb.savedDate,
              }),
            }
          );
          if (!resp.ok) {
            const errData = await resp.json();
            throw new Error(errData.detail || "Confirm failed");
          }
          activeQueueCard = null;
        }
        addMsg(
          `Verified saved: ${rb.savedName} — ${rb.savedVaccines.join(", ")} on ${rb.savedDate}. Click 'Next in Queue' for the next child.`
        );
      } catch (err) {
        addMsg(
          err instanceof Error ? err.message : "Read-back failed",
          "msg err"
        );
      }
    };

    toolbar.append(nextBtn, fillBtn, readbackBtn);

    const form = document.createElement("form");
    form.style.display = "flex";
    form.style.gap = "6px";

    const input = document.createElement("input");
    input.placeholder = "Type search order (e.g. find Aakriti)...";
    const sendBtn = document.createElement("button");
    sendBtn.className = "primary";
    sendBtn.type = "submit";
    sendBtn.textContent = "Go";

    form.append(input, sendBtn);
    container.append(toolbar, log, form);

    form.onsubmit = async (e) => {
      e.preventDefault();
      const text = input.value.trim();
      if (!text) return;
      input.value = "";
      addMsg(text, "msg user");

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
        if (!resp.ok) throw new Error(agent.detail || "Backend error");

        addMsg(agent.reply);

        if (agent.data?.action === "uwin_search") {
          const rawMatches: MatchedBeneficiary[] = await runUwinSearch(
            agent.data.searchBy,
            agent.data.query
          );

          // Rank with fuzzy Hindi/Hinglish matcher when matches exist
          let displayMatches: (MatchedBeneficiary & { match_score?: number })[] =
            rawMatches;
          if (rawMatches.length > 0) {
            const matchResp = await fetch(`${API_BASE}/patients/match`, {
              method: "POST",
              headers: {
                "Content-Type": "application/json",
                Authorization: `Bearer ${activeAuth.token}`,
              },
              body: JSON.stringify({
                query_name:
                  agent.data.searchBy === "Name" ? agent.data.query : "",
                query_phone:
                  agent.data.searchBy === "Mobile" ? agent.data.query : "",
                candidates: rawMatches.map((m) => ({
                  name: m.name,
                  phone: m.mobile,
                  type: m.type,
                })),
              }),
            });
            if (matchResp.ok) {
              const ranked = await matchResp.json();
              if (ranked.matches?.length) {
                displayMatches = ranked.matches.map(
                  (m: {
                    name: string;
                    phone: string;
                    type: string;
                    match_score?: number;
                  }) => ({
                    name: m.name,
                    mobile: m.phone,
                    type: m.type,
                    match_score: m.match_score,
                  })
                );
              }
            }
          }

          if (displayMatches.length === 0) {
            addMsg("No matching patients found on Mock U-WIN.");
          } else {
            displayMatches.forEach((m) => {
              const card = document.createElement("div");
              card.className = "match-card";
              const scoreLabel =
                m.match_score !== undefined ? ` · ${m.match_score}%` : "";
              card.innerHTML = `<div><strong>${m.name}</strong><br/><span>${m.type} · ${m.mobile}${scoreLabel}</span></div>`;
              const confirmBtn = document.createElement("button");
              confirmBtn.className = "secondary";
              confirmBtn.textContent = "Confirm";
              confirmBtn.onclick = () => {
                allocateMemberByName(m.name);
                addMsg(
                  `Confirmed & allocated: ${m.name}. Complete Verify -> Vaccinate, then click 'Fill Form'.`
                );
              };
              card.appendChild(confirmBtn);
              log.appendChild(card);
            });
          }
        }
      } catch (err) {
        addMsg(
          err instanceof Error ? err.message : "Failed to run search",
          "msg err"
        );
      }
    };
  }
}

initMascot();
