# ADR 0008: No guessed integrations

**Decision.** No code calls Theqa, the Oman Business Platform, Riyada or any bank. Masar links to official services instead. When access is granted, each integration sits behind an interface with a development mock.

**Access to request (owner action):**
| System | What we would ask for | Why |
|---|---|---|
| Theqa / national PKI (MTCIT) | Relying-party onboarding for authentication | Sign in with national digital ID via Keycloak |
| Oman Business Platform (MoCIIP) | Read access to activity list and licence requirements, or a published data feed | Show the right licences per activity |
| Riyada | Programme data feed; referral agreement | Keep programme facts current; consented referrals (v2) |
| Banks in the Riyada cooperation programme | Product sheets and a referral channel | Partner portal (v2) |
| Official Sanad centre directory | Dataset with locations | Populate "Help near me" and the map |
