import { ChevronRight, KeyRound, LogOut, NotebookPen, PenLine, Shield } from "lucide-react";
import type { ReactNode } from "react";
import { Avatar } from "../components/ui/Avatar";
import { Card } from "../components/ui/Card";
import styles from "./Account.module.css";

export interface AccountProps {
  username: string;
  email: string;
  regularUser: boolean;
  superuser: boolean;
  urls: {
    changePassword: string;
    myPosts: string;
    createPost: string;
    logout: string;
    admin: string;
  };
}

function ActionRow({ href, icon, label, description }: { href: string; icon: ReactNode; label: string; description: string }) {
  return (
    <a href={href} className={styles.row}>
      <span className={styles.rowIcon} aria-hidden="true">
        {icon}
      </span>
      <span className={styles.rowText}>
        <span className={styles.rowLabel}>{label}</span>
        <span className={styles.rowDescription}>{description}</span>
      </span>
      <ChevronRight className={styles.chevron} aria-hidden="true" />
    </a>
  );
}

export function Account({ username, email, regularUser, superuser, urls }: AccountProps) {
  return (
    <div className={`page ${styles.page}`}>
      <Card padding="lg" className={styles.profile}>
        <Avatar name={username} size="lg" />
        <div className={styles.identity}>
          <p className={styles.eyebrow}>Your account</p>
          <h1 className={styles.name}>Welcome, {username}</h1>
        </div>
        <dl className={styles.details}>
          <div>
            <dt>Username</dt>
            <dd>{username}</dd>
          </div>
          <div>
            <dt>Email</dt>
            <dd>{email || "Not set"}</dd>
          </div>
        </dl>
      </Card>

      <Card padding="md" className={styles.actions} aria-label="Account actions">
        {regularUser && (
          <>
            <ActionRow href={urls.myPosts} icon={<NotebookPen />} label="My posts" description="Edit or delete what you've written" />
            <ActionRow href={urls.createPost} icon={<PenLine />} label="Write a post" description="Share something new" />
          </>
        )}
        {superuser && <ActionRow href={urls.admin} icon={<Shield />} label="Admin" description="Manage users and posts" />}
        <ActionRow href={urls.changePassword} icon={<KeyRound />} label="Change password" description="Update your login password" />
        <ActionRow href={urls.logout} icon={<LogOut />} label="Log out" description="End your session on this device" />
      </Card>
    </div>
  );
}
