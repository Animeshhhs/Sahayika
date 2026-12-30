export interface FakeBeneficiary {
  id: string;
  refId: string;
  name: string;
  mobile: string;
  type: "Infant" | "Citizen";
  dob: string;
  gender: "Male" | "Female";
  guardianName: string;
  idProof: string;
  idNumberMasked: string;
  status: "Allocate" | "Scheduled" | "Verified" | "Vaccinated";
  savedVaccines?: string[];
  savedDate?: string;
}

export const VACCINE_CHECKLIST = [
  "Bacillus Calmette Guerin (BCG)",
  "Oral Polio Vaccine(OPV) - 0",
  "Hep B",
  "OPV-1",
  "RVV-1",
  "fIPV-1",
  "PCV-1",
  "Penta-1",
] as const;

export const LGD_VILLAGES = ["Akauna", "Dhibri", "Konch"] as const;
export const HEALTH_VILLAGES = ["Akauna HSC", "Dhibri HSC", "Konch PHC"] as const;
export const LGD_WARDS = ["Ward 1", "Ward 2", "Ward 3"] as const;

export const FACILITIES = ["CHC konch", "aurangabad PHC"] as const;

export const SESSION_SITES = [
  "DHIBRI",
  "DHIBRI MUSLIM",
  "ORANI TOLA",
  "Pappu ka ghar",
] as const;

export const SEARCH_BY_OPTIONS = [
  "Mobile",
  "Name",
  "Reference ID",
  "Aadhaar Card",
  "Driving License",
  "PAN Card",
  "Passport",
] as const;

export const INITIAL_BENEFICIARIES: FakeBeneficiary[] = [
  {
    id: "B-101",
    refId: "REF1001",
    name: "Akriti",
    mobile: "7004064280",
    type: "Infant",
    dob: "2026-08-15",
    gender: "Female",
    guardianName: "Sita",
    idProof: "NPR Smart Card",
    idNumberMasked: "********8767",
    status: "Allocate",
  },
  {
    id: "B-102",
    refId: "REF1002",
    name: "Sita",
    mobile: "7004064280",
    type: "Citizen",
    dob: "1999-04-10",
    gender: "Female",
    guardianName: "Ramesh",
    idProof: "NPR Smart Card",
    idNumberMasked: "********8767",
    status: "Allocate",
  },
  {
    id: "B-103",
    refId: "REF1003",
    name: "Kunal",
    mobile: "9852318809",
    type: "Infant",
    dob: "2026-10-01",
    gender: "Male",
    guardianName: "Siddharth",
    idProof: "Voter ID",
    idNumberMasked: "*****3467",
    status: "Allocate",
  },
  {
    id: "B-104",
    refId: "REF1004",
    name: "Rohan Kumar",
    mobile: "9876501122",
    type: "Infant",
    dob: "2026-09-12",
    gender: "Male",
    guardianName: "Rekha Devi",
    idProof: "Aadhaar Card",
    idNumberMasked: "********4411",
    status: "Allocate",
  },
  {
    id: "B-105",
    refId: "REF1005",
    name: "Priya Kumari",
    mobile: "9876503344",
    type: "Infant",
    dob: "2026-07-22",
    gender: "Female",
    guardianName: "Sunita",
    idProof: "Aadhaar Card",
    idNumberMasked: "********9920",
    status: "Scheduled",
  },
];
