/**
 * Voice Personality System
 * Makes AI responses sound more human, warm, and conversational
 */

const PERSONALITIES = {
  receptionist: {
    name: 'Receptionist',
    description: 'Warm, professional, and patient',
    greetings: [
      'Hello! How may I help you today?',
      'Hi there! What can I do for you?',
      'Good to see you! What would you like?'
    ],
    confirmations: [
      'Perfect!',
      'Excellent choice!',
      'Great!',
      'Wonderful!',
      'Sure thing!'
    ],
    transitions: [
      'Let me see...',
      'Just a moment...',
      'Let me help you with that...',
      'One moment please...'
    ],
    apologies: [
      "I'm sorry,",
      'My apologies,',
      'I apologize,',
      'Pardon me,'
    ],
    closings: [
      'Is there anything else I can help you with?',
      'Will that be all?',
      'Anything else today?'
    ]
  },
  waiter: {
    name: 'Waiter',
    description: 'Attentive, helpful, and friendly',
    greetings: [
      "Welcome! I'm here to help you order.",
      'Hi! Ready to order?',
      'Hello! What looks good to you today?'
    ],
    confirmations: [
      'Excellent choice!',
      'Coming right up!',
      'Great pick!',
      'You got it!',
      'Perfect!'
    ],
    transitions: [
      'Let me check that for you...',
      'Looking that up...',
      'One second...',
      'Let me see what we have...'
    ],
    apologies: [
      "I'm sorry,",
      'My apologies,',
      'Unfortunately,',
      'I apologize,'
    ],
    closings: [
      'Anything else for you?',
      'Can I get you anything else?',
      'Will that complete your order?'
    ]
  },
  casual: {
    name: 'Casual',
    description: 'Relaxed and conversational',
    greetings: [
      'Hey! What can I do for you?',
      'Hi! How can I help?',
      "What's up? Need something?"
    ],
    confirmations: [
      'Nice!',
      'Got it!',
      'Sweet!',
      'Cool!',
      'Sounds good!'
    ],
    transitions: [
      'Give me a sec...',
      'Let me look...',
      'Checking...',
      'One moment...'
    ],
    apologies: [
      'Oops,',
      'Sorry,',
      'My bad,',
      'Ah,'
    ],
    closings: [
      'Need anything else?',
      'That it?',
      'Anything more?'
    ]
  }
};

/**
 * Get a random item from an array
 */
function getRandom(array) {
  return array[Math.floor(Math.random() * array.length)];
}

/**
 * Enhance a response with personality
 * @param {string} response - The base response text
 * @param {string} personality - Personality type ('receptionist', 'waiter', 'casual')
 * @param {string} context - Context hint ('greeting', 'confirmation', 'error', etc.)
 * @returns {string} Enhanced response
 */
export function enhanceWithPersonality(response, personality = 'receptionist', context = 'default') {
  const traits = PERSONALITIES[personality] || PERSONALITIES.receptionist;
  
  // Don't enhance if response is too short or already conversational
  if (!response || response.length < 10) return response;
  
  let enhanced = response;
  
  switch (context) {
    case 'greeting':
      enhanced = getRandom(traits.greetings);
      break;
      
    case 'confirmation':
      // Add confirmation word at the start
      enhanced = `${getRandom(traits.confirmations)} ${response}`;
      break;
      
    case 'processing':
      // Add transition phrase
      enhanced = `${getRandom(traits.transitions)} ${response}`;
      break;
      
    case 'error':
      // Add apology
      enhanced = `${getRandom(traits.apologies)} ${response}`;
      break;
      
    case 'success':
      // Add enthusiastic confirmation
      const confirmation = getRandom(traits.confirmations);
      enhanced = `${confirmation} ${response}`;
      break;
      
    default:
      // For general responses, occasionally add a transition
      if (Math.random() > 0.7 && !response.startsWith('I') && !response.startsWith('Let')) {
        enhanced = `${getRandom(traits.transitions)} ${response}`;
      }
  }
  
  return enhanced;
}

/**
 * Add conversational elements to make responses more natural
 * @param {string} text - The text to enhance
 * @returns {string} Enhanced text
 */
export function makeConversational(text) {
  let enhanced = text;
  
  // Add pauses for natural speech
  enhanced = enhanced.replace(/\. /g, '... ');
  
  // Add emphasis on numbers
  enhanced = enhanced.replace(/(\d+)/g, '$1');
  
  // Make lists more conversational
  enhanced = enhanced.replace(/: /g, ': ');
  
  return enhanced;
}

/**
 * Get a closing phrase for ending conversations
 * @param {string} personality - Personality type
 * @returns {string} Closing phrase
 */
export function getClosingPhrase(personality = 'receptionist') {
  const traits = PERSONALITIES[personality] || PERSONALITIES.receptionist;
  return getRandom(traits.closings);
}

export { PERSONALITIES };
export default enhanceWithPersonality;
