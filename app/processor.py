import asyncio
import json
import time
from pathlib import Path
from . import *
async def treat_comment(comment:CommmentPayload)->CommentPayload:
    lang=await detect_language(comment.language)
    feeling=await detect_feeling(comment.feeling)
    return CommentPayload(text=comment.text,language=lang,feeling=feeling,reactions=comment.reactions)
async def get_aspect_feedback(comment:CommentPayload)->list[AspectFeedback]:
   laspects=await get_aspect_list(comment.text)
   return(laspects)
DEFAULT_ASPECT_WEIGHT={"food":1.0,"service":1.0,"price":1.0,"hygiene":1.0,"other":1.0}
async def calc_score(comment:CommentPayload,custom_weight:dict[str,float]|None=None,negativity_bias:float=1.15)->float:
    laspects=await get_aspect_feedback(comment)
    if not laspects:
        return 0.0
    weights=DEFAULT_ASPECT_WEIGHT|(custom_weight or {})
    up=0
    down=0
    for l in laspects:
        polarity=l.prob_pos-l.prob_neg
        if polarity<0:
            polarity*=negativity_bias
        aspect_key=l.category.value.lower() if hasattr(l.category,"value") else l.category.lower()
        w_i=weights.get(aspect_key,1.0)
        intensity=max(1-l.prob_neu,0.05)
        tot_weight=w_i*intensity
        up+=tot_weight*polarity
        down+=tot_weight
    score=up/down if down>0.0 else 0.0
    return round(max(-1.0,min(1.0,score)),4)
def process(request:FeedbackRequest,custom_weight:dict[str,float]|None=None,negativity_bias:float=1.15)->PredictionResult:
    comment_list=request.comments
    taks=[]
    for c in comment_list:
        task=asyncio.create_task(calc_score(c,custom_weight,negativity_bias))
        tasks.append(task)

    cresults=asyncio.gather(*tasks)
    rresults=asyncio



















async def process(filepath:Path) -> PredictionResult:
    try:

        start_time=time.perf_counter()
        await asyncio.sleep(0.1)
        raw_text=filepath.read_text(encoding="utf-8").lower()
        data=json.loads(raw_text)
        payload_text=data["payload"]["feeling"]
        if "happy" in payload_text:
            pred_data={"label":"positive","score":0.90}
        elif "worried" in payload_text:
            pred_data={"label":"negative","score":0.40}
        elif "broken" in payload_text:
            pred_data={"label":"negative","score":0.20}
        elif "excited" in payload_text:
            pred_data={"label":"positive","score":1}
        else:
            pred_data={"label":"neutral","score":0.50}

        return(PredictionResult(filepath.name,"SUCCESS",data["id"],pred_data,execution_time=round(time.perf_counter()-start_time,4)))
    except FileNotFoundError:
        print("file not found ")
        return(PredictionResult(None,"FAILURE",None,None,execution_time=round(time.perf_counter()-start_time,4)))
    except json.JSONDecodeError:
        print(f"check the syntax of {filepath.name}")
        return(PredictionResult(filepath.name,"FAILURE",None,None,execution_time=round(time.perf_counter()-start_time,4)))
    except Exception:
        return(PredictionResult(None,"FAILURE",None,None,execution_time=round(time.perf_counter()-start_time,4)))
    

