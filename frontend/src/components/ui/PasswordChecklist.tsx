import { Check, Circle } from "lucide-react";
import { cx } from "../../lib/cx";
import styles from "./PasswordChecklist.module.css";

interface Rule {
  label: string;
  passed: boolean;
}

/**
 * Mirrors Django's configured validators (MinimumLength, Numeric,
 * UserAttributeSimilarity) as hints. The server still has the final word,
 * e.g. for the common-password check.
 */
export function passwordRules(password: string, username = ""): Rule[] {
  const name = username.trim().toLowerCase();
  return [
    { label: "At least 8 characters", passed: password.length >= 8 },
    { label: "Not only numbers", passed: password.length > 0 && !/^\d+$/.test(password) },
    {
      label: "Not too similar to your username",
      passed: password.length > 0 && (name.length < 3 || !password.toLowerCase().includes(name)),
    },
  ];
}

export function PasswordChecklist({ password, username }: { password: string; username?: string }) {
  const rules = passwordRules(password, username);
  return (
    <ul className={styles.list} aria-label="Password requirements">
      {rules.map((rule) => (
        <li key={rule.label} className={cx(styles.rule, rule.passed && styles.passed)}>
          {rule.passed ? <Check aria-hidden="true" /> : <Circle aria-hidden="true" />}
          <span>{rule.label}</span>
          <span className="visually-hidden">{rule.passed ? "(met)" : "(not met yet)"}</span>
        </li>
      ))}
      <li className={styles.rule}>
        <Circle aria-hidden="true" />
        <span>Avoid common passwords</span>
      </li>
    </ul>
  );
}
