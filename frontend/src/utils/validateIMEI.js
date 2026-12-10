export function validateIMEI(value) {
  if (!value || !String(value).trim()) return true;
  const cleaned = String(value).replace(/[\s-]+/g, "");
  return /^\d{14,16}$/.test(cleaned);
}

export function maskIMEI(imei) {
  if (!imei) return "—";
  const cleaned = String(imei).trim();
  if (cleaned.length <= 4) return cleaned;
  return `${"*".repeat(cleaned.length - 4)}${cleaned.slice(-4)}`;
}
