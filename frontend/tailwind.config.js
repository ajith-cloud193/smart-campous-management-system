/** @type {import('tailwindcss').Config} */
export default {
  darkMode: 'class',
  content: ['./index.html', './src/**/*.{js,ts,jsx,tsx}'],
  theme: {
    extend: {
      fontFamily: {
        sans: ['Inter', 'system-ui', 'sans-serif'],
        display: ['Space Grotesk', 'Inter', 'sans-serif'],
      },
      colors: {
        campus: {
          obsidian: '#060913',
          navy: '#0d1526',
          cyan: '#06b6d4',
          indigo: '#6366f1',
          violet: '#8b5cf6',
          emerald: '#10b981',
        },
      },
      boxShadow: {
        glow: '0 0 32px -6px rgba(99, 102, 241, 0.45)',
        cyanGlow: '0 0 28px -6px rgba(6, 182, 212, 0.4)',
      },
    },
  },
  plugins: [],
};
