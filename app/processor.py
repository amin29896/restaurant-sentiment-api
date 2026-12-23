import asyncio
import json
import time
from pathlib import Path
from .filtering import filter_comments
from .schemas import *
from . import *
async def feeling(comment:CommmentPayload)->CommentPayload:
    feeling=await detect_feeling(comment.text)
    comment.feeling=feeling
    return comment

async def detect_sentiment(comment:CommentPayload)->dict:
   sentiment=await get_sentiment(comment.text)
   return(sentiment)

async def calc_score(comment:CommentPayload,negativity_bias:float=1.15)->float:
    sentiment=await detect_sentiment(comment.text)
    if not sentiment:
        return 0.0
    polarity=sentiment["prob_pos"]-sentiment["prob_neg"]
    confidence=1-sentiment["prob_neu"]
    if polarity<0:
        score=polarity*negativity_bias*confidence
        return score,
    score=polarity*confidence
    return (score,confidence)
def convert_score(score:float)->float:
    score=score+1
    final_score=(1-(2-score)/2)*100
    return final_score
    

def process(request:FeedbackRequest,negativity_bias:float=1.15)->PredictionResult:
    comment_list=filter_comments(request.comments)
    received_comments=len(request.comments)
    used_comments=len(comment_list)
    taks1=[]
    tasks2=[]
    for c in comment_list:
        task1=asyncio.create_task(calc_score(c,negativity_bias))
        task2=asyncio.create_task(feeling(c))
        tasks1.append(task1)
        tasks2.append(task2)

    scores_confidences=asyncio.gather(*tasks1)
    comments=asyncio.gather(*tasks2)
     if not scores_confidences:
        final_score=0.0
    else:
        tot_score=0.0
        for s in scores_confidences:
            tot_score+=s[0]
            confidence+=s[1]
        result=tot_score/len(scores_confidences)
        confidence=confidence/len(scores_confidences)
        final_score=convert_score(result)
        if final_score<50.0:
            overall_sentiment=SentimentLabel().NEGATIVE
        elif final_score==50.0:
            overall_sentiment=SentimentLabel().NEUTRAL
        else:
            overall_sentiment=SentimentLabel().POSITIVE
        analysis_result=AnalysisDetails(overall_sentiment=overall_sentiment,satisfaction_score=final_score,confidence=confidence)





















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
    

