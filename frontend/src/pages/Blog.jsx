import React from 'react';
import { Calendar, User, ArrowRight } from 'lucide-react';

const Blog = () => {
  const posts = [
    {
      id: 1,
      title: "The Future of Personalized Nutrition",
      excerpt: "How AI is transforming the way we understand our dietary needs and making healthy eating easier than ever.",
      author: "Sarah Johnson",
      date: "Nov 20, 2025",
      image: "https://images.unsplash.com/photo-1490645935967-10de6ba17061?auto=format&fit=crop&w=800&q=80",
      category: "Technology"
    },
    {
      id: 2,
      title: "Top 10 Superfoods for Energy",
      excerpt: "Boost your daily energy levels naturally with these nutrient-dense foods available at your local restaurants.",
      author: "Dr. Michael Chen",
      date: "Nov 18, 2025",
      image: "https://images.unsplash.com/photo-1512621776951-a57141f2eefd?auto=format&fit=crop&w=800&q=80",
      category: "Nutrition"
    },
    {
      id: 3,
      title: "Understanding Macronutrients",
      excerpt: "A comprehensive guide to proteins, fats, and carbohydrates, and how to balance them in your diet.",
      author: "Emma Wilson",
      date: "Nov 15, 2025",
      image: "https://images.unsplash.com/photo-1505253758473-96b701d2cd3e?auto=format&fit=crop&w=800&q=80",
      category: "Education"
    },
    {
      id: 3,
      title: "Understanding Macronutrients",
      excerpt: "A comprehensive guide to proteins, fats, and carbohydrates, and how to balance them in your diet.",
      author: "Ige Dickson",
      date: "Nov 31, 2025",
      image: "https://images.unsplash.com/photo-1505253758473-96b701d2cd3e?auto=format&fit=crop&w=800&q=80",
      category: "Education"
    }
  ];

  return (
    <div className="min-h-screen bg-secondary-50 py-12">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="text-center mb-12">
          <h1 className="text-3xl font-bold text-secondary-900 mb-4">NutriDine Blog</h1>
          <p className="text-secondary-600 max-w-2xl mx-auto">
            Insights, tips, and news about nutrition, health, and technology.
          </p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-8">
          {posts.map(post => (
            <article key={post.id} className="bg-white rounded-2xl overflow-hidden shadow-sm border border-secondary-100 hover:shadow-md transition-shadow flex flex-col">
              <div className="h-48 overflow-hidden">
                <img src={post.image} alt={post.title} className="w-full h-full object-cover hover:scale-105 transition-transform duration-500" />
              </div>
              <div className="p-6 flex-1 flex flex-col">
                <div className="flex items-center space-x-4 text-xs text-secondary-500 mb-3">
                  <span className="bg-primary-50 text-primary-700 px-2 py-1 rounded-full font-medium">{post.category}</span>
                  <span className="flex items-center"><Calendar size={14} className="mr-1" /> {post.date}</span>
                </div>
                <h2 className="text-xl font-bold text-secondary-900 mb-3 line-clamp-2 hover:text-primary-600 transition-colors cursor-pointer">
                  {post.title}
                </h2>
                <p className="text-secondary-600 text-sm mb-4 line-clamp-3 flex-1">
                  {post.excerpt}
                </p>
                <div className="flex items-center justify-between pt-4 border-t border-secondary-50">
                  <div className="flex items-center text-sm text-secondary-500">
                    <User size={16} className="mr-2" />
                    {post.author}
                  </div>
                  <button className="text-primary-600 hover:text-primary-700 font-medium text-sm flex items-center">
                    Read More <ArrowRight size={16} className="ml-1" />
                  </button>
                </div>
              </div>
            </article>
          ))}
        </div>
      </div>
    </div>
  );
};

export default Blog;
