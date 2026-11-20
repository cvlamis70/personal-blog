import { useState } from "react";
import { Mail } from "lucide-react";
import { AuthShell } from "../components/layout/AuthShell";
import { Button } from "../components/ui/Button";
import { CsrfInput } from "../components/ui/CsrfInput";
import { FormErrors, TextField } from "../components/ui/Field";
import form from "../components/ui/Form.module.css";

export interface ResetPasswordRequestProps {
  action: string;
  csrf: string;
  loginUrl: string;
  email: string;
  emailErrors: string[];
  formErrors: string[];
  /** Wording overrides; users/resend_confirmation.html reuses this form. */
  title?: string;
  subtitle?: string;
  submitLabel?: string;
}

/** A single-`email` form: Django's PasswordResetView, and the resend-confirmation page. */
export function ResetPasswordRequest({
  action,
  csrf,
  loginUrl,
  email,
  emailErrors,
  formErrors,
  title = "Reset your password",
  subtitle = "Enter the email you registered with and we'll send you a link to set a new password.",
  submitLabel = "Send reset link",
}: ResetPasswordRequestProps) {
  const [submitting, setSubmitting] = useState(false);
  return (
    <AuthShell
      icon={<Mail />}
      title={title}
      subtitle={subtitle}
      footer={
        <>
          Remembered it? <a href={loginUrl}>Back to log in</a>
        </>
      }
    >
      <form method="POST" action={action} className={form.form} onSubmit={() => setSubmitting(true)}>
        <CsrfInput token={csrf} />
        <FormErrors errors={formErrors} />
        <TextField
          label="Email"
          name="email"
          type="email"
          autoComplete="email"
          inputMode="email"
          required
          autoFocus
          defaultValue={email}
          errors={emailErrors}
        />
        <Button type="submit" size="lg" block disabled={submitting}>
          {submitting ? "Sending…" : submitLabel}
        </Button>
      </form>
    </AuthShell>
  );
}
