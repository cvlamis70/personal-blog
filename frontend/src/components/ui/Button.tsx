import type { AnchorHTMLAttributes, ButtonHTMLAttributes, ReactNode, Ref } from "react";
import { cx } from "../../lib/cx";
import styles from "./Button.module.css";

type Variant = "primary" | "secondary" | "ghost" | "danger";
type Size = "sm" | "md" | "lg";

interface CommonProps {
  variant?: Variant;
  size?: Size;
  /** Icon shown before the label. */
  icon?: ReactNode;
  /** Stretch to the full width of the container. */
  block?: boolean;
  children?: ReactNode;
}

// React 19 passes `ref` as an ordinary prop, so it reaches the <button> through `rest`
export type ButtonAsButton = CommonProps &
  ButtonHTMLAttributes<HTMLButtonElement> & { href?: undefined; ref?: Ref<HTMLButtonElement> };
export type ButtonAsLink = CommonProps & AnchorHTMLAttributes<HTMLAnchorElement> & { href: string };

/** A button, or a link styled as a button when `href` is given. */
export function Button(props: ButtonAsButton | ButtonAsLink) {
  const { variant = "primary", size = "md", icon, block, children, className, ...rest } = props;
  const classes = cx(
    styles.button,
    styles[variant],
    styles[size],
    block && styles.block,
    children === undefined && styles.iconOnly,
    className,
  );
  const content = (
    <>
      {icon}
      {children !== undefined && <span>{children}</span>}
    </>
  );

  if (typeof rest.href === "string") {
    return (
      <a className={classes} {...(rest as AnchorHTMLAttributes<HTMLAnchorElement>)}>
        {content}
      </a>
    );
  }
  return (
    <button type="button" className={classes} {...(rest as ButtonHTMLAttributes<HTMLButtonElement>)}>
      {content}
    </button>
  );
}
