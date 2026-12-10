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
