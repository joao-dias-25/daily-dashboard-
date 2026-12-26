import { useState } from "react";

interface Task {
  id: number;
  title: string;
  description?: string;
  priority: string;
  is_completed: boolean;
  due_date?: string;
}

interface TasksWidgetProps {
  data: Task[];
  onUpdate: () => void;
}

export function TasksWidget({ data, onUpdate }: TasksWidgetProps) {
  const [newTask, setNewTask] = useState("");
  const [isAdding, setIsAdding] = useState(false);

  const handleAddTask = async () => {
    if (!newTask.trim()) return;

    setIsAdding(true);
    try {
      await fetch("/api/dashboard/tasks", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ title: newTask, priority: "medium" }),
      });
      setNewTask("");
      onUpdate();
    } finally {
      setIsAdding(false);
    }
  };

  const toggleTask = async (id: number, isCompleted: boolean) => {
    await fetch(`/api/dashboard/tasks/${id}`, {
      method: "PUT",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ is_completed: !isCompleted }),
    });
    onUpdate();
  };

  const deleteTask = async (id: number) => {
    await fetch(`/api/dashboard/tasks/${id}`, { method: "DELETE" });
    onUpdate();
  };

  const todayTasks = data.filter((task) => {
    if (!task.due_date) return true;
    const dueDate = new Date(task.due_date);
    const today = new Date();
    return dueDate.toDateString() === today.toDateString();
  });

  const priorityColors = {
    high: "bg-red-100 text-red-800",
    medium: "bg-yellow-100 text-yellow-800",
    low: "bg-green-100 text-green-800",
  };

  return (
    <div className="bg-white rounded-lg shadow-md p-6">
      <h2 className="text-xl font-semibold mb-4 flex items-center">
        <span className="mr-2">✅</span> Today's Tasks
      </h2>

      <div className="mb-4">
        <div className="flex gap-2">
          <input
            type="text"
            value={newTask}
            onChange={(e) => setNewTask(e.target.value)}
            onKeyPress={(e) => e.key === "Enter" && handleAddTask()}
            placeholder="Add task..."
            className="flex-1 px-3 py-2 border rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
          />
          <button
            onClick={handleAddTask}
            disabled={isAdding || !newTask.trim()}
            className="px-4 py-2 bg-blue-500 text-white rounded-md hover:bg-blue-600 disabled:opacity-50"
          >
            Add
          </button>
        </div>
      </div>

      <div className="space-y-2 max-h-64 overflow-y-auto">
        {todayTasks.length === 0 ? (
          <p className="text-gray-500 text-center py-4">No tasks for today</p>
        ) : (
          todayTasks.map((task) => (
            <div
              key={task.id}
              className="flex items-center justify-between p-2 hover:bg-gray-50 rounded"
            >
              <div className="flex items-center gap-2 flex-1">
                <input
                  type="checkbox"
                  checked={task.is_completed}
                  onChange={() => toggleTask(task.id, task.is_completed)}
                  className="w-4 h-4"
                />
                <div className="flex-1">
                  <span
                    className={task.is_completed ? "line-through text-gray-400" : ""}
                  >
                    {task.title}
                  </span>
                  <span
                    className={`ml-2 px-2 py-0.5 text-xs rounded-full ${
                      priorityColors[task.priority as keyof typeof priorityColors]
                    }`}
                  >
                    {task.priority}
                  </span>
                </div>
              </div>
              <button
                onClick={() => deleteTask(task.id)}
                className="text-red-500 hover:text-red-700 ml-2"
              >
                ×
              </button>
            </div>
          ))
        )}
      </div>
    </div>
  );
}
