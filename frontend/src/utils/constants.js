export const SHOP_INFO = {
  name: "Nanu Mobile Repairing",
  tagline: "Repair. Manage. Simplify.",
  headline: "Fixing Phones, Restoring Trust",
  subheadline: "Professional mobile repairing with care, precision, and trust.",
  address: "98/A, Charari, Lal Bangla, J K Puri, Kanpur, Uttar Pradesh 208007",
  phone: "088080 90800",
  email: "nanumobilerepairing@gmail.com",
  instagramUrl: "https://www.instagram.com/nanu_mobile_repairing/",
  instagramHandle: "@nanu_mobile_repairing",
  mapsUrl: "https://maps.app.goo.gl/BNeHvCUpd4PBkbok6",
  hours: [
    { day: "Monday – Sunday (Daily)", time: "10:30 AM – 9:30 PM" },
  ],
};

export const REPAIR_STATUS_META = {
  in_progress: { label: "In Progress", tone: "purple" },
  completed: { label: "Completed", tone: "success" },
};

export const PAYMENT_STATUS_META = {
  unpaid: { label: "Unpaid", tone: "danger" },
  partially_paid: { label: "Partially Paid", tone: "warning" },
  paid: { label: "Paid", tone: "success" },
  overpaid: { label: "Overpaid / Refund Due", tone: "purple" },
};

export const ALLOWED_STATUS_TRANSITIONS = {
  in_progress: ["completed"],
  completed: [],
};

export const PAYMENT_METHODS = [
  { value: "cash", label: "Cash" },
  { value: "upi", label: "UPI" },
];

export const LANDING_SERVICES = [
  { title: "Display & Touch Replacement", desc: "Careful OLED/LCD assembly and touch glass replacement." },
  { title: "Battery & Charging Repair", desc: "Safe battery swaps and Type-C / Lightning port fixes." },
  { title: "Motherboard & IC Work", desc: "Chip-level diagnosis and logic board micro-soldering." },
  { title: "Speaker, Mic & Camera", desc: "Clear audio and camera module restoration." },
  { title: "Water Damage Diagnosis", desc: "Liquid spill cleaning and full hardware inspection." },
  { title: "Software Troubleshooting", desc: "OS recovery, bootloop resolution, and software fixes." },
];

export const SUPPORTED_BRANDS_PREVIEW = [
  "Apple",
  "Samsung",
  "Vivo",
  "OPPO",
  "Realme",
  "Xiaomi",
  "Redmi",
  "POCO",
  "OnePlus",
  "Motorola",
  "Nothing",
  "Google",
  "iQOO",
  "Infinix",
  "Tecno",
  "Nokia",
];
