import re
from collections.abc import Callable
from enum import Enum, auto
from heapq import heappop, heappush
from hmac import compare_digest, new
from secrets import token_bytes, token_hex
from threading import Lock
from time import monotonic

_TOKEN_PATTERN = re.compile(r"(([0-9]{1,15})\.[0-9a-f]{32})\.([0-9a-f]{64})")


class CheckoutAttemptClaim(Enum):
    ACCEPTED = auto()
    INVALID = auto()
    ALREADY_USED = auto()
    UNAVAILABLE = auto()


class CheckoutAttempts:
    """Issue and claim single-use checkout forms within one application process."""

    def __init__(
        self,
        *,
        capacity: int = 10_000,
        ttl_seconds: int = 30 * 60,
        clock: Callable[[], float] = monotonic,
    ) -> None:
        self._capacity = capacity
        self._ttl_seconds = ttl_seconds
        self._clock = clock
        self._key = token_bytes(32)
        self._claimed: set[str] = set()
        self._expiry_queue: list[tuple[int, str]] = []
        self._lock = Lock()

    def issue(self, path: str) -> str:
        # Unsubmitted forms occupy no space in the claim store.
        expires_at = int(self._clock()) + self._ttl_seconds
        attempt = f"{expires_at}.{token_hex(16)}"
        return f"{attempt}.{self._signature(path, attempt)}"

    def claim(self, path: str, token: str) -> CheckoutAttemptClaim:
        match = _TOKEN_PATTERN.fullmatch(token)
        if match is None:
            return CheckoutAttemptClaim.INVALID
        attempt, expires, signature = match.groups()
        if not compare_digest(signature, self._signature(path, attempt)):
            return CheckoutAttemptClaim.INVALID
        expires_at = int(expires)

        with self._lock:
            now = self._clock()
            if expires_at <= now:
                return CheckoutAttemptClaim.INVALID
            if attempt in self._claimed:
                return CheckoutAttemptClaim.ALREADY_USED

            while self._expiry_queue and self._expiry_queue[0][0] <= now:
                _, expired_attempt = heappop(self._expiry_queue)
                self._claimed.remove(expired_attempt)
            if len(self._claimed) >= self._capacity:
                return CheckoutAttemptClaim.UNAVAILABLE

            self._claimed.add(attempt)
            heappush(self._expiry_queue, (expires_at, attempt))
            return CheckoutAttemptClaim.ACCEPTED

    def _signature(self, path: str, attempt: str) -> str:
        return new(self._key, f"{path}\n{attempt}".encode(), "sha256").hexdigest()
