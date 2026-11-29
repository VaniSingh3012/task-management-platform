import { useEffect, useState } from "react";
import { getTaskActivity, updateTask, deleteTask } from "./api";

const PRIORITIES = ["Low", "Medium", "High", "Critical"];

export default function TaskDetail({ task, users, onClose, onChanged }) {
  const [activity, setActivity] = useState([]);

  useEffect(() => {
    getTaskActivity(task.id).then(setActivity);
  }, [task.id]);

  const reassign = async (e) => {
    const updated = await updateTask(task.id, { assignee_id: e.target.value || null });
    onChanged(updated);
    getTaskActivity(task.id).then(setActivity);
  };

  const changePriority = async (e) => {
    const updated = await updateTask(task.id, { priority: e.target.value });
    onChanged(updated);
    getTaskActivity(task.id).then(setActivity);
  };

  const remove = async () => {
    await deleteTask(task.id);
    onChanged(null, task.id);
    onClose();
  };

  return (
    <div className="modal-backdrop" onClick={onClose}>
      <div className="modal" onClick={(e) => e.stopPropagation()} style={{ width: 400 }}>
        <h3>{task.title}</h3>
        <div style={{ fontSize: 12, color: "#a7adc2", marginBottom: 10 }}>
          {task.id} · {task.project_id} · {task.status.replace("_", " ")}
        </div>

        <label>Assignee</label>
        <select value={task.assignee_id || ""} onChange={reassign}>
          <option value="">Unassigned</option>
          {users.map((u) => <option key={u.id} value={u.id}>{u.name}</option>)}
        </select>

        <label>Priority</label>
        <select value={task.priority} onChange={changePriority}>
          {PRIORITIES.map((p) => <option key={p} value={p}>{p}</option>)}
        </select>

        <h4 style={{ marginTop: 18, marginBottom: 6, fontSize: 13, color: "#a7adc2" }}>Activity Log</h4>
        <div style={{ maxHeight: 200, overflowY: "auto" }}>
          {activity.length === 0 && <div style={{ fontSize: 12, color: "#6b7390" }}>No activity yet.</div>}
          {activity.map((a) => (
            <div className="activity-item" key={a.id}>
              <span className="action">{a.action.replace("_", " ")}</span>
              {a.detail ? ` — ${a.detail}` : ""}
              <div className="time">{new Date(a.timestamp).toLocaleString()}</div>
            </div>
          ))}
        </div>

        <div className="modal-actions">
          <button onClick={remove} style={{ color: "#ff8787" }}>Delete</button>
          <button className="primary" onClick={onClose}>Close</button>
        </div>
      </div>
    </div>
  );
}
