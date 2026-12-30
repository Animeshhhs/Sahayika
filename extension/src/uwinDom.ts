export interface MatchedBeneficiary {
  name: string;
  mobile: string;
  type: string;
}

export interface SavedReadback {
  savedName: string;
  savedDate: string;
  savedVaccines: string[];
}

const VACCINE_LABEL_MAP: Record<string, string> = {
  bcg: "Bacillus Calmette Guerin (BCG)",
  "opv-0": "Oral Polio Vaccine(OPV) - 0",
  "opv 0": "Oral Polio Vaccine(OPV) - 0",
  "hep b": "Hep B",
  hepb: "Hep B",
  "opv-1": "OPV-1",
  "rvv-1": "RVV-1",
  "fipv-1": "fIPV-1",
  "pcv-1": "PCV-1",
  "penta-1": "Penta-1",
};

function setReactInputValue(
  el: HTMLInputElement | HTMLSelectElement,
  value: string
): void {
  const proto =
    el instanceof HTMLSelectElement
      ? HTMLSelectElement.prototype
      : HTMLInputElement.prototype;
  const descriptor = Object.getOwnPropertyDescriptor(proto, "value");
  descriptor?.set?.call(el, value);
  el.dispatchEvent(new Event("input", { bubbles: true }));
  el.dispatchEvent(new Event("change", { bubbles: true }));
}

function waitTick(ms = 60): Promise<void> {
  return new Promise((resolve) => setTimeout(resolve, ms));
}

export async function runUwinSearch(
  searchBy: string,
  query: string
): Promise<MatchedBeneficiary[]> {
  const filterBtn = document.querySelector<HTMLButtonElement>(
    '[data-uwin="filter-open"]'
  );
  if (!filterBtn) {
    throw new Error("FILTER button not found on this page. Open a session first.");
  }

  filterBtn.click();
  await waitTick();

  const selectEl = document.querySelector<HTMLSelectElement>(
    '[data-uwin="search-by"]'
  );
  const inputEl = document.querySelector<HTMLInputElement>(
    '[data-uwin="search-members"]'
  );
  const applyBtn = document.querySelector<HTMLButtonElement>(
    '[data-uwin="filter-apply"]'
  );

  if (!selectEl || !inputEl || !applyBtn) {
    throw new Error("U-WIN Filter modal controls did not match expected selectors.");
  }

  setReactInputValue(selectEl, searchBy);
  setReactInputValue(inputEl, query);
  applyBtn.click();
  await waitTick(100);

  const cards = Array.from(
    document.querySelectorAll<HTMLElement>('[data-uwin="member-card"]')
  );
  return cards.map((card) => ({
    name:
      card.querySelector('[data-uwin="member-name"]')?.textContent?.trim() ||
      "Unknown",
    mobile:
      card.querySelector('[data-uwin="member-mobile"]')?.textContent?.trim() ||
      "",
    type:
      card.querySelector('[data-uwin="member-type"]')?.textContent?.trim() || "",
  }));
}

export function allocateMemberByName(name: string): boolean {
  const cards = Array.from(
    document.querySelectorAll<HTMLElement>('[data-uwin="member-card"]')
  );
  for (const card of cards) {
    const cardName = card
      .querySelector('[data-uwin="member-name"]')
      ?.textContent?.trim();
    if (cardName && cardName.toLowerCase() === name.toLowerCase()) {
      const btn = card.querySelector<HTMLButtonElement>(
        '[data-uwin="allocate-btn"]'
      );
      if (btn) {
        btn.click();
        return true;
      }
    }
  }
  return false;
}

export function fillVaccinationForm(
  vaccines: string[],
  dateGiven: string
): string[] {
  const screen = document.querySelector('[data-uwin="vaccination-screen"]');
  if (!screen) {
    throw new Error(
      "Open the Member Vaccination screen first (Allocate -> Verify -> Vaccinate)."
    );
  }

  if (dateGiven.trim()) {
    const dateInput = document.querySelector<HTMLInputElement>(
      '[data-uwin="vaccine-date"]'
    );
    if (dateInput) {
      setReactInputValue(dateInput, dateGiven.trim());
    }
  }

  const wantedLabels = new Set(
    vaccines.map((v) => VACCINE_LABEL_MAP[v.trim().toLowerCase()] || v.trim())
  );
  const checkboxes = Array.from(
    document.querySelectorAll<HTMLInputElement>('[data-uwin="vaccine-checkbox"]')
  );

  const checked: string[] = [];
  for (const box of checkboxes) {
    const label = box.dataset.vaccine || "";
    const shouldCheck = wantedLabels.has(label);
    if (shouldCheck && !box.checked) {
      box.click();
    }
    if (shouldCheck) {
      checked.push(label);
    }
  }
  // Guardrail: NEVER click Save & Continue or Vaccinate Member automatically.
  return checked;
}

export function readBackSavedRecord(): SavedReadback {
  const box = document.querySelector('[data-uwin="vaccinated-success"]');
  if (!box) {
    throw new Error(
      "Confirmation screen not visible yet. Press 'Vaccinate Member' first."
    );
  }
  const savedName =
    box.querySelector('[data-uwin="saved-name"]')?.textContent?.trim() || "";
  const savedDate =
    box.querySelector('[data-uwin="saved-date"]')?.textContent?.trim() || "";
  const savedVaccines = Array.from(
    box.querySelectorAll('[data-uwin="saved-vaccines"] li')
  )
    .map((li) => li.textContent?.trim() || "")
    .filter(Boolean);

  return { savedName, savedDate, savedVaccines };
}
