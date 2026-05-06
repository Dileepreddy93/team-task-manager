import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";

import {
  getApiFieldErrors,
  getApiGeneralErrorMessage,
} from "../api/errors";
import { useAuth } from "../auth/AuthContext";
import Button from "../components/ui/Button";
import Card from "../components/ui/Card";
import Input from "../components/ui/Input";
import Notice from "../components/ui/Notice";
import ThemeToggle from "../components/ui/ThemeToggle";

const onboardingHighlights = [
  {
    title: "Fast setup",
    copy: "Create a member account quickly and start working in the shared workspace.",
  },
  {
    title: "Clear roles",
    copy: "Admin permissions stay managed separately, keeping signup simple and secure.",
  },
  {
    title: "Clean workflow",
    copy: "Track assigned tasks, status, and deadlines in a straightforward interface.",
  },
];

function SignupPage() {
  const navigate = useNavigate();
  const { signup } = useAuth();
  const [formValues, setFormValues] = useState({ name: "", email: "", password: "" });
  const [fieldErrors, setFieldErrors] = useState({});
  const [error, setError] = useState("");
  const [isSubmitting, setIsSubmitting] = useState(false);

  function handleChange(event) {
    const { name, value } = event.target;
    setFormValues((current) => ({ ...current, [name]: value }));
    setFieldErrors((current) => ({ ...current, [name]: "" }));
  }

  async function handleSubmit(event) {
    event.preventDefault();
    setError("");
    setFieldErrors({});
    setIsSubmitting(true);

    try {
      await signup(formValues);
      navigate("/dashboard", { replace: true });
    } catch (requestError) {
      const nextFieldErrors = getApiFieldErrors(requestError);
      setFieldErrors(nextFieldErrors);
      setError(
        getApiGeneralErrorMessage(
          requestError,
          Object.keys(nextFieldErrors).length ? "" : "Unable to create your account right now."
        )
      );
    } finally {
      setIsSubmitting(false);
    }
  }

  return (
    <div className="auth-page">
      <div className="auth-shell">
        <section className="auth-showcase auth-showcase-alt">
          <div className="auth-showcase-header">
            <p className="auth-kicker">New account</p>
            <ThemeToggle compact />
          </div>
          <h1 className="auth-title">Join the workspace with a simple member setup.</h1>
          <p className="auth-description">
            Sign up once and start tracking assigned work in a clean, role-aware interface.
          </p>
          <div className="auth-feature-list">
            {onboardingHighlights.map((item) => (
              <article key={item.title} className="auth-feature-item">
                <strong>{item.title}</strong>
                <p>{item.copy}</p>
              </article>
            ))}
          </div>
        </section>
        <Card className="auth-card">
          <div className="auth-card-header">
            <p className="page-header-eyebrow">Create account</p>
            <h2 className="auth-card-title">Start as a team member</h2>
            <p className="auth-card-description">New signups are created with member access.</p>
          </div>
          <form className="auth-form" onSubmit={handleSubmit}>
            <Input
              label="Full name"
              type="text"
              name="name"
              value={formValues.name}
              onChange={handleChange}
              autoComplete="name"
              placeholder="Your full name"
              error={fieldErrors.name}
              required
            />
            <Input
              label="Email"
              type="email"
              name="email"
              value={formValues.email}
              onChange={handleChange}
              autoComplete="email"
              placeholder="you@company.com"
              error={fieldErrors.email}
              required
            />
            <Input
              label="Password"
              type="password"
              name="password"
              value={formValues.password}
              onChange={handleChange}
              autoComplete="new-password"
              placeholder="At least 8 characters"
              error={fieldErrors.password}
              minLength="8"
              required
            />
            <div className="auth-helper">
              <strong>Admin access</strong>
              <p>Admin permissions are managed separately and are not available through signup.</p>
            </div>
            {error ? (
              <Notice
                variant="error"
                title="Sign-up failed"
                description={error}
              />
            ) : null}
            <Button
              type="submit"
              fullWidth
              loading={isSubmitting}
              loadingLabel="Creating account..."
              disabled={!formValues.name || !formValues.email || !formValues.password}
            >
              Create account
            </Button>
          </form>
          <p className="auth-footer">
            Already have an account? <Link className="auth-link" to="/login">Log in</Link>
          </p>
        </Card>
      </div>
    </div>
  );
}

export default SignupPage;
