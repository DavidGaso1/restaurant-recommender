import { useState } from 'react';
import { Search, Plus, Star, MapPin, DollarSign, Edit, Trash2 } from 'lucide-react';

const Restaurants = () => {
  const [searchTerm, setSearchTerm] = useState('');

  const restaurants = [
    { id: 1, name: 'Healthy Bites', cuisine: 'Vegan', rating: 4.8, location: 'Lagos', price: '$$', status: 'active', orders: 234 },
    { id: 2, name: 'Green Garden', cuisine: 'Vegetarian', rating: 4.6, location: 'Abuja', price: '$', status: 'active', orders: 189 },
    { id: 3, name: 'Protein Palace', cuisine: 'Keto', rating: 4.9, location: 'Lagos', price: '$$$', status: 'active', orders: 312 },
    { id: 4, name: 'Vegan Delight', cuisine: 'Vegan', rating: 4.7, location: 'Port Harcourt', price: '$$', status: 'pending', orders: 0 },
    { id: 5, name: 'Balanced Bowls', cuisine: 'Mediterranean', rating: 4.5, location: 'Lagos', price: '$$', status: 'active', orders: 156 },
  ];

  const filteredRestaurants = restaurants.filter(restaurant =>
    restaurant.name.toLowerCase().includes(searchTerm.toLowerCase()) ||
    restaurant.cuisine.toLowerCase().includes(searchTerm.toLowerCase())
  );

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold text-secondary-900">Restaurant Management</h1>
          <p className="text-secondary-600 mt-1">Manage restaurant listings and approvals</p>
        </div>
        <button className="flex items-center space-x-2 px-4 py-2.5 bg-primary-600 text-white rounded-xl hover:bg-primary-700 transition-colors shadow-lg">
          <Plus size={20} />
          <span className="font-medium">Add Restaurant</span>
        </button>
      </div>

      {/* Search */}
      <div className="bg-white rounded-2xl p-6 border border-secondary-100 shadow-sm">
        <div className="relative">
          <Search className="absolute left-3 top-1/2 -translate-y-1/2 text-secondary-400" size={20} />
          <input
            type="text"
            placeholder="Search restaurants by name or cuisine..."
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
            className="w-full pl-10 pr-4 py-2.5 rounded-xl border border-secondary-200 focus:ring-2 focus:ring-primary-500 focus:border-transparent outline-none"
          />
        </div>
      </div>

      {/* Restaurants Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        {filteredRestaurants.map((restaurant) => (
          <div key={restaurant.id} className="bg-white rounded-2xl border border-secondary-100 shadow-sm overflow-hidden hover:shadow-md transition-shadow">
            {/* Image Placeholder */}
            <div className="h-48 bg-gradient-to-br from-primary-100 to-primary-200 flex items-center justify-center">
              <span className="text-4xl font-bold text-primary-600">{restaurant.name.charAt(0)}</span>
            </div>

            {/* Content */}
            <div className="p-6">
              <div className="flex items-start justify-between mb-3">
                <div>
                  <h3 className="text-lg font-bold text-secondary-900">{restaurant.name}</h3>
                  <p className="text-sm text-secondary-500">{restaurant.cuisine}</p>
                </div>
                <span className={`px-2.5 py-1 rounded-full text-xs font-medium ${
                  restaurant.status === 'active'
                    ? 'bg-green-100 text-green-700'
                    : 'bg-yellow-100 text-yellow-700'
                }`}>
                  {restaurant.status.charAt(0).toUpperCase() + restaurant.status.slice(1)}
                </span>
              </div>

              <div className="space-y-2 mb-4">
                <div className="flex items-center space-x-2 text-sm text-secondary-600">
                  <Star size={16} className="text-yellow-500" fill="currentColor" />
                  <span className="font-medium">{restaurant.rating}</span>
                  <span>·</span>
                  <span>{restaurant.orders} orders</span>
                </div>
                <div className="flex items-center space-x-2 text-sm text-secondary-600">
                  <MapPin size={16} />
                  <span>{restaurant.location}</span>
                </div>
                <div className="flex items-center space-x-2 text-sm text-secondary-600">
                  <DollarSign size={16} />
                  <span>{restaurant.price}</span>
                </div>
              </div>

              {/* Actions */}
              <div className="flex space-x-2">
                <button className="flex-1 flex items-center justify-center space-x-2 px-4 py-2 border border-secondary-200 rounded-lg hover:bg-secondary-50 transition-colors">
                  <Edit size={16} />
                  <span className="text-sm font-medium">Edit</span>
                </button>
                <button className="flex-1 flex items-center justify-center space-x-2 px-4 py-2 border border-red-200 text-red-600 rounded-lg hover:bg-red-50 transition-colors">
                  <Trash2 size={16} />
                  <span className="text-sm font-medium">Delete</span>
                </button>
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};

export default Restaurants;
