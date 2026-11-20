import { ArrowLeft, Home } from "lucide-react";
import { Button } from "../components/ui/Button";
import styles from "./ErrorPage.module.css";

export interface ErrorPageProps {
  code: string;
  title: string;
  message: string;
  homeUrl: string;
}

export function ErrorPage({ code, title, message, homeUrl }: ErrorPageProps) {
  return (
    <div className={`page ${styles.page}`}>
      <p className={styles.code} aria-hidden="true">
        {code}
      </p>
      <h1 className={styles.title}>
        <span className="visually-hidden">Error {code}: </span>
        {title}
      </h1>
      <p className={styles.message}>{message}</p>
      <div className={styles.actions}>
        <Button href={homeUrl} icon={<Home aria-hidden="true" />}>
          Go home
        </Button>
        <Button variant="secondary" icon={<ArrowLeft aria-hidden="true" />} onClick={() => window.history.back()}>
          Go back
        </Button>
      </div>
    </div>
  );
}
