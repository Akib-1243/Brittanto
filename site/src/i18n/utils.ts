// Brittanto i18n utility functions
import en from './en.json';
import bn from './bn.json';

export type Lang = 'en' | 'bn';
export const LANGUAGES: Lang[] = ['en', 'bn'];
export const DEFAULT_LANG: Lang = 'en';

const translations: Record<Lang, typeof en> = { en, bn };

/**
 * Validate and return a Lang from a URL param string.
 */
export function getLang(param: string | undefined): Lang {
  if (param === 'bn') return 'bn';
  return 'en';
}

/**
 * Get a translation string by dot-notation key.
 * Falls back to English if the key is missing in the requested language.
 */
export function t(lang: Lang, key: string): string {
  const keys = key.split('.');
  // Try requested language
  let value: unknown = translations[lang];
  for (const k of keys) {
    if (value && typeof value === 'object' && k in (value as object)) {
      value = (value as Record<string, unknown>)[k];
    } else {
      value = undefined;
      break;
    }
  }
  if (typeof value === 'string') return value;

  // Fallback to English
  value = translations.en;
  for (const k of keys) {
    if (value && typeof value === 'object' && k in (value as object)) {
      value = (value as Record<string, unknown>)[k];
    } else return key;
  }
  return typeof value === 'string' ? value : key;
}

/** Returns the other language. */
export function otherLang(lang: Lang): Lang {
  return lang === 'en' ? 'bn' : 'en';
}

/** Returns the display name of a language. */
export function langName(lang: Lang): string {
  return lang === 'en' ? 'English' : 'বাংলা';
}

/** Builds a localized URL path, e.g. ('/archive', 'bn') → '/bn/archive' */
export function localePath(path: string, lang: Lang): string {
  const cleanPath = path.startsWith('/') ? path : `/${path}`;
  return `/${lang}${cleanPath}`;
}

/** Switches the language in a given URL path. */
export function switchLangPath(currentPath: string, targetLang: Lang): string {
  for (const lang of LANGUAGES) {
    const prefix = `/${lang}`;
    if (currentPath.startsWith(prefix)) {
      return `/${targetLang}${currentPath.slice(prefix.length)}`;
    }
  }
  return `/${targetLang}${currentPath}`;
}

