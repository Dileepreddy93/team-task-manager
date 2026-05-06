import { Navigate } from "react-router-dom";

import { useAuth } from "../auth/AuthContext";
import Card from "./ui/Card";
import LoadingState from "./ui/LoadingState";

function LoadingScreen() {
  return (
    <div className="fullscreen-shell">
      <Card className="fullscreen-card">
        <LoadingState label="Preparing workspace" />
      </Card>
    </div>
  );
}

export function ProtectedRoute({ children }) {
  const { isReady, user } = useAuth();

  if (!isReady) {
    return <LoadingScreen />;
  }

  if (!user) {
    return <Navigate to="/login" replace />;
  }

  return children;
}

export function PublicOnlyRoute({ children }) {
  const { isReady, user } = useAuth();

  if (!isReady) {
    return <LoadingScreen />;
  }

  if (user) {
    return <Navigate to="/dashboard" replace />;
  }

  return children;
}
