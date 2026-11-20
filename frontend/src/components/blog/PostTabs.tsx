import { cx } from "../../lib/cx";
import styles from "./PostTabs.module.css";

interface PostTabsProps {
  current: "all" | "mine";
  allUrl: string;
  mineUrl: string;
}

/** "All posts / My posts" switch. Each is its own Django page, so these are links. */
export function PostTabs({ current, allUrl, mineUrl }: PostTabsProps) {
  return (
    <nav className={styles.tabs} aria-label="Post views">
      <a href={allUrl} className={cx(styles.tab, current === "all" && styles.active)} aria-current={current === "all" ? "page" : undefined}>
        All posts
      </a>
      <a href={mineUrl} className={cx(styles.tab, current === "mine" && styles.active)} aria-current={current === "mine" ? "page" : undefined}>
        My posts
      </a>
    </nav>
  );
}
