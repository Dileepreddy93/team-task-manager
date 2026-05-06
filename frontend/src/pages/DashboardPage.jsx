import { useEffect, useState } from "react";

import { fetchDashboard, fetchTasks } from "../api/services";
import { useAuth } from "../auth/AuthContext";
import Card from "../components/ui/Card";
import EmptyState from "../components/ui/EmptyState";
import LoadingState from "../components/ui/LoadingState";
import Notice from "../components/ui/Notice";
import PageHeader from "../components/ui/PageHeader";
import StatusBadge from "../components/ui/StatusBadge";
import Table from "../components/ui/Table";
import { formatDate } from "../utils/formatters";

function DashboardPage() {
  const { user, isAdmin } = useAuth();
  const [summary, setSummary] = useState(null);
  const [tasks, setTasks] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    let isCancelled = false;

    async function loadDashboard() {
      setLoading(true);
      setError("");

      try {
        const [summaryData, taskData] = await Promise.all([fetchDashboard(), fetchTasks()]);
        if (isCancelled) {
          return;
        }

        setSummary(summaryData);
        setTasks(taskData.slice(0, 5));
      } catch {
        if (!isCancelled) {
          setError("Unable to load dashboard data.");
        }
      } finally {
        if (!isCancelled) {
          setLoading(false);
        }
      }
    }

    loadDashboard();

    return () => {
      isCancelled = true;
    };
  }, []);

  if (loading) {
    return (
      <LoadingState
        label="Loading dashboard"
        description="Fetching summary metrics and recent task activity."
        variant="page"
      />
    );
  }

  return (
    <div className="page-stack">
      <PageHeader
        eyebrow="Overview"
        title="Dashboard"
        description={
          isAdmin
            ? "Track delivery across all projects and keep work moving."
            : `Welcome back, ${user?.name}. Review your assigned work and upcoming deadlines.`
        }
      />
      {error ? (
        <Notice
          variant="error"
          title="Unable to load dashboard"
          description={error}
        />
      ) : null}
      <div className="stats-grid">
        <Card className="stat-card">
          <span className="stat-label">Total tasks</span>
          <strong>{summary?.total_tasks ?? 0}</strong>
        </Card>
        <Card className="stat-card">
          <span className="stat-label">Completed</span>
          <strong>{summary?.completed_tasks ?? 0}</strong>
        </Card>
        <Card className="stat-card">
          <span className="stat-label">Overdue</span>
          <strong>{summary?.overdue_tasks ?? 0}</strong>
        </Card>
      </div>
      <Card title="Recent tasks" description="Latest tasks visible in your workspace.">
        {tasks.length > 0 ? (
          <Table
            columns={[
              { key: "task", label: "Task" },
              { key: "project", label: "Project" },
              { key: "status", label: "Status" },
              { key: "dueDate", label: "Due date" },
            ]}
          >
            {tasks.map((task) => (
              <tr key={task.id}>
                <td>{task.title}</td>
                <td>{task.project_details.name}</td>
                <td>
                  <StatusBadge status={task.status} />
                </td>
                <td>{formatDate(task.due_date)}</td>
              </tr>
            ))}
          </Table>
        ) : (
          <EmptyState
            title="No tasks yet"
            description="Recent task activity will appear here when work is assigned."
          />
        )}
      </Card>
    </div>
  );
}

export default DashboardPage;
