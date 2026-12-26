import { useQuery } from "@tanstack/react-query";
import { useState } from "react";

import { ShoppingListWidget } from "@/components/widgets/shopping-list";
import { TasksWidget } from "@/components/widgets/tasks";
import { WeatherWidget } from "@/components/widgets/weather";
import { StocksWidget } from "@/components/widgets/stocks";
import { CalendarWidget } from "@/components/widgets/calendar";
import { NewsWidget } from "@/components/widgets/news";

async function fetchDashboardData() {
  const baseUrl = "/api";
  const [shoppingList, tasks, weather, stocks, calendar, news] = await Promise.all([
    fetch(`${baseUrl}/dashboard/shopping-list`).then((r) => r.json()),
    fetch(`${baseUrl}/dashboard/tasks`).then((r) => r.json()),
    fetch(`${baseUrl}/dashboard/weather`).then((r) => r.json()),
    fetch(`${baseUrl}/dashboard/stocks`).then((r) => r.json()),
    fetch(`${baseUrl}/dashboard/calendar`).then((r) => r.json()),
    fetch(`${baseUrl}/dashboard/news`).then((r) => r.json()),
  ]);

  return { shoppingList, tasks, weather, stocks, calendar, news };
}

export function Dashboard() {
  const { data, isLoading, error, refetch } = useQuery({
    queryKey: ["dashboard"],
    queryFn: fetchDashboardData,
    refetchInterval: 60000, // Refresh every minute
  });

  if (isLoading) {
    return (
      <div className="flex items-center justify-center min-h-screen">
        <div className="text-xl">Loading dashboard...</div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="flex items-center justify-center min-h-screen">
        <div className="text-red-500">Error loading dashboard: {error.message}</div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50 p-4">
      <div className="max-w-7xl mx-auto">
        <header className="mb-8">
          <h1 className="text-4xl font-bold text-gray-900">Daily Dashboard</h1>
          <p className="text-gray-600 mt-2">
            {new Date().toLocaleDateString("en-US", {
              weekday: "long",
              year: "numeric",
              month: "long",
              day: "numeric",
            })}
          </p>
        </header>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          <WeatherWidget data={data.weather} />
          <StocksWidget data={data.stocks} />
          <CalendarWidget data={data.calendar} />
          <TasksWidget data={data.tasks} onUpdate={() => refetch()} />
          <ShoppingListWidget data={data.shoppingList} onUpdate={() => refetch()} />
          <NewsWidget data={data.news} />
        </div>
      </div>
    </div>
  );
}
