import json,os
from app.config import PROVIDER,OPENAI_MODEL,ANTHROPIC_MODEL

def complete_json(system_prompt:str,user_prompt:str)->dict:
    if PROVIDER=='anthropic':
        import anthropic
        client=anthropic.Anthropic(api_key=os.getenv('ANTHROPIC_API_KEY'))
        msg=client.messages.create(model=ANTHROPIC_MODEL,max_tokens=1600,system=system_prompt,messages=[{'role':'user','content':user_prompt}])
        raw=''.join(block.text for block in msg.content if getattr(block,'type',None)=='text')
    else:
        from openai import OpenAI
        client=OpenAI(api_key=os.getenv('OPENAI_API_KEY'))
        res=client.chat.completions.create(model=OPENAI_MODEL,response_format={'type':'json_object'},messages=[{'role':'system','content':system_prompt},{'role':'user','content':user_prompt}])
        raw=res.choices[0].message.content or '{}'
    return json.loads(raw)
