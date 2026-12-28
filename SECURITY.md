# Security Policy — `cell-tower-chassis`

## Security Invariants

1. **Non-Root Execution & Immutable Layer-0 Watchdog:**
   - All Blue/Green operational slots (`:8000` and `:8001`), candidate upgraders, and local Nginx edge runners execute strictly as unprivileged non-root users.
   - Layer-0 watchdog binaries are enforced at mode `0555` (`verify_layer0_watchdog_immutable_mode`) and kernel-immutable (`chattr +i` / `chflags uchg` in production) so application-layer bugs cannot overwrite recovery logic.
2. **Closed-Contract `4.58-Bit` Health Signals:**
   - Slot health probes exchange only `SlotHealthSignalClosed` (`ITU-T ASN.1 DER` Canonical Bijection), structurally incapable of carrying vault keys or cloud credentials.
3. **Edge `HTTP 451` Anti-Enclosure Perimeter:**
   - Disqualified enclosure crawlers receive `HTTP 451 Unavailable For Legal Reasons` with `Link: </LEGAL_CONTRACT.md>; rel="blocked-by"`, while `/LEGAL_CONTRACT.md` and `/robots.txt` remain readable for legal notice.

## Reporting Security Issues

Open a GitHub Security Advisory on this repository with a minimal reproduction containing zero live credentials or personal host identifiers.
