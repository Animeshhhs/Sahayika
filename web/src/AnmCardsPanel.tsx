import { FormEvent, useEffect, useState } from "react";

export interface DoseItem {
  vaccine_name: string;
  date_given: string;
}

export interface CardRecord {
  id: number;
  image_filename: string;
  status: string;
  sheets_synced: boolean;
  child_name: string;
  mother_name: string;
  father_name: string;
  phone: string;
  dob: string;
  gender: string;
  doses: DoseItem[];
  flagged_fields: string[];
  missing_birth_doses: string[];
  extractor_mode: string;
}

interface Props {
  apiBase: string;
  token: string;
}

export default function AnmCardsPanel({ apiBase, token }: Props) {
  const [cards, setCards] = useState<CardRecord[]>([]);
  const [selected, setSelected] = useState<CardRecord | null>(null);
  const [uploading, setUploading] = useState(false);
  const [saving, setSaving] = useState(false);
  const [message, setMessage] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  async function loadCards() {
    try {
      const resp = await fetch(`${apiBase}/cards`, {
        headers: { Authorization: `Bearer ${token}` },
      });
      if (resp.ok) {
        const data: CardRecord[] = await resp.json();
        setCards(data);
      }
    } catch {
      // Ignore initial fetch errors if server restarted
    }
  }

  useEffect(() => {
    loadCards();
  }, []);

  async function handleUpload(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    const fileInput = e.currentTarget.elements.namedItem(
      "cardFile"
    ) as HTMLInputElement | null;
    const file = fileInput?.files?.[0];
    if (!file) return;

    setError(null);
    setMessage(null);
    setUploading(true);
    try {
      const formData = new FormData();
      formData.append("file", file);
      const resp = await fetch(`${apiBase}/cards/extract`, {
        method: "POST",
        headers: { Authorization: `Bearer ${token}` },
        body: formData,
      });
      const data = await resp.json();
      if (!resp.ok) {
        setError(data.detail || "Extraction failed");
        return;
      }
      setSelected(data);
      setMessage(
        data.extractor_mode === "fallback_no_key"
          ? "Extracted in fallback mode (set GEMINI_API_KEY in backend/.env for real OCR)."
          : "Card extracted! Please review flagged fields below."
      );
      await loadCards();
    } catch {
      setError("Failed to upload card image.");
    } finally {
      setUploading(false);
    }
  }

  async function handleSaveReview(e: FormEvent) {
    e.preventDefault();
    if (!selected) return;
    setError(null);
    setMessage(null);
    setSaving(true);
    try {
      const resp = await fetch(`${apiBase}/cards/${selected.id}/review`, {
        method: "PUT",
        headers: {
          "Content-Type": "application/json",
          Authorization: `Bearer ${token}`,
        },
        body: JSON.stringify({
          child_name: selected.child_name,
          mother_name: selected.mother_name,
          father_name: selected.father_name,
          phone: selected.phone,
          dob: selected.dob,
          gender: selected.gender,
          doses: selected.doses,
          sync_to_sheets: true,
        }),
      });
      const data = await resp.json();
      if (!resp.ok) {
        setError(data.detail || "Failed to save review");
        return;
      }
      setSelected(data);
      setMessage("Saved to database and synced to Google Sheets.");
      await loadCards();
    } catch {
      setError("Failed to save review.");
    } finally {
      setSaving(false);
    }
  }

  function updateDose(index: number, key: keyof DoseItem, val: string) {
    if (!selected) return;
    const nextDoses = selected.doses.map((d, i) =>
      i === index ? { ...d, [key]: val } : d
    );
    setSelected({ ...selected, doses: nextDoses });
  }

  function addDoseRow() {
    if (!selected) return;
    setSelected({
      ...selected,
      doses: [...selected.doses, { vaccine_name: "", date_given: "" }],
    });
  }

  const isFlagged = (field: string) => selected?.flagged_fields.includes(field);

  return (
    <div className="stack">
      <section className="card">
        <h2>Upload Vaccine Card Photo</h2>
        <p className="muted">
          Upload a child immunization card photo to extract fields, flag missing birth doses, and sync to Sheets.
        </p>
        <form onSubmit={handleUpload} className="row">
          <input type="file" name="cardFile" accept="image/*" required />
          <button type="submit" disabled={uploading}>
            {uploading ? "Extracting..." : "Upload & Extract"}
          </button>
        </form>
        {message && <p className="success">{message}</p>}
        {error && <p className="error">{error}</p>}
      </section>

      {selected && (
        <section className="card">
          <div className="topbar">
            <h2>Review Card #{selected.id}</h2>
            <span className="pill">{selected.status}</span>
          </div>

          {selected.missing_birth_doses.length > 0 && (
            <div className="warn-box">
              <strong>Missing Birth Dose(s):</strong>{" "}
              {selected.missing_birth_doses.join(", ")}
            </div>
          )}

          <form onSubmit={handleSaveReview} className="form">
            <div className="grid-2">
              <label className={isFlagged("child_name") ? "flagged" : ""}>
                Child Name *
                <input
                  value={selected.child_name}
                  onChange={(e) =>
                    setSelected({ ...selected, child_name: e.target.value })
                  }
                  required
                />
              </label>
              <label className={isFlagged("dob") ? "flagged" : ""}>
                Date of Birth
                <input
                  value={selected.dob}
                  placeholder="YYYY-MM-DD"
                  onChange={(e) =>
                    setSelected({ ...selected, dob: e.target.value })
                  }
                />
              </label>
              <label>
                Mother Name
                <input
                  value={selected.mother_name}
                  onChange={(e) =>
                    setSelected({ ...selected, mother_name: e.target.value })
                  }
                />
              </label>
              <label>
                Father Name
                <input
                  value={selected.father_name}
                  onChange={(e) =>
                    setSelected({ ...selected, father_name: e.target.value })
                  }
                />
              </label>
              <label className={isFlagged("phone") ? "flagged" : ""}>
                Phone
                <input
                  value={selected.phone}
                  onChange={(e) =>
                    setSelected({ ...selected, phone: e.target.value })
                  }
                />
              </label>
              <label>
                Gender
                <input
                  value={selected.gender}
                  placeholder="Male / Female"
                  onChange={(e) =>
                    setSelected({ ...selected, gender: e.target.value })
                  }
                />
              </label>
            </div>

            <h3>Recorded Doses</h3>
            {selected.doses.map((dose, idx) => (
              <div key={idx} className="row">
                <input
                  placeholder="Vaccine (e.g. BCG)"
                  value={dose.vaccine_name}
                  onChange={(e) =>
                    updateDose(idx, "vaccine_name", e.target.value)
                  }
                />
                <input
                  placeholder="dd/mm/yyyy"
                  value={dose.date_given}
                  onChange={(e) => updateDose(idx, "date_given", e.target.value)}
                />
              </div>
            ))}
            <div className="row">
              <button
                type="button"
                className="btn-secondary"
                onClick={addDoseRow}
              >
                + Add Dose
              </button>
              <button type="submit" disabled={saving}>
                {saving ? "Saving..." : "Save Review & Sync to Sheets"}
              </button>
            </div>
          </form>
        </section>
      )}

      <section className="card">
        <h2>Uploaded Cards ({cards.length})</h2>
        {cards.length === 0 ? (
          <p className="muted">No cards uploaded yet.</p>
        ) : (
          <ul className="list">
            {cards.map((c) => (
              <li key={c.id} className="list-item">
                <div>
                  <strong>
                    #{c.id} {c.child_name || "(Unnamed)"}
                  </strong>{" "}
                  · <span className="muted">{c.status}</span> ·{" "}
                  <span className="muted">
                    {c.sheets_synced ? "Sheets synced" : "Not synced"}
                  </span>
                </div>
                <button
                  type="button"
                  className="btn-secondary"
                  onClick={() => setSelected(c)}
                >
                  Open
                </button>
              </li>
            ))}
          </ul>
        )}
      </section>
    </div>
  );
}
