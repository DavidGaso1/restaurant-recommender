import { Link } from 'react-router-dom';
import { ArrowRight, Search, Activity, Star, ChefHat } from 'lucide-react';

const Home = () => {
  return (
    <div className="flex flex-col">
      {/* Hero Section */}
      <section className="relative bg-white overflow-hidden">
        <div className="absolute inset-0 bg-gradient-to-br from-primary-50 to-secondary-50 z-0" />
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 relative z-10 pt-20 pb-24 lg:pt-32 lg:pb-40">
          <div className="text-center max-w-3xl mx-auto">
            <div className="inline-flex items-center px-3 py-1 rounded-full bg-primary-100 text-primary-700 text-sm font-medium mb-6 animate-fade-in">
              <Star size={16} className="mr-2 fill-primary-700" />
              AI-Powered Nutrition
            </div>
            <h1 className="text-5xl md:text-7xl font-display font-bold text-secondary-900 mb-6 leading-tight animate-slide-up">
              Eat Smarter, <br />
              <span className="text-transparent bg-clip-text bg-gradient-to-r from-primary-600 to-accent-600">
                Live Better
              </span>
            </h1>
            <p className="text-xl text-secondary-600 mb-10 leading-relaxed animate-slide-up" style={{ animationDelay: '0.1s' }}>
              Discover personalized restaurant recommendations tailored to your taste buds and health goals. 
              Let AI be your personal food guide.
            </p>
            <div className="flex flex-col sm:flex-row items-center justify-center gap-4 animate-slide-up" style={{ animationDelay: '0.2s' }}>
              <Link to="/search" className="btn btn-primary w-full sm:w-auto px-8 py-4 text-lg rounded-xl shadow-xl shadow-primary-500/20 hover:shadow-2xl hover:shadow-primary-500/30 transform hover:-translate-y-1 transition-all">
                <Search className="mr-2" size={20} />
                Find Food
              </Link>
              <Link to="/signup" className="btn btn-secondary w-full sm:w-auto px-8 py-4 text-lg rounded-xl hover:bg-white transform hover:-translate-y-1 transition-all">
                Get Started
              </Link>
            </div>
          </div>
        </div>
        
        {/* Decorative blobs */}
        <div className="absolute top-0 left-0 -translate-x-1/2 -translate-y-1/2 w-96 h-96 bg-primary-200 rounded-full mix-blend-multiply filter blur-3xl opacity-30 animate-pulse-slow" />
        <div className="absolute bottom-0 right-0 translate-x-1/2 translate-y-1/2 w-96 h-96 bg-accent-200 rounded-full mix-blend-multiply filter blur-3xl opacity-30 animate-pulse-slow" style={{ animationDelay: '1s' }} />
      </section>

      {/* Features Section */}
      <section className="py-24 bg-white">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center mb-16">
            <h2 className="text-3xl md:text-4xl font-bold text-secondary-900 mb-4">
              Why Choose NutriDine?
            </h2>
            <p className="text-lg text-secondary-600 max-w-2xl mx-auto">
              We combine advanced AI with nutritional science to help you make better food choices without sacrificing flavor.
            </p>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
            <FeatureCard
              icon={<ChefHat size={32} className="text-primary-600" />}
              title="Smart Recommendations"
              description="Our hybrid algorithm learns your preferences to suggest dishes you'll love from local restaurants."
            />
            <FeatureCard
              icon={<Activity size={32} className="text-accent-600" />}
              title="Health Analysis"
              description="Get instant nutritional insights and health scores for any menu item before you order."
            />
            <FeatureCard
              icon={<Star size={32} className="text-yellow-500" />}
              title="Personalized Plans"
              description="Receive daily meal advice that balances your macros and fits your dietary restrictions."
            />
          </div>
        </div>
      </section>

      {/* CTA Section */}
      <section className="py-24 bg-secondary-900 text-white relative overflow-hidden">
        <div className="absolute inset-0 bg-[url('https://images.unsplash.com/photo-1498837167922-ddd27525d352?ixlib=rb-4.0.3&auto=format&fit=crop&w=2070&q=80')] bg-cover bg-center opacity-10" />
        <div className="max-w-4xl mx-auto px-4 text-center relative z-10">
          <h2 className="text-3xl md:text-5xl font-bold mb-6">
            Ready to transform your dining experience?
          </h2>
          <p className="text-xl text-secondary-300 mb-10">
            Join thousands of foodies who are eating healthier and tastier meals every day.
          </p>
          <Link to="/signup" className="inline-flex items-center px-8 py-4 rounded-xl bg-primary-600 text-white font-bold text-lg hover:bg-primary-500 transition-colors shadow-lg shadow-primary-900/50">
            Get Started Now <ArrowRight className="ml-2" size={20} />
          </Link>
        </div>
      </section>
    </div>
  );
};

const FeatureCard = ({ icon, title, description }) => (
  <div className="p-8 rounded-2xl bg-secondary-50 border border-secondary-100 hover:shadow-lg hover:bg-white transition-all duration-300 group">
    <div className="w-14 h-14 rounded-xl bg-white shadow-sm flex items-center justify-center mb-6 group-hover:scale-110 transition-transform duration-300">
      {icon}
    </div>
    <h3 className="text-xl font-bold text-secondary-900 mb-3">{title}</h3>
    <p className="text-secondary-600 leading-relaxed">
      {description}
    </p>
  </div>
);

export default Home;
