import { useState } from "react";
import { KanbanColumn } from "./KanbanColumn";
import type { Task, KanbanColumnId } from "../../types/task";
import { TASK_STATUS_TO_KANBAN } from "../../types/task";

const COLUMNS: { id: KanbanColumnId; title: string }[] = [
  { id: "todo", title: "Todo" },
  { id: "in-progress", title: "In Progress" },
  { id: "done", title: "Done" },
];

export interface KanbanBoardProps {
  tasks: Task[];
  onTaskMove?: (taskId: string | number, newColumnId: KanbanColumnId) => void;
  className?: string;
}

/**
 * KanbanBoard Component
 * Three-column board (Todo, In Progress, Done) with drag-and-drop placeholders
 */
export const KanbanBoard = ({
  tasks,
  onTaskMove,
  className = "",
}: KanbanBoardProps) => {
  const [draggedTaskId, setDraggedTaskId] = useState<string | number | null>(
    null
  );
  const [dropTargetColumn, setDropTargetColumn] = useState<
    KanbanColumnId | null
  >(null);

  const tasksByColumn = COLUMNS.reduce(
    (acc, col) => {
      acc[col.id] = tasks.filter(
        (t) => TASK_STATUS_TO_KANBAN[t.status] === col.id
      );
      return acc;
    },
    {} as Record<KanbanColumnId, Task[]>
  );

  const handleTaskDragStart = (_e: React.DragEvent, taskId: string | number) => {
    setDraggedTaskId(taskId);
  };

  const handleTaskDragEnd = () => {
    setDraggedTaskId(null);
    setDropTargetColumn(null);
  };

  const handleDragOver = (e: React.DragEvent) => {
    e.preventDefault();
  };

  const handleDrop = (e: React.DragEvent, columnId: KanbanColumnId) => {
    e.preventDefault();
    setDropTargetColumn(null);
    const taskId = e.dataTransfer.getData("text/plain");
    if (taskId && onTaskMove) {
      onTaskMove(taskId, columnId);
    }
    setDraggedTaskId(null);
  };

  const handleDragEnter = (columnId: KanbanColumnId) => {
    if (draggedTaskId) {
      setDropTargetColumn(columnId);
    }
  };

  const handleDragLeave = (e: React.DragEvent) => {
    const relatedTarget = e.relatedTarget as HTMLElement | null;
    const columnId = e.currentTarget.getAttribute("data-column-id");
    if (
      !relatedTarget?.closest(`[data-column-id="${columnId}"]`)
    ) {
      setDropTargetColumn(null);
    }
  };

  return (
    <div
      className={`flex gap-6 overflow-x-auto pb-4 ${className}`}
      role="application"
      aria-label="Kanban board"
    >
      {COLUMNS.map((column) => (
        <div
          key={column.id}
          onDragEnter={() => handleDragEnter(column.id)}
        >
          <KanbanColumn
            id={column.id}
            title={column.title}
            tasks={tasksByColumn[column.id]}
            isDropTarget={dropTargetColumn === column.id}
            onDrop={handleDrop}
            onDragOver={handleDragOver}
            onDragLeave={handleDragLeave}
            onTaskDragStart={handleTaskDragStart}
            onTaskDragEnd={handleTaskDragEnd}
          />
        </div>
      ))}
    </div>
  );
};
