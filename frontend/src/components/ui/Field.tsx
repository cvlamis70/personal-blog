import { useId, useState, type InputHTMLAttributes, type ReactNode, type Ref, type TextareaHTMLAttributes } from "react";
import { AlertCircle, Eye, EyeOff } from "lucide-react";
import { cx } from "../../lib/cx";
import styles from "./Field.module.css";

interface FieldChromeProps {
  label: string;
  hint?: ReactNode;
  errors?: string[];
  /** Extra content on the right of the label row, e.g. a link or a counter. */
  aside?: ReactNode;
}

interface ShellProps extends FieldChromeProps {
  id: string;
  hintId: string;
  errorId: string;
  children: ReactNode;
}

function FieldShell({ id, label, hint, errors = [], aside, hintId, errorId, children }: ShellProps) {
  return (
    <div className={styles.field}>
      <div className={styles.labelRow}>
        <label htmlFor={id} className={styles.label}>
          {label}
        </label>
        {aside && <div className={styles.aside}>{aside}</div>}
      </div>
      {children}
      {hint && (
        <div id={hintId} className={styles.hint}>
          {hint}
        </div>
      )}
      {errors.length > 0 && (
        <ul id={errorId} className={styles.errors}>
          {errors.map((error) => (
            <li key={error}>
              <AlertCircle aria-hidden="true" />
              {error}
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}

function useFieldIds(id: string | undefined, hint: ReactNode, errors: string[]) {
  const generated = useId();
  const fieldId = id ?? generated;
  const hintId = `${fieldId}-hint`;
  const errorId = `${fieldId}-errors`;
  const describedBy = cx(Boolean(hint) && hintId, errors.length > 0 && errorId) || undefined;
  return { fieldId, hintId, errorId, describedBy };
}

type TextFieldProps = FieldChromeProps & InputHTMLAttributes<HTMLInputElement> & { name: string };

export function TextField({ label, hint, errors = [], aside, id, className, ...input }: TextFieldProps) {
  const { fieldId, hintId, errorId, describedBy } = useFieldIds(id, hint, errors);
  return (
    <FieldShell id={fieldId} label={label} hint={hint} errors={errors} aside={aside} hintId={hintId} errorId={errorId}>
      <input
        id={fieldId}
        className={cx(styles.control, className)}
        aria-invalid={errors.length > 0 || undefined}
        aria-describedby={describedBy}
        {...input}
      />
    </FieldShell>
  );
}

export function PasswordField({ label, hint, errors = [], aside, id, className, ...input }: Omit<TextFieldProps, "type">) {
  const { fieldId, hintId, errorId, describedBy } = useFieldIds(id, hint, errors);
  const [visible, setVisible] = useState(false);
  return (
    <FieldShell id={fieldId} label={label} hint={hint} errors={errors} aside={aside} hintId={hintId} errorId={errorId}>
      <div className={styles.withAction}>
        <input
          id={fieldId}
          type={visible ? "text" : "password"}
          className={cx(styles.control, className)}
          aria-invalid={errors.length > 0 || undefined}
          aria-describedby={describedBy}
          autoCapitalize="none"
          spellCheck={false}
          {...input}
        />
        <button
          type="button"
          className={styles.inlineAction}
          onClick={() => setVisible((v) => !v)}
          aria-label={visible ? "Hide password" : "Show password"}
          aria-pressed={visible}
        >
          {visible ? <EyeOff aria-hidden="true" /> : <Eye aria-hidden="true" />}
        </button>
      </div>
    </FieldShell>
  );
}

type TextAreaFieldProps = FieldChromeProps &
  TextareaHTMLAttributes<HTMLTextAreaElement> & { name: string; ref?: Ref<HTMLTextAreaElement> };

export function TextAreaField({ label, hint, errors = [], aside, id, className, ...textarea }: TextAreaFieldProps) {
  const { fieldId, hintId, errorId, describedBy } = useFieldIds(id, hint, errors);
  return (
    <FieldShell id={fieldId} label={label} hint={hint} errors={errors} aside={aside} hintId={hintId} errorId={errorId}>
      <textarea
        id={fieldId}
        className={cx(styles.control, styles.textarea, className)}
        aria-invalid={errors.length > 0 || undefined}
        aria-describedby={describedBy}
        {...textarea}
      />
    </FieldShell>
  );
}

/** Errors that don't belong to one field (e.g. a Django form's non_field_errors). */
export function FormErrors({ errors, children }: { errors: string[]; children?: ReactNode }) {
  if (errors.length === 0) return null;
  return (
    <div className={styles.formErrors} role="alert">
      <AlertCircle aria-hidden="true" />
      <div className={styles.formErrorsBody}>
        <ul>
          {errors.map((error) => (
            <li key={error}>{error}</li>
          ))}
        </ul>
        {children}
      </div>
    </div>
  );
}
