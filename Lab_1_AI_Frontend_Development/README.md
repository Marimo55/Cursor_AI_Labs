# React + TypeScript + Vite + Tailwind CSS

A modern React application built with TypeScript, Vite, and Tailwind CSS.
Project deployed with Netlify. Available here -> https://idyllic-tiramisu-b9e828.netlify.app/

## Tech Stack

- **React 18** - UI library
- **TypeScript** - Type safety
- **Vite** - Fast build tool and dev server
- **Tailwind CSS** - Utility-first CSS framework

## Getting Started

### Installation

```bash
npm install
```

### Development

```bash
npm run dev
```

The application will be available at `http://localhost:5173`

### Build

```bash
npm run build
```

### Preview Production Build

```bash
npm run preview
```

## Project Structure

```
src/
├── assets/          # Static assets (images, fonts, etc.)
├── components/      # React components
│   ├── ui/         # Reusable UI components (Button, Card, Input, etc.)
│   ├── layout/     # Layout components (Header, Footer, Container, etc.)
│   └── index.ts    # Central export file for components
├── pages/          # Page components
├── hooks/          # Custom React hooks
├── utils/          # Utility functions
├── types/          # TypeScript type definitions
├── App.tsx         # Main App component
├── main.tsx        # Application entry point
└── index.css       # Global styles with Tailwind directives
```

## Component Organization

### UI Components (`src/components/ui/`)

Reusable, presentational components like buttons, cards, inputs, modals, etc.

Example usage:
```tsx
import { Button, Card } from '@/components/ui';

<Button variant="primary" size="md">
  Click me
</Button>
```

### Layout Components (`src/components/layout/`)

Components that define the page structure like headers, footers, containers, sidebars, etc.

Example usage:
```tsx
import { Header, Container } from '@/components/layout';

<Header>
  <Container>
    <h1>My App</h1>
  </Container>
</Header>
```

### Pages (`src/pages/`)

Page-level components that represent different routes in your application.

### Hooks (`src/hooks/`)

Custom React hooks for shared logic across components.

### Utils (`src/utils/`)

Helper functions and utilities.

### Types (`src/types/`)

Shared TypeScript interfaces and types.

## Tailwind CSS

This project uses Tailwind CSS for styling. The configuration can be found in `tailwind.config.js`.

### Custom Configuration

The Tailwind config includes:
- Custom animations (e.g., `animate-spin-slow`)
- Extendable theme
- Full TypeScript support

## Scripts

- `npm run dev` - Start development server
- `npm run build` - Build for production
- `npm run preview` - Preview production build
- `npm run lint` - Run ESLint

## Contributing

1. Create a new branch for your feature
2. Make your changes
3. Test thoroughly
4. Submit a pull request

## License

MIT
