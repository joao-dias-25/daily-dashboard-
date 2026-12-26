interface WeatherData {
  location: string;
  temperature: number;
  feels_like: number;
  humidity: number;
  wind_speed: number;
  description: string;
  icon: string;
}

interface WeatherWidgetProps {
  data: WeatherData;
}

export function WeatherWidget({ data }: WeatherWidgetProps) {
  return (
    <div className="bg-white rounded-lg shadow-md p-6">
      <h2 className="text-xl font-semibold mb-4 flex items-center">
        <span className="mr-2">🌤️</span> Weather
      </h2>

      <div className="text-center">
        <div className="text-6xl mb-2">{data.icon}</div>
        <div className="text-4xl font-bold text-gray-900">
          {Math.round(data.temperature)}°C
        </div>
        <div className="text-gray-600 mt-1">{data.description}</div>
        <div className="text-sm text-gray-500 mt-2">{data.location}</div>
      </div>

      <div className="grid grid-cols-3 gap-4 mt-6 pt-4 border-t">
        <div className="text-center">
          <div className="text-xs text-gray-500">Feels like</div>
          <div className="font-semibold">{Math.round(data.feels_like)}°C</div>
        </div>
        <div className="text-center">
          <div className="text-xs text-gray-500">Humidity</div>
          <div className="font-semibold">{data.humidity}%</div>
        </div>
        <div className="text-center">
          <div className="text-xs text-gray-500">Wind</div>
          <div className="font-semibold">{Math.round(data.wind_speed)} km/h</div>
        </div>
      </div>
    </div>
  );
}
