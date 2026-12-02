import { readFileSync } from "node:fs";
const palette = JSON.parse(readFileSync(new URL("../../docs/design/brand-visual-palette.json", import.meta.url), "utf8"));
const color = name => palette.colors.find(item => item.name === name).hex;
function luminance(hex) {
  const channels = [1, 3, 5].map(start => parseInt(hex.slice(start, start + 2), 16) / 255)
    .map(channel => channel <= 0.03928 ? channel / 12.92 : ((channel + 0.055) / 1.055) ** 2.4);
  return 0.2126 * channels[0] + 0.7152 * channels[1] + 0.0722 * channels[2];
}
function ratio(a, b) {
  const [light, dark] = [luminance(a), luminance(b)].sort((x, y) => y - x);
  return (light + 0.05) / (dark + 0.05);
}
const pairs = [
  ["body", color("neutral-700"), color("neutral-0")],
  ["secondary", color("neutral-600"), color("neutral-0")],
  ["primary", color("primary-500"), color("neutral-0")],
  ["accent", color("accent-500"), color("neutral-0")],
  ["error", color("error-light"), color("neutral-0")],
  ["nav-heading", color("neutral-600"), color("neutral-0")]
];
for (const [name, fg, bg] of pairs) {
  const value = ratio(fg, bg);
  console.log(`${name}: ${value.toFixed(2)}`);
  if (value < 4.5) process.exitCode = 1;
}
