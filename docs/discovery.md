# Discovery Notes

> Placeholder for field notes from interviews with the ANM and ASHA workers in Bihar.

## Confirmed So Far
- **Users:** One ANM (uses U-WIN on Android tablet; laptop for extension demo) and one ASHA.
- **Problem:** Finding the right patient and entering vaccination records on U-WIN is slow and error-prone when families do not know IDs or exact name spellings.
- **Proposed Metric:** Minutes from vaccine card to a correct saved entry (baseline timing to be recorded with the ANM).
- **U-WIN Dashboard & Inner Flows (Observed from screenshots + walkthrough):**
  - **Dashboard:** `Select Facility`, `Session Sites`, `SESSION DETAILS` (cards with `YET TO START`, time window, `SLOTS LEFT`), `Pre Registration`, `Create ABHA`, `Session History`.
  - **Session Screen:** `FILTER` button, `START SESSION` / `END SESSION`, `SLOTS AVAILABLE # 40 / 40`, `REGISTRATIONS` tabs (`Scheduled`, `Verified`, `Vaccinated`, `Allocate`), floating `+` button.
  - **Filter / Search Modal:** `Search By` (`Mobile`, `Reference ID`, `Aadhaar Card`, `Driving License`, `PAN Card`, `Passport`), `Search Members` input, `Apply` / `Cancel` / `Close`.
  - **Allocate Results:** Cards showing `NAME`, `MOBILE`, `TYPE` (`Infant`, `Citizen`), `ID PROOF`, masked `ID NUMBER`, and `Add to Session` icon (`Beneficiary Allocate to Session` confirmation).
  - **Pre/On-site Registration:** Guardian first (`Mobile*`, `Re-enter Mobile Number*`, `Full Name*`, `Year of Birth`, `Gender*`, `Type of Category*`: `Citizen` / `Pregnant Woman`, Photo ID type/number, `Submit` -> OTP modal with `Skip OTP` -> `Registered Successfully` -> `Add Child` / `Skip`), then Child (`Child Registration`: `GUARDIAN DETAILS`, `Full Name*`, `Date of Birth*`, `Gender*`, `Child Weight at Birth In KG's`, `Father Name`, `Type of Category`: `Infant` -> OTP / `Skip OTP` -> `Add Vaccination` / `Add More Child` / `Skip`).
  - **Member Verification (4-step):** Step `2/4 Identification` (`MANUAL VERIFICATION` / `AADHAAR EKYC`, `Photo ID Type*`, `Photo ID Number*`, `UPLOAD PHOTO ID`) -> Step `3/4 Personal Details` (shows ID, Name, Gender, Child Weight, Father Name + `Year of Birth` input + `Continue`) -> `Member Verified Successfully` (`Continue >`).
  - **Member Vaccination & Read-back:** `LGD Village`, `Health Village`, `LGD Ward` dropdowns -> tabs `Current Vaccination` / `Previous Vaccination` -> vaccine checkboxes (e.g., `Bacillus Calmette Guerin (BCG)`, `Oral Polio Vaccine(OPV) - 0`) -> `Save & Continue` -> `REVIEW VACCINATION DETAILS` (`Vaccinate Member` = final human Submit / `Reject Member`) -> `Member Vaccinated Successfully` (`NAME`, `AGE`, `VACCINE NAME`, `DATE OF VACCINATION`, `Download Acknowledgement`, green toast `Vaccinated Successfully` — read back by extension to verify). Undo arrow icon on row to edit.
- **Real-Time Extension Flow:** ANM can upload a vaccine card photo (web or extension panel), agent extracts fields and drives U-WIN search (`Filter` -> `Search By` / `Search Members`) + form fill in real time, stopping for ANM confirmation and Submit.
- **Vaccine Card:** 2-page Bihar Hindi immunization card received (Birth to 16 years + Vit-A 3..9 + missed vaccine table + ASHA incentive tracking: FIC, CIC, DPT 2nd Booster). Child/parent identity page pending.

## Open Questions
- [ ] Timed baseline with the ANM.
- [ ] Inner U-WIN screens (search results, vaccination entry form) with patient details blacked out.
- [ ] ASHA incentive/payment rules.
