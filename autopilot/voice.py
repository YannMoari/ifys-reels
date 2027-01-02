#!/usr/bin/env python3
"""French narration. ElevenLabs when a key and a voice are configured, else the free Kokoro voice (Apache-2.0; voice trained on SIWIS, CC BY 4.0).
Every sentence is transcribed back and compared with the script: a badly spoken sentence is retried, then refused."""
import os, re, sys, json, hashlib, difflib, unicodedata, urllib.request, subprocess, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); import clarity; CFG = json.load(open(HERE + '/config.json'))
CACHE = os.environ.get('IFYS_CACHE', os.path.expanduser('~/.cache/ifys-voice')); os.makedirs(CACHE, exist_ok=True)
KO = 'https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/'

def spoken(t):
    """Written French -> what the voice must say (units, hours, symbols). Never changes a fact."""
    t = t.replace('\u00a0', ' ').replace('\u202f', ' ').replace('’', "'")
    t = re.sub(r'(?<=\d) (?=\d{3}\b)', '', t)
    t = re.sub(r'\b(\d+) h (\d\d)\b', r'\1 heures \2', t)
    t = re.sub(r'\b1 h\b', 'une heure', t); t = re.sub(r'\b(\d+) h\b', r'\1 heures', t)
    for a, b in ((r'm²', 'mètres carrés'), (r'km²', 'kilomètres carrés'), (r'km', 'kilomètres'), (r'cm', 'centimètres'), (r'kg', 'kilos'), (r'm', 'mètres'), (r'%', 'pour cent'), (r'€', 'euros')):
        t = re.sub(r'(?<=\d) ?' + a + r'(?![\w²])', ' ' + b, t)
    t = re.sub(r'\b[Nn]° ?(\d)', r'numéro \1', t); t = re.sub(r'\b1er\b', 'premier', t); t = re.sub(r'\b1re\b', 'première', t)
    t = re.sub(r'\b(\d+)e\b', r'\1ième', t); t = t.replace(' = ', ', ').replace(' + ', ' et ').replace('« ', '').replace(' »', '')
    t = re.sub(r'\s*…\s*$', '.', t).replace('…', ','); t = re.sub(r'\s+([,.])', r'\1', t).strip()
    return t if t[-1:] in '.!?' else t + '.'

def _norm(t):
    for a, b in (('m²', ' metres carres'), ('km²', ' kilometres carres'), ('€', ' euros'), ('%', ' pour cent')): t = t.replace(a, b)
    for a, b in (('km', 'kilometres'), ('cm', 'centimetres'), ('m', 'metres')): t = re.sub(r'(?<=\d) ?' + a + r'\b', ' ' + b, t)
    t = unicodedata.normalize('NFD', t.lower().replace('œ', 'oe')); t = ''.join(c for c in t if unicodedata.category(c) != 'Mn')
    return re.sub(r'[^a-z0-9]+', ' ', t).split()

_k = _w = None
def _kokoro(text, out, speed):
    global _k
    if _k is None:
        for f in ('kokoro-v1.0.onnx', 'voices-v1.0.bin'):
            p = f'{CACHE}/{f}'
            if not os.path.exists(p): subprocess.run(['curl', '-sfL', '--retry', '3', '-o', p + '.part', KO + f], check=True); os.rename(p + '.part', p)
        from kokoro_onnx import Kokoro
        _k = Kokoro(f'{CACHE}/kokoro-v1.0.onnx', f'{CACHE}/voices-v1.0.bin')
    import soundfile as sf
    s, r = _k.create(text, voice=CFG['voice']['kokoro_voice'], speed=speed, lang='fr-fr'); sf.write(out, s, r)

def _eleven(text, out):
    v = CFG['voice']['elevenlabs']
    rq = urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{v['voice_id']}?output_format=mp3_44100_128", method='POST',
        headers={'xi-api-key': os.environ['ELEVENLABS_API_KEY'], 'Content-Type': 'application/json'},
        data=json.dumps({'text': text, 'model_id': v['model'], 'language_code': 'fr'} if 'multilingual_v2' not in v['model'] else {'text': text, 'model_id': v['model']}).encode())
    for n in range(CFG['max_attempts']):
        try:
            open(out + '.mp3', 'wb').write(urllib.request.urlopen(rq, timeout=60).read()); break
        except urllib.error.HTTPError as e:
            if e.code not in (429, 500, 502, 503, 504) or n == CFG['max_attempts'] - 1: raise   # never retry a refused key or an empty quota
            time.sleep(5 * 3 ** n)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', out + '.mp3', out], check=True); os.remove(out + '.mp3')

def provider():
    p = CFG['voice']['provider']
    if p == 'auto': return 'elevenlabs' if os.environ.get('ELEVENLABS_API_KEY') and CFG['voice']['elevenlabs']['voice_id'] else 'kokoro'
    return p

def _small():
    global _w
    if _w is None:
        from faster_whisper import WhisperModel; _w = WhisperModel('small', compute_type='int8')
    return _w

def segments(path):
    """The usual transcription, used by both stages of the voice clarity check."""
    return [x.text for x in _small().transcribe(path, language='fr')[0]]

def second_segments(path):
    """Same model, silence removed, no memory of the sentence before: a gap or an invented sentence cannot spread."""
    return [x.text for x in _small().transcribe(path, language='fr', vad_filter=True, condition_on_previous_text=False, temperature=0)[0]]

def heard(path): return ' '.join(segments(path)).strip()

def attempts(path):
    """Transcriptions for clarity.py, in order: the usual one, the same model with other settings, then a second and larger model. The last two run only when needed."""
    def usual(): return 'small', segments(path)
    def second_attempt():
        return 'small, silence removed, no memory', second_segments(path)
    def other_model():
        from faster_whisper import WhisperModel; w = WhisperModel(CFG['limits']['voice_clarity']['second_model'], compute_type='int8')
        return 'second model', [x.text for x in w.transcribe(path, language='fr', vad_filter=True, condition_on_previous_text=False)[0]]
    return [usual, second_attempt, other_model]

def match(script, h):
    """Letters-only similarity; a number must be heard as the same number."""
    a, b = ''.join(_norm(script)), ''.join(_norm(h)); r = difflib.SequenceMatcher(None, a, b).ratio()
    h = re.sub(r'(?<=\d)[ .\u202f\u00a0](?=\d{3}\b)', '', h); na, nb = re.findall(r'\d+', script), re.findall(r'\d+', h)
    miss = [x for x in na if int(x) > 16 and x not in nb]      # small numbers are often transcribed as words
    return r, miss

def say(text):
    """-> dict(path, seconds, spoken, heard, match, ok, provider)"""
    s = spoken(text); pv = provider(); key = hashlib.sha1(json.dumps([s, pv, CFG['voice']], sort_keys=True).encode()).hexdigest()[:16]
    wav = f'{CACHE}/{key}.wav'; meta = wav + '.json'
    if os.path.exists(meta): return json.load(open(meta))
    best = None
    for sp in ((CFG['voice']['speed'], 0.88, 1.0) if pv == 'kokoro' else (None,)):
        _kokoro(s, wav, sp) if pv == 'kokoro' else _eleven(s, wav)
        h = heard(wav); r, miss = match(s, h); ok = r >= CFG['limits']['min_asr_match'] and not miss; sure = True
        if not ok and not clarity.assess([s], [h])['reliable']:   # an unreliable transcription never refuses a sentence: listen again, same minimum
            h = ' '.join(second_segments(wav)).strip(); r, miss = match(s, h); ok = r >= CFG['limits']['min_asr_match'] and not miss; sure = ok or clarity.assess([s], [h])['reliable']
        sec = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', wav]))
        c = dict(path=wav, seconds=round(sec, 2), spoken=s, heard=h, match=round(r, 3), numbers_missed=miss, ok=ok, reliable=sure, provider=pv)
        if best is None or (ok, r) > (best['ok'], best['match']): best = c; subprocess.run(['cp', wav, wav + '.best'])
        if ok: break
    os.replace(wav + '.best', wav); json.dump(best, open(meta, 'w'), ensure_ascii=False); return best
if __name__ == '__main__':
    import sys; print(json.dumps(say(' '.join(sys.argv[1:])), ensure_ascii=False, indent=1))
