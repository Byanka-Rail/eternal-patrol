# Python port of the game's SupertonicEngine (for listening tests only)
import json, unicodedata, numpy as np, onnxruntime as ort, sys, wave
D='/home/claude/vp/'
cfg=json.load(open(D+'onnx/tts.json')); SR=cfg['ae']['sample_rate']; BASE=cfg['ae']['base_chunk_size']
CCF=cfg['ttl']['chunk_compress_factor']; LD=cfg['ttl']['latent_dim']
idx=json.load(open(D+'onnx/unicode_indexer.json'))
o=ort.SessionOptions(); o.intra_op_num_threads=2
S={k:ort.InferenceSession(D+'onnx/%s.onnx'%k,o) for k in ['duration_predictor','text_encoder','vector_estimator','vocoder']}
def style(v):
    j=json.load(open(D+'voice_styles/%s.json'%v))
    f=lambda s: np.array(s['data'],dtype=np.float32).reshape(s['dims'])
    return f(j['style_ttl']), f(j['style_dp'])
def proc(text, keep_tags=False):
    s=unicodedata.normalize('NFKD',text)
    s=' '.join(s.split())
    if not s[-1] in '.!?,': s+='.'
    s='<ko>'+s+'</ko>'
    ids=np.array([[idx[ord(c)] for c in s]],dtype=np.int64); return ids, np.ones((1,1,ids.shape[1]),dtype=np.float32)
def synth(text, voice='M1', speed=1.0, steps=8, seed=1):
    ttl,dp=style(voice); ids,m=proc(text)
    dur=float(np.array(S['duration_predictor'].run(None,{'text_ids':ids,'style_dp':dp,'text_mask':m})[0]).ravel()[0])/speed
    emb=S['text_encoder'].run(None,{'text_ids':ids,'style_ttl':ttl,'text_mask':m})[0]
    n=int(dur*SR); fr=(n+BASE*CCF-1)//(BASE*CCF)
    rng=np.random.default_rng(seed); x=rng.standard_normal((1,LD*CCF,fr)).astype(np.float32); lm=np.ones((1,1,fr),dtype=np.float32)
    for st in range(steps):
        x=S['vector_estimator'].run(None,{'noisy_latent':x,'text_emb':emb,'style_ttl':ttl,'latent_mask':lm,'text_mask':m,'current_step':np.array([st],dtype=np.float32),'total_step':np.array([steps],dtype=np.float32)})[0]
    w=np.array(S['vocoder'].run(None,{'latent':x})[0]).ravel()[:n]
    return w.astype(np.float32), dur
def save(path,w,sr=SR):
    w=np.clip(w,-1,1); pcm=(w*32767).astype(np.int16)
    with wave.open(path,'wb') as f: f.setnchannels(1); f.setsampwidth(2); f.setframerate(sr); f.writeframes(pcm.tobytes())
