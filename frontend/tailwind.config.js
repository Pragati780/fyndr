/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,jsx}"],
  theme: {
    extend: {
      colors: {
        // Blue-black theme: near-black surfaces with an electric-blue accent.
        ink: {
          950: "#05070d",
          900: "#0a0e18",
          850: "#0d1220",
          800: "#111827",
          700: "#1a2236",
          600: "#28324a",
          500: "#3a4763",
        },
        accent: {
          950: "#031229",
          900: "#062454",
          800: "#0b3a80",
          700: "#124fac",
          600: "#1b63d1",
          500: "#2f7ef0",
          400: "#5b9bff",
          300: "#8fbcff",
          200: "#c2dbff",
        },
      },
      fontFamily: {
        sans: ["Inter", "ui-sans-serif", "system-ui", "sans-serif"],
      },
      boxShadow: {
        glow: "0 0 0 1px rgba(91,155,255,0.15), 0 8px 30px -8px rgba(47,126,240,0.35)",
      },
      backgroundImage: {
        "grid-fade":
          "radial-gradient(circle at 20% -10%, rgba(47,126,240,0.18), transparent 45%), radial-gradient(circle at 90% 10%, rgba(27,99,209,0.12), transparent 40%)",
      },
    },
  },
  plugins: [],
};
