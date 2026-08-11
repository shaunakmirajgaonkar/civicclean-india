# CivicClean Production Hardened Build

## Fixed
- Verification Center SQLite binding mismatch: the UPDATE has 14 placeholders and exactly 14 parameters.
- `new_status` is now correctly written to `verification_status`.
- Verification requires an officer name and audit remarks.
- Verification expiry cannot be set in the past.
- Expired verified facilities are reconciled automatically.
- Facility score remains separate from administrative verification.
- Existing image-analysis protections remain in place.

## Important
This is a hardened local/pilot dashboard. A true multi-user government production deployment additionally requires authenticated access, PostgreSQL/PostGIS, HTTPS, server-side authorization, secure file handling, centralized audit logging, backups, monitoring, formal SOPs and official data integrations.
