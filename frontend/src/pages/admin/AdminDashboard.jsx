import { Users, Store, TrendingUp, DollarSign, ArrowUp, ArrowDown } from 'lucide-react';

const AdminDashboard = () => {
  const stats = [
    { name: 'Total Users', value: '2,543', change: '+12.5%', trend: 'up', icon: Users, color: 'blue' },
    { name: 'Restaurants', value: '156', change: '+8.2%', trend: 'up', icon: Store, color: 'green' },
    { name: 'Active Orders', value: '89', change: '-3.1%', trend: 'down', icon: TrendingUp, color: 'orange' },
    { name: 'Revenue', value: '$45,231', change: '+23.5%', trend: 'up', icon: DollarSign, color: 'purple' },
  ];

  const recentActivity = [
    { id: 1, user: 'John Doe', action: 'Placed an order', restaurant: 'Healthy Bites', time: '5 min ago' },
    { id: 2, user: 'Jane Smith', action: 'Left a review', restaurant: 'Green Garden', time: '12 min ago' },
    { id: 3, user: 'Mike Johnson', action: 'Signed up', restaurant: '-', time: '23 min ago' },
    { id: 4, user: 'Sarah Williams', action: 'Updated profile', restaurant: '-', time: '1 hour ago' },
    { id: 5, user: 'Tom Brown', action: 'Placed an order', restaurant: 'Vegan Delight', time: '2 hours ago' },
  ];

  return (
    <div className="space-y-6">
      {/* Header */}
      <div>
        <h1 className="text-3xl font-bold text-secondary-900">Dashboard</h1>
        <p className="text-secondary-600 mt-1">Welcome back! Here's what's happening today.</p>
      </div>

      {/* Stats Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        {stats.map((stat) => (
          <div key={stat.name} className="bg-white rounded-2xl p-6 border border-secondary-100 shadow-sm">
            <div className="flex items-center justify-between mb-4">
              <div className={`w-12 h-12 rounded-xl bg-${stat.color}-50 flex items-center justify-center`}>
                <stat.icon className={`text-${stat.color}-600`} size={24} />
              </div>
              <div className={`flex items-center space-x-1 text-sm font-medium ${
                stat.trend === 'up' ? 'text-green-600' : 'text-red-600'
              }`}>
                {stat.trend === 'up' ? <ArrowUp size={16} /> : <ArrowDown size={16} />}
                <span>{stat.change}</span>
              </div>
            </div>
            <h3 className="text-2xl font-bold text-secondary-900">{stat.value}</h3>
            <p className="text-sm text-secondary-500 mt-1">{stat.name}</p>
          </div>
        ))}
      </div>

      {/* Recent Activity */}
      <div className="bg-white rounded-2xl border border-secondary-100 shadow-sm">
        <div className="p-6 border-b border-secondary-100">
          <h2 className="text-xl font-bold text-secondary-900">Recent Activity</h2>
        </div>
        <div className="divide-y divide-secondary-100">
          {recentActivity.map((activity) => (
            <div key={activity.id} className="p-6 hover:bg-secondary-50 transition-colors">
              <div className="flex items-center justify-between">
                <div className="flex items-center space-x-4">
                  <div className="w-10 h-10 bg-secondary-200 rounded-full flex items-center justify-center">
                    <span className="text-sm font-medium text-secondary-700">
                      {activity.user.split(' ').map(n => n[0]).join('')}
                    </span>
                  </div>
                  <div>
                    <p className="text-sm font-medium text-secondary-900">
                      <span className="font-semibold">{activity.user}</span> {activity.action}
                      {activity.restaurant !== '-' && (
                        <span className="text-primary-600"> at {activity.restaurant}</span>
                      )}
                    </p>
                    <p className="text-xs text-secondary-500 mt-1">{activity.time}</p>
                  </div>
                </div>
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};

export default AdminDashboard;
