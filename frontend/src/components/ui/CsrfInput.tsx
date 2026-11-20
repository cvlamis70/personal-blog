/** Re-renders the token Django put in `{% csrf_token %}` inside a React form. */
export function CsrfInput({ token }: { token: string }) {
  return <input type="hidden" name="csrfmiddlewaretoken" value={token} />;
}
