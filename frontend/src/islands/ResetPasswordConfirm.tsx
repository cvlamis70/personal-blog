import { useState } from "react";
import { KeyRound, LinkIcon } from "lucide-react";
import { AuthShell } from "../components/layout/AuthShell";
import { Button } from "../components/ui/Button";
import { CsrfInput } from "../components/ui/CsrfInput";
import { FormErrors, PasswordField } from "../components/ui/Field";
import { PasswordChecklist } from "../components/ui/PasswordChecklist";
import form from "../components/ui/Form.module.css";

export interface ResetPasswordConfirmProps {
  validLink: boolean;
  action: string;
  csrf: string;
  requestUrl: string;
  password1Errors: string[];
  password2Errors: string[];
  formErrors: string[];
}

/** Django's PasswordResetConfirmView (SetPasswordForm: new_password1 / new_password2). */
export function ResetPasswordConfirm(props: ResetPasswordConfirmProps) {
  const { validLink, action, csrf, requestUrl, password1Errors, password2Errors, formErrors } = props;
  const [password, setPassword] = useState("");
  const [confirm, setConfirm] = useState("");
  const [checked, setChecked] = useState(false);
  const [submitting, setSubmitting] = useState(false);

  if (!validLink) {
    return (
      <AuthShell
        icon={<LinkIcon />}
        title="This link has expired"
        subtitle="The password reset link is invalid, possibly because it has already been used. Please request a new one."
      >
        <Button href={requestUrl} size="lg" block>
          Request a new link
        </Button>
      </AuthShell>
    );
  }

  const mismatch = confirm.length > 0 && confirm !== password;

  return (
    <AuthShell icon={<KeyRound />} title="Set a new password" subtitle="Almost done. Pick a new password for your account.">
      <form
        method="POST"
        action={action}
        className={form.form}
        onSubmit={(event) => {
          setChecked(true);
          if (mismatch) {
            event.preventDefault();
            return;
          }
          setSubmitting(true);
        }}
      >
        <CsrfInput token={csrf} />
        <FormErrors errors={formErrors} />
        <PasswordField
          label="New password"
          name="new_password1"
          autoComplete="new-password"
          required
          autoFocus
          value={password}
          onChange={(event) => setPassword(event.target.value)}
          errors={password1Errors}
          hint={<PasswordChecklist password={password} />}
        />
        <PasswordField
          label="Confirm new password"
          name="new_password2"
          autoComplete="new-password"
          required
          value={confirm}
          onChange={(event) => setConfirm(event.target.value)}
          errors={mismatch && checked ? ["Passwords don't match."] : password2Errors}
        />
        <Button type="submit" size="lg" block disabled={submitting}>
          {submitting ? "Saving…" : "Set new password"}
        </Button>
      </form>
    </AuthShell>
  );
}
