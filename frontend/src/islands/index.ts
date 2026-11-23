/**
 * Registry of React islands, and the contract between each Django template
 * and its component: every reader below says which data-* attributes and
 * child elements the template must render.
 */
import { FlashMessages } from "../components/layout/FlashMessages";
import { Navbar } from "../components/layout/Navbar";
import { parseCount, readComments, toPostSummary } from "../components/blog/types";
import { csrf, errorsFor, fieldValue, flag, records, str, text, texts } from "../lib/dom";
import { island, type Island } from "../lib/island";
import { claimMessages, unclaimedMessages } from "../lib/messages";
import { Account } from "./Account";
import { ChangePasswordForm } from "./ChangePasswordForm";
import { ChooseUsername } from "./ChooseUsername";
import { ErrorPage } from "./ErrorPage";
import { Home } from "./Home";
import { InfoPanel, type InfoPanelProps } from "./InfoPanel";
import { LoginForm } from "./LoginForm";
import { MyPosts } from "./MyPosts";
import { PostDetail } from "./PostDetail";
import { PostForm } from "./PostForm";
import { PostList } from "./PostList";
import { RegisterForm } from "./RegisterForm";
import { ResetPasswordConfirm } from "./ResetPasswordConfirm";
import { ResetPasswordRequest } from "./ResetPasswordRequest";

const postUrls = (el: HTMLElement) => ({
  all: str(el, "postsUrl"),
  mine: str(el, "myPostsUrl"),
  create: str(el, "createUrl"),
});

export const islands: Record<string, Island> = {
  // base.html
  Navbar: island(Navbar, (el) => ({
    authenticated: flag(el, "authenticated"),
    superuser: flag(el, "superuser"),
    staff: flag(el, "staff"),
    username: str(el, "username"),
    path: str(el, "path", window.location.pathname),
    urls: {
      home: str(el, "homeUrl", "/"),
      login: str(el, "loginUrl"),
      register: str(el, "registerUrl"),
      posts: str(el, "postsUrl"),
      createPost: str(el, "createPostUrl"),
      account: str(el, "accountUrl"),
      logout: str(el, "logoutUrl"),
      admin: str(el, "adminUrl"),
    },
  })),

  // Mounted last (main.tsx): shows only the messages no form claimed.
  FlashMessages: island(FlashMessages, () => ({ messages: unclaimedMessages() })),

  // users/index.html
  Home: island(Home, (el) => ({
    authenticated: flag(el, "authenticated"),
    regularUser: flag(el, "regularUser"),
    username: str(el, "username"),
    urls: {
      posts: str(el, "postsUrl"),
      createPost: str(el, "createPostUrl"),
      register: str(el, "registerUrl"),
      login: str(el, "loginUrl"),
      account: str(el, "accountUrl"),
      admin: str(el, "adminUrl"),
    },
  })),

  // users/login.html
  LoginForm: island(LoginForm, (el) => ({
    action: str(el, "action"),
    csrf: csrf(el),
    resetUrl: str(el, "resetUrl"),
    registerUrl: str(el, "registerUrl"),
    resendUrl: str(el, "resendUrl"),
    googleUrl: el.dataset.googleUrl ?? null,
    // messages from users.views.login and users/adapters.py (Google sign-in refused)
    unconfirmed: claimMessages((m) => m.text === "Please confirm your email address before logging in.").length > 0,
    serverErrors: claimMessages(
      (m) =>
        m.text === "Invalid credentials" ||
        m.text.startsWith("An account with this email already exists") ||
        m.text === "Admin accounts must log in with their username and password.",
    ),
  })),

  // users/register.html
  RegisterForm: island(RegisterForm, (el) => ({
    action: str(el, "action"),
    csrf: csrf(el),
    loginUrl: str(el, "loginUrl"),
    googleUrl: el.dataset.googleUrl ?? null,
    // messages from users.views.register; the rest are Django password validator messages.
    // "An account with that username does not exist" comes from the login view and stays a toast.
    serverErrors: {
      form: claimMessages((m) => m.text.startsWith("We couldn't send the confirmation email")),
      username: claimMessages((m) => m.text === "Username already exists" || m.text.startsWith("This username isn't allowed")),
      email: claimMessages((m) => m.text === "Invalid email" || m.text === "Email already exists"),
      password: claimMessages((m) => m.text !== "An account with that username does not exist"),
    },
  })),

  // users/account.html
  Account: island(Account, (el) => ({
    username: str(el, "username"),
    email: str(el, "email"),
    regularUser: flag(el, "regularUser"),
    superuser: flag(el, "superuser"),
    // older markup without the attribute: assume a password exists
    hasPassword: el.dataset.hasPassword === undefined || flag(el, "hasPassword"),
    emailVerified: flag(el, "emailVerified"),
    googleConnected: flag(el, "googleConnected"),
    csrf: csrf(el),
    urls: {
      changePassword: str(el, "changePasswordUrl"),
      myPosts: str(el, "myPostsUrl"),
      createPost: str(el, "createPostUrl"),
      logout: str(el, "logoutUrl"),
      admin: str(el, "adminUrl"),
      verifyEmail: str(el, "verifyEmailUrl"),
      deleteAccount: str(el, "deleteAccountUrl"),
      googleConnect: el.dataset.googleConnectUrl ?? null,
    },
  })),

  // users/change-password.html
  ChangePasswordForm: island(ChangePasswordForm, (el) => ({
    action: str(el, "action"),
    csrf: csrf(el),
    username: str(el, "username"),
    accountUrl: str(el, "accountUrl"),
    // messages from users.views.change_password. A successful change redirects to
    // the account page, so every message that lands here is a failure; anything
    // not matched below is a Django password validator message.
    serverErrors: {
      old: claimMessages((m) => m.text === "Old password is incorrect"),
      confirm: claimMessages((m) => m.text === "Passwords do not match"),
      new: claimMessages(() => true),
    },
  })),

  // socialaccount/signup.html (Google sign-up, username taken)
  ChooseUsername: island(ChooseUsername, (el) => ({
    action: str(el, "action"),
    csrf: csrf(el),
    email: str(el, "email"),
    username: fieldValue(el, "username"),
    suggestionProblem: str(el, "suggestionProblem"),
    usernameErrors: errorsFor(el, "username"),
    formErrors: errorsFor(el, "__all__"),
    next: fieldValue(el, "next"),
    cancelUrl: str(el, "cancelUrl"),
  })),

  // users/reset_password.html, users/resend_confirmation.html
  ResetPasswordRequest: island(ResetPasswordRequest, (el) => ({
    title: el.dataset.title,
    subtitle: el.dataset.subtitle,
    submitLabel: el.dataset.submitLabel,
    action: str(el, "action"),
    csrf: csrf(el),
    loginUrl: str(el, "loginUrl"),
    email: fieldValue(el, "email"),
    emailErrors: errorsFor(el, "email"),
    formErrors: errorsFor(el, "__all__"),
  })),

  // users/password_reset_confirm.html
  ResetPasswordConfirm: island(ResetPasswordConfirm, (el) => ({
    validLink: flag(el, "validlink"),
    action: str(el, "action"),
    csrf: csrf(el),
    requestUrl: str(el, "requestUrl"),
    password1Errors: errorsFor(el, "new_password1"),
    password2Errors: errorsFor(el, "new_password2"),
    formErrors: errorsFor(el, "__all__"),
  })),

  // users/reset_password_done.html, users/password_reset_complete.html, socialaccount/*.html
  InfoPanel: island(InfoPanel, (el) => ({
    icon: (str(el, "icon", "info") as InfoPanelProps["icon"]),
    title: str(el, "title") || text(el, "h1"),
    paragraphs: texts(el, "p"),
    actionLabel: str(el, "actionLabel"),
    actionHref: str(el, "actionHref"),
    formAction: str(el, "formAction"),
    csrf: csrf(el),
    secondaryLabel: str(el, "secondaryLabel"),
    secondaryHref: str(el, "secondaryHref"),
  })),

  // blog/posts.html
  PostList: island(PostList, (el) => ({
    posts: records(el, "[data-post]").map(toPostSummary),
    currentUser: str(el, "currentUser"),
    urls: postUrls(el),
  })),

  // blog/my-posts.html
  MyPosts: island(MyPosts, (el) => ({
    posts: records(el, "[data-post]").map(toPostSummary),
    urls: postUrls(el),
  })),

  // blog/post.html
  PostDetail: island(PostDetail, (el) => {
    // blog.views.toggle_like_post's messages: the heart already shows it, so no toast
    claimMessages((m) => m.text === "You liked the post!" || m.text === "You unliked the post!");
    return {
      title: str(el, "title"),
      // read from the element so line breaks in the post survive
      content: el.querySelector("[data-content]")?.textContent ?? "",
      creator: str(el, "creator"),
      currentUser: str(el, "currentUser"),
      createdAt: str(el, "createdAt"),
      isOwner: flag(el, "isOwner"),
      csrf: csrf(el),
      liked: flag(el, "liked"),
      likeCount: parseCount(el.dataset.likeCount),
      comments: readComments(el),
      commentMaxLength: parseCount(el.dataset.commentMaxLength) || 1000,
      // blog.views.add_comment, after a rejected comment: shown under the comment box
      commentErrors: claimMessages((m) => m.text.startsWith("Your comment must be between")),
      // blog.views.edit_comment, after a rejected edit: shown in that comment's editor
      editCommentErrors: claimMessages((m) => m.text.startsWith("Your edited comment must be between")),
      urls: {
        back: str(el, "backUrl"),
        edit: str(el, "editUrl"),
        delete: str(el, "deleteUrl"),
        like: str(el, "likeUrl"),
        comment: str(el, "commentUrl"),
      },
    };
  }),

  // blog/create-post.html, blog/edit-post.html
  PostForm: island(PostForm, (el) => ({
    mode: str(el, "mode") === "edit" ? ("edit" as const) : ("create" as const),
    action: str(el, "action"),
    csrf: csrf(el),
    initialTitle: fieldValue(el, "title"),
    initialContent: fieldValue(el, "content"),
    cancelUrl: str(el, "cancelUrl"),
  })),

  // errors/*.html
  ErrorPage: island(ErrorPage, (el) => ({
    code: str(el, "code"),
    title: str(el, "title"),
    message: str(el, "message") || text(el, "p"),
    homeUrl: str(el, "homeUrl", "/"),
  })),
};
