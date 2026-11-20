import type { ReactNode } from "react";
import styles from "./AuthShell.module.css";

interface AuthShellProps {
  icon: ReactNode;
  title: string;
  subtitle?: ReactNode;
  children: ReactNode;
  footer?: ReactNode;
}

/** Centred card used by login, register and the password pages. */
export function AuthShell({ icon, title, subtitle, children, footer }: AuthShellProps) {
  return (
    <div className={`page ${styles.shell}`}>
      <div className={styles.card}>
        <div className={styles.head}>
          <div className={styles.icon} aria-hidden="true">
            {icon}
          </div>
          <h1 className={styles.title}>{title}</h1>
          {subtitle && <p className={styles.subtitle}>{subtitle}</p>}
        </div>
        {children}
      </div>
      {footer && <p className={styles.footer}>{footer}</p>}
    </div>
  );
}
