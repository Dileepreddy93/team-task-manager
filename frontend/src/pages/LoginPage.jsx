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

const productHighlights = [
  {
    title: "Focused dashboard",
    copy: "See tasks, deadlines, and progress without unnecessary visual noise.",
  },
  {
    title: "Role-based access",
    copy: "Admins manage delivery while members stay focused on their own assigned work.",
  },
  {
    title: "Simple daily workflow",
    copy: "Projects, assignments, and status updates stay easy to scan and update.",
  },
];

const demoAccounts = [
  {
    label: "Admin",
    email: "admin@teamtask.local",
    password: "AdminPass123!",
  },
  {
    label: "Member",
    email: "member@teamtask.local",
    password: "MemberPass123!",
  },
];

function LoginPage() {
  const navigate = useNavigate();
  const { login } = useAuth();
  const [formValues, setFormValues] = useState({ email: "", password: "" });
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
      await login(formValues);
      navigate("/dashboard", { replace: true });
    } catch (requestError) {
      const nextFieldErrors = getApiFieldErrors(requestError);
      setFieldErrors(nextFieldErrors);
      setError(
        getApiGeneralErrorMessage(
          requestError,
          Object.keys(nextFieldErrors).length ? "" : "Unable to sign in with those credentials."
        )
      );
    } finally {
      setIsSubmitting(false);
    }
  }

  return (
    <div className="auth-page">
      <div className="auth-shell">
        <section className="auth-showcase">
          <div className="auth-showcase-header">
            <p className="auth-kicker">Team Task Manager</p>
            <ThemeToggle compact />
          </div>
          <h1 className="auth-title">Clarity for projects, tasks, and delivery.</h1>
          <p className="auth-description">
            A simple workspace to organize work, assign owners, and keep the team aligned.
          </p>
          <div className="auth-feature-list">
            {productHighlights.map((item) => (
              <article key={item.title} className="auth-feature-item">
                <strong>{item.title}</strong>
                <p>{item.copy}</p>
              </article>
            ))}
          </div>
        </section>
        <Card className="auth-card">
          <div className="auth-card-header">
            <p className="page-header-eyebrow">Welcome back</p>
            <h2 className="auth-card-title">Log in</h2>
            <p className="auth-card-description">Access projects, tasks, and team progress.</p>
          </div>
          <form className="auth-form" onSubmit={handleSubmit}>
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
              autoComplete="current-password"
              placeholder="Enter your password"
              error={fieldErrors.password}
              required
            />
            {error ? (
              <Notice
                variant="error"
                title="Sign-in failed"
                description={error}
              />
            ) : null}
            <Button
              type="submit"
              fullWidth
              loading={isSubmitting}
              loadingLabel="Signing in..."
              disabled={!formValues.email || !formValues.password}
            >
              Log in
            </Button>
          </form>
          <div className="auth-demo">
            <p className="auth-demo-title">Demo accounts</p>
            {demoAccounts.map((account) => (
              <div key={account.label} className="auth-demo-row">
                <div className="auth-demo-copy">
                  <p className="auth-demo-label">{account.label}</p>
                  <p className="auth-demo-value">{account.email}</p>
                </div>
                <span className="auth-demo-value">{account.password}</span>
              </div>
            ))}
          </div>
          <p className="auth-footer">
            Need an account? <Link className="auth-link" to="/signup">Create one</Link>
          </p>
        </Card>
      </div>
    </div>
  );
}

export default LoginPage;
