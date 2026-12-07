# Stitch implementation reference

Source: `stitch_e_ballot_digital_voting_system (2).zip`.

Implemented visual direction from `e_ballot_design_system.md`:
- Civic Minimalism: calm, trustworthy, accessible, and practical on low-bandwidth devices.
- Forest Green `#244B3B`, Sage Green `#A4B59A`, Muted Gold `#C49A50`, Warm Ivory `#F7F5EE`, Charcoal `#343B36`.
- Light surfaces: Warm Ivory canvas and white content surfaces. Dark surfaces: `#181C19` canvas, `#212622` cards, `#EFECE2` text, `#8BB4A0` primary action.
- Inter for UI; JetBrains Mono reserved for receipt references; Lucide outline icons.
- 1120px content width, 240px administrator navigation concept, mobile breakpoint below 640px, minimum 44px touch targets, 4px/8px spacing.
- No gradients, glassmorphism, decorative illustrations, emoji icons, or excessive shadows.
- Receipt/history never reveals the selected candidate.

Representative screen references used for page structure and content:
`landing_page_desktop_light.html`, `landing_page_mobile_light.html`, `auth_sign_in_desktop.html`, `auth_sign_in_mobile.html`, `voter_eligible_elections_desktop.html`, `voter_election_details_candidates_desktop.html`, `voter_ballot_selection_desktop.html`, `voter_ballot_review_confirmation_desktop.html`, `voter_confirmation_blinded_receipt_desktop.html`, `candidate_nomination_status_desktop.html`, `candidate_profile_manifesto_desktop.html`, `admin_elections_overview_desktop.html`, `admin_create_configure_election_desktop.html`, `admin_voter_management_mobile.html`, and `admin_results_verification_publication_desktop.html`.

This MVP implements representative responsive workflows rather than copying all 91 exported HTML files one-for-one. The supplied Stitch ZIP remains the source of truth for further screen-by-screen expansion.
