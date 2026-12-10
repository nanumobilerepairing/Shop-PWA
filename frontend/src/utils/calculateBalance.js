export function calculateBalance({ agreedAmount, estimatedAmount, totalReceipts = 0, totalRefunds = 0, advanceAmount = 0 }) {
  const target = Number(
    agreedAmount !== "" && agreedAmount !== null && agreedAmount !== undefined
      ? agreedAmount
      : estimatedAmount || 0
  );
  const netPaid = Number(totalReceipts || 0) - Number(totalRefunds || 0) + Number(advanceAmount || 0);
  const balanceDue = Math.round((target - netPaid) * 100) / 100;

  let paymentStatus = "unpaid";
  if (balanceDue < 0) {
    paymentStatus = "overpaid";
  } else if (target > 0 && balanceDue === 0) {
    paymentStatus = "paid";
  } else if (netPaid > 0) {
    paymentStatus = "partially_paid";
  }

  return {
    targetAmount: Math.round(target * 100) / 100,
    netPaid: Math.round(netPaid * 100) / 100,
    balanceDue,
    paymentStatus,
  };
}

export function computeRepairDiscount(repair) {
  if (!repair) return { subtotal: 0, discount: 0, finalTotal: 0 };
  const servicesSubtotal = (repair.services || []).reduce(
    (sum, s) => sum + Number(s.quantity || 1) * Number(s.unit_price || 0),
    0
  );
  const agreed = Number(repair.agreed_amount ?? repair.estimated_amount ?? 0);
  const estimated = Number(repair.estimated_amount ?? 0);
  const gross = servicesSubtotal > 0 ? servicesSubtotal : estimated > 0 ? estimated : agreed;
  const discount = gross > agreed ? Math.round((gross - agreed) * 100) / 100 : 0;

  return {
    subtotal: Math.round(gross * 100) / 100,
    discount,
    finalTotal: Math.round(agreed * 100) / 100,
  };
}
