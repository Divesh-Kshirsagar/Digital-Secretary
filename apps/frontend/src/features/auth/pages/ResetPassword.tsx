import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { useState } from "react";
import { useSearchParams, useNavigate, Link } from "react-router";
import { AuthLayout } from "../components/AuthLayout";
import { resetPasswordSchema, type ResetPasswordFormValues } from "../schemas";
import { Label } from "@/components/ui/label";
import { Input } from "@/components/ui/input";
import { Button } from "@/components/ui/button";

export default function ResetPassword() {
  const [searchParams] = useSearchParams();
  const navigate = useNavigate();
  const token = searchParams.get("token") ?? "";
  const [serverError, setServerError] = useState<string | null>(null);

  const {
    register,
    handleSubmit,
    formState: { errors, isSubmitting },
  } = useForm<ResetPasswordFormValues>({
    resolver: zodResolver(resetPasswordSchema as any),
  });

  const onSubmit = async (values: ResetPasswordFormValues) => {
    setServerError(null);
    try {
      const res = await fetch("/api/v1/auth/reset-password", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ token, new_password: values.password }),
      });

      if (!res.ok) {
        const data = await res.json().catch(() => ({}));
        setServerError(data.detail ?? "Reset failed. The link may have expired.");
        return;
      }

      navigate("/login?reset=success");
    } catch {
      setServerError("Something went wrong. Please try again.");
    }
  };

  if (!token) {
    return (
      <AuthLayout title="Invalid link" description="This reset link is invalid or has expired">
        <p className="text-center text-sm text-muted-foreground mb-4">
          Please request a new password reset.
        </p>
        <Link to="/forgot-password">
          <Button className="w-full" variant="outline">Request new link</Button>
        </Link>
      </AuthLayout>
    );
  }

  return (
    <AuthLayout title="Choose a new password" description="Your new password must be at least 8 characters">
      <form onSubmit={handleSubmit(onSubmit)} className="space-y-4" noValidate>
        {serverError && (
          <p className="text-sm text-destructive text-center" role="alert">{serverError}</p>
        )}

        <div className="space-y-1.5">
          <Label htmlFor="reset-password">New password</Label>
          <Input
            id="reset-password"
            type="password"
            autoComplete="new-password"
            placeholder="Min. 8 characters"
            {...register("password")}
            aria-invalid={!!errors.password}
          />
          {errors.password && (
            <p className="text-xs text-destructive">{errors.password.message}</p>
          )}
        </div>

        <div className="space-y-1.5">
          <Label htmlFor="reset-confirm">Confirm password</Label>
          <Input
            id="reset-confirm"
            type="password"
            autoComplete="new-password"
            placeholder="Repeat your password"
            {...register("confirm")}
            aria-invalid={!!errors.confirm}
          />
          {errors.confirm && (
            <p className="text-xs text-destructive">{errors.confirm.message}</p>
          )}
        </div>

        <Button id="reset-submit" type="submit" className="w-full" disabled={isSubmitting}>
          {isSubmitting ? "Resetting…" : "Reset password"}
        </Button>
      </form>
    </AuthLayout>
  );
}
