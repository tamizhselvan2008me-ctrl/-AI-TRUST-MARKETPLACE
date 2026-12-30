import type { Config } from "tailwindcss";

const config: Config = {
  content: [
    "./src/pages/**/*.{js,ts,jsx,tsx,mdx}",
    "./src/components/**/*.{js,ts,jsx,tsx,mdx}",
    "./src/app/**/*.{js,ts,jsx,tsx,mdx}",
  ],
  theme: {
    extend: {
      colors: {
        navy: "#101C35",
        "premium-blue": "#2563EB",
        "electric-blue": "#38BDF8",
        surface: "#FFFFFF",
        "surface-subtle": "#F5F7FB",
        verified: "#16A34A",
        "verified-bg": "#E8F8EE",
        suspicious: "#F59E0B",
        "suspicious-bg": "#FFEEDE",
        unverified: "#64748B",
        "unverified-bg": "#F0F0F8",
      },
      fontFamily: {
        display: ["Poppins", "system-ui", "sans-serif"],
        ui: ["Manrope", "system-ui", "sans-serif"],
        sans: ["Inter", "system-ui", "sans-serif"],
      },
    },
  },
  plugins: [],
};
export default config;
