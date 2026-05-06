import { useEffect, useState } from "react";

import {
  getApiErrorMessage,
  getApiFieldErrors,
  getApiGeneralErrorMessage,
} from "../api/errors";
import {
  createProject,
  deleteProject,
  fetchProjects,
  fetchUsers,
  updateProject,
} from "../api/services";
import { useAuth } from "../auth/AuthContext";
import Button from "../components/ui/Button";
import Card from "../components/ui/Card";
import EmptyState from "../components/ui/EmptyState";
import Input from "../components/ui/Input";
import LoadingState from "../components/ui/LoadingState";
import Modal from "../components/ui/Modal";
import Notice from "../components/ui/Notice";
import PageHeader from "../components/ui/PageHeader";
import Table from "../components/ui/Table";
import { formatDate } from "../utils/formatters";

function createInitialForm() {
  return {
    name: "",
    description: "",
    memberIds: [],
  };
}

function getFormValues(project) {
  if (!project) {
    return createInitialForm();
  }

  return {
    name: project.name,
    description: project.description ?? "",
    memberIds: project.members.map((member) => member.id),
  };
}

function ProjectsPage() {
  const { isAdmin } = useAuth();
  const [projects, setProjects] = useState([]);
  const [users, setUsers] = useState([]);
  const [formValues, setFormValues] = useState(createInitialForm);
  const [formErrors, setFormErrors] = useState({});
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [deleting, setDeleting] = useState(false);
  const [isProjectModalOpen, setIsProjectModalOpen] = useState(false);
  const [editingProject, setEditingProject] = useState(null);
  const [deletingProjectRecord, setDeletingProjectRecord] = useState(null);
  const [error, setError] = useState("");
  const [successMessage, setSuccessMessage] = useState("");

  async function loadProjects() {
    setLoading(true);
    setError("");

    try {
      const requests = [fetchProjects()];
      if (isAdmin) {
        requests.push(fetchUsers());
      }

      const [projectData, userData = []] = await Promise.all(requests);
      setProjects(projectData);
      setUsers(userData);
    } catch (requestError) {
      setError(getApiErrorMessage(requestError, "Unable to load projects right now."));
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    loadProjects();
  }, [isAdmin]);

  function handleChange(event) {
    const { name, value } = event.target;
    setFormValues((current) => ({ ...current, [name]: value }));
    setFormErrors((current) => ({ ...current, [name]: "" }));
  }

  function toggleMember(memberId) {
    setFormValues((current) => {
      const isSelected = current.memberIds.includes(memberId);
      return {
        ...current,
        memberIds: isSelected
          ? current.memberIds.filter((id) => id !== memberId)
          : [...current.memberIds, memberId],
      };
    });
    setFormErrors((current) => ({ ...current, member_ids: "" }));
  }

  function openCreateModal() {
    setError("");
    setSuccessMessage("");
    setFormErrors({});
    setFormValues(createInitialForm());
    setEditingProject(null);
    setIsProjectModalOpen(true);
  }

  function openEditModal(project) {
    setError("");
    setSuccessMessage("");
    setFormErrors({});
    setEditingProject(project);
    setFormValues(getFormValues(project));
    setIsProjectModalOpen(true);
  }

  function closeProjectModal() {
    if (saving) {
      return;
    }

    setFormErrors({});
    setEditingProject(null);
    setIsProjectModalOpen(false);
  }

  function openDeleteModal(project) {
    setError("");
    setSuccessMessage("");
    setDeletingProjectRecord(project);
  }

  function closeDeleteModal() {
    if (deleting) {
      return;
    }

    setDeletingProjectRecord(null);
  }

  async function handleSubmit(event) {
    event.preventDefault();
    setSaving(true);
    setError("");
    setSuccessMessage("");
    setFormErrors({});

    try {
      const payload = {
        name: formValues.name,
        description: formValues.description,
        member_ids: formValues.memberIds,
      };

      if (editingProject) {
        await updateProject(editingProject.id, payload);
      } else {
        await createProject(payload);
      }

      setFormValues(createInitialForm());
      setEditingProject(null);
      setIsProjectModalOpen(false);
      await loadProjects();
      setSuccessMessage(
        editingProject ? "Project updated successfully." : "Project created successfully."
      );
    } catch (requestError) {
      const nextFieldErrors = getApiFieldErrors(requestError);
      setFormErrors(nextFieldErrors);
      setError(
        getApiGeneralErrorMessage(
          requestError,
          Object.keys(nextFieldErrors).length
            ? ""
            : editingProject
              ? "Unable to update project."
              : "Unable to create project."
        )
      );
    } finally {
      setSaving(false);
    }
  }

  async function handleDeleteProject() {
    if (!deletingProjectRecord) {
      return;
    }

    setDeleting(true);
    setError("");
    setSuccessMessage("");

    try {
      await deleteProject(deletingProjectRecord.id);
      setDeletingProjectRecord(null);
      await loadProjects();
      setSuccessMessage("Project deleted successfully.");
    } catch (requestError) {
      setError(getApiErrorMessage(requestError, "Unable to delete project."));
    } finally {
      setDeleting(false);
    }
  }

  const isEditingProject = Boolean(editingProject);
  const canSubmitProject = Boolean(formValues.name.trim());

  return (
    <div className="page-stack">
      <PageHeader
        eyebrow="Projects"
        title="Projects"
        description="Manage project scope and see who is assigned to each project."
        actions={
          isAdmin ? <Button onClick={openCreateModal}>Create project</Button> : null
        }
      />
      {successMessage ? (
        <Notice variant="success" title="Saved" description={successMessage} />
      ) : null}
      {error ? <Notice variant="error" title="Unable to continue" description={error} /> : null}
      {!isAdmin ? (
        <Notice
          variant="info"
          title="Member access"
          description="You can review project details here. Only admins can create or update projects."
        />
      ) : null}
      {loading ? (
        <LoadingState
          label="Loading projects"
          description="Retrieving project owners, members, and metadata."
          variant="page"
        />
      ) : null}
      {!loading ? (
        projects.length > 0 ? (
          <Card title="Project list" description="All projects visible to your account.">
            <Table
              columns={[
                { key: "name", label: "Project" },
                { key: "owner", label: "Owner" },
                { key: "members", label: "Members" },
                { key: "created", label: "Created" },
                ...(isAdmin ? [{ key: "actions", label: "Actions" }] : []),
              ]}
            >
              {projects.map((project) => (
                <tr key={project.id}>
                  <td>
                    <div className="table-primary">{project.name}</div>
                    <p className="ui-table-cell-subtext">
                      {project.description || "No description provided."}
                    </p>
                  </td>
                  <td>{project.created_by.name}</td>
                  <td>
                    <div className="table-member-list">
                      {project.members.map((member) => (
                        <span key={member.id} className="table-member-chip">
                          {member.name}
                        </span>
                      ))}
                    </div>
                  </td>
                  <td>{formatDate(project.created_at)}</td>
                  {isAdmin ? (
                    <td>
                      <div className="table-row-actions">
                        <Button
                          variant="ghost"
                          className="table-row-button"
                          onClick={() => openEditModal(project)}
                        >
                          Edit
                        </Button>
                        <Button
                          variant="ghost"
                          className="table-row-button table-row-button-danger"
                          onClick={() => openDeleteModal(project)}
                        >
                          Delete
                        </Button>
                      </div>
                    </td>
                  ) : null}
                </tr>
              ))}
            </Table>
          </Card>
        ) : (
          <Card>
            <EmptyState
              title="No projects yet"
              description={
                isAdmin
                  ? "Create your first project to start assigning work."
                  : "Projects assigned to you will appear here."
              }
              action={isAdmin ? <Button onClick={openCreateModal}>Create project</Button> : null}
            />
          </Card>
        )
      ) : null}
      <Modal
        open={isProjectModalOpen}
        title={isEditingProject ? "Edit project" : "Create project"}
        description={
          isEditingProject
            ? "Update project details and manage the assigned team members."
            : "Add a project and assign team members."
        }
        onClose={closeProjectModal}
      >
        <form className="form-stack" onSubmit={handleSubmit}>
          <div className="form-grid">
            <Input
              label="Project name"
              name="name"
              value={formValues.name}
              onChange={handleChange}
              error={formErrors.name}
              placeholder="Website redesign"
              required
            />
            <Input
              as="textarea"
              label="Description"
              name="description"
              value={formValues.description}
              onChange={handleChange}
              error={formErrors.description}
              rows="4"
              placeholder="Briefly describe the project scope"
            />
          </div>
          <div className="form-section">
            <div className="form-section-header">
              <h3>Team members</h3>
              <p>Select the people who should have access to this project.</p>
            </div>
            <div className="member-picker">
              {users.map((user) => {
                const isSelected = formValues.memberIds.includes(user.id);
                return (
                  <label
                    key={user.id}
                    className={[
                      "member-option",
                      isSelected ? "member-option-active" : "",
                    ]
                      .filter(Boolean)
                      .join(" ")}
                  >
                    <input
                      type="checkbox"
                      checked={isSelected}
                      onChange={() => toggleMember(user.id)}
                    />
                    <div>
                      <span className="member-option-name">{user.name}</span>
                      <span className="member-option-role">{user.role}</span>
                    </div>
                  </label>
                );
              })}
            </div>
            {formErrors.member_ids ? (
              <p className="form-message form-message-error">{formErrors.member_ids}</p>
            ) : null}
          </div>
          <div className="form-actions">
            <Button variant="secondary" onClick={closeProjectModal} disabled={saving}>
              Cancel
            </Button>
            <Button
              type="submit"
              loading={saving}
              loadingLabel={isEditingProject ? "Saving project..." : "Creating project..."}
              disabled={!canSubmitProject}
            >
              {isEditingProject ? "Save changes" : "Create project"}
            </Button>
          </div>
        </form>
      </Modal>
      <Modal
        open={Boolean(deletingProjectRecord)}
        title="Delete project"
        description="Remove the project and all related tasks from the workspace."
        onClose={closeDeleteModal}
      >
        <div className="form-stack">
          <Notice
            variant="error"
            title={deletingProjectRecord ? `Delete ${deletingProjectRecord.name}?` : "Delete project?"}
            description="This action cannot be undone. Confirm only if you no longer need this project or its tasks."
          />
          <div className="form-actions">
            <Button variant="secondary" onClick={closeDeleteModal} disabled={deleting}>
              Cancel
            </Button>
            <Button
              variant="danger"
              loading={deleting}
              loadingLabel="Deleting project..."
              onClick={handleDeleteProject}
            >
              Delete project
            </Button>
          </div>
        </div>
      </Modal>
    </div>
  );
}

export default ProjectsPage;
