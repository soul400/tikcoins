/** @type {import('tailwindcss').Config} */
module.exports = {
  content: [
    "./app/**/*.{js,ts,jsx,tsx,mdx}",
    "./pages/**/*.{js,ts,jsx,tsx,mdx}",
    "./components/**/*.{js,ts,jsx,tsx,mdx}",
  ],
  theme: {
    extend: {
      colors: {
        cyber: {
          dark: '#06080d',
          panel: 'rgba(11, 16, 28, 0.8)',
          border: 'rgba(30, 41, 59, 0.7)',
          red: '#ef4444',
          amber: '#f59e0b',
          cyan: '#38bdf8',
          emerald: '#10b981',
        }
      }
    },
  },
  plugins: [],
};
