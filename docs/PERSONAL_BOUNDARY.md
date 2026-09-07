# The personal-build boundary

There is one user, one owner, two controlled Android phones, and a known set
of paid AI/application accounts.

This phase does not need customer tenancy, public onboarding, customer billing,
arbitrary-device support, enterprise administration, generalized deployment,
public plugin distribution, customer account isolation, or a universal provider
abstraction for every conceivable service.

Controls that remain necessary even for one person:

1. Credentials stay out of the ledger and out of prompts.
2. Destructive operations need an explicit owner boundary.
3. Uncertain mutations cannot be blindly repeated.
4. The system needs enough state and logging to recover when an automation fails.
5. Completion is evidence, never a claim.

Everything else is evaluated against one criterion: does it help this particular
two-phone system work reliably now?
