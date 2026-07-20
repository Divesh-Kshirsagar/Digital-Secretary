import { useEffect, useState } from "react";
import { useSearchParams, Link } from "react-router";
import { AuthLayout } from "../components/AuthLayout";
import { Button } from "@/components/ui/button";

type Status = "verifying" | "success" | "error";

export default function VerifyEmail() {
  const [searchParams] = useSearchParams();
  const token = searchParams.get("token") ?? "";
  const [status, setStatus] = useState<Status>(token ? "verifying" : "error");

  useEffect(() => {
    if (!token) return;

    const verify = async () => {
      try {
        const res = await fetch("/api/v1/auth/verify-email", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ token }),
        });
        setStatus(res.ok ? "success" : "error");
      } catch {
        setStatus("error");
      }
    };

    verify();
  }, [token]);

  if (status === "verifying") {
    return (
      <AuthLayout title="Verifying your email" description="Just a moment…">
        <div className="flex justify-center py-4">
          <div className="size-6 border-2 border-muted-foreground border-t-foreground rounded-full animate-spin" />
        </div>
      </AuthLayout>
    );
  }

  if (status === "success") {
    return (
      <AuthLayout title="Email verified" description="Your account is now active">
        <div className="text-center space-y-4">
          <div className="size-12 rounded-full bg-muted flex items-center justify-center mx-auto">
            <svg className="size-5 text-foreground" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M5 13l4 4L19 7" />
            </svg>
          </div>
          <p className="text-sm text-muted-foreground">
            Your email has been verified. You can now sign in.
          </p>
          <Link to="/login">
            <Button className="w-full">Sign in</Button>
          </Link>
        </div>
      </AuthLayout>
    );
  }

  return (
    <AuthLayout title="Verification failed" description="The link may have expired">
      <div className="text-center space-y-4">
        <p className="text-sm text-muted-foreground">
          Please request a new verification email.
        </p>
        <Link to="/login">
          <Button variant="outline" className="w-full">Back to sign in</Button>
        </Link>
      </div>
    </AuthLayout>
  );
}
