import { useState, useEffect } from 'react';
import { useSearchParams } from 'react-router-dom';
import { Search as SearchIcon, Filter, X } from 'lucide-react';
import RestaurantCard from '@/components/RestaurantCard';
import { api } from '@/api';

const Search = () => {
  const [searchParams, setSearchParams] = useSearchParams();
  const [items, setItems] = useState([]);
  const [loading, setLoading] = useState(true);
  const [filters, setFilters] = useState({
    cuisines: searchParams.get('cuisine')?.split(',').filter(Boolean) || [],
    dietaryTags: searchParams.get('dietary')?.split(',').filter(Boolean) || [],
    search: searchParams.get('q') || ''
  });

  useEffect(() => {
    let active = true;
    const fetchItems = async () => {
      setLoading(true);
      try {
        const data = await api.items.list({
          cuisine: filters.cuisines.join(','),
          dietary_tag: filters.dietaryTags.join(','),
          q: filters.search
        });
        
        if (active) {
          setItems(data.items || []);
        }
      } catch (error) {
        console.error('Failed to fetch items:', error);
      } finally {
        if (active) {
          setLoading(false);
        }
      }
    };

    const timeoutId = setTimeout(() => {
        fetchItems();
    }, 300); // 300ms debounce

    return () => {
        active = false;
        clearTimeout(timeoutId);
    };
  }, [filters]);

  const handleSearch = (e) => {
    e.preventDefault();
    setSearchParams({ 
      q: filters.search, 
      cuisine: filters.cuisines.join(','),
      dietary: filters.dietaryTags.join(',')
    });
  };

  const toggleCuisine = (cuisine) => {
    setFilters(prev => ({
      ...prev,
      cuisines: prev.cuisines.includes(cuisine)
        ? prev.cuisines.filter(c => c !== cuisine)
        : [...prev.cuisines, cuisine]
    }));
  };

  const toggleDietary = (tag) => {
    setFilters(prev => ({
      ...prev,
      dietaryTags: prev.dietaryTags.includes(tag)
        ? prev.dietaryTags.filter(t => t !== tag)
        : [...prev.dietaryTags, tag]
    }));
  };


  const cuisines = ['Italian', 'Asian', 'Mexican', 'Mediterranean', 'American', 'Nigerian'];
  const dietaryTags = ['vegetarian', 'vegan', 'gluten-free', 'keto', 'pescatarian'];

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
      {/* Header */}
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-secondary-900 mb-4">Find Your Next Meal</h1>
        
        {/* Search Bar */}
        <form onSubmit={handleSearch} className="relative max-w-2xl">
          <input
            type="text"
            placeholder="Search for food, restaurants, or cuisines..."
            className="w-full pl-12 pr-4 py-4 rounded-xl border border-secondary-200 shadow-sm focus:ring-2 focus:ring-primary-500 focus:border-transparent transition-all text-lg"
            value={filters.search}
            onChange={(e) => setFilters({ ...filters, search: e.target.value })}
          />
          <SearchIcon className="absolute left-4 top-1/2 -translate-y-1/2 text-secondary-400" size={24} />
          <button type="submit" className="absolute right-2 top-2 bottom-2 btn btn-primary rounded-lg px-6">
            Search
          </button>
        </form>
      </div>

      <div className="flex flex-col lg:flex-row gap-8">
        {/* Filters Sidebar */}
        <aside className="w-full lg:w-64 flex-shrink-0 space-y-8">
          <div>
            <h3 className="font-bold text-secondary-900 mb-4 flex items-center">
              <Filter size={18} className="mr-2" /> Filters
            </h3>
            
            <div className="space-y-6">
              {/* Cuisine Filter */}
              <div>
                <h4 className="text-sm font-semibold text-secondary-700 mb-3">
                  Cuisine {filters.cuisines.length > 0 && `(${filters.cuisines.length})`}
                </h4>
                <div className="space-y-2">
                  {cuisines.map(c => (
                    <label key={c} className="flex items-center space-x-2 cursor-pointer group">
                      <input
                        type="checkbox"
                        checked={filters.cuisines.includes(c)}
                        onChange={() => toggleCuisine(c)}
                        className="form-checkbox h-4 w-4 text-primary-600 rounded focus:ring-primary-500"
                      />
                      <span className="text-secondary-600 group-hover:text-secondary-900 transition-colors">{c}</span>
                    </label>
                  ))}
                </div>
              </div>

              {/* Dietary Filter */}
              <div>
                <h4 className="text-sm font-semibold text-secondary-700 mb-3">
                  Dietary {filters.dietaryTags.length > 0 && `(${filters.dietaryTags.length})`}
                </h4>
                <div className="space-y-2">
                  {dietaryTags.map(tag => (
                    <label key={tag} className="flex items-center space-x-2 cursor-pointer group">
                      <input
                        type="checkbox"
                        checked={filters.dietaryTags.includes(tag)}
                        onChange={() => toggleDietary(tag)}
                        className="form-checkbox h-4 w-4 text-primary-600 rounded focus:ring-primary-500"
                      />
                      <span className="text-secondary-600 group-hover:text-secondary-900 transition-colors capitalize">{tag}</span>
                    </label>
                  ))}
                </div>
              </div>

              {/* Clear Filters */}
              {(filters.cuisines.length > 0 || filters.dietaryTags.length > 0) && (
                <button
                  onClick={() => setFilters({ ...filters, cuisines: [], dietaryTags: [] })}
                  className="text-sm text-red-600 hover:text-red-700 flex items-center font-medium"
                >
                  <X size={14} className="mr-1" /> Clear all filters
                </button>
              )}
            </div>
          </div>
        </aside>

        {/* Results Grid */}
        <div className="flex-grow">
          <div className="flex justify-between items-center mb-6">
            <p className="text-secondary-500">
              Showing <span className="font-bold text-secondary-900">{items.length}</span> results
            </p>
            <select className="bg-white border border-secondary-200 rounded-lg px-3 py-2 text-sm focus:ring-2 focus:ring-primary-500 focus:outline-none">
              <option>Recommended</option>
              <option>Health Score: High to Low</option>
              <option>Rating: High to Low</option>
            </select>
          </div>

          {loading ? (
            <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-6">
              {[1, 2, 3, 4, 5, 6].map(i => (
                <div key={i} className="bg-white rounded-2xl h-96 animate-pulse border border-secondary-100">
                  <div className="h-48 bg-secondary-100 rounded-t-2xl" />
                  <div className="p-5 space-y-4">
                    <div className="h-6 bg-secondary-100 rounded w-3/4" />
                    <div className="h-4 bg-secondary-100 rounded w-1/2" />
                    <div className="h-20 bg-secondary-100 rounded w-full" />
                  </div>
                </div>
              ))}
            </div>
          ) : items.length > 0 ? (
            <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-6">
              {items.map(item => (
                <RestaurantCard key={item.item_id} item={item} />
              ))}
            </div>
          ) : (
            <div className="text-center py-20 bg-white rounded-2xl border border-secondary-100 border-dashed">
              <div className="bg-secondary-50 w-16 h-16 rounded-full flex items-center justify-center mx-auto mb-4">
                <SearchIcon size={32} className="text-secondary-400" />
              </div>
              <h3 className="text-lg font-bold text-secondary-900 mb-2">No results found</h3>
              <p className="text-secondary-500">Try adjusting your filters or search terms.</p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default Search;
