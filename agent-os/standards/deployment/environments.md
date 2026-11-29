# Environments & URLs

Deployment environments and configuration.

## URLs

| Environment | URL |
|-------------|-----|
| Production | https://colorfocus.vercel.app |
| Preview | Auto-generated per PR/branch |

## Environment Variables

None are needed today: the app is static and has no backend services. If one is added, set it in the Vercel dashboard (not in code).

**Never commit secrets to git.**

## Preview Deployments

- Every PR gets a unique preview URL
- Preview URL shown in Vercel CLI output
- Test changes before merging to main

## Local Development

```bash
python3 -m http.server 8080
# Open http://localhost:8080/frontend/puzzle.html
```
