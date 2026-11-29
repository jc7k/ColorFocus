# Content Security Policy

CSP header to prevent XSS and injection attacks.

## Current Policy

```html
<meta http-equiv="Content-Security-Policy" content="
  default-src 'self';
  script-src 'self' 'unsafe-inline';
  style-src 'self' 'unsafe-inline';
  img-src 'self' data:;
  connect-src 'self';
">
```

## Directives Explained

| Directive | Allowed | Why |
|-----------|---------|-----|
| `default-src` | 'self' | Baseline: only same-origin |
| `script-src` | 'self', 'unsafe-inline' | Same-origin modules, inline JS |
| `style-src` | 'self', 'unsafe-inline' | Inline CSS in single-file |
| `img-src` | 'self', data: | Local images and inline SVG |
| `connect-src` | 'self' | Fetching the shared JSON files |

## Known Tradeoffs

- `'unsafe-inline'` required for single-file architecture
- Future: extract CSS/JS to files and remove unsafe-inline
