export function formatCurrency(value) {
  return new Intl.NumberFormat("en-IN", {
    style: "currency",
    currency: "INR",
    maximumFractionDigits: 2,
  }).format(Number(value));
}

export function formatNumber(value) {
  return new Intl.NumberFormat("en-IN").format(
    Number(value)
  );
}
