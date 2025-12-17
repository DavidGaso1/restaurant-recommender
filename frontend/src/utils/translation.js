/**
 * Translation utilities
 * Provides text translation capabilities
 */

// Simple translation API wrapper (can be replaced with LibreTranslate or Google Translate API)
class TranslationManager {
  constructor() {
    this.cache = new Map();
    this.API_URL = 'https://translate.googleapis.com/translate_a/single';
  }

  /**
   * Translate text from one language to another
   * @param {string} text - Text to translate
   * @param {string} fromLang - Source language code (e.g., 'en')
   * @param {string} toLang - Target language code (e.g., 'es')
   * @returns {Promise<string>} Translated text
   */
  async translate(text, fromLang, toLang) {
    if (!text || fromLang === toLang) {
      return text;
    }

    // Check cache
    const cacheKey = `${text}_${fromLang}_${toLang}`;
    if (this.cache.has(cacheKey)) {
      return this.cache.get(cacheKey);
    }

    try {
      // Using MyMemory Translation API (free, no API key required)
      const response = await fetch(
        `https://api.mymemory.translated.net/get?q=${encodeURIComponent(text)}&langpair=${fromLang}|${toLang}`
      );

      const data = await response.json();
      
      if (data.responseStatus === 200 && data.responseData) {
        const translated = data.responseData.translatedText;
        this.cache.set(cacheKey, translated);
        return translated;
      }

      throw new Error('Translation failed');
    } catch (error) {
      console.error('Translation error:', error);
      // Return original text if translation fails
      return text;
    }
  }

  /**
   * Detect language of text
   * @param {string} text - Text to detect
   * @returns {Promise<string>} Language code
   */
  async detectLanguage(text) {
    // Simple heuristic-based detection (can be improved with API)
    if (!text) return 'en';

    // Check for common patterns
    const patterns = {
      'en': /\b(the|and|or|is|are|was|were|have|has|had|do|does|did)\b/i,
      'es': /\b(el|la|los|las|un|una|y|o|es|son|era|fueron)\b/i,
      'fr': /\b(le|la|les|un|une|et|ou|est|sont|était|étaient)\b/i,
      'de': /\b(der|die|das|ein|eine|und|oder|ist|sind|war|waren)\b/i
    };

    for (const [lang, pattern] of Object.entries(patterns)) {
      if ( pattern.test(text)) {
        return lang;
      }
    }

    return 'en'; // Default to English
  }

  /**
   * Clear translation cache
   */
  clearCache() {
    this.cache.clear();
  }
}

// Create singleton instance
const translationManager = new TranslationManager();

export default translationManager;

// Helper functions
export const translate = (text, fromLang, toLang) => translationManager.translate(text, fromLang, toLang);
export const detectLanguage = (text) => translationManager.detectLanguage(text);
export const clearCache = () => translationManager.clearCache();

// Supported languages
export const LANGUAGES = {
  'en-US': { code: 'en', name: 'English', flag: '🇺🇸' },
  'es-ES': { code: 'es', name: 'Spanish', flag: '🇪🇸' },
  'fr-FR': { code: 'fr', name: 'French', flag: '🇫🇷' },
  'de-DE': { code: 'de', name: 'German', flag: '🇩🇪' },
  'pt-BR': { code: 'pt', name: 'Portuguese', flag: '🇧🇷' },
  'it-IT': { code: 'it', name: 'Italian', flag: '🇮🇹' },
  'zh-CN': { code: 'zh', name: 'Chinese', flag: '🇨🇳' },
  'ja-JP': { code: 'ja', name: 'Japanese', flag: '🇯🇵' },
  'ar-SA': { code: 'ar', name: 'Arabic', flag: '🇸🇦' },
  'ig-NG': { code: 'ig', name: 'Igbo', flag: '🇳🇬' },
  'ha-NG': { code: 'ha', name: 'Hausa', flag: '🇳🇬' },
  'yo-NG': { code: 'yo', name: 'Yoruba', flag: '🇳🇬' },
};
