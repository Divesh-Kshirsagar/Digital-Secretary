// Shared auth layout wrapper — logo + centered card, consistent across all auth pages
import { Link } from "react-router";

interface AuthLayoutProps {
  children: React.ReactNode;
  title: string;
  description: string;
}

export function AuthLayout({ children, title, description }: AuthLayoutProps) {
  return (
    <div className="min-h-screen flex flex-col items-center justify-center bg-background px-4">
      {/* Logo */}
      <Link to="/" className="flex items-center gap-2.5 mb-8 group">
        <img src="/logo.svg" alt="Digital Secretary" className="size-7 transition-opacity group-hover:opacity-70" />
        <span className="text-sm font-semibold tracking-tight text-foreground">Secretary</span>
      </Link>

      {/* Card */}
      <div className="w-full max-w-sm">
        <div className="mb-6 text-center">
          <h1 className="text-xl font-semibold tracking-tight text-foreground">{title}</h1>
          <p className="mt-1 text-sm text-muted-foreground">{description}</p>
        </div>

        <div className="bg-card border border-border rounded-xl p-6 shadow-sm">
          {children}
        </div>
      </div>
    </div>
  );
}
