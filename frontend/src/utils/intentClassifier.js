/**
 * Intent Classification System for Voice Commands
 * Hybrid approach: AI-powered + keyword-based fallback
 */

// Intent types
export const INTENT_TYPES = {
  ORDER_FOOD: 'order_food',
  HEALTH_QUESTION: 'health_question',
  SEARCH_RESTAURANT: 'search_restaurant',
  UNKNOWN: 'unknown'
};

// Keyword patterns for fallback classification
const INTENT_PATTERNS = {
  [INTENT_TYPES.ORDER_FOOD]: [
    /\b(order|get|want|buy|add|purchase)\b.*\b(food|meal|dish|from)\b/i,
    /\b(add|put).*\b(to|in).*\b(cart|basket)\b/i,
    /\bget me\b/i,
    /\bi want\b/i,
    /\bcheckout\b/i
  ],
  [INTENT_TYPES.HEALTH_QUESTION]: [
    /\b(is|are).*\b(healthy|good|bad|safe)\b/i,
    /\bhow many\b.*\b(calories|carbs|protein|fat)\b/i,
    /\bshould i eat\b/i,
    /\bcan i eat\b/i,
    /\bnutrition|nutritional|nutrients\b/i,
    /\bbenefits?\b.*\bof\b/i,
    /\banalyze.*\b(meal|food|diet)\b/i
  ],
  [INTENT_TYPES.SEARCH_RESTAURANT]: [
    /\b(find|search|show|locate|where).*\b(restaurant|place|spot)\b/i,
    /\b(find|show|get).*\b(near me|nearby|around)\b/i,
    /\brestaurants?\b.*\b(that|with|serving)\b/i,
    /\b(italian|chinese|nigerian|indian|mexican|vegan|vegetarian|keto).*\brestaurant\b/i,
    /\bwhere can i (get|find|eat)\b/i
  ]
};

// Extract entities from text
function extractEntities(text, intent) {
  const entities = {
    foodName: null,
    restaurantName: null,
    cuisine: null,
    dietaryPreference: null,
    quantity: null
  };

  // Extract food names (simple approach: look for nouns after key verbs)
  const foodPatterns = [
    /\b(order|get|want|buy|eat)\s+([a-z\s]+?)(?:\s+from|\s+at|$)/i,
    /\bis\s+([a-z\s]+?)\s+healthy/i,
    /\bhow many.*in\s+([a-z\s]+)/i
  ];

  for (const pattern of foodPatterns) {
    const match = text.match(pattern);
    if (match && match[1]) {
      entities.foodName = match[1].trim();
      break;
    }
  }

  // Extract restaurant name
  const restaurantMatch = text.match(/\bfrom\s+([a-z\s]+?)(?:\s|$)/i);
  if (restaurantMatch) {
    entities.restaurantName = restaurantMatch[1].trim();
  }

  // Extract cuisine type
  const cuisines = ['italian', 'chinese', 'nigerian', 'indian', 'mexican', 'american', 'japanese', 'thai'];
  for (const cuisine of cuisines) {
    if (text.toLowerCase().includes(cuisine)) {
      entities.cuisine = cuisine;
      break;
    }
  }

  // Extract dietary preferences
  const dietaryPrefs = ['vegan', 'vegetarian', 'keto', 'gluten-free', 'halal', 'kosher', 'healthy'];
  for (const pref of dietaryPrefs) {
    if (text.toLowerCase().includes(pref)) {
      entities.dietaryPreference = pref;
      break;
    }
  }

  // Extract quantity
  const quantityMatch = text.match(/\b(\d+)\s+(of|pieces?|items?)/i);
  if (quantityMatch) {
    entities.quantity = parseInt(quantityMatch[1], 10);
  }

  return entities;
}

// Keyword-based intent classification (fallback)
function classifyWithKeywords(text) {
  for (const [intent, patterns] of Object.entries(INTENT_PATTERNS)) {
    for (const pattern of patterns) {
      if (pattern.test(text)) {
        return intent;
      }
    }
  }
  return INTENT_TYPES.UNKNOWN;
}

// AI-powered intent classification (optional, requires OpenAI API key)
async function classifyWithAI(text) {
  // This would use OpenAI API for more sophisticated classification
  // For now, we'll use the keyword-based approach as the primary method
  // since we don't want to require an OpenAI API key for basic functionality
  
  // Future implementation could look like:
  // const response = await fetch('/api/voice/classify', {
  //   method: 'POST',
  //   headers: { 'Content-Type': 'application/json' },
  //   body: JSON.stringify({ text })
  // });
  // return response.json();
  
  return null; // Not implemented yet
}

/**
 * Classify user intent from voice command
 * @param {string} text - The transcribed voice command
 * @returns {Promise<{intent: string, entities: object, confidence: number}>}
 */
export async function classifyIntent(text) {
  if (!text || typeof text !== 'string') {
    return {
      intent: INTENT_TYPES.UNKNOWN,
      entities: {},
      confidence: 0
    };
  }

  const normalizedText = text.toLowerCase().trim();

  // Try AI classification first (if available)
  let intent = await classifyWithAI(normalizedText);
  let confidence = 0.9;

  // Fall back to keyword-based classification
  if (!intent) {
    intent = classifyWithKeywords(normalizedText);
    confidence = 0.7; // Lower confidence for keyword matching
  }

  // If still unknown, set low confidence
  if (intent === INTENT_TYPES.UNKNOWN) {
    confidence = 0.1;
  }

  // Extract entities based on detected intent
  const entities = extractEntities(normalizedText, intent);

  return {
    intent,
    entities,
    confidence,
    originalText: text
  };
}

/**
 * Check if the command is a follow-up to a previous command
 * @param {string} text - The transcribed voice command
 * @param {object} context - Previous conversation context
 * @returns {boolean}
 */
export function isFollowUp(text, context) {
  const followUpPhrases = [
    /\btell me more\b/i,
    /\bwhat about\b/i,
    /\band (that|this|it)\b/i,
    /\b(yes|yeah|sure|ok|okay)\b/i,
    /\b(no|nope|nah)\b/i,
    /\bshow me\b/i
  ];

  return followUpPhrases.some(pattern => pattern.test(text));
}

export default classifyIntent;
