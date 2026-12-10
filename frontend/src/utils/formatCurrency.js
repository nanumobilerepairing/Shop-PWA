export function formatCurrency(value, { showSymbol = true } = {}) {
  const num = Number(value ?? 0);
  if (Number.isNaN(num)) return showSymbol ? "₹0.00" : "0.00";
  const formatted = new Intl.NumberFormat("en-IN", {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  }).format(num);
  return showSymbol ? `₹${formatted}` : formatted;
}
