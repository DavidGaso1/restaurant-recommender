import React from 'react';
import { ChefHat, Users, Heart, Globe } from 'lucide-react';

const About = () => {
  return (
    <div className="bg-white">
      {/* Hero Section */}
      <div className="relative bg-primary-600 py-20 text-white overflow-hidden">
        <div className="absolute inset-0 bg-black/10"></div>
        <div className="relative max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 text-center">
          <h1 className="text-4xl md:text-5xl font-bold font-display mb-6">Revolutionizing How You Eat</h1>
          <p className="text-xl text-primary-100 max-w-2xl mx-auto">
            NutriDine combines advanced AI with nutritional science to help you make smarter, healthier food choices every day.
          </p>
        </div>
      </div>

      {/* Mission Section */}
      <div className="py-16 max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="text-center mb-16">
          <h2 className="text-3xl font-bold text-secondary-900 mb-4">Our Mission</h2>
          <p className="text-lg text-secondary-600 max-w-3xl mx-auto">
            To empower everyone to live a healthier life through personalized nutrition, making healthy eating accessible, enjoyable, and effortless.
          </p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-12">
          <FeatureCard 
            icon={<ChefHat size={32} />}
            title="Culinary Excellence"
            description="We partner with top-rated restaurants to bring you meals that are not only healthy but delicious."
          />
          <FeatureCard 
            icon={<Heart size={32} />}
            title="Health First"
            description="Your well-being is our priority. Our AI analyzes every meal to ensure it meets your nutritional needs."
          />
          <FeatureCard 
            icon={<Globe size={32} />}
            title="Cultural Diversity"
            description="We celebrate local flavors, offering recommendations that respect your cultural and dietary preferences."
          />
        </div>
      </div>

      {/* Team Section */}
      <div className="bg-secondary-50 py-16">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <h2 className="text-3xl font-bold text-secondary-900 mb-12 text-center">Meet the Team</h2>
          <div className="grid grid-cols-1 md:grid-cols-4 gap-8">
            <TeamMember name="Davidson Ahuruezenma" role="Founder & CEO" />
            <TeamMember name="Sarah Johnson" role="Head of Nutrition" />
            <TeamMember name="David Chen" role="Lead AI Engineer" />
            <TeamMember name="Amara Okeke" role="Community Manager" />
          </div>
        </div>
      </div>
    </div>
  );
};

const FeatureCard = ({ icon, title, description }) => (
  <div className="text-center p-6 rounded-2xl bg-white border border-secondary-100 shadow-sm hover:shadow-md transition-shadow">
    <div className="inline-flex items-center justify-center w-16 h-16 rounded-full bg-primary-50 text-primary-600 mb-6">
      {icon}
    </div>
    <h3 className="text-xl font-bold text-secondary-900 mb-3">{title}</h3>
    <p className="text-secondary-600 leading-relaxed">{description}</p>
  </div>
);

const TeamMember = ({ name, role }) => (
  <div className="bg-white p-6 rounded-xl text-center shadow-sm border border-secondary-100">
    <div className="w-24 h-24 bg-secondary-200 rounded-full mx-auto mb-4 overflow-hidden">
      <img src={`https://ui-avatars.com/api/?name=${name}&background=random`} alt={name} className="w-full h-full object-cover" />
    </div>
    <h3 className="font-bold text-lg text-secondary-900">{name}</h3>
    <p className="text-primary-600 text-sm">{role}</p>
  </div>
);

export default About;
