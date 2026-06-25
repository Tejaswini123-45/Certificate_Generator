/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        purple: {
          50: '#F5F0FF',
          100: '#E8D5F5',
          200: '#D4B0F0',
          300: '#B87DE8',
          400: '#9B59D0',
          500: '#7B2D8E',
          600: '#6A1B7A',
          700: '#4A1259',
          800: '#2D1B4E',
          900: '#1A0A2E',
        },
        accent: '#A855F7',
      },
      fontFamily: {
        sans: ['Inter', 'system-ui', 'sans-serif'],
      },
    },
  },
  plugins: [],
}
