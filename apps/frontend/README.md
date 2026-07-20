# DigitalSecretary Frontend

This is the React frontend for the DigitalSecretary application, built with Vite, Tailwind CSS v4, and shadcn/ui.

## Development Commands

We use `pnpm` (configured as a workspace) for dependency management.

### Setup
Install all dependencies:
```bash
pnpm install
```

### Running the App
Run the Vite development server with hot-reloading (runs on `http://localhost:5173`):
```bash
pnpm run dev
```

### Building for Production
Type-check and bundle the application for deployment:
```bash
pnpm run build
```

### OpenAPI Type Generation
To sync the frontend types with the FastAPI backend, run `openapi-typescript` against the dumped JSON schema:
```bash
npx openapi-typescript ../backend/openapi.json -o src/api-types.ts
```
*(Run this whenever the backend API changes to ensure `openapi-fetch` remains fully typed).*

### Adding Shadcn UI Components
To add a new Shadcn UI component, use the CLI inside this directory:
```bash
npx shadcn@latest add <component-name>
```
*(Example: `npx shadcn@latest add dialog`)*
