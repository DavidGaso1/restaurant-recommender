import { useState, useEffect } from 'react';
import { useAuthStore } from '@/store';
import { useOrderStore } from '@/stores/payment';
import { Clock, Package, CheckCircle, XCircle, ChevronDown, ChevronUp } from 'lucide-react';
import { Link } from 'react-router-dom';

const OrderHistory = () => {
  const { token } = useAuthStore();
  const { orders, getOrders, isLoading } = useOrderStore();
  const [expandedOrder, setExpandedOrder] = useState(null);

  useEffect(() => {
    if (token) {
      getOrders(token);
    }
  }, [token]);

  const formatCurrency = (amount) => `₦${amount?.toLocaleString('en-NG', { minimumFractionDigits: 2 })}`;

  const getStatusIcon = (status) => {
    const icons = {
      pending: <Clock className="text-yellow-600" size={20} />,
      confirmed: <Package className="text-blue-600" size={20} />,
      preparing: <Package className="text-orange-600" size={20} />,
      ready: <Package className="text-green-600" size={20} />,
      delivered: <CheckCircle className="text-green-600" size={20} />,
      cancelled: <XCircle className="text-red-600" size={20} />
    };
    return icons[status] || icons.pending;
  };

  const getStatusBadge = (status) => {
    const badges = {
      pending: 'bg-yellow-100 text-yellow-700',
      confirmed: 'bg-blue-100 text-blue-700',
      preparing: 'bg-orange-100 text-orange-700',
      ready: 'bg-green-100 text-green-700',
      delivered: 'bg-emerald-100 text-emerald-700',
      cancelled: 'bg-red-100 text-red-700'
    };
    return badges[status] || 'bg-gray-100 text-gray-700';
  };

  return (
    <div className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-secondary-900">Order History</h1>
        <p className="text-secondary-600 mt-2">View and track your orders</p>
      </div>

      {isLoading ? (
        <div className="text-center py-12">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600 mx-auto"></div>
          <p className="text-secondary-600 mt-4">Loading orders...</p>
        </div>
      ) : orders.length === 0 ? (
        <div className="bg-white rounded-2xl border border-secondary-100 p-12 text-center shadow-sm">
          <Package size={64} className="mx-auto text-secondary-300 mb-4" />
          <h3 className="text-xl font-bold text-secondary-900 mb-2">No orders yet</h3>
          <p className="text-secondary-600 mb-6">Start ordering to see your history here</p>
          <Link to="/" className="btn btn-primary">
            Browse Restaurants
          </Link>
        </div>
      ) : (
        <div className="space-y-4">
          {orders.map((order) => (
            <div key={order.order_id} className="bg-white rounded-2xl border border-secondary-100 shadow-sm overflow-hidden">
              {/* Order Header */}
              <div className="p-6">
                <div className="flex items-center justify-between">
                  <div className="flex-grow">
                    <div className="flex items-center gap-3 mb-2">
                      {getStatusIcon(order.status)}
                      <span className={`text-sm px-3 py-1 rounded-full font-medium ${getStatusBadge(order.status)}`}>
                        {order.status.charAt(0).toUpperCase() + order.status.slice(1)}
                      </span>
                    </div>
                    <h3 className="font-bold text-secondary-900">
                      Order #{order.order_id.slice(0, 12)}...
                    </h3>
                    <p className="text-sm text-secondary-600 mt-1">
                      {new Date(order.created_at).toLocaleDateString('en-NG', {
                        month: 'long',
                        day: 'numeric',
                        year: 'numeric',
                        hour: '2-digit',
                        minute: '2-digit'
                      })}
                    </p>
                    {order.delivery_address && (
                      <p className="text-sm text-secondary-500 mt-2">
                        📍 {order.delivery_address}
                      </p>
                    )}
                  </div>
                  
                  <div className="text-right">
                    <p className="text-2xl font-bold text-primary-600">
                      {formatCurrency(order.total_amount)}
                    </p>
                    <button
                      onClick={() => setExpandedOrder(expandedOrder === order.order_id ? null : order.order_id)}
                      className="mt-3 text-primary-600 hover:text-primary-700 text-sm font-medium flex items-center"
                    >
                      {expandedOrder === order.order_id ? 'Hide' : 'View'} Details
                      {expandedOrder === order.order_id ? 
                        <ChevronUp size={18} className="ml-1" /> : 
                        <ChevronDown size={18} className="ml-1" />
                      }
                    </button>
                  </div>
                </div>
              </div>

              {/* Expanded Order Details */}
              {expandedOrder === order.order_id && (
                <div className="border-t border-secondary-100 bg-secondary-50 p-6">
                  <h4 className="font-bold text-secondary-900 mb-4">Order Details</h4>
                  <div className="space-y-2">
                    <div className="flex justify-between text-sm">
                      <span className="text-secondary-600">Order ID:</span>
                      <span className="font-mono text-secondary-900">{order.order_id}</span>
                    </div>
                    <div className="flex justify-between text-sm">
                      <span className="text-secondary-600">Restaurant ID:</span>
                      <span className="font-mono text-secondary-900">{order.restaurant_id}</span>
                    </div>
                    {order.notes && (
                      <div className="pt-3 border-t border-secondary-200">
                        <p className="text-sm text-secondary-600 mb-1">Special Instructions:</p>
                        <p className="text-sm text-secondary-900">{order.notes}</p>
                      </div>
                    )}
                  </div>
                </div>
              )}
            </div>
          ))}
        </div>
      )}
    </div>
  );
};

export default OrderHistory;
