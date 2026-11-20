import { CheckCircle2, Info, MailCheck } from "lucide-react";
import { AuthShell } from "../components/layout/AuthShell";
import { Button } from "../components/ui/Button";
import styles from "./InfoPanel.module.css";

export interface InfoPanelProps {
  icon: "mail" | "success" | "info";
  title: string;
  paragraphs: string[];
  actionLabel: string;
  actionHref: string;
}

const icons = {
  mail: <MailCheck />,
  success: <CheckCircle2 />,
  info: <Info />,
};

/** Simple message pages: "check your email", "password updated". */
export function InfoPanel({ icon, title, paragraphs, actionLabel, actionHref }: InfoPanelProps) {
  return (
    <AuthShell icon={icons[icon]} title={title}>
      <div className={styles.body}>
        {paragraphs.map((paragraph) => (
          <p key={paragraph}>{paragraph}</p>
        ))}
      </div>
      {actionHref && (
        <Button href={actionHref} size="lg" block>
          {actionLabel}
        </Button>
      )}
    </AuthShell>
  );
}
