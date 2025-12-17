import { TrendingUp, Users, ShoppingBag, DollarSign } from 'lucide-react';

const Analytics = () => {
  const metrics = [
    { name: 'User Growth', value: '+23.5%', description: 'vs last month', color: 'blue' },
    { name: 'Order Volume', value: '+18.2%', description: 'vs last month', color: 'green' },
    { name: 'Revenue Growth', value: '+31.4%', description: 'vs last month', color: 'purple' },
    { name: 'Avg Order Value', value: '$42.50', description: '+5.2% vs last month', color: 'orange' },
  ];

  const topRestaurants = [
    { name: 'Protein Palace', orders: 312, revenue: '$13,248' },
    { name: 'Healthy Bites', orders: 234, revenue: '$9,828' },
    { name: 'Green Garden', orders: 189, revenue: '$7,182' },
    { name: 'Balanced Bowls', orders: 156, revenue: '$6,552' },
    { name: 'Vegan Delight', orders: 98, revenue: '$4,116' },
  ];

  const popularCuisines = [
    { name: 'Vegan', percentage: 35, orders: 445 },
    { name: 'Keto', percentage: 28, orders: 356 },
    { name: 'Vegetarian', percentage: 22, orders: 280 },
    { name: 'Mediterranean', percentage: 15, orders: 191 },
  ];

  return (
    <div className="space-y-6">
      {/* Header */}
      <div>
        <h1 className="text-3xl font-bold text-secondary-900">Analytics</h1>
        <p className="text-secondary-600 mt-1">Track performance and insights</p>
      </div>

      {/* Metrics */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        {metrics.map((metric) => (
          <div key={metric.name} className="bg-white rounded-2xl p-6 border border-secondary-100 shadow-sm">
            <p className="text-sm text-secondary-600 mb-2">{metric.name}</p>
            <p className="text-3xl font-bold text-secondary-900 mb-1">{metric.value}</p>
            <p className="text-xs text-secondary-500">{metric.description}</p>
          </div>
        ))}
      </div>

      {/* Charts Row */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Top Restaurants */}
        <div className="bg-white rounded-2xl border border-secondary-100 shadow-sm">
          <div className="p-6 border-b border-secondary-100">
            <h2 className="text-xl font-bold text-secondary-900">Top Restaurants</h2>
          </div>
          <div className="p-6">
            <div className="space-y-4">
              {topRestaurants.map((restaurant, index) => (
                <div key={restaurant.name} className="flex items-center justify-between">
                  <div className="flex items-center space-x-3">
                    <div className="w-8 h-8 bg-primary-100 rounded-full flex items-center justify-center text-primary-600 font-bold text-sm">
                      {index + 1}
                    </div>
                    <div>
                      <p className="font-medium text-secondary-900">{restaurant.name}</p>
                      <p className="text-sm text-secondary-500">{restaurant.orders} orders</p>
                    </div>
                  </div>
                  <p className="font-bold text-secondary-900">{restaurant.revenue}</p>
                </div>
              ))}
            </div>
          </div>
        </div>

        {/* Popular Cuisines */}
        <div className="bg-white rounded-2xl border border-secondary-100 shadow-sm">
          <div className="p-6 border-b border-secondary-100">
            <h2 className="text-xl font-bold text-secondary-900">Popular Cuisines</h2>
          </div>
          <div className="p-6">
            <div className="space-y-4">
              {popularCuisines.map((cuisine) => (
                <div key={cuisine.name}>
                  <div className="flex items-center justify-between mb-2">
                    <span className="font-medium text-secondary-900">{cuisine.name}</span>
                    <span className="text-sm text-secondary-600">{cuisine.orders} orders</span>
                  </div>
                  <div className="w-full bg-secondary-100 rounded-full h-2">
                    <div
                      className="bg-primary-600 h-2 rounded-full transition-all"
                      style={{ width: `${cuisine.percentage}%` }}
                    />
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>

      {/* Revenue Chart Placeholder */}
      <div className="bg-white rounded-2xl border border-secondary-100 shadow-sm">
        <div className="p-6 border-b border-secondary-100">
          <h2 className="text-xl font-bold text-secondary-900">Revenue Overview</h2>
        </div>
        <div className="p-6">
          <div className="h-64 flex items-center justify-center bg-secondary-50 rounded-xl">
            <div className="text-center">
              <TrendingUp size={48} className="text-secondary-300 mx-auto mb-3" />
              <p className="text-secondary-500">Chart visualization would go here</p>
              <p className="text-sm text-secondary-400 mt-1">Integrate with Chart.js or Recharts</p>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default Analytics;
