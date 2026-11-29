// Client-side Pagefind UI initialization (external script for strict CSP: script-src 'self')
window.addEventListener('DOMContentLoaded', () => {
  if (typeof PagefindUI !== 'undefined') {
    new PagefindUI({
      element: '#search',
      showSubResults: true,
      translations: {
        placeholder: document.documentElement.lang === 'bn'
          ? 'ডকুমেন্ট খুঁজুন...'
          : 'Search documents...',
        zero_results: document.documentElement.lang === 'bn'
          ? 'কোনো ফলাফল পাওয়া যায়নি।'
          : 'No results found.',
      },
    });
  }
});
