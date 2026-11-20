import { useState } from "react";
import { LogIn } from "lucide-react";
import { AuthShell } from "../components/layout/AuthShell";
import { Button } from "../components/ui/Button";
import { CsrfInput } from "../components/ui/CsrfInput";
import { FormErrors, PasswordField, TextField } from "../components/ui/Field";
import form from "../components/ui/Form.module.css";

export interface LoginFormProps {
  action: string;
  csrf: string;
  resetUrl: string;
  registerUrl: string;
  /** e.g. "Invalid credentials" from the last attempt. */
  serverErrors: string[];
}

export function LoginForm({ action, csrf, resetUrl, registerUrl, serverErrors }: LoginFormProps) {
  const [submitting, setSubmitting] = useState(false);
  return (
    <AuthShell
      icon={<LogIn />}
      title="Welcome back"
      subtitle="Log in to read and write posts."
      footer={
        <>
          New here? <a href={registerUrl}>Create an account</a>
        </>
      }
    >
      <form
        method="POST"
        action={action}
        className={form.form}
        onSubmit={() => setSubmitting(true)}
      >
        <CsrfInput token={csrf} />
        <FormErrors errors={serverErrors.map((error) => (error === "Invalid credentials" ? "Incorrect username or password." : error))} />
        <TextField label="Username" name="username" autoComplete="username" autoCapitalize="none" spellCheck={false} required autoFocus />
        <PasswordField
          label="Password"
          name="password"
          autoComplete="current-password"
          required
          aside={
            <a href={resetUrl} className={form.link}>
              Forgot password?
            </a>
          }
        />
        <Button type="submit" size="lg" block disabled={submitting}>
          {submitting ? "Logging in…" : "Log in"}
        </Button>
      </form>
    </AuthShell>
  );
}
