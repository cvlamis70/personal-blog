import { AlertTriangle, CheckCircle2, Info, MailCheck } from "lucide-react";
import { AuthShell } from "../components/layout/AuthShell";
import { Button } from "../components/ui/Button";
import { CsrfInput } from "../components/ui/CsrfInput";
import { GoogleLogo } from "../components/ui/GoogleButton";
import styles from "./InfoPanel.module.css";

export interface InfoPanelProps {
  icon: "mail" | "success" | "info" | "error" | "google";
  title: string;
  paragraphs: string[];
  actionLabel: string;
  /** The main action as a link... */
  actionHref: string;
  /** ...or as a POST form to this URL (with the page's CSRF token). */
  formAction: string;
  csrf: string;
  secondaryLabel: string;
  secondaryHref: string;
}

const icons = {
  mail: <MailCheck />,
  success: <CheckCircle2 />,
  info: <Info />,
  error: <AlertTriangle />,
  google: <GoogleLogo />,
};

/** Simple message pages: "check your email", "password updated", Google sign-in results. */
export function InfoPanel({
  icon,
  title,
  paragraphs,
  actionLabel,
  actionHref,
  formAction,
  csrf,
  secondaryLabel,
  secondaryHref,
}: InfoPanelProps) {
  return (
    <AuthShell icon={icons[icon] ?? icons.info} title={title}>
      <div className={styles.body}>
        {paragraphs.map((paragraph) => (
          <p key={paragraph}>{paragraph}</p>
        ))}
      </div>
      {formAction ? (
        <form method="POST" action={formAction}>
          <CsrfInput token={csrf} />
          <Button type="submit" size="lg" block>
            {actionLabel}
          </Button>
        </form>
      ) : (
        actionHref && (
          <Button href={actionHref} size="lg" block>
            {actionLabel}
          </Button>
        )
      )}
      {secondaryHref && (
        <Button href={secondaryHref} variant="ghost" size="lg" block>
          {secondaryLabel}
        </Button>
      )}
    </AuthShell>
  );
}
