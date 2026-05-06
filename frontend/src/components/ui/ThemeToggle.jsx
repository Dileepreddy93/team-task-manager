import { useTheme } from "../../theme/ThemeContext";

function ThemeToggle({ compact = false, className = "" }) {
  const { isDarkTheme, toggleTheme } = useTheme();

  const classes = [
    "theme-toggle",
    compact ? "theme-toggle-compact" : "",
    className,
  ]
    .filter(Boolean)
    .join(" ");

  return (
    <button type="button" className={classes} onClick={toggleTheme}>
      <span className="theme-toggle-track" aria-hidden="true">
        <span className="theme-toggle-thumb" />
      </span>
      <span className="theme-toggle-copy">
        <span className="theme-toggle-label">Theme</span>
        <strong>{isDarkTheme ? "Dark" : "Light"} mode</strong>
      </span>
    </button>
  );
}

export default ThemeToggle;