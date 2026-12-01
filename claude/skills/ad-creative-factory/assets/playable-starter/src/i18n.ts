const T: Record<string, Record<string, string>> = __TEXTS__;
declare const __TEXTS__: Record<string, Record<string, string>>;
const lang = (navigator.language || 'en').slice(0, 2).toLowerCase();
export const t = (k: string) => (T[lang] ?? T.en)[k] ?? T.en[k] ?? k;
