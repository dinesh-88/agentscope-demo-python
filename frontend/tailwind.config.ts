import type { Config } from "tailwindcss";

const config: Config = {
  content: ["./app/**/*.{js,ts,jsx,tsx}", "./components/**/*.{js,ts,jsx,tsx}"],
  theme: {
    extend: {
      colors: {
        bg: "#f5f7fa",
        panel: "#ffffff",
        ink: "#101828",
        muted: "#475467",
        accent: "#0f766e",
        danger: "#b42318"
      }
    }
  },
  plugins: []
};

export default config;
