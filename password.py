from dataclasses import dataclass
import logging
import secrets
import string

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)
logger = logging.getLogger(__name__)

# Ambiguous characters like 'O', '0', 'l', 'I', '1' can be hard to distinguish visually
AMBIGUOUS_CHARS: frozenset[str] = frozenset("O0lI1|")
MIN_PASSWORD_LENGTH: int = 8


@dataclass(frozen=True)
class PasswordPolicy:
    """Configuration rules for generating a strong password."""

    length: int = 16
    use_lowercase: bool = True
    use_uppercase: bool = True
    use_digits: bool = True
    use_symbols: bool = True
    exclude_ambiguous: bool = True

    def validate(self) -> list[str]:
        """Return a list of enabled character pools and validate minimum length."""
        pools: list[str] = []

        char_groups = [
            (self.use_lowercase, string.ascii_lowercase),
            (self.use_uppercase, string.ascii_uppercase),
            (self.use_digits, string.digits),
            (self.use_symbols, string.punctuation),
        ]

        for enabled, group in char_groups:
            if enabled:
                filtered = (
                    "".join(ch for ch in group if ch not in AMBIGUOUS_CHARS)
                    if self.exclude_ambiguous
                    else group
                )
                if filtered:
                    pools.append(filtered)

        if not pools:
            raise ValueError("At least one character type must be enabled and non-empty.")

        minimum_required = max(MIN_PASSWORD_LENGTH, len(pools))
        if self.length < minimum_required:
            raise ValueError(
                f"Password length must be at least {minimum_required} characters."
            )

        return pools


def generate_password(policy: PasswordPolicy) -> str:
    """Generate a cryptographically secure password satisfying the given policy."""
    pools = policy.validate()
    combined_pool = "".join(pools)

    # Guarantee at least one character from each enabled character category
    password_chars: list[str] = [secrets.choice(pool) for pool in pools]

    # Fill remaining characters using OS-level cryptographic randomness
    remaining_length = policy.length - len(password_chars)
    password_chars.extend(secrets.choice(combined_pool) for _ in range(remaining_length))

    # Shuffle securely in place so required characters aren't at predictable positions
    secrets.SystemRandom().shuffle(password_chars)

    return "".join(password_chars)


def evaluate_strength(password: str) -> str:
    """Provide a basic strength label based on length and character variety."""
    score = 0
    if len(password) >= 12:
        score += 1
    if len(password) >= 16:
        score += 1
    if any(c.islower() for c in password):
        score += 1
    if any(c.isupper() for c in password):
        score += 1
    if any(c.isdigit() for c in password):
        score += 1
    if any(c in string.punctuation for c in password):
        score += 1

    if score >= 5:
        return "Strong"
    if score >= 3:
        return "Moderate"
    return "Weak"


def prompt_yes_no(question: str, default: bool = True) -> bool:
    """Prompt the user for a yes/no response with a safe default."""
    hint = "Y/n" if default else "y/N"
    while True:
        answer = input(f"{question} [{hint}]: ").strip().lower()
        if not answer:
            return default
        if answer in {"y", "yes"}:
            return True
        if answer in {"n", "no"}:
            return False
        print("Please enter 'y' or 'n'.")


def prompt_int(question: str, default: int, min_value: int = 1) -> int:
    """Prompt the user for a positive integer with fallback to default."""
    while True:
        raw = input(f"{question} [default {default}]: ").strip()
        if not raw:
            return default
        try:
            value = int(raw)
            if value < min_value:
                print(f"Please enter a number greater than or equal to {min_value}.")
                continue
            return value
        except ValueError:
            print("Invalid input. Please enter a valid integer.")


def main() -> None:
    """Run an interactive CLI session to generate secure passwords."""
    print("\n===== Secure Password Generator =====")

    while True:
        length = prompt_int("Enter password length", default=16, min_value=MIN_PASSWORD_LENGTH)
        use_lower = prompt_yes_no("Include lowercase letters (a-z)?", default=True)
        use_upper = prompt_yes_no("Include uppercase letters (A-Z)?", default=True)
        use_digits = prompt_yes_no("Include digits (0-9)?", default=True)
        use_symbols = prompt_yes_no("Include symbols (!@#$...)?", default=True)
        exclude_ambig = prompt_yes_no(
            "Exclude ambiguous characters (O, 0, l, I, 1)?", default=True
        )
        count = prompt_int("How many passwords to generate?", default=1, min_value=1)

        policy = PasswordPolicy(
            length=length,
            use_lowercase=use_lower,
            use_uppercase=use_upper,
            use_digits=use_digits,
            use_symbols=use_symbols,
            exclude_ambiguous=exclude_ambig,
        )

        try:
            print("\nGenerated Passwords:")
            for idx in range(1, count + 1):
                pwd = generate_password(policy)
                strength = evaluate_strength(pwd)
                print(f"  {idx}. {pwd}   [{strength}]")
        except ValueError as exc:
            logger.error("Policy error: %s", exc)

        if not prompt_yes_no("\nGenerate another batch?", default=False):
            logger.info("Exiting password generator.")
            break


if __name__ == "__main__":
    main()