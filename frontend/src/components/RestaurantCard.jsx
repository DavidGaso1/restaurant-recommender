import { Link } from 'react-router-dom';
import { Star, Clock, MapPin, Leaf, Heart, Plus, ShoppingBag } from 'lucide-react';
import { useFavoriteStore } from '@/store';
import { useOrderStore } from '@/stores/payment';
import { toast } from 'react-hot-toast';

const RestaurantCard = ({ item }) => {
  const { addToCart } = useOrderStore();
  const { isFavorite, toggleFavorite } = useFavoriteStore();
  
  const {
    item_id,
    name,
    restaurant,
    cuisine,
    nutrition,
    dietary_tags,
    health_score,
    price
  } = item;

  const isFav = isFavorite(item_id);

  const handleFavorite = (e) => {
    e.preventDefault();
    e.stopPropagation();
    toggleFavorite(item);
  };

  const handleAddToCart = (e) => {
    e.preventDefault();
    e.stopPropagation();
    addToCart(item);
    toast.success(`Added ${name} to cart`);
  };

  // Calculate a simple health score color if not provided
  const getHealthColor = (score) => {
    if (score >= 80) return 'bg-emerald-100 text-emerald-700';
    if (score >= 60) return 'bg-yellow-100 text-yellow-700';
    return 'bg-red-100 text-red-700';
  };

  return (
    <Link 
      to={`/restaurant/${item_id}`}
      className="group bg-white rounded-2xl border border-secondary-100 overflow-hidden hover:shadow-xl transition-all duration-300 transform hover:-translate-y-1 flex flex-col h-full relative"
    >
      {/* Image Placeholder */}
      <div className="h-48 bg-secondary-100 relative overflow-hidden">
        <div className="absolute inset-0 bg-gradient-to-t from-black/60 to-transparent z-10" />
        <img 
          src={`https://source.unsplash.com/800x600/?${cuisine},food`} 
          alt={name}
          className="w-full h-full object-cover group-hover:scale-105 transition-transform duration-500"
          onError={(e) => {
            e.target.src = 'https://images.unsplash.com/photo-1546069901-ba9599a7e63c?ixlib=rb-4.0.3&auto=format&fit=crop&w=800&q=80';
          }}
        />
        
        {/* Health Score Badge */}
        <div className="absolute top-4 left-4 z-20">
          <span className={`px-3 py-1 rounded-full text-xs font-bold uppercase tracking-wide ${getHealthColor(health_score || 70)}`}>
            Health Score: {health_score || 70}
          </span>
        </div>

        {/* Favorite Button */}
        <button
          onClick={handleFavorite}
          className={`absolute top-4 right-4 z-30 p-2 rounded-full backdrop-blur-md transition-all duration-200 ${
            isFav 
              ? 'bg-red-500 text-white shadow-lg scale-110' 
              : 'bg-white/30 text-white hover:bg-white hover:text-red-500'
          }`}
        >
          <Heart size={18} className={isFav ? 'fill-current' : ''} />
        </button>
        
        <div className="absolute bottom-4 left-4 z-20 text-white">
          <h3 className="font-bold text-lg mb-1">{restaurant}</h3>
          <div className="flex items-center text-xs text-white/80 space-x-2">
            <span className="flex items-center"><MapPin size={12} className="mr-1" /> 1.2 km</span>
            <span className="flex items-center"><Clock size={12} className="mr-1" /> 20-30 min</span>
          </div>
        </div>
      </div>

      <div className="p-5 flex-grow flex flex-col">
        <div className="flex justify-between items-start mb-2">
          <h4 className="font-display font-bold text-xl text-secondary-900 group-hover:text-primary-600 transition-colors line-clamp-1">
            {name}
          </h4>
          <div className="flex items-center bg-secondary-50 px-2 py-1 rounded-lg">
            <Star size={14} className="text-yellow-400 fill-yellow-400 mr-1" />
            <span className="text-xs font-bold text-secondary-700">4.5</span>
          </div>
        </div>

        <p className="text-sm text-secondary-500 mb-4 capitalize">
          {cuisine} • {nutrition?.calories || 0} kcal
        </p>

        <div className="flex flex-wrap gap-2 mb-4">
          {dietary_tags?.slice(0, 3).map((tag) => (
            <span 
              key={tag} 
              className="inline-flex items-center px-2.5 py-1 rounded-md bg-secondary-50 text-secondary-600 text-xs font-medium border border-secondary-100"
            >
              {tag === 'vegetarian' && <Leaf size={10} className="mr-1 text-green-500" />}
              {tag}
            </span>
          ))}
        </div>

        <div className="mt-auto flex items-center justify-between pt-4 border-t border-secondary-100">
          <div className="text-lg font-bold text-secondary-900">
            ₦{(price || 0).toLocaleString()}
          </div>
          <button
            onClick={handleAddToCart}
            className="flex items-center px-4 py-2 bg-primary-600 text-white rounded-xl hover:bg-primary-700 transition-colors shadow-sm font-semibold text-sm group-hover:shadow-md"
          >
            <Plus size={16} className="mr-1" /> Add
          </button>
        </div>
      </div>
    </Link>
  );
};

export default RestaurantCard;
