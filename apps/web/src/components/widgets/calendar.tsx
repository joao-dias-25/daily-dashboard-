interface CalendarEvent {
  id: string;
  title: string;
  start: string;
  end: string;
  description?: string;
  location?: string;
}

interface CalendarWidgetProps {
  data: CalendarEvent[];
}

export function CalendarWidget({ data }: CalendarWidgetProps) {
  const formatDate = (dateString: string) => {
    const date = new Date(dateString);
    return date.toLocaleDateString("en-US", {
      weekday: "short",
      month: "short",
      day: "numeric",
      hour: "2-digit",
      minute: "2-digit",
    });
  };

  // Get next 7 days
  const today = new Date();
  const nextWeek = Array.from({ length: 7 }, (_, i) => {
    const date = new Date(today);
    date.setDate(date.getDate() + i);
    return date;
  });

  const eventsByDay = nextWeek.map((day) => ({
    day,
    events: data.filter((event) => {
      const eventDate = new Date(event.start);
      return eventDate.toDateString() === day.toDateString();
    }),
  }));

  return (
    <div className="bg-white rounded-lg shadow-md p-6">
      <h2 className="text-xl font-semibold mb-4 flex items-center">
        <span className="mr-2">📅</span> Next 7 Days
      </h2>

      <div className="space-y-3 max-h-64 overflow-y-auto">
        {eventsByDay.map(({ day, events }) => (
          <div key={day.toDateString()} className="border-b pb-2 last:border-0">
            <div className="font-medium text-sm text-gray-700 mb-1">
              {day.toLocaleDateString("en-US", {
                weekday: "short",
                month: "short",
                day: "numeric",
              })}
            </div>
            {events.length === 0 ? (
              <div className="text-sm text-gray-400 pl-2">No events</div>
            ) : (
              events.map((event) => (
                <div key={event.id} className="pl-2 py-1">
                  <div className="text-sm font-medium">{event.title}</div>
                  <div className="text-xs text-gray-500">
                    {formatDate(event.start)}
                  </div>
                  {event.location && (
                    <div className="text-xs text-gray-400">📍 {event.location}</div>
                  )}
                </div>
              ))
            )}
          </div>
        ))}
      </div>
    </div>
  );
}
