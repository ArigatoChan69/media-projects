import timeline from "./timeline.json";
export const C = {
  ink: "#171d2d",
  navy: "#161e46",
  black: "#000000",
  red: "#ff3131",
  hex: "#ff1616",
  globe: "#d9d9d9",
  accent: "#ff9e48",
  paper: "#fff",
  bg: "#f8f9fa",
  dark: "#151f31",
  gray: "#536077",
  line: "#e0e4ea",
  green: "#00785f",
  alert: "#d32c24",
  shade: "#19253723",
  sky: ["#edf3fb", "#fffdfa", "#ffead8"],
  sun: ["#ffcd63", "#ff4833"],
};
export const type = {
  hero: 106,
  sub: 74,
  label: 28,
  number: 98,
  description: 32,
  caption: 24,
  legal: 36,
  cta: 42,
};
export const { fps, cuts, bills, after, load, solar, rollingStops } = timeline;
export const before = bills[2],
  saved = before - after,
  annual = saved * 12;
export const rm = (c: number) =>
  (c / 100).toLocaleString("en-US", {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  });

export const copy = {
  hook: "Setiap bulan...",
  problem: ["Bil elektrik", "semakin tinggi?"],
  smarter: ["Bagaimana", "jika ada cara", "yang lebih bijak?"],
  sun: ["Gunakan kuasa", "matahari."],
  intro: "Memperkenalkan",
  how: ["Jana sendiri.", "Guna sendiri.", "Lebih jimat."],
  switch: ["Kurangkan kebergantungan", "kepada grid."],
  services: [
    "Analisis Keperluan",
    "Reka Bentuk Sistem",
    "Pemasangan Solar",
    "Penyelenggaraan",
  ],
  legal:
    "Simulasi sahaja. Penjimatan sebenar bergantung pada penggunaan elektrik, kapasiti sistem, tarif dan keadaan tapak.",
  motto: "LET THE SUN PAY YOUR BILLS",
  cta: "Mulakan perjalanan solar anda hari ini.",
  site: "www.solartimur.com",
  phone: "+60 11-5982 0668",
};
