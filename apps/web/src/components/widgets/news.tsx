interface NewsArticle {
  id: string;
  title: string;
  summary: string;
  source: string;
  url: string;
  published_at: string;
}

interface NewsWidgetProps {
  data: NewsArticle[];
}

export function NewsWidget({ data }: NewsWidgetProps) {
  const formatDate = (dateString: string) => {
    const date = new Date(dateString);
    const now = new Date();
    const diffMs = now.getTime() - date.getTime();
    const diffMins = Math.floor(diffMs / 60000);
    const diffHours = Math.floor(diffMs / 3600000);
    const diffDays = Math.floor(diffMs / 86400000);

    if (diffMins < 60) return `${diffMins}m ago`;
    if (diffHours < 24) return `${diffHours}h ago`;
    return `${diffDays}d ago`;
  };

  return (
    <div className="bg-white rounded-lg shadow-md p-6">
      <h2 className="text-xl font-semibold mb-4 flex items-center">
        <span className="mr-2">📰</span> News Feed
      </h2>

      <div className="space-y-4 max-h-64 overflow-y-auto">
        {data.length === 0 ? (
          <p className="text-gray-500 text-center py-4">No news available</p>
        ) : (
          data.map((article) => (
            <a
              key={article.id}
              href={article.url}
              target="_blank"
              rel="noopener noreferrer"
              className="block border-b pb-3 last:border-0 hover:bg-gray-50 -mx-2 px-2 py-2 rounded"
            >
              <div className="font-medium text-gray-900 hover:text-blue-600">
                {article.title}
              </div>
              <div className="text-sm text-gray-600 mt-1 line-clamp-2">
                {article.summary}
              </div>
              <div className="flex justify-between items-center mt-2">
                <span className="text-xs text-gray-500">{article.source}</span>
                <span className="text-xs text-gray-400">
                  {formatDate(article.published_at)}
                </span>
              </div>
            </a>
          ))
        )}
      </div>
    </div>
  );
}
