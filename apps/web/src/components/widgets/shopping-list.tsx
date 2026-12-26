import { useState } from "react";

interface ShoppingListItem {
  id: number;
  name: string;
  quantity: string;
  category: string;
  is_completed: boolean;
}

interface ShoppingListWidgetProps {
  data: ShoppingListItem[];
  onUpdate: () => void;
}

export function ShoppingListWidget({ data, onUpdate }: ShoppingListWidgetProps) {
  const [newItem, setNewItem] = useState("");
  const [isAdding, setIsAdding] = useState(false);

  const handleAddItem = async () => {
    if (!newItem.trim()) return;

    setIsAdding(true);
    try {
      await fetch("/api/dashboard/shopping-list", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ name: newItem, quantity: "1", category: "other" }),
      });
      setNewItem("");
      onUpdate();
    } finally {
      setIsAdding(false);
    }
  };

  const toggleItem = async (id: number, isCompleted: boolean) => {
    await fetch(`/api/dashboard/shopping-list/${id}`, {
      method: "PUT",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ is_completed: !isCompleted }),
    });
    onUpdate();
  };

  const deleteItem = async (id: number) => {
    await fetch(`/api/dashboard/shopping-list/${id}`, { method: "DELETE" });
    onUpdate();
  };

  return (
    <div className="bg-white rounded-lg shadow-md p-6">
      <h2 className="text-xl font-semibold mb-4 flex items-center">
        <span className="mr-2">🛒</span> Shopping List
      </h2>

      <div className="mb-4">
        <div className="flex gap-2">
          <input
            type="text"
            value={newItem}
            onChange={(e) => setNewItem(e.target.value)}
            onKeyPress={(e) => e.key === "Enter" && handleAddItem()}
            placeholder="Add item..."
            className="flex-1 px-3 py-2 border rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
          />
          <button
            onClick={handleAddItem}
            disabled={isAdding || !newItem.trim()}
            className="px-4 py-2 bg-blue-500 text-white rounded-md hover:bg-blue-600 disabled:opacity-50"
          >
            Add
          </button>
        </div>
      </div>

      <div className="space-y-2 max-h-64 overflow-y-auto">
        {data.length === 0 ? (
          <p className="text-gray-500 text-center py-4">No items yet</p>
        ) : (
          data.map((item) => (
            <div
              key={item.id}
              className="flex items-center justify-between p-2 hover:bg-gray-50 rounded"
            >
              <div className="flex items-center gap-2 flex-1">
                <input
                  type="checkbox"
                  checked={item.is_completed}
                  onChange={() => toggleItem(item.id, item.is_completed)}
                  className="w-4 h-4"
                />
                <span
                  className={item.is_completed ? "line-through text-gray-400" : ""}
                >
                  {item.name} <span className="text-gray-500">({item.quantity})</span>
                </span>
              </div>
              <button
                onClick={() => deleteItem(item.id)}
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
