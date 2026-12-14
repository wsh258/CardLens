function parseDecimal(value) {
  // A first-card credit together with rewards can exceed the purchase cost.
  if (typeof value !== "string" || !/^-?\d+(?:\.\d+)?$/.test(value)) {
    throw new TypeError("net must be a decimal string");
  }
  const [whole, fraction = ""] = value.split(".");
  return { units: BigInt(whole + fraction), scale: fraction.length };
}

function compareDecimal(a, b) {
  const scale = Math.max(a.scale, b.scale);
  const left = a.units * 10n ** BigInt(scale - a.scale);
  const right = b.units * 10n ** BigInt(scale - b.scale);
  return left < right ? -1 : left > right ? 1 : 0;
}

function formatDifference(units, scale) {
  const digits = units.toString().padStart(scale + 1, "0");
  if (scale === 0) return digits;
  return `${digits.slice(0, -scale)}.${digits.slice(-scale)}`;
}

export function compareCost(rows, currentId) {
  if (!Array.isArray(rows)) return null;
  const current = rows.find((row) => row && row.id === currentId);
  if (!current || current.net === null) return null;

  const currentValue = parseDecimal(current.net);
  let best = current;
  let bestValue = currentValue;
  for (const row of rows) {
    if (!row || row.net === null) continue;
    const value = parseDecimal(row.net);
    if (compareDecimal(value, bestValue) < 0) {
      best = row;
      bestValue = value;
    }
  }

  const scale = Math.max(currentValue.scale, bestValue.scale);
  const currentUnits = currentValue.units * 10n ** BigInt(scale - currentValue.scale);
  const bestUnits = bestValue.units * 10n ** BigInt(scale - bestValue.scale);
  return { bestId: best.id, saving: formatDifference(currentUnits - bestUnits, scale) };
}
