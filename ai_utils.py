import os, json, re
import streamlit as st
from data import FALLBACK_MCQ, APTITUDE_BANK, INTERVIEW_BANK
from question_bank import BANK

OLLAMA_MODEL = 'qwen3:4b-instruct'

def _get_groq_key():
    key = os.getenv('GROQ_API_KEY', '').strip()
    if key:
        return key
    try:
        return str(st.secrets.get('GROQ_API_KEY', '')).strip()
    except Exception:
        return ''

def _get_active_groq_models(client):
    try:
        models = [
            m.id for m in client.models.list().data
            if not any(x in m.id.lower() for x in ('whisper', 'tts', 'guard', 'safeguard', 'embed', 'vision'))
        ]
        preferred = sorted(
            models,
            key=lambda x: (0 if any(k in x.lower() for k in ('llama', 'qwen', 'gpt')) else 1, x)
        )
        return preferred or ['llama-3.1-8b-instant']
    except Exception:
        return ['llama-3.1-8b-instant', 'gemma2-9b-it', 'mixtral-8x7b-32768']

def ask_ai(prompt, temperature=0.4):
    groq_key = _get_groq_key()
    if groq_key:
        from groq import Groq
        client = Groq(api_key=groq_key)
        last_err = ''
        for model_name in _get_active_groq_models(client):
            try:
                r = client.chat.completions.create(
                    model=model_name,
                    messages=[{'role': 'user', 'content': prompt[:12000]}],
                    temperature=temperature,
                )
                return r.choices[0].message.content.strip()
            except Exception as e:
                last_err = f"{model_name}: {e}"
                continue
        return f'AI_ERROR::{last_err}'

    try:
        import ollama
        r = ollama.chat(
            model=OLLAMA_MODEL,
            messages=[{'role': 'user', 'content': prompt}],
            options={'temperature': temperature},
        )
        return r['message']['content'].strip()
    except Exception as e:
        return f'AI_ERROR::{e}'

def clean_ai_error(text): return isinstance(text,str) and text.startswith('AI_ERROR::')

def extract_json(text):
    if not isinstance(text,str): return None
    text=re.sub(r'<think>.*?</think>','',text,flags=re.S).strip()
    text=re.sub(r'```(?:json)?\s*|\s*```','',text,flags=re.I)
    try: return json.loads(text)
    except: pass
    for pat in (r'\{.*\}',r'\[.*\]'):
        m=re.search(pat,text,re.S)
        if m:
            try: return json.loads(m.group(0))
            except: pass
    return None

def _normalise(qs,qtype,count):
    out=[]; seen=set()
    for q in qs or []:
        if not isinstance(q,dict) or not str(q.get('question','')).strip(): continue
        if qtype in ('MCQ','MSQ'):
            opts=q.get('options')
            if not isinstance(opts,dict) or not all(k in opts for k in 'ABCD'): continue
            if qtype=='MCQ' and q.get('answer') not in 'ABCD': continue
            if qtype=='MSQ' and not isinstance(q.get('answer'),list): continue
            q['options']={k:opts[k] for k in 'ABCD'}
        elif qtype=='True / False' and not isinstance(q.get('answer'),bool): continue
        elif qtype=='Numerical':
            try: q['answer']=float(q['answer'])
            except: continue
        key=q['question'].strip().lower()
        if key not in seen: seen.add(key); out.append(q)
    return out[:count]

def _bank_questions(topic, qtype, count):
    if qtype != 'MCQ':
        return []
    items = BANK.get(topic, [])
    return [{'question':q,'options':dict(zip('ABCD',opts)),'answer':ans,'explanation':exp} for q,opts,ans,exp in items[:count]]

def _fallback(topic,qtype,count):
    qs=_bank_questions(topic,qtype,count)
    if len(qs)>=count: return qs
    if qtype=='True / False':
        by_topic={
          'C':[('Pointers can store addresses.',True),('C arrays use index 1 for the first element.',False)],
          'Python':[('Python uses indentation to define blocks.',True),('A tuple is mutable.',False)],
          'Java':[('Java supports method overloading.',True),('String is a primitive type.',False)],
          'DBMS':[('A primary key uniquely identifies a row.',True),('A foreign key must always be unique.',False)],
          'SQL':[('SELECT retrieves data.',True),('WHERE is used only after GROUP BY.',False)],
          'DSA':[('A stack follows LIFO.',True),('Binary search requires sorted data.',True)],
          'Machine Learning':[('Classification predicts discrete classes.',True),('Overfitting always improves unseen-data performance.',False)],
          'Data Analytics':[('Correlation alone proves causation.',False),('A histogram can show a numeric distribution.',True)],
          'Cybersecurity':[('MFA can strengthen account security.',True),('Phishing is a database normalization technique.',False)]}
        b=by_topic.get(topic,[])
        return [{'question':q,'answer':a,'explanation':'Correct statement.' if a else 'The statement is false.'} for q,a in b[:count]]
    return []

def generate_questions(topic,qtype,difficulty,count):
    # Fast path: curated questions are immediate and subject-specific.
    bank=_bank_questions(topic,qtype,count)
    if len(bank)>=count:
        return bank[:count],None
    fb=_fallback(topic,qtype,count)
    if len(fb)>=count:
        return fb[:count],None
    missing=count-len(bank)
    schema={
    'MCQ':'{\"questions\":[{\"question\":\"...\",\"options\":{\"A\":\"...\",\"B\":\"...\",\"C\":\"...\",\"D\":\"...\"},\"answer\":\"A\",\"explanation\":\"...\"}]}',
    'MSQ':'{\"questions\":[{\"question\":\"...\",\"options\":{\"A\":\"...\",\"B\":\"...\",\"C\":\"...\",\"D\":\"...\"},\"answer\":[\"A\",\"C\"],\"explanation\":\"...\"}]}',
    'True / False':'{\"questions\":[{\"question\":\"...\",\"answer\":true,\"explanation\":\"...\"}]}',
    'Numerical':'{\"questions\":[{\"question\":\"...\",\"answer\":42,\"tolerance\":0,\"explanation\":\"...\"}]}',
    'Short Answer':'{\"questions\":[{\"question\":\"...\",\"answer\":\"key points\",\"explanation\":\"...\"}]}',
    '2 Mark':'{\"questions\":[{\"question\":\"...\",\"answer\":\"key points\",\"explanation\":\"...\"}]}',
    '5 Mark':'{\"questions\":[{\"question\":\"...\",\"answer\":\"key points\",\"explanation\":\"...\"}]}',
    '10 Mark':'{\"questions\":[{\"question\":\"...\",\"answer\":\"key points\",\"explanation\":\"...\"}]}',
    '16 Mark':'{\"questions\":[{\"question\":\"...\",\"answer\":\"key points\",\"explanation\":\"...\"}]}',
    'Coding':'{\"questions\":[{\"question\":\"...\",\"input_format\":\"...\",\"output_format\":\"...\",\"constraints\":\"...\",\"answer\":\"reference solution\"}]}'
    }
    schema_text=schema.get(qtype,schema['MCQ'])
    prompt=(f"You are the CSE question engine for AI PrepArena. Create exactly {missing} additional unique questions "
            f"ONLY about this subject: {topic}. Type: {qtype}. Difficulty: {difficulty}. "
            "Do not write generic placement, career, interview, or assessment-theory questions. "
            f"Return ONLY valid JSON matching this schema: {schema_text}")
    d=extract_json(ask_ai(prompt,0.2))
    generated=_normalise(d.get('questions',[]) if isinstance(d,dict) else [],qtype,missing)
    if len(bank)+len(generated)>=count:
        return (bank+generated)[:count],None
    return None,f'Could not generate the remaining {missing} questions. Please try again in a moment.'

def generate_lesson(topic):
    r=ask_ai(f'''Teach {topic} to a CSE student. Give definition, core concepts, simple example, text diagram when useful, common mistakes, interview points and 5 self-check questions without answers.''',0.25)
    return None if clean_ai_error(r) else r

def evaluate_text_answer(question,answer,marks):
    r=ask_ai(f'''Evaluate this CSE answer fairly. Question: {question}. Marks: {marks}. Student answer: {answer}. Return ONLY JSON: {{\"score\":0,\"max_score\":{marks},\"feedback\":\"...\",\"missing_points\":[]}}''',0.2)
    d=extract_json(r)
    if not isinstance(d,dict): return None
    try: d['score']=max(0,min(int(d.get('score',0)),marks))
    except: d['score']=0
    d['max_score']=marks; return d

def generate_interview_questions(role,difficulty,count):
    r=ask_ai(f'''Create exactly {count} unique mock interview questions for a fresher applying as {role}. Difficulty {difficulty}. Mix technical, scenario and reasoning questions. Return ONLY JSON: {{\"questions\":[{{\"question\":\"...\",\"focus\":\"...\"}}]}}''',0.35)
    d=extract_json(r); qs=d.get('questions',[]) if isinstance(d,dict) else []
    if len(qs)>=count: return qs[:count],None
    items=INTERVIEW_BANK.get(role,INTERVIEW_BANK['General CSE'])
    if len(items)>=count: return items[:count],None
    return None,'Could not generate enough interview questions.'
def transcribe_audio(audio_bytes, filename="answer.wav"):
    groq_key = _get_groq_key()
    if not groq_key:
        return None, "Groq API key is required for voice transcription."
    try:
        from groq import Groq
        client = Groq(api_key=groq_key)
        transcription = client.audio.transcriptions.create(
            file=(filename, audio_bytes),
            model="whisper-large-v3-turbo",
            response_format="text",
        )
        text = str(transcription).strip()
        if not text:
            return None, "No speech detected. Please speak clearly and try again."
        return text, None
    except Exception as e:
        return None, f"Audio transcription failed: {e}"


def evaluate_spoken_answer(question, transcript, marks=10):
    r = ask_ai(
        f"""Evaluate this spoken CSE mock interview response for BOTH technical accuracy and verbal communication clarity.
Question: {question}
Max Marks: {marks}
Spoken Transcript: {transcript}
Return ONLY valid JSON: {{"score":0,"max_score":{marks},"communication_score":0,"feedback":"...","communication_tips":"...","missing_points":[]}}""",
        0.2,
    )
    d = extract_json(r)
    if not isinstance(d, dict):
        return None
    try:
        d["score"] = max(0, min(int(d.get("score", 0)), marks))
    except Exception:
        d["score"] = 0
    try:
        d["communication_score"] = max(0, min(int(d.get("communication_score", 7)), 10))
    except Exception:
        d["communication_score"] = 7
    d["max_score"] = marks
    return d