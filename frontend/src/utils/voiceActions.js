/**
 * Voice Action Handlers
 * Execute actions based on classified voice intents
 */

import axios from 'axios';

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

/**
 * Handle food ordering intent
 * @param {object} entities - Extracted entities from voice command
 * @param {object} user - Current user object
 * @returns {Promise<{success: boolean, message: string, data: any}>}
 */
export async function handleOrderFood(entities, user) {
  try {
    const { foodName, restaurantName, quantity } = entities;

    if (!foodName) {
      return {
        success: false,
        message: "I didn't catch the food name. What would you like to order?",
        requiresClarification: true
      };
    }

    // Search for the food item in the database
    const searchResponse = await axios.get(`${API_URL}/api/items`, {
      params: {
        search: foodName,
        restaurant: restaurantName || undefined
      }
    });

    const items = searchResponse.data.items || [];

    if (items.length === 0) {
      return {
        success: false,
        message: `I couldn't find "${foodName}" in our database. Would you like me to search for something similar?`,
        suggestions: [] // Could add similar items here
      };
    }

    // If multiple items found, return options
    if (items.length > 1 && !restaurantName) {
      return {
        success: true,
        message: `I found ${items.length} options for "${foodName}". Which one would you like?`,
        data: {
          action: 'show_options',
          items: items.slice(0, 5) // Limit to top 5
        }
      };
    }

    // Single item or restaurant specified - prepare to add to cart
    const selectedItem = items[0];
    
    return {
      success: true,
      message: `Great! ${selectedItem.name} from ${selectedItem.restaurant}. How many would you like to order?`,
      data: {
        action: 'confirm_order',
        item: selectedItem,
        quantity: quantity || 1
      }
    };

  } catch (error) {
    console.error('Order food error:', error);
    return {
      success: false,
      message: "Sorry, I had trouble processing your order. Please try again.",
      error: error.message
    };
  }
}

/**
 * Handle health question intent
 * @param {object} entities - Extracted entities from voice command
 * @param {object} user - Current user object
 * @returns {Promise<{success: boolean, message: string, data: any}>}
 */
export async function handleHealthQuestion(entities, user) {
  try {
    const { foodName } = entities;

    if (!foodName) {
      return {
        success: false,
        message: "What food would you like to know about?",
        requiresClarification: true
      };
    }

    // Call the health analysis API
    const response = await axios.post(`${API_URL}/api/analyze/food`, {
      food_name: foodName,
      dietary_preference: user?.dietary_preferences?.[0] || null,
      analysis_depth: 'standard'
    });

    const analysis = response.data;

    // Format response for speech
    const healthScore = analysis.health_score || 0;
    const scoreDescription = healthScore >= 80 ? 'very healthy' : 
                            healthScore >= 60 ? 'moderately healthy' : 
                            healthScore >= 40 ? 'okay in moderation' : 'not very healthy';

    const benefits = analysis.health_benefits?.slice(0, 2).join(', ') || 'some nutritional value';
    const concerns = analysis.considerations?.[0] || '';

    let message = `${foodName} is ${scoreDescription}, with a health score of ${healthScore} out of 100. `;
    message += `It provides ${benefits}. `;
    if (concerns) {
      message += `However, ${concerns}. `;
    }

    return {
      success: true,
      message,
      data: {
        action: 'show_health_analysis',
        analysis
      }
    };

  } catch (error) {
    console.error('Health question error:', error);
    return {
      success: false,
      message: "I couldn't analyze that food right now. Please try asking again.",
      error: error.message
    };
  }
}

/**
 * Handle restaurant search intent
 * @param {object} entities - Extracted entities from voice command
 * @param {object} user - Current user object
 * @returns {Promise<{success: boolean, message: string, data: any}>}
 */
export async function handleSearchRestaurant(entities, user) {
  try {
    const { cuisine, dietaryPreference, foodName } = entities;

    // Build search query
    let searchQuery = [];
    if (cuisine) searchQuery.push(cuisine);
    if (dietaryPreference) searchQuery.push(dietaryPreference);
    if (foodName) searchQuery.push(foodName);

    if (searchQuery.length === 0) {
      return {
        success: false,
        message: "What type of restaurant are you looking for?",
        requiresClarification: true
      };
    }

    // Search for restaurants
    const response = await axios.get(`${API_URL}/api/items`, {
      params: {
        cuisine: cuisine || undefined,
        dietary: dietaryPreference || undefined,
        search: foodName || undefined,
        limit: 10
      }
    });

    const items = response.data.items || [];

    // Get unique restaurants from items
    const restaurants = [...new Set(items.map(item => item.restaurant))];

    if (restaurants.length === 0) {
      return {
        success: false,
        message: `I couldn't find any restaurants matching "${searchQuery.join(' ')}". Would you like to try a different search?`,
      };
    }

    const restaurantCount = restaurants.length;
    const topRestaurants = restaurants.slice(0, 3).join(', ');

    let message = `I found ${restaurantCount} restaurant${restaurantCount > 1 ? 's' : ''} `;
    message += searchQuery.length > 0 ? `for ${searchQuery.join(' ')}. ` : '. ';
    
    if (restaurantCount <= 3) {
      message += `${topRestaurants}. `;
    } else {
      message += `Top options include ${topRestaurants}, and more. `;
    }

    return {
      success: true,
      message,
      data: {
        action: 'show_restaurants',
        restaurants,
        items
      }
    };

  } catch (error) {
    console.error('Restaurant search error:', error);
    return {
      success: false,
      message: "I had trouble searching for restaurants. Please try again.",
      error: error.message
    };
  }
}

/**
 * Handle unknown or unsupported intent
 * @param {string} originalText - The original voice command
 * @returns {Promise<{success: boolean, message: string}>}
 */
export async function handleUnknown(originalText) {
  return {
    success: false,
    message: "I'm not sure how to help with that. I can help you order food, answer health questions, or find restaurants. What would you like to do?",
    data: {
      action: 'show_help',
      suggestions: [
        "Order Jollof Rice",
        "Is pizza healthy for me?",
        "Find Nigerian restaurants near me"
      ]
    }
  };
}

/**
 * Main action dispatcher
 * @param {string} intent - Classified intent type
 * @param {object} entities - Extracted entities
 * @param {object} user - Current user object
 * @param {string} originalText - Original voice command
 * @returns {Promise<{success: boolean, message: string, data: any}>}
 */
export async function executeVoiceAction(intent, entities, user, originalText) {
  switch (intent) {
    case 'order_food':
      return handleOrderFood(entities, user);
    case 'health_question':
      return handleHealthQuestion(entities, user);
    case 'search_restaurant':
      return handleSearchRestaurant(entities, user);
    default:
      return handleUnknown(originalText);
  }
}

export default executeVoiceAction;
