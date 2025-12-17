import { useState, useEffect } from 'react';
import { useParams, Link } from 'react-router-dom';
import { ArrowLeft, MapPin, Clock, Star, Share2, Heart, X, ShoppingBag } from 'lucide-react';
import { api } from '@/api';
import FoodAnalyzer from '@/components/FoodAnalyzer';
import { useOrderStore } from '@/stores/payment';
import { useFavoriteStore } from '@/store';
import { toast } from 'react-hot-toast';

const RestaurantDetail = () => {
  const { id } = useParams();
  const [item, setItem] = useState(null);
  const [loading, setLoading] = useState(true);
  const [similarItems, setSimilarItems] = useState([]);
  const [showImageModal, setShowImageModal] = useState(false);

  const { addToCart } = useOrderStore();
  const { isFavorite, toggleFavorite } = useFavoriteStore();

  useEffect(() => {
    const fetchData = async () => {
      setLoading(true);
      try {
        const itemData = await api.items.get(id);
        setItem(itemData);
        
        // Fetch similar items
        const similar = await api.recommendations.getSimilar(id);
        setSimilarItems(similar.similar_items || []);
      } catch (error) {
        console.error('Failed to fetch details:', error);
      } finally {
        setLoading(false);
      }
    };

    fetchData();
  }, [id]);

  if (loading) {
    return (
      <div className="max-w-7xl mx-auto px-4 py-8 animate-pulse">
        <div className="h-96 bg-secondary-200 rounded-3xl mb-8" />
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
          <div className="lg:col-span-2 space-y-4">
            <div className="h-10 bg-secondary-200 rounded w-3/4" />
            <div className="h-4 bg-secondary-200 rounded w-1/2" />
            <div className="h-64 bg-secondary-200 rounded" />
          </div>
          <div className="h-96 bg-secondary-200 rounded" />
        </div>
      </div>
    );
  }

  if (!item) return <div className="text-center py-20">Item not found</div>;

  return (
    <div className="pb-20">
      {/* Hero Image */}
      <div className="relative h-[400px] w-full">
        <div className="absolute inset-0 bg-gradient-to-t from-black/80 to-transparent z-10" />
        <img 
          src={`https://source.unsplash.com/1600x900/?${encodeURIComponent(item.name)},food`}
          alt={item.name}
          className="w-full h-full object-cover"
          onError={(e) => {
            e.target.src = 'https://images.unsplash.com/photo-1504674900247-0877df9cc836?ixlib=rb-4.0.3&auto=format&fit=crop&w=1600&q=80';
          }}
        />
        <div className="absolute top-6 left-6 z-20">
          <Link to="/search" className="btn bg-white/20 backdrop-blur-md text-white hover:bg-white/30 border-none">
            <ArrowLeft size={20} className="mr-2" /> Back to Search
          </Link>
        </div>
        
        <div className="absolute bottom-0 left-0 right-0 p-8 z-20 text-white max-w-7xl mx-auto">
          <div className="flex flex-col md:flex-row md:items-end justify-between gap-4">
            <div>
              <div className="flex items-center space-x-2 mb-2 text-white/80">
                <span className="bg-primary-600 px-3 py-1 rounded-full text-xs font-bold uppercase">
                  {item.cuisine}
                </span>
                <span>•</span>
                <span>{item.category}</span>
              </div>
              <h1 className="text-4xl md:text-5xl font-display font-bold mb-2">{item.name}</h1>
              <div className="flex items-center text-lg text-white/90">
                <MapPin size={20} className="mr-2" />
                {item.restaurant}
              </div>
            </div>
            
            <div className="flex gap-3">
              <button className="btn bg-white text-secondary-900 hover:bg-secondary-100 border-none">
                <Share2 size={20} className="mr-2" /> Share
              </button>
              
              <button 
                onClick={() => toggleFavorite(item)}
                className={`btn border-none transition-all ${
                  isFavorite(item.item_id)
                    ? 'bg-red-500 text-white hover:bg-red-600'
                    : 'bg-white text-secondary-900 hover:bg-secondary-100'
                }`}
              >
                <Heart size={20} className={`mr-2 ${isFavorite(item.item_id) ? 'fill-current' : ''}`} /> 
                {isFavorite(item.item_id) ? 'Saved' : 'Save'}
              </button>

              <button 
                onClick={() => {
                  addToCart(item);
                  toast.success(`Added ${item.name} to cart`);
                }}
                className="btn bg-primary-600 text-white hover:bg-primary-700 border-none shadow-lg shadow-primary-600/30"
              >
                <ShoppingBag size={20} className="mr-2" /> Add to Cart
              </button>
            </div>
          </div>
        </div>
      </div>

      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-12">
          {/* Main Content */}
          <div className="lg:col-span-2 space-y-12">
            {/* Description */}
            <section>
              <h2 className="text-2xl font-bold text-secondary-900 mb-4">About this dish</h2>
              <p className="text-secondary-600 leading-relaxed text-lg">
                A delicious {item.cuisine} specialty from {item.restaurant}. 
                Prepared with fresh ingredients including {item.ingredients.join(', ')}.
                Perfect for {item.dietary_tags.join(', ')} diets.
              </p>
            </section>

            {/* Nutrition Grid */}
            <section>
              <h2 className="text-2xl font-bold text-secondary-900 mb-6">Nutrition Facts</h2>
              <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                <NutritionCard label="Calories" value={item.nutrition?.calories} unit="kcal" />
                <NutritionCard label="Protein" value={item.nutrition?.protein} unit="g" />
                <NutritionCard label="Carbs" value={item.nutrition?.carbs} unit="g" />
                <NutritionCard label="Fat" value={item.nutrition?.fat} unit="g" />
              </div>
            </section>

            {/* Ingredients */}
            <section>
              <h2 className="text-2xl font-bold text-secondary-900 mb-6">Ingredients</h2>
              <div className="flex flex-wrap gap-3">
                {item.ingredients.map((ing, idx) => (
                  <span key={idx} className="px-4 py-2 rounded-xl bg-secondary-50 text-secondary-700 border border-secondary-100 capitalize">
                    {ing}
                  </span>
                ))}
              </div>
            </section>
          </div>

          {/* Sidebar */}
          <div className="space-y-8">
            {/* Health Analysis */}
            <FoodAnalyzer foodName={item.name} />

            {/* Restaurant Info */}
            <div className="bg-white p-6 rounded-2xl border border-secondary-100 shadow-sm">
              <h3 className="font-bold text-lg mb-4">Restaurant Info</h3>
              <div className="space-y-4">
                <div className="flex items-start">
                  <MapPin className="text-secondary-400 mr-3 mt-1" size={20} />
                  <div>
                    <p className="font-medium text-secondary-900">123 Culinary Ave</p>
                    <p className="text-sm text-secondary-500">New York, NY 10001</p>
                  </div>
                </div>
                <div className="flex items-center">
                  <Clock className="text-secondary-400 mr-3" size={20} />
                  <p className="text-secondary-600">Open today: 11:00 AM - 10:00 PM</p>
                </div>
                <div className="flex items-center">
                  <Star className="text-yellow-400 mr-3" size={20} />
                  <p className="text-secondary-600">4.8 (120+ reviews)</p>
                </div>
              </div>
              <button 
                className="w-full btn btn-secondary mt-6"
                onClick={() => setShowImageModal(true)}
              >
                View Menu
              </button>
            </div>
          </div>
        </div>
      </div>
      {/* Image Modal */}
      {showImageModal && (
        <div 
          className="fixed inset-0 z-50 flex items-center justify-center bg-black/90 p-4 backdrop-blur-sm transition-all duration-300"
          onClick={() => setShowImageModal(false)}
        >
          <button 
            className="absolute top-6 right-6 text-white/70 hover:text-white transition-colors"
            onClick={() => setShowImageModal(false)}
          >
            <X size={32} />
          </button>
          <img 
            src={`https://source.unsplash.com/1600x900/?${encodeURIComponent(item.name)},food`}
            alt={item.name}
            className="max-w-full max-h-[90vh] rounded-2xl shadow-2xl object-contain"
            onClick={(e) => e.stopPropagation()}
            onError={(e) => {
              e.target.src = 'https://images.unsplash.com/photo-1504674900247-0877df9cc836?ixlib=rb-4.0.3&auto=format&fit=crop&w=1600&q=80';
            }}
          />
        </div>
      )}
    </div>
  );
};

const NutritionCard = ({ label, value, unit }) => (
  <div className="bg-secondary-50 p-4 rounded-xl border border-secondary-100 text-center">
    <div className="text-2xl font-bold text-secondary-900">
      {value}<span className="text-sm text-secondary-500 font-normal ml-1">{unit}</span>
    </div>
    <div className="text-xs font-bold text-secondary-400 uppercase tracking-wider mt-1">{label}</div>
  </div>
);

export default RestaurantDetail;
