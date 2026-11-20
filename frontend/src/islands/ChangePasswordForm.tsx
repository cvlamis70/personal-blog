import { useState } from "react";
import { KeyRound } from "lucide-react";
import { AuthShell } from "../components/layout/AuthShell";
import { Button } from "../components/ui/Button";
import { CsrfInput } from "../components/ui/CsrfInput";
import { FormErrors, PasswordField } from "../components/ui/Field";
import { PasswordChecklist } from "../components/ui/PasswordChecklist";
import form from "../components/ui/Form.module.css";

export interface ChangePasswordFormProps {
  action: string;
  csrf: string;
  username: string;
  accountUrl: string;
  /** Errors the Django view sent back after the last submit, per field. */
  serverErrors: { old: string[]; new: string[]; confirm: string[] };
}

export function ChangePasswordForm({ action, csrf, username, accountUrl, serverErrors }: ChangePasswordFormProps) {
  const [oldPassword, setOldPassword] = useState("");
  const [newPassword, setNewPassword] = useState("");
  const [confirm, setConfirm] = useState("");
  const [checked, setChecked] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  // server errors stay until the user edits that field
  const [server, setServer] = useState(serverErrors);
  const hadServerErrors = serverErrors.old.length + serverErrors.new.length + serverErrors.confirm.length > 0;

  const mismatch = confirm.length > 0 && confirm !== newPassword;
  const sameAsOld = newPassword.length > 0 && newPassword === oldPassword;
  const showMismatch = mismatch && (checked || confirm.length >= newPassword.length);

  const newErrors = [...(sameAsOld && checked ? ["Your new password must be different from the current one."] : []), ...server.new];
  const confirmErrors = showMismatch ? ["Passwords don't match."] : server.confirm;

  return (
    <AuthShell icon={<KeyRound />} title="Change password" subtitle="Choose a strong password you don't use anywhere else.">
      <form
        method="POST"
        action={action}
        className={form.form}
        onSubmit={(event) => {
          setChecked(true);
          if (mismatch || sameAsOld) {
            event.preventDefault();
            return;
          }
          setSubmitting(true);
        }}
      >
        <CsrfInput token={csrf} />
        {hadServerErrors && <FormErrors errors={["Your password wasn't changed. Please fix the errors below and try again."]} />}
        <PasswordField
          label="Current password"
          name="old_password"
          autoComplete="current-password"
          required
          autoFocus
          value={oldPassword}
          onChange={(event) => {
            setOldPassword(event.target.value);
            setServer((s) => ({ ...s, old: [] }));
          }}
          errors={server.old}
        />
        <PasswordField
          label="New password"
          name="new_password"
          autoComplete="new-password"
          required
          value={newPassword}
          onChange={(event) => {
            setNewPassword(event.target.value);
            setServer((s) => ({ ...s, new: [] }));
          }}
          errors={newErrors}
          hint={<PasswordChecklist password={newPassword} username={username} />}
        />
        <PasswordField
          label="Confirm new password"
          name="confirm_password"
          autoComplete="new-password"
          required
          value={confirm}
          onChange={(event) => {
            setConfirm(event.target.value);
            setServer((s) => ({ ...s, confirm: [] }));
          }}
          errors={confirmErrors}
        />
        <div className={form.actions}>
          <Button type="submit" size="lg" disabled={submitting}>
            {submitting ? "Saving…" : "Update password"}
          </Button>
          <Button href={accountUrl} variant="ghost" size="lg">
            Cancel
          </Button>
        </div>
      </form>
    </AuthShell>
  );
}
