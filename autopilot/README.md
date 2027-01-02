# IFYS autopilot (29/12/2026)
Turns an approved Reel into narrated versions for YouTube and TikTok, and publishes Pins. Instagram and Facebook keep their own routine (RULES-IFYS.md § 2): nothing here touches it.
1. `queue.json` – texts per platform. **The decision is made in the distribution Sheet (« Approved »), never here.**
2. `jobs/{date}.json` pushed to this branch → GitHub Actions builds, checks and hosts the files as release `v-{id}` (public links). Free.
3. `episode.py` – narration → scene lengths → approved Reel design (`reel-template/reel.py`) → music lowered under the voice → 40–60 s → last screen per platform → FR and EN subtitle files.
4. `voice.py` – free Kokoro voice, or ElevenLabs when the secret `ELEVENLABS_API_KEY` and `voice_id` in `config.json` are set. Each sentence is transcribed back; an unclear one is refused.
5. `gate.py` – blocking: approved Reel, photo source and licence, music licence and credit, format, sound, voice clarity (below), wording, duplicates. Exit 0 = PASS, 1 = REFUSED, 2 = NEEDS REVIEW. **Only PASS is published.** `selftest.py` and `clarity_selftest.py` prove it refuses what it must.
6. `ledger.py` – « sending » is written before the call; a timeout is never retried before looking on the platform; 3 attempts at most.
Never: a presenter or avatar, an unverified photo, music that is not in `assets/music/LICENSES.md`, an unapproved item.

## Voice clarity validation – mandatory rule (Stephanie, 02/01/2027)
Why: on 02/01 a video scored 0.98 during the build and 0.74 at the final check. The second transcription had skipped the opening and invented sentences. The refusal of that video stands (`hold` in `queue.json`).
- **Two stages, both recorded.** Production: `build_jobs.py` → `voice_validation` in `{reel}.report.json`. Final: `gate.py` → `data/validation-log.json`, which holds both results. No passed production result for exactly this file = NEEDS REVIEW.
- **The transcription is judged first** (`clarity.py`). It is unreliable when one of the two opening sentences is missing, when speech is skipped, when it contains text that is not in the script, or when it is empty. Its score then decides nothing, good or bad.
- **Additional verification** when the transcription is unreliable or when the final score is more than 0.10 away from the production score: same model with other settings, then a second, larger model. To pass: two reliable results that agree (production may be one) and no reliable one below the minimum.
- **Limits not lowered:** 0.80 for the whole video, 0.85 for each sentence, numbers heard correctly.
- **Sentences of the narration** (`voice.py`): an unreliable transcription is listened to again, same minimum; if still unreliable, the video is built and marked NEEDS REVIEW, so that there is something to listen to.

| Result in the record | Meaning | Published? |
| --- | --- | --- |
| VALIDATION PASSED | clear at both stages | yes, if every other check passes |
| VOICE CLARITY FAILED | reliable transcription, score below the minimum | no, « Refused » |
| TRANSCRIPTION UNRELIABLE | finding: that transcription does not count | depends on the additional verification |
| VALIDATION INCONSISTENT | finding: the two stages, or two reliable results, differ | depends on the additional verification |
| NEEDS MANUAL REVIEW | could not be settled automatically | only with Stephanie's written approval (below) |

- A video that needs review after the build goes to release `review-{id}`, never to `v-{id}`. `gate.py` still makes all its checks on it. `ledger.py start` refuses any file without a passed final validation or a valid manual approval.
- Instagram and Facebook: their Reels have no narration today, so there is no voice to check. The rule applies there as soon as narration is enabled.
- Never rerun a check until it passes. Published videos are not checked again.
- Tests: `python3 autopilot/clarity_selftest.py` (no model needed; runs on GitHub at each change and before each build) and `python3 autopilot/selftest.py REPORT VIDEO`.

## Manual approval exception (Stephanie, 02/01/2027)
A video is published in two cases only: VALIDATION PASSED at the final check, or Stephanie's written approval under this exception.
1. **Blocked first.** The line says « Needs review ». She gets the link of the final file and one sentence to copy: `VOICE OK {version}`. The version is the first 8 characters of the file's sha256 (`approve.py request`).
2. **She listens, then confirms in writing:** in column M of the Sheet (only she writes there) or directly to Claude in a conversation. An email, a score, silence or a decision « Approved » in column A is not a confirmation.
3. **Recorded** in `data/manual-approvals.json` with `approve.py record`: her exact words, where and when, file, full sha256, platform, both scores and the reason for the exception.
4. **Exactly this file, on this platform.** Changed or rebuilt = another sha256 = no approval: full validation again. YouTube and TikTok are two files, so two versions.
5. **Only for a doubt:** TRANSCRIPTION UNRELIABLE or VALIDATION INCONSISTENT. Never for VOICE CLARITY FAILED, another refusal (photo, licence, music, format, duplicate), a missing production check or an item on `hold`. A later failure of the same file cancels the approval; `approve.py revoke` withdraws it.
6. **Last look before sending or preparing:** `python3 autopilot/gate.py --authorised ID PLATFORM VIDEO` (exit 0 = allowed). `ledger.py start` makes the same check and notes `authorised_by`.
