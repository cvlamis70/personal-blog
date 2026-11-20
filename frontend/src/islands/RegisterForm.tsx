import { useState } from "react";
import { UserPlus } from "lucide-react";
import { AuthShell } from "../components/layout/AuthShell";
import { Button } from "../components/ui/Button";
import { CsrfInput } from "../components/ui/CsrfInput";
import { FormErrors, PasswordField, TextField } from "../components/ui/Field";
import { GoogleButton, OrDivider } from "../components/ui/GoogleButton";
import { PasswordChecklist } from "../components/ui/PasswordChecklist";
import form from "../components/ui/Form.module.css";

export interface RegisterFormProps {
  action: string;
  csrf: string;
  loginUrl: string;
  /** Errors the Django view sent back after the last submit, per field. */
  serverErrors: { form: string[]; username: string[]; email: string[]; password: string[] };
  /** Set only when Google sign-in is configured (settings.GOOGLE_LOGIN_ENABLED). */
  googleUrl: string | null;
}

/** Same pattern the server checks in users/views.py `is_valid_email`. */
const EMAIL_PATTERN = /^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$/;

export function RegisterForm({ action, csrf, loginUrl, serverErrors, googleUrl }: RegisterFormProps) {
  const [username, setUsername] = useState("");
  const [email, setEmail] = useState("");
  const [emailTouched, setEmailTouched] = useState(false);
  const [password, setPassword] = useState("");
  const [submitting, setSubmitting] = useState(false);
  // server errors stay until the user edits that field
  const [server, setServer] = useState(serverErrors);
  const hadFieldErrors = serverErrors.username.length + serverErrors.email.length + serverErrors.password.length > 0;

  const emailInvalid = emailTouched && email.length > 0 && !EMAIL_PATTERN.test(email);
  const emailErrors = emailInvalid ? ["Enter a valid email address, like name@example.com."] : server.email;

  return (
    <AuthShell
      icon={<UserPlus />}
      title="Create your account"
      subtitle="Join to write posts and read what others are sharing."
      footer={
        <>
          Already have an account? <a href={loginUrl}>Log in</a>
        </>
      }
    >
      {googleUrl && (
        <>
          <GoogleButton action={googleUrl} csrf={csrf} label="Sign up with Google" />
          <OrDivider />
        </>
      )}
      <form
        method="POST"
        action={action}
        className={form.form}
        onSubmit={(event) => {
          if (!EMAIL_PATTERN.test(email)) {
            event.preventDefault();
            setEmailTouched(true);
            return;
          }
          setSubmitting(true);
        }}
      >
        <CsrfInput token={csrf} />
        <FormErrors errors={serverErrors.form} />
        {hadFieldErrors && <FormErrors errors={["Your account wasn't created. Please fix the errors below and try again."]} />}
        <TextField
          label="Username"
          name="username"
          autoComplete="username"
          autoCapitalize="none"
          spellCheck={false}
          required
          autoFocus
          value={username}
          onChange={(event) => {
            setUsername(event.target.value);
            setServer((s) => ({ ...s, username: [] }));
          }}
          errors={server.username}
        />
        <TextField
          label="Email"
          name="email"
          type="email"
          autoComplete="email"
          inputMode="email"
          required
          value={email}
          onChange={(event) => {
            setEmail(event.target.value);
            setServer((s) => ({ ...s, email: [] }));
          }}
          onBlur={() => setEmailTouched(true)}
          errors={emailErrors}
        />
        <PasswordField
          label="Password"
          name="password"
          autoComplete="new-password"
          required
          value={password}
          onChange={(event) => {
            setPassword(event.target.value);
            setServer((s) => ({ ...s, password: [] }));
          }}
          errors={server.password}
          hint={<PasswordChecklist password={password} username={username} />}
        />
        <Button type="submit" size="lg" block disabled={submitting}>
          {submitting ? "Creating account…" : "Create account"}
        </Button>
      </form>
    </AuthShell>
  );
}
