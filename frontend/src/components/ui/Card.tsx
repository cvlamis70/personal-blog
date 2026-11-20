import type { HTMLAttributes, ReactNode } from "react";
import { cx } from "../../lib/cx";
import styles from "./Card.module.css";

interface CardProps extends HTMLAttributes<HTMLElement> {
  as?: "section" | "article" | "div";
  padding?: "md" | "lg";
  children: ReactNode;
}

export function Card({ as: Tag = "section", padding = "md", className, children, ...rest }: CardProps) {
  return (
    <Tag className={cx(styles.card, styles[padding], className)} {...rest}>
      {children}
    </Tag>
  );
}
