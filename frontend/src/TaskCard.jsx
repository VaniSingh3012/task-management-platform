import { Draggable } from "@hello-pangea/dnd";

function fmtDate(d) {
  if (!d) return null;
  return new Date(d).toLocaleDateString(undefined, { month: "short", day: "numeric" });
}

export default function TaskCard({ task, index, usersById, onSelect }) {
  const assignee = task.assignee_id ? usersById[task.assignee_id] : null;

  return (
    <Draggable draggableId={task.id} index={index}>
      {(provided, snapshot) => (
        <div
          ref={provided.innerRef}
          {...provided.draggableProps}
          {...provided.dragHandleProps}
          className={`task-card ${snapshot.isDragging ? "dragging" : ""} ${task.is_overdue ? "overdue" : ""}`}
          onClick={() => onSelect(task)}
        >
          <div className="task-title">{task.title}</div>
          <div className="task-meta">
            <span className={`priority-badge priority-${task.priority}`}>{task.priority}</span>
            <span>{assignee ? assignee.name : "Unassigned"}</span>
          </div>
          <div className="task-meta" style={{ marginTop: 6 }}>
            <span className={task.is_overdue ? "due-overdue" : ""}>
              {task.due_date ? `Due ${fmtDate(task.due_date)}${task.is_overdue ? " (overdue)" : ""}` : "No due date"}
            </span>
            <span>💬 {task.comments_count}</span>
          </div>
        </div>
      )}
    </Draggable>
  );
}
