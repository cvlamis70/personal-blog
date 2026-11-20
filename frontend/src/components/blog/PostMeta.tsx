import { formatDate, formatDateTime } from "../../lib/format";
import { Avatar } from "../ui/Avatar";
import styles from "./PostMeta.module.css";

interface PostMetaProps {
  creator: string;
  createdAt: string;
  /** Extra item after the date, e.g. "3 min read". */
  extra?: string;
  size?: "sm" | "md";
}

export function PostMeta({ creator, createdAt, extra, size = "sm" }: PostMetaProps) {
  return (
    <div className={styles.meta}>
      <Avatar name={creator} size={size} />
      <span className={styles.author}>{creator}</span>
      <span className={styles.dot} aria-hidden="true">
        ·
      </span>
      <time dateTime={createdAt} title={formatDateTime(createdAt)}>
        {formatDate(createdAt)}
      </time>
      {extra && (
        <>
          <span className={styles.dot} aria-hidden="true">
            ·
          </span>
          <span>{extra}</span>
        </>
      )}
    </div>
  );
}
