import tseslint from "typescript-eslint";

export default tseslint.config(
  { ignores: ["dist", "vite.config.d.ts"] },
  ...tseslint.configs.recommended,
  {
    files: ["src/**/*.{ts,tsx}"],
    languageOptions: {
      parserOptions: {
        project: "./tsconfig.json"
      }
    }
  }
);
