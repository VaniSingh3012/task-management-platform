import { useEffect, useMemo, useState, useCallback } from "react";
import { DragDropContext, Droppable } from "@hello-pangea/dnd";
import { getTasks, getUsers, getProjects, getStats, getActivity, updateTask, createTask } from "./api";
import TaskCard from "./TaskCard";
import NewTaskModal from "./NewTaskModal";
import TaskDetail from "./TaskDetail";

const STATUSES = ["Todo", "In_Progress", "Review", "Blocked", "Done"];
const STATUS_LABELS = {
  Todo: "To Do",
  In_Progress: "In Progress",
  Review: "Review",
  Blocked: "Blocked",
  Done: "Done",
};

export default function App() {
  const [tasks, setTasks] = useState([]);
  const [users, setUsers] = useState([]);
  const [projects, setProjects] = useState([]);
  const [stats, setStats] = useState(null);
  const [activity, setActivity] = useState([]);
  const [projectFilter, setProjectFilter] = useState("");
  const [showNewTask, setShowNewTask] = useState(false);
  const [selectedTask, setSelectedTask] = useState(null);

  const refresh = useCallback(async (projectId) => {
    const [t, s, a] = await Promise.all([
      getTasks(projectId ? { project_id: projectId } : {}),
      getStats(),
      getActivity(20),
    ]);
    setTasks(t);
    setStats(s);
    setActivity(a);
  }, []);

  useEffect(() => {
    getUsers().then(setUsers);
    getProjects().then((ps) => {
      setProjects(ps);
    });
    refresh();
  }, [refresh]);

  useEffect(() => {
    refresh(projectFilter);
  }, [projectFilter, refresh]);

  const usersById = useMemo(() => Object.fromEntries(users.map((u) => [u.id, u])), [users]);

  const columns = useMemo(() => {
    const byStatus = Object.fromEntries(STATUSES.map((s) => [s, []]));
    for (const t of tasks) {
      (byStatus[t.status] ||= []).push(t);
    }
    return byStatus;
  }, [tasks]);

  const onDragEnd = async (result) => {
    const { destination, source, draggableId } = result;
    if (!destination) return;
    if (destination.droppableId === source.droppableId && destination.index === source.index) return;

    const newStatus = destination.droppableId;

    // optimistic update
    setTasks((prev) => {
      const copy = prev.map((t) => (t.id === draggableId ? { ...t, status: newStatus } : t));
      return copy;
    });

    const updated = await updateTask(draggableId, { status: newStatus, position: destination.index });
    setTasks((prev) => prev.map((t) => (t.id === updated.id ? updated : t)));
    getStats().then(setStats);
    getActivity(20).then(setActivity);
  };

  const handleCreate = async (payload) => {
    const t = await createTask(payload);
    setTasks((prev) => [...prev, t]);
    setShowNewTask(false);
    getStats().then(setStats);
    getActivity(20).then(setActivity);
  };

  const handleTaskChanged = (updated, deletedId) => {
    if (deletedId) {
      setTasks((prev) => prev.filter((t) => t.id !== deletedId));
      getStats().then(setStats);
      return;
    }
    setTasks((prev) => prev.map((t) => (t.id === updated.id ? updated : t)));
    setSelectedTask(updated);
    getStats().then(setStats);
  };

  return (
    <div className="app">
      <div className="topbar">
        <h1>📋 Task Management &amp; Collaboration Platform</h1>
        {stats && (
          <div className="stats-row">
            <span className="stat-pill">{stats.total_tasks} tasks</span>
            <span className="stat-pill overdue">⚠ {stats.overdue} overdue</span>
          </div>
        )}
      </div>

      <div className="filters">
        <select value={projectFilter} onChange={(e) => setProjectFilter(e.target.value)}>
          <option value="">All projects</option>
          {projects.map((p) => <option key={p.id} value={p.id}>{p.name}</option>)}
        </select>
        <button className="primary" onClick={() => setShowNewTask(true)}>+ New Task</button>
      </div>

      <div className="main">
        <DragDropContext onDragEnd={onDragEnd}>
          <div className="board-area">
            {STATUSES.map((status) => (
              <div className="column" key={status}>
                <div className="column-header">
                  <span>{STATUS_LABELS[status]}</span>
                  <span className="column-count">{columns[status]?.length || 0}</span>
                </div>
                <Droppable droppableId={status}>
                  {(provided) => (
                    <div className="column-body" ref={provided.innerRef} {...provided.droppableProps}>
                      {(columns[status] || []).map((task, idx) => (
                        <TaskCard
                          key={task.id}
                          task={task}
                          index={idx}
                          usersById={usersById}
                          onSelect={setSelectedTask}
                        />
                      ))}
                      {provided.placeholder}
                    </div>
                  )}
                </Droppable>
              </div>
            ))}
          </div>
        </DragDropContext>

        <div className="sidebar">
          <h2>Recent Activity</h2>
          {activity.map((a) => (
            <div className="activity-item" key={a.id}>
              <span className="action">{a.task_id}</span> — {a.action.replace("_", " ")}
              {a.detail ? `: ${a.detail}` : ""}
              <div className="time">{new Date(a.timestamp).toLocaleString()}</div>
            </div>
          ))}
          {activity.length === 0 && <div style={{ fontSize: 12, color: "#6b7390" }}>No activity yet.</div>}
        </div>
      </div>

      {showNewTask && (
        <NewTaskModal
          projects={projects}
          users={users}
          onClose={() => setShowNewTask(false)}
          onCreate={handleCreate}
        />
      )}

      {selectedTask && (
        <TaskDetail
          task={selectedTask}
          users={users}
          onClose={() => setSelectedTask(null)}
          onChanged={handleTaskChanged}
        />
      )}
    </div>
  );
}
