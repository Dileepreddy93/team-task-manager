import { useEffect, useMemo, useState } from "react";

import {
  getApiErrorMessage,
  getApiFieldErrors,
  getApiGeneralErrorMessage,
} from "../api/errors";
import { createTask, fetchProjects, fetchTasks, updateTask } from "../api/services";
import { useAuth } from "../auth/AuthContext";
import Button from "../components/ui/Button";
import Card from "../components/ui/Card";
import EmptyState from "../components/ui/EmptyState";
import Input from "../components/ui/Input";
import LoadingState from "../components/ui/LoadingState";
import Modal from "../components/ui/Modal";
import Notice from "../components/ui/Notice";
import PageHeader from "../components/ui/PageHeader";
import StatusBadge from "../components/ui/StatusBadge";
import Table from "../components/ui/Table";
import { formatDate, formatStatusLabel } from "../utils/formatters";

function createInitialTaskForm() {
  return {
  title: "",
  description: "",
  project: "",
  assignedTo: "",
  status: "PENDING",
  dueDate: "",
  };
}

const statusOptions = ["PENDING", "IN_PROGRESS", "DONE"];

function TasksPage() {
  const { user, isAdmin } = useAuth();
  const [projects, setProjects] = useState([]);
  const [tasks, setTasks] = useState([]);
  const [filters, setFilters] = useState({ status: "", search: "" });
  const [taskForm, setTaskForm] = useState(createInitialTaskForm);
  const [formErrors, setFormErrors] = useState({});
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [updatingTaskId, setUpdatingTaskId] = useState(null);
  const [isCreateOpen, setIsCreateOpen] = useState(false);
  const [error, setError] = useState("");
  const [successMessage, setSuccessMessage] = useState("");

  const selectedProjectMembers = useMemo(() => {
    const selectedProject = projects.find((project) => project.id === Number(taskForm.project));
    return selectedProject?.members ?? [];
  }, [projects, taskForm.project]);

  useEffect(() => {
    if (
      taskForm.assignedTo &&
      !selectedProjectMembers.some((member) => member.id === Number(taskForm.assignedTo))
    ) {
      setTaskForm((current) => ({ ...current, assignedTo: "" }));
    }
  }, [selectedProjectMembers, taskForm.assignedTo]);

  async function loadData(nextFilters = filters) {
    setLoading(true);
    setError("");

    try {
      const [taskData, projectData] = await Promise.all([
        fetchTasks({
          status: nextFilters.status || undefined,
          search: nextFilters.search || undefined,
        }),
        fetchProjects(),
      ]);

      setTasks(taskData);
      setProjects(projectData);
    } catch (requestError) {
      setError(getApiErrorMessage(requestError, "Unable to load tasks right now."));
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    loadData();
  }, []);

  function handleFilterChange(event) {
    const { name, value } = event.target;
    setFilters((current) => ({ ...current, [name]: value }));
  }

  function handleTaskFieldChange(event) {
    const { name, value } = event.target;
    setTaskForm((current) => ({ ...current, [name]: value }));
    const errorKey = name === "assignedTo" ? "assigned_to" : name === "dueDate" ? "due_date" : name;
    setFormErrors((current) => ({ ...current, [errorKey]: "" }));
  }

  async function handleFilterSubmit(event) {
    event.preventDefault();
    await loadData(filters);
  }

  async function handleTaskCreate(event) {
    event.preventDefault();
    setSaving(true);
    setError("");
    setSuccessMessage("");
    setFormErrors({});

    try {
      await createTask({
        title: taskForm.title,
        description: taskForm.description,
        project: Number(taskForm.project),
        assigned_to: Number(taskForm.assignedTo),
        status: taskForm.status,
        due_date: taskForm.dueDate,
      });
      setTaskForm(createInitialTaskForm());
      setIsCreateOpen(false);
      await loadData();
      setSuccessMessage("Task created successfully.");
    } catch (requestError) {
      const nextFieldErrors = getApiFieldErrors(requestError);
      setFormErrors(nextFieldErrors);
      setError(
        getApiGeneralErrorMessage(
          requestError,
          Object.keys(nextFieldErrors).length ? "" : "Unable to create task."
        )
      );
    } finally {
      setSaving(false);
    }
  }

  async function handleStatusChange(taskId, statusValue) {
    setUpdatingTaskId(taskId);
    setError("");
    setSuccessMessage("");

    try {
      await updateTask(taskId, { status: statusValue });
      await loadData();
      setSuccessMessage("Task status updated.");
    } catch (requestError) {
      setError(getApiErrorMessage(requestError, "Unable to update task status."));
    } finally {
      setUpdatingTaskId(null);
    }
  }

  function openCreateModal() {
    setError("");
    setSuccessMessage("");
    setFormErrors({});
    setTaskForm(createInitialTaskForm());
    setIsCreateOpen(true);
  }

  function closeCreateModal() {
    if (saving) {
      return;
    }

    setFormErrors({});
    setIsCreateOpen(false);
  }

  const canCreateTask = Boolean(
    taskForm.title.trim() && taskForm.project && taskForm.assignedTo && taskForm.dueDate
  );

  return (
    <div className="page-stack">
      <PageHeader
        eyebrow="Tasks"
        title="Tasks"
        description="Track work, update status, and review due dates in one place."
        actions={isAdmin ? <Button onClick={openCreateModal}>Create task</Button> : null}
      />
      {successMessage ? (
        <Notice variant="success" title="Updated" description={successMessage} />
      ) : null}
      {error ? <Notice variant="error" title="Unable to continue" description={error} /> : null}
      {!isAdmin ? (
        <Notice
          variant="info"
          title="Member access"
          description="You can update the status of your assigned tasks only. Creating and assigning work remains admin-only."
        />
      ) : null}
      <Card title="Filters" description="Search tasks or narrow the list by status.">
        <form className="filters-grid" onSubmit={handleFilterSubmit}>
          <Input
            label="Search"
            type="text"
            name="search"
            value={filters.search}
            onChange={handleFilterChange}
            placeholder="Search title or project"
          />
          <Input
            as="select"
            label="Status"
            name="status"
            value={filters.status}
            onChange={handleFilterChange}
          >
            <option value="">All statuses</option>
            {statusOptions.map((statusOption) => (
              <option key={statusOption} value={statusOption}>
                {formatStatusLabel(statusOption)}
              </option>
            ))}
          </Input>
          <div className="filter-actions">
            <Button type="submit">Apply filters</Button>
            <Button
              type="button"
              variant="secondary"
              onClick={() => {
                const clearedFilters = { status: "", search: "" };
                setFilters(clearedFilters);
                loadData(clearedFilters);
              }}
            >
              Clear
            </Button>
          </div>
        </form>
      </Card>
      {loading ? (
        <LoadingState
          label="Loading tasks"
          description="Preparing tasks, projects, and filter options."
          variant="page"
        />
      ) : null}
      {!loading ? (
        tasks.length > 0 ? (
          <Card title="Task list" description="Tasks visible to your account.">
            <Table
              columns={[
                { key: "task", label: "Task" },
                { key: "project", label: "Project" },
                { key: "assignee", label: "Assigned to" },
                { key: "dueDate", label: "Due date" },
                { key: "status", label: "Status" },
              ]}
            >
              {tasks.map((task) => {
                const canUpdate = isAdmin || user?.id === task.assigned_to;
                return (
                  <tr key={task.id}>
                    <td>
                      <div className="table-primary">{task.title}</div>
                      <p className="ui-table-cell-subtext">
                        {task.description || "No description provided."}
                      </p>
                    </td>
                    <td>{task.project_details.name}</td>
                    <td>{task.assigned_to_details.name}</td>
                    <td>{formatDate(task.due_date)}</td>
                    <td>
                      {canUpdate ? (
                        <select
                          className="ui-input status-select"
                          value={task.status}
                          disabled={updatingTaskId === task.id}
                          onChange={(event) => handleStatusChange(task.id, event.target.value)}
                        >
                          {statusOptions.map((statusOption) => (
                            <option key={statusOption} value={statusOption}>
                              {formatStatusLabel(statusOption)}
                            </option>
                          ))}
                        </select>
                      ) : (
                        <StatusBadge status={task.status} />
                      )}
                    </td>
                  </tr>
                );
              })}
            </Table>
          </Card>
        ) : (
          <Card>
            <EmptyState
              title={filters.search || filters.status ? "No matching tasks" : "No tasks yet"}
              description={
                filters.search || filters.status
                  ? "Try adjusting or clearing your filters to see more results."
                  : isAdmin
                    ? "Create a task to start assigning work to your team."
                    : "Tasks assigned to you will appear here."
              }
              action={
                filters.search || filters.status ? (
                  <Button
                    variant="secondary"
                    onClick={() => {
                      const clearedFilters = { status: "", search: "" };
                      setFilters(clearedFilters);
                      loadData(clearedFilters);
                    }}
                  >
                    Clear filters
                  </Button>
                ) : isAdmin ? (
                  <Button onClick={openCreateModal}>Create task</Button>
                ) : null
              }
            />
          </Card>
        )
      ) : null}
      <Modal
        open={isCreateOpen}
        title="Create task"
        description="Assign new work to a member of the selected project."
        onClose={closeCreateModal}
      >
        <form className="form-stack" onSubmit={handleTaskCreate}>
          <div className="form-grid form-grid-3">
            <Input
              label="Title"
              name="title"
              value={taskForm.title}
              onChange={handleTaskFieldChange}
              error={formErrors.title}
              placeholder="Prepare sprint plan"
              required
            />
            <Input
              as="select"
              label="Project"
              name="project"
              value={taskForm.project}
              onChange={handleTaskFieldChange}
              error={formErrors.project}
              required
            >
              <option value="">Select a project</option>
              {projects.map((project) => (
                <option key={project.id} value={project.id}>
                  {project.name}
                </option>
              ))}
            </Input>
            <Input
              as="select"
              label="Assigned to"
              name="assignedTo"
              value={taskForm.assignedTo}
              onChange={handleTaskFieldChange}
              error={formErrors.assigned_to}
              disabled={!taskForm.project}
              required
            >
              <option value="">Select a member</option>
              {selectedProjectMembers.map((member) => (
                <option key={member.id} value={member.id}>
                  {member.name}
                </option>
              ))}
            </Input>
            <Input
              as="select"
              label="Status"
              name="status"
              value={taskForm.status}
              onChange={handleTaskFieldChange}
            >
              {statusOptions.map((statusOption) => (
                <option key={statusOption} value={statusOption}>
                  {formatStatusLabel(statusOption)}
                </option>
              ))}
            </Input>
            <Input
              label="Due date"
              type="date"
              name="dueDate"
              value={taskForm.dueDate}
              onChange={handleTaskFieldChange}
              error={formErrors.due_date}
              required
            />
            <Input
              as="textarea"
              className="field-span-2"
              label="Description"
              name="description"
              value={taskForm.description}
              onChange={handleTaskFieldChange}
              error={formErrors.description}
              rows="4"
              placeholder="Add helpful details for the assignee"
            />
          </div>
          <div className="form-actions">
            <Button variant="secondary" onClick={closeCreateModal} disabled={saving}>
              Cancel
            </Button>
            <Button
              type="submit"
              loading={saving}
              loadingLabel="Creating task..."
              disabled={!canCreateTask}
            >
              Create task
            </Button>
          </div>
        </form>
      </Modal>
    </div>
  );
}

export default TasksPage;
