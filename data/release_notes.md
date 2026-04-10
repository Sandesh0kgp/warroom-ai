# Release Notes: PurplePay Integration

## Overview
The PurplePay integration is our new flagship checkout experience, designed to reduce payment friction and improve checkout completion rates by 15%. This rollout introduces a new API routing layer and a reworked UI for the payment selection screen.

## Rollout Phasing
- Currently rolled out to 100% of US users.

## Known Risks
- The new biometric auth flow on Android had some minor race conditions during beta testing.
- The new payment gateway integration heavily relies on our `stripe-proxy` microservice, which may see increased load and latency spikes.
- We noticed a 2% memory leak in the frontend client over long sessions during internal testing, but it was deemed acceptable for a V1 launch.
