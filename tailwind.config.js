/** @type {import('tailwindcss').Config} */
module.exports = {
  content: [
    "./hero_templates/**/*.html",
    "./working_templates/**/*.html", 
    "./generated/**/*.html"  // ¡IMPORTANTE! Para que detecte clases en el output
  ],
  theme: {
    extend: {},
  },
  plugins: [],
}
