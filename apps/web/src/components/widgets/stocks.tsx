interface Stock {
  symbol: string;
  name: string;
  price: number;
  change_percent: number;
  currency: string;
}

interface StocksWidgetProps {
  data: Stock[];
}

export function StocksWidget({ data }: StocksWidgetProps) {
  return (
    <div className="bg-white rounded-lg shadow-md p-6">
      <h2 className="text-xl font-semibold mb-4 flex items-center">
        <span className="mr-2">📈</span> Markets
      </h2>

      <div className="space-y-4">
        {data.map((stock) => (
          <div key={stock.symbol} className="border-b pb-3 last:border-0">
            <div className="flex justify-between items-start">
              <div>
                <div className="font-semibold text-gray-900">{stock.name}</div>
                <div className="text-sm text-gray-500">{stock.symbol}</div>
              </div>
              <div className="text-right">
                <div className="text-lg font-bold">
                  {stock.price.toLocaleString("en-US", {
                    style: "currency",
                    currency: stock.currency,
                  })}
                </div>
                <div
                  className={`text-sm font-medium ${
                    stock.change_percent >= 0 ? "text-green-600" : "text-red-600"
                  }`}
                >
                  {stock.change_percent >= 0 ? "+" : ""}
                  {stock.change_percent.toFixed(2)}%
                </div>
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
