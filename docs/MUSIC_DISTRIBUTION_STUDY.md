# Original music and streaming distribution: feasibility study

**Date:** 2026-12-13

**Purpose:** the owner asked for an independent study for review (including by ChatGPT). Nothing has been bought or published, and no paid API has been called. Existing stream and Shorts production was not touched.

**How facts are marked:**
- **[V]** means verified on an official page on 2026-12-13. The source URL is listed in the appendix.
- **[3P]** means a third-party report.
- **[E]** means my estimate.
- **UNVERIFIED** means I could not confirm it.

---

## 0. Verdict first

**Decision: CONDITIONAL GO, but much smaller than proposed.**

The case for owning our music is mainly about the YouTube stream, not about Spotify income:
- The stream gets a soundtrack we own. Today it relies on a CC BY catalogue (Purrple Cat).
- It gets a recognisable sound. The owner already prefers the "golden guitar" songs.

Distribution should be a near-free side test, not a new business line.

The realistic Spotify and other-store income for a new artist with our current audience (7 subscribers, about 3.6k total views) is **about $0–35/month in year one** in the base case **[E]**. That is true whether the catalogue has 30 or 300 tracks.

The three conditions:
1. **Sample quality.** The owner listens to the three samples in `docs/music_samples/` and agrees they are release quality. If not, we use ElevenLabs Music (already paid for) or stop.
2. **Honest AI disclosure to distributors.** The owner accepts that the release must declare AI use to the distributor and stores (DistroKid "AI Credits", Apple Music transparency tags, Deezer detection). This is required by their terms and is separate from how our YouTube videos are labelled. Hiding it risks takedown of the whole catalogue.
3. **No YouTube Content ID, ever, on these tracks.** Our own 24/7 livestream would be the first thing claimed (see §3).

---

## 1. Audit of the existing setup

### What we can reuse

| Existing piece | Reuse for original music |
|---|---|
| `work/music_el/`: 21 ElevenLabs Music songs already in the stream pool (the "golden guitar" songs are among them) | These are already original, owned songs. The best-rated ones could be the first release. |
| `data/music/stream_pool.json` plus `livestream_build.music_pool()`. EL songs are weighted 2x and never play back to back. | New original tracks drop into `work/music_el/` and the stream uses them automatically. This is how we gradually replace third-party music. |
| Audio screening: CLAP instrument tagging plus a click/hiss measure (screened all 366 Purrple Cat tracks) | Reuse as an automatic quality-control gate for bells, crackle, hiss and clicks. |
| `pipeline/audio_gate.py`, ffmpeg loudness tooling | Mastering: loudness normalisation, true-peak limiting, fades and format conversion. |
| Two Hetzner servers (CPU, 8 GB) and the R2 bucket | Batch generation overnight in the gaps between city builds, plus storage. |
| YouTube Data API, Buffer, Shorts pipeline | Promotion: the "Music:" line in stream descriptions, a pinned comment, and Shorts end cards. |
| Free model ACE-Step 1.5 (MIT), installed and tested on our CPU in this study | Free generation with no subscription. |

### What would be new
- **A distributor account in the owner's name.** It needs a tax form and payout details, so I cannot do this.
- **Artwork:** our city illustrations already serve as covers. A 3000×3000 export would be a small script.
- **Metadata and provenance logs:** a `data/music/releases/*.json` file per track with the generation tool, model version, prompt, seed, date and the licence text that applied.

### Effect on current production
Low. Generation runs on idle CPU. The stream already plays EL songs, so original music arrives through an existing path.

### Owner's manual time
- **One-time:** about 1 hour (distributor account, tax form, payout).
- **Ongoing:** about 20–30 minutes a week to listen and approve, plus about 15 minutes per release to upload. No distributor I checked offers a public upload API **[V, absence UNVERIFIED]**. I can prepare everything except the final upload click and the legal declarations.

---

## 2. Music generation options

The owner asked to check Suno, Udio, Stable Audio, MusicGen, ACE-Step and others.

| Tool | Cost to us | Commercial use, streaming distribution and Content ID | Verdict |
|---|---|---|---|
| **ElevenLabs Eleven Music** | **$0 extra.** We already pay for the Creator plan. Music costs about 900 credits per minute **[V]**. | Commercial use allowed. Distribution to streaming services allowed on **Creator and above** **[V]**. Content ID not addressed. We keep all rights. Creator is for individual use only. | **Best quality-to-cost option. Needs the owner's OK to spend credits.** Earlier ask: about 20k credits for about 8 guitar songs. |
| **ACE-Step 1.5** (open, MIT) | $0 | MIT licence. The model card claims "commercial-ready" training on licensed data **[V, model card]**. The weights repo has no separate licence file and the training data is not itemised. No CPU timings are published. | **Best free option.** Tested here: 30 s of audio takes 85 s on 4 CPU cores. Samples in §7. |
| ACE-Step v1 (Apache-2.0) | $0 | Commercial use allowed. CPU support unclear. | Superseded by 1.5. |
| **Suno** (v6) | Pro $10/mo (20 downloads), Premier $30/mo **[V]** | Paid plans give you the outputs and explicitly allow distribution through any distributor **[V]**. TuneCore approves Suno v6 only **[V]**. | Good fallback, but it is a new subscription. |
| Udio | n/a | Downloads disabled since the UMG deal (Oct 2025) **[3P]** | **Not usable.** |
| Stable Audio 2.5 (hosted) / Stable Audio Open | Hosted plan price UNVERIFIED. Open model is free under $1M revenue. | Open model clips are only 47 s or 11 s long, and it is better at sound effects than songs. | Not suitable for full tracks. |
| Meta MusicGen | Free | Weights are **CC-BY-NC (non-commercial)** **[V]** | **Ruled out.** |
| YuE | Free | Weights are CC-BY-NC with an exception for individuals. Needs a 24 GB GPU. | Ruled out on hardware. |
| Google Lyria 3.5 | $0.08/song via the Gemini API **[V]** | Distribution rights UNVERIFIED | Worth a later look. |
| AIVA, Soundraw | €11–33/mo | Soundraw appears to forbid Content ID by users **[V]** | No advantage. |

**No tool's terms explicitly allow Content ID registration.** A commercial licence is not the same as permission for Content ID. The owner was right to flag this.

---

## 3. Distributors

| Service | AI policy | Cost | Commission | If you stop paying | Content ID |
|---|---|---|---|---|---|
| **Amuse (Artist)** | Allowed. No AI covers or imitations **[V]**. | $23.99/yr | 0%; 25% after it lapses | **Releases stay live** | **AI releases are automatically excluded** (good for us) **[V]** |
| **LANDR (Basic)** | Allowed. Auto-detected. Max 20 AI tracks a month **[V]**. | $24/yr | 0%; 15% after cancelling | **Stays live** | AI not eligible **[V]** |
| CD Baby | Banned if made wholly or mainly by AI trained on unlicensed recordings **[V]** | $14.99 one-time per album | 9% | Stays live (not guaranteed) | Opt-in; claims your own videos and you dispute each one **[V]** |
| DistroKid | Allowed with "AI Credits" disclosure **[V]** | $24.99/yr | 0% | **Removed** unless you pay "Leave a Legacy" per release **[V]** | Optional. You cannot allowlist a whole channel **[V]**. |
| TuneCore | Only tools trained on licensed data (Suno v6 approved) **[V]** | $22.99/yr | 20% on social platforms | Removed | Included. **Sleep and meditation music not eligible** **[V]**. |
| RouteNote | AI policy UNVERIFIED | Free tier | 15% | Free releases stay | UNVERIFIED |
| UnitedMasters, Ditto | Allowed, with a spam-flag risk | $19–60/yr | 0% | UNVERIFIED | Ditto: Content ID on the Pro plan only |

**Why Content ID is a trap for us:**
- YouTube requires exclusive rights and rejects material licensed non-exclusively **[V]**. Outputs from these tools may not meet that bar, and other users of the same tool can produce near-identical material.
- A Content ID match during a livestream can **replace, interrupt or end the stream**, even when you are licensed. The fix is allowlisting, which only the rights owner can do and which some distributors do not support **[V]**.
- Since 4 Dec 2026, YouTube no longer pays subscription royalties for fully AI tracks **[V]**. The upside is small anyway.

**Recommendation: Amuse Artist ($23.99/yr).**
- Releases stay live if we stop paying.
- It allows AI with disclosure.
- It keeps AI releases out of Content ID automatically, which protects our livestream.

LANDR Basic ($24) is an equal alternative. Avoid DistroKid for this test, because releases come down if the subscription lapses.

---

## 4. Spotify economics and platform risk

### Verified facts **[V]**
- **Minimum streams:** a track needs **at least 1,000 streams in the past 12 months** to earn anything, plus a minimum number of unique listeners that Spotify does not publish. Each recording qualifies on its own, eligibility is checked monthly, and streams from before a track qualifies are never paid.
- **Noise and functional music:** noise tracks (white noise, nature sounds) must be at least 2 minutes long and earn a fraction of the normal rate. "Light piano, meditation beats" are listed as functional music, which earns lower rates. **Lo-fi padded with rain or ambient sound is at risk; melodic lo-fi is not "noise".**
- **Artificial streaming:** distributors and labels are charged a per-track fee and risk takedown (amount not public).
- **AI policy:**
  - Sept 2025: a spam filter stops recommending mass uploads, duplicates and SEO-stuffed or very short tracks. AI disclosure follows the DDEX standard and Spotify says disclosure does not down-rank a track.
  - Aug 2026: profiles whose identity (name and imagery) is AI-made get an "AI Persona" badge and are **excluded from recommendations by default**.
- **Deezer:** tags fully AI tracks and excludes them from recommendations. AI tracks are over 50% of daily uploads but get 1–3% of streams.
- **Apple Music:** AI transparency tags are mandatory from Aug 2026.

### What this means for us **[E]**
- Release slowly, with genuinely distinct tracks.
- Present a real (human-run) artist identity.
- Our illustrated train-window art is AI-made. If the store artist profile is built around it, the "AI Persona" badge could apply. That is UNVERIFIED and is open question Q4.

### Payout assumptions **[E]**
Net per stream: low $0.0025, base $0.0035, high $0.0045. This assumes a 0%-commission distributor and a lo-fi audience skewed to lower-paying countries and free tiers.

### Streams and listeners needed per month
Listeners assume about 4 streams per listener per month.

| Target | Streams per month at base rate | Monthly listeners at base rate | Streams at low rate |
|---|---|---|---|
| $100 | 28,600 | ~7,100 | 40,000 |
| $500 | 143,000 | ~36,000 | 200,000 |
| $1,000 | 286,000 | ~71,000 | 400,000 |
| $5,000 | 1,430,000 | ~357,000 | 2,000,000 |

### Revenue scenarios, months 6–12, starting from today's audience **[E]**

| Catalogue | Conservative | Base | Optimistic |
|---|---|---|---|
| 30 tracks | $0–1 | $3–7 | ~$175 |
| 100 tracks | $0–2 | $8–18 | ~$350 |
| 300 tracks | $0–3 (spam-filter risk) | $10–35 | ~$700 |

The optimistic column needs mid-sized user-playlist placements or Radio/Autoplay pickup. That is unlikely in year one.

**More songs do not mean more listeners:**
- Streams pile up in a few tracks.
- Tracks under 1,000 streams a year earn $0.
- Bulk uploads trigger Spotify's spam filter, which can cut recommendations for the whole catalogue.

### Costs against income
| Item | Cost |
|---|---|
| Distributor | $24/yr |
| Generation | $0 (ACE-Step, or ElevenLabs credits we already pay for) |
| Artwork | $0 |

The base case pays back the $24 in roughly 3–8 months. It does not move the needle.

---

## 5. Brand and content strategy

**Artist name: use "Lofi Train POV", the same as the channel. No separate artist.**
- YouTube merges an artist's Topic channel with the main channel (Official Artist Channel) only when the names match. That is the single real cross-platform benefit.
- A second brand splits an audience that does not exist yet.
- One caveat: the artist identity should be presented as the person running the channel (see the AI Persona badge risk in §4).

**Albums:**
- The city themes fit perfectly and reuse our art: *Midnight in Tokyo*, *Rainy Afternoon in Edinburgh*, *Golden Hour Express*, *Alpine Express*.
- Start with **one 8–10 track EP**, not five albums.

**Promotion we control (all free and automatable):**
- A "Listen on Spotify / Apple Music" line in the 24/7 stream description.
- A pinned comment on Shorts.
- "Now playing: <track> — Lofi Train POV" on the stream overlay.
- The Topic channel's Art Tracks appear on YouTube Music search. That is a small extra discovery surface.

**Competitive edge for the livestream (the real benefit):**
- A soundtrack we own ends the dependency on CC BY attribution.
- No third-party catalogue can change its licence on us.
- It gives a consistent, recognisable "golden guitar" identity, which is exactly what the owner likes on TV.

**Do not:**
- Copy Lofi Girl tracks or artists, or prompt with artist names.
- Use vocals.
- Make "rain + piano" functional filler (lower royalty tier and spam risk).

---

## 6. Automation architecture (light; nothing built beyond the samples)

| Step | Automated? |
|---|---|
| Concept and prompt sheet per album (city, mood, key, BPM, instrument) | Auto (template) |
| Generation: ACE-Step on the servers overnight, or ElevenLabs Music API | Auto, after budget approval |
| Quality control: duration, clipping, loudness, clicks/hiss, bells and instrument tags (existing CLAP gate), silence gaps | Auto |
| Duplicate and similarity check: audio embeddings across our whole catalogue, reject if cosine above about 0.9 | Auto |
| Mastering: −14 LUFS, −1 dBTP, fades, 44.1 kHz/16-bit WAV plus MP3 | Auto |
| Artwork: city illustration at 3000×3000 with title | Auto |
| Metadata: title, genre "Lo-Fi / Chillhop", ISRC (assigned by the distributor), AI-credit fields | Auto draft |
| Provenance log: tool, model hash, prompt, seed, licence snapshot | Auto |
| **Listening approval (weekly)** | **Human: the owner** |
| **Distributor upload and declarations (rights, AI use, tax)** | **Human: the owner, about 15 min per release.** No public API. Automating the web form would breach the distributor's terms. |
| Add to the stream pool and descriptions | Auto (existing pipeline) |
| Analytics: distributor dashboards are manual | Weekly glance |

**Never:** bots, stream farms, paid "guaranteed streams" playlists, or fake accounts.

---

## 7. Low-cost validation (60–90 days)

The proposed $25–50 budget is realistic, but **20–30 tracks is too many for a first test.** A smaller, better test:

1. **Week 0 (no cost).** The owner listens to the 3 ACE-Step samples below. I can also make 2–3 ElevenLabs samples if the owner OKs about 8k credits from the existing plan.
2. **Weeks 1–3.**
   - Produce 10 tracks for one EP, *Golden Hour Express*, guitar-led.
   - Put them on the 24/7 stream first (they enter the existing pool) and watch average watch time and chat reactions.
   - **Cost: $0.**
3. **Week 4.** If the owner approves:
   - Amuse Artist ($23.99/yr) for one EP release with honest AI disclosure and no Content ID.
   - Add the streaming links to the stream description.
4. **Days 30–90.** Measure:
   - Spotify monthly listeners and streams per track;
   - how many tracks pass 1,000 streams a year (pace check);
   - YouTube Music Topic views;
   - any change in the livestream's average view duration.
5. **Decision at day 90.**
   - Above 2,000 monthly listeners or any track on pace for 1,000/yr: make a second EP.
   - Otherwise: keep making original music **for the stream only** and stop distribution spend.

**Total incremental spend: $23.99.**

### Samples prepared (ACE-Step 1.5, free, MIT, CPU)
Three mastered 2:30 tracks are in `docs/music_samples/`. The README there has the track list, measurements and provenance.

- **Speed:** about 7 minutes of CPU time per 2:30 track on 4 cores. About 30 tracks could be made in one night on one server.
- **Mastering:** all three are at −14 LUFS and −1 dBTP.
- **Automatic checks:** no clipping and no gaps.
- **Weak spots:**
  - The high end is duller than our ElevenLabs songs.
  - Two of the three have high click counts. That may be the drums, or real crackle.

I could not judge them by ear, and the audio-tagging model is not fine-grained enough to grade production quality. **The owner's listening test is the real gate.**

---

## 8. Final recommendation

| Measure | Rating or estimate |
|---|---|
| Overall opportunity | **4/10** |
| Technical feasibility | 8/10 (tooling exists; samples made here for free) |
| Automation feasibility | 6/10 (everything except the upload, declarations and listening) |
| Revenue potential | **2/10** with today's audience |
| Competitive differentiation | 6/10 for the livestream (owned signature sound); 2/10 on Spotify (lo-fi is saturated with AI uploads) |
| Startup cost | $24 (Amuse) |
| Monthly ongoing cost | $0 extra (ACE-Step free; ElevenLabs Creator already paid) |
| Manual time | About 1 h once, then about 30 min a week during the test |
| Recommended tools | ACE-Step 1.5 (free) and ElevenLabs Music (existing plan); Amuse Artist as distributor |

**Comparison with staying YouTube-only:**
- Streaming income is driven by audience, and the audience will come from YouTube. Every hour spent on distribution is an hour not spent on the stream and Shorts that build that audience.
- That is why the test is capped at one EP, near-zero cost and about 30 min a week.
- The owned-music part is worth doing regardless, because it improves the stream.

**Decision: CONDITIONAL GO.** The three conditions are in §0.

### Major risks and open questions
1. **Q1 (owner): AI disclosure.** Distributors and stores require AI disclosure on releases. Is the owner OK with that for the music releases? If not, the answer is **NO-GO**, because false declarations risk catalogue takedown and account bans.
2. **Q2: training-data uncertainty.** ACE-Step 1.5's training data is described as licensed but not itemised. ElevenLabs states licensed training data (Merlin/Kobalt deals, per their announcements). For a commercial release, ElevenLabs is the lower-risk source.
3. **Q3: "individual use" plans.** ElevenLabs Creator is for individual use. That is fine if the channel is run by the owner personally.
4. **Q4: AI Persona badge.** Would Spotify's badge apply to an artist profile built around AI-made illustrations? UNVERIFIED. Use a simple real photo or logo as the profile image to be safe.
5. **Q5: royalty rate.** Fully AI tracks earn no YouTube Premium royalties (since Dec 2026). Deezer suppresses them. Real money will mostly come from Spotify and Apple, if it comes at all.
6. **Q6: genre saturation.** Lo-fi is one of the genres most flooded with AI uploads. Editorial playlists are very unlikely.

---

## Appendix: sources (checked 2026-12-13)

### Spotify
- Track monetisation eligibility: https://support.spotify.com/us/artists/article/track-monetization-eligibility/
- Royalty system changes: https://artists.spotify.com/en/blog/modernizing-our-royalty-system
- Functional music: https://support.spotify.com/us/artists/article/functional-music/
- Artificial streaming: https://artists.spotify.com/artificial-streaming
- AI protections (Sept 2025): https://newsroom.spotify.com/2025-09-25/spotify-strengthens-ai-protections/
- AI Persona badges (Aug 2026): https://newsroom.spotify.com/2026-08-11/ai-persona-badges-transparency/

### Other stores
- Deezer:
  - https://newsroom-deezer.com/2026/04/ai-generated-tracks-represent-44-of-new-uploaded-music/
  - https://newsroom-deezer.com/2026/07/ai-music-exceeds-50-percent-daily-uploads-deezer/
- Apple Music: https://macrumors.com/2026/08/20/apple-music-to-label-ai-generated-songs (third-party report)

### Generation tools
- ElevenLabs:
  - https://elevenlabs.io/pricing
  - https://elevenlabs.io/eleven-music-model-specific-terms
- Suno:
  - https://suno.com/pricing
  - https://suno.com/terms
  - https://help.suno.com/en/articles/2410177
- ACE-Step 1.5:
  - https://huggingface.co/ACE-Step/Ace-Step1.5
  - https://github.com/ace-step/ACE-Step-1.5
- MusicGen: https://huggingface.co/facebook/musicgen-medium
- YuE: https://github.com/multimodal-art-projection/YuE
- Stable Audio:
  - https://stability.ai/license
  - https://stableaudio.com/pricing

### Distributors
- Amuse:
  - https://www.amuse.io/pricing
  - https://support.amuse.io/en/articles/131081-content-not-approved-on-amuse
- LANDR:
  - https://support.landr.com/hc/en-us/articles/23716156904983
  - https://support.landr.com/hc/en-us/articles/4821752136599
  - https://support.landr.com/hc/en-us/articles/31618026457239
- DistroKid:
  - https://distrokid.com/pricing/
  - https://support.distrokid.com/hc/en-us/articles/50784235803411
  - https://support.distrokid.com/hc/en-us/articles/360013649233
  - https://support.distrokid.com/hc/en-us/articles/360013535114
- TuneCore:
  - https://support.tunecore.com/hc/en-us/articles/46914166185236
  - https://support.tunecore.com/hc/en-us/articles/115006693068
- CD Baby:
  - https://cdbaby.com/pricing/
  - https://support.cdbaby.com/hc/en-us/articles/41589514049037
  - https://support.cdbaby.com/hc/en-us/articles/211095303

### YouTube
- Content ID eligibility: https://support.google.com/youtube/answer/2605065
- Content ID during live streams: https://support.google.com/youtube/answer/3367684
- AI music royalties: https://blog.youtube/news-and-events/youtube-ai-music-artist-protections/
- AI music royalties (DistroKid explainer): https://support.distrokid.com/hc/en-us/articles/58356210394643
