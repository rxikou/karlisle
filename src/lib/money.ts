const pesos = new Intl.NumberFormat('en-PH', {
  style: 'currency',
  currency: 'PHP',
  minimumFractionDigits: 0,
  maximumFractionDigits: 0,
});

/** Shows whole centavos as pesos: 590000 becomes ₱5,900. */
export const formatPrice = (centavos: number) => pesos.format(centavos / 100);
