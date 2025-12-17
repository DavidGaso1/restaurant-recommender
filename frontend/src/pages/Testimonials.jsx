import React from 'react';
import { Star, Quote } from 'lucide-react';

const Testimonials = () => {
  const testimonials = [
    {
      id: 1,
      name: "Jessica M.",
      role: "Fitness Enthusiast",
      content: "NutriDine has completely changed how I eat out. I can finally find meals that fit my macros without guessing. The AI recommendations are spot on!",
      rating: 5,
      image: "https://ui-avatars.com/api/?name=Jessica+M&background=random"
    },
    {
      id: 2,
      name: "David K.",
      role: "Busy Professional",
      content: "As someone with a gluten allergy, finding safe places to eat was a nightmare. NutriDine makes it incredibly easy to filter for safe options. Highly recommended!",
      rating: 5,
      image: "https://ui-avatars.com/api/?name=David+K&background=random"
    },
    {
      id: 3,
      name: "Sarah L.",
      role: "Foodie",
      content: "I love discovering new restaurants, and NutriDine helps me find hidden gems that are also healthy. The interface is beautiful and easy to use.",
      rating: 4,
      image: "https://ui-avatars.com/api/?name=Sarah+L&background=random"
    },
    {
      id: 4,
      name: "Michael R.",
      role: "Weight Loss Journey",
      content: "I've lost 10 pounds in 2 months just by making better choices with NutriDine. The health scores really help me understand what I'm eating.",
      rating: 5,
      image: "https://ui-avatars.com/api/?name=Michael+R&background=random"
    }
  ];

  return (
    <div className="min-h-screen bg-secondary-50 py-12">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="text-center mb-16">
          <h1 className="text-3xl font-bold text-secondary-900 mb-4">What Our Users Say</h1>
          <p className="text-secondary-600 max-w-2xl mx-auto">
            Join thousands of happy users who are eating healthier and living better with NutriDine.
          </p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
          {testimonials.map(testimonial => (
            <div key={testimonial.id} className="bg-white p-8 rounded-2xl shadow-sm border border-secondary-100 relative">
              <Quote className="absolute top-8 right-8 text-primary-100" size={48} />
              
              <div className="flex items-center space-x-1 text-yellow-400 mb-6">
                {[...Array(5)].map((_, i) => (
                  <Star key={i} size={20} fill={i < testimonial.rating ? "currentColor" : "none"} className={i < testimonial.rating ? "" : "text-secondary-200"} />
                ))}
              </div>

              <p className="text-secondary-700 text-lg leading-relaxed mb-8 relative z-10">
                "{testimonial.content}"
              </p>

              <div className="flex items-center">
                <img src={testimonial.image} alt={testimonial.name} className="w-12 h-12 rounded-full mr-4" />
                <div>
                  <h4 className="font-bold text-secondary-900">{testimonial.name}</h4>
                  <p className="text-sm text-secondary-500">{testimonial.role}</p>
                </div>
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};

export default Testimonials;
