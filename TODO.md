# TODO: Fix Login Error After API Modularization

## Issues Identified and Fixed:
- [x] Incorrect `url_for` endpoint in `auth.py`: Changed 'sites_api.google_callback' to 'auth_api.google_callback' in both `google_login` and `google_callback` functions.
- [x] Duplicate/incorrect `VUE_FRONTEND_URL` in `ProductionConfig`: Removed the erroneous line setting it to GOOGLE_CLIENT_ID.

## Root Cause:
The error `{"error": {"code": "builderror", "message": "An unexpected error occurred"}}` was caused by `werkzeug.routing.BuildError` when `url_for` couldn't find the 'sites_api.google_callback' endpoint, as the callback route is actually under 'auth_api'. The `@safe_handler` decorator caught this exception and returned a JSON error with code "builderror".

## Next Steps:
- [ ] Test the login functionality to ensure it works correctly.
- [ ] Verify that the OAuth flow completes successfully and redirects back to the frontend with the token.
- [ ] Check server logs for any remaining issues.
