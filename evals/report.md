# Sahayika Evaluation Report

## Phase 3 Baseline (v1)
- **Cases:** 15
- **Passed:** 15/15 (100.0%)
- **Scope:** Deterministic birth-dose flagging, vaccine name normalization, and Phase 2/3 search-intent parsing.
- **Next:** Expand to 50+ messy cases (handwritten OCR, Hindi/Hinglish fuzzy matching, twins, multi-agent vs single-agent) in Phases 4–5.

| ID | Category | Result | Details |
| --- | --- | --- | --- |
| E01 | birth_doses | PASS | expected=[] actual=[] |
| E02 | birth_doses | PASS | expected=['Hep B'] actual=['Hep B'] |
| E03 | birth_doses | PASS | expected=[] actual=[] |
| E04 | birth_doses | PASS | expected=['OPV-0', 'Hep B', 'BCG'] actual=['OPV-0', 'Hep B', 'BCG'] |
| E05 | birth_doses | PASS | expected=['OPV-0'] actual=['OPV-0'] |
| E06 | normalization | PASS | expected=[] actual=[] |
| E07 | twins_shared_phone | PASS | expected=['BCG'] actual=['BCG'] |
| E08 | hindi_card_ocr_noise | PASS | expected=['Hep B'] actual=['Hep B'] |
| E09 | empty_card | PASS | expected=['OPV-0', 'Hep B', 'BCG'] actual=['OPV-0', 'Hep B', 'BCG'] |
| E10 | partial_6w | PASS | expected=[] actual=[] |
| E11 | search_intent | PASS | expected=(Mobile, 7004064280) actual=(Mobile, 7004064280) |
| E12 | search_intent | PASS | expected=(Name, Akriti) actual=(Name, Akriti) |
| E13 | search_intent | PASS | expected=(Reference ID, REF1001) actual=(Reference ID, REF1001) |
| E14 | search_intent | PASS | expected=(Name, सीता देवी) actual=(Name, सीता देवी) |
| E15 | search_intent | PASS | expected=(Mobile, 9852318809) actual=(Mobile, 9852318809) |
