# IFYS autopilot (29/12/2026)
Turns an approved Reel into narrated versions for YouTube and TikTok, and publishes Pins. Instagram and Facebook keep their own routine (RULES-IFYS.md § 2): nothing here touches it.
1. `queue.json` – texts per platform. **The decision is made in the distribution Sheet (« Approved »), never here.**
2. `jobs/{date}.json` pushed to this branch → GitHub Actions builds, checks and hosts the files as release `v-{id}` (public links). Free.
3. `episode.py` – narration → scene lengths → approved Reel design (`reel-template/reel.py`) → music lowered under the voice → 40–60 s → last screen per platform → FR and EN subtitle files.
4. `voice.py` – free Kokoro voice, or ElevenLabs when the secret `ELEVENLABS_API_KEY` and `voice_id` in `config.json` are set. Each sentence is transcribed back; an unclear one is refused.
5. `gate.py` – blocking: approved Reel, photo source and licence, music licence and credit, format, sound, wording, duplicates. `selftest.py` proves it refuses what it must.
6. `ledger.py` – « sending » is written before the call; a timeout is never retried before looking on the platform; 3 attempts at most.
Never: a presenter or avatar, an unverified photo, music that is not in `assets/music/LICENSES.md`, an unapproved item.
