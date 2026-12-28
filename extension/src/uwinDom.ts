export interface MatchedBeneficiary {
  name: string;
  mobile: string;
  type: string;
}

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
