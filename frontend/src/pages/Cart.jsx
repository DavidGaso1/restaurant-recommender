import { useState, useEffect } from 'react';
import { useAuthStore } from '@/store';
import { useOrderStore } from '@/stores/payment';
import { usePaymentStore } from '@/stores/payment';
import { Trash2, Plus, Minus, ShoppingBag, ArrowRight } from 'lucide-react';
import { Link, useNavigate } from 'react-router-dom';

const Cart = () => {
  const navigate = useNavigate();
  const { user, token } = useAuthStore();
  const { cart, updateQuantity, removeFromCart, getCartTotal, createOrder, clearCart } = useOrderStore();
  const { balance, fetchBalance } = usePaymentStore();
  const [deliveryAddress, setDeliveryAddress] = useState('');
  const [notes, setNotes] = useState('');
  const [isSubmitting, setIsSubmitting] = useState(false);

  useEffect(() => {
    if (token) {
      fetchBalance(token);
    }
  }, [token]);

  const handleCheckout = async () => {
    if (!deliveryAddress) {
      alert('Please enter a delivery address');
      return;
    }

    const total = getCartTotal();
    if (balance < total) {
      alert('Insufficient balance. Please fund your account.');
      navigate('/fund-account');
      return;
    }

    if (cart.length === 0) {
      alert('Your cart is empty');
      return;
    }

    // Get restaurant_id from first item (assuming all items from same restaurant)
    const restaurantId = cart[0].restaurant_id || 'restaurant_001';

    setIsSubmitting(true);
    try {
      await createOrder(restaurantId, deliveryAddress, notes, token);
      alert('Order placed successfully!');
      // Refresh balance
      await fetchBalance(token);
      navigate('/orders');
    } catch (error) {
      alert(`Failed to place order: ${error.message}`);
    } finally {
      setIsSubmitting(false);
    }
  };

  const formatCurrency = (amount) => `₦${amount?.toLocaleString('en-NG', { minimumFractionDigits: 2 })}`;

  if (cart.length === 0) {
    return (
      <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
        <div className="text-center py-16">
          <ShoppingBag size={80} className="mx-auto text-secondary-300 mb-4" />
          <h2 className="text-2xl font-bold text-secondary-900 mb-2">Your cart is empty</h2>
          <p className="text-secondary-600 mb-8">Add some delicious items to get started!</p>
          <Link to="/search" className="btn btn-primary">
            Browse Restaurants
          </Link>
        </div>
      </div>
    );
  }

  const total = getCartTotal();

  return (
    <div className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-secondary-900">Shopping Cart</h1>
        <p className="text-secondary-600 mt-2">{cart.length} item(s) in your cart</p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        {/* Cart Items */}
        <div className="lg:col-span-2 space-y-4">
          {cart.map((item) => (
            <div key={item.item_id} className="bg-white rounded-2xl border border-secondary-100 p-6 shadow-sm">
              <div className="flex items-center gap-4">
                {/* Item Image */}
                <div className="w-24 h-24 rounded-lg bg-secondary-100 flex-shrink-0 overflow-hidden">
                  {item.image_url ? (
                    <img src={item.image_url} alt={item.name} className="w-full h-full object-cover" />
                  ) : (
                    <div className="w-full h-full flex items-center justify-center text-3xl">
                      🍽️
                    </div>
                  )}
                </div>

                {/* Item Details */}
                <div className="flex-grow">
                  <h3 className="font-bold text-secondary-900 text-lg">{item.name}</h3>
                  <p className="text-sm text-secondary-600">{item.restaurant || 'Restaurant'}</p>
                  <p className="text-primary-600 font-bold mt-2">{formatCurrency(item.price)}</p>
                </div>

                {/* Quantity Controls */}
                <div className="flex items-center gap-3">
                  <button
                    onClick={() => updateQuantity(item.item_id, item.quantity - 1)}
                    className="p-2 rounded-lg bg-secondary-100 hover:bg-secondary-200 transition-colors"
                  >
                    <Minus size={16} />
                  </button>
                  <span className="text-lg font-bold w-8 text-center">{item.quantity}</span>
                  <button
                    onClick={() => updateQuantity(item.item_id, item.quantity + 1)}
                    className="p-2 rounded-lg bg-secondary-100 hover:bg-secondary-200 transition-colors"
                  >
                    <Plus size={16} />
                  </button>
                </div>

                {/* Subtotal & Remove */}
                <div className="text-right">
                  <p className="font-bold text-secondary-900 mb-2">
                    {formatCurrency(item.price * item.quantity)}
                  </p>
                  <button
                    onClick={() => removeFromCart(item.item_id)}
                    className="text-red-600 hover:text-red-700 p-2"
                  >
                    <Trash2 size={18} />
                  </button>
                </div>
              </div>
            </div>
          ))}
        </div>

        {/* Order Summary */}
        <div className="space-y-6">
          {/* Balance */}
          <div className="bg-white rounded-2xl border border-secondary-100 p-6 shadow-sm">
            <div className="flex justify-between items-center mb-2">
              <span className="text-sm text-secondary-600">Available Balance</span>
              <span className="font-bold text-secondary-900">{formatCurrency(balance)}</span>
            </div>
            {balance < total && (
              <div className="mt-3 p-3 bg-red-50 border border-red-200 rounded-lg">
                <p className="text-xs text-red-700">Insufficient balance</p>
                <Link to="/fund-account" className="text-xs text-primary-600 underline mt-1 block">
                  Fund your account
                </Link>
              </div>
            )}
          </div>

          {/* Delivery Details */}
          <div className="bg-white rounded-2xl border border-secondary-100 p-6 shadow-sm">
            <h3 className="font-bold text-secondary-900 mb-4">Delivery Details</h3>
            <div className="space-y-4">
              <div>
                <label className="block text-sm font-medium text-secondary-700 mb-2">
                  Delivery Address *
                </label>
                <textarea
                  value={deliveryAddress}
                  onChange={(e) => setDeliveryAddress(e.target.value)}
                  className="w-full px-3 py-2 rounded-lg border border-secondary-200 focus:border-primary-500 focus:ring-2 focus:ring-primary-200"
                  rows="3"
                  placeholder="Enter your delivery address"
                  required
                />
              </div>
              <div>
                <label className="block text-sm font-medium text-secondary-700 mb-2">
                  Special Instructions
                </label>
                <textarea
                  value={notes}
                  onChange={(e) => setNotes(e.target.value)}
                  className="w-full px-3 py-2 rounded-lg border border-secondary-200 focus:border-primary-500 focus:ring-2 focus:ring-primary-200"
                  rows="2"
                  placeholder="Any special requests? (optional)"
                />
              </div>
            </div>
          </div>

          {/* Order Summary */}
          <div className="bg-white rounded-2xl border border-secondary-100 p-6 shadow-sm">
            <h3 className="font-bold text-secondary-900 mb-4">Order Summary</h3>
            <div className="space-y-3 mb-4">
              <div className="flex justify-between text-sm">
                <span className="text-secondary-600">Subtotal</span>
                <span className="font-medium">{formatCurrency(total)}</span>
              </div>
              <div className="flex justify-between text-sm">
                <span className="text-secondary-600">Delivery Fee</span>
                <span className="font-medium text-green-600">Free</span>
              </div>
              <div className="pt-3 border-t border-secondary-200">
                <div className="flex justify-between">
                  <span className="font-bold text-secondary-900">Total</span>
                  <span className="font-bold text-primary-600 text-xl">{formatCurrency(total)}</span>
                </div>
              </div>
            </div>

            <button
              onClick={handleCheckout}
              disabled={isSubmitting || balance < total || !deliveryAddress}
              className="btn btn-primary w-full"
            >
              {isSubmitting ? 'Processing...' : 'Place Order'}
              <ArrowRight size={18} className="ml-2" />
            </button>
          </div>
        </div>
      </div>
    </div>
  );
};

export default Cart;
