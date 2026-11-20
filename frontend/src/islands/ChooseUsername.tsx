import { useState } from "react";
import { AuthShell } from "../components/layout/AuthShell";
import { Button } from "../components/ui/Button";
import { CsrfInput } from "../components/ui/CsrfInput";
import { FormErrors, TextField } from "../components/ui/Field";
import { GoogleLogo } from "../components/ui/GoogleButton";
import form from "../components/ui/Form.module.css";

export interface ChooseUsernameProps {
  action: string;
  csrf: string;
  /** The Google address; can't be changed here. */
  email: string;
  /** Suggested username (on first load) or the last one tried. */
  username: string;
  /** Why the suggestion couldn't be used: taken, or reserved ("admin"). */
  suggestionProblem: string;
  usernameErrors: string[];
  formErrors: string[];
  /** allauth's hidden "next" field, if any. */
  next: string;
  cancelUrl: string;
}

/** First Google sign-in when the username made from the email is already taken. */
export function ChooseUsername({
  action,
  csrf,
  email,
  username,
  suggestionProblem,
  usernameErrors,
  formErrors,
  next,
  cancelUrl,
}: ChooseUsernameProps) {
  const [submitting, setSubmitting] = useState(false);
  const [edited, setEdited] = useState(false);
  // first visit (nothing posted yet): explain why the suggestion can't be used
  const firstVisit = usernameErrors.length === 0 && formErrors.length === 0;
  const serverErrors = firstVisit ? (suggestionProblem ? [suggestionProblem] : []) : usernameErrors;
  const shownErrors = edited ? [] : serverErrors;
  return (
    <AuthShell
      icon={<GoogleLogo />}
      title="Choose a username"
      subtitle={
        <>
          You're signing up with Google as <strong>{email}</strong>. Pick a username for your blog account.
        </>
      }
      footer={<a href={cancelUrl}>Cancel</a>}
    >
      <form method="POST" action={action} className={form.form} onSubmit={() => setSubmitting(true)}>
        <CsrfInput token={csrf} />
        {next && <input type="hidden" name="next" value={next} />}
        <FormErrors errors={formErrors} />
        <TextField
          label="Username"
          name="username"
          autoComplete="username"
          autoCapitalize="none"
          spellCheck={false}
          required
          autoFocus
          maxLength={150}
          defaultValue={username}
          onChange={() => setEdited(true)}
          errors={shownErrors}
          hint="Letters, digits and @ . + - _ only."
        />
        <Button type="submit" size="lg" block disabled={submitting}>
          {submitting ? "Creating account…" : "Create account"}
        </Button>
      </form>
    </AuthShell>
  );
}
