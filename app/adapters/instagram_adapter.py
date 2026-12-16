from needed_modules import *

def list_comments(raw_data:dict)->list[CommentPayload]:
    comments=[]
    for com in raw_data.get("comments",{}).get("data",[]):
        reactions=[]
        text=com.get("text","")
        nb_likes=com.get("like_count",0)
        if nb_likes>0:
            reactions.append(ReactionCount(type=ReactionType.LIKE,count=nb_likes))
        comments.append(CommentPayload(text=text,reactions=reactions))
    return comments

def instagram_to_feedback_request(raw_data:dict)->FeedbackRequest:
    iden=raw_data.get("id","")
    nbrec=raw_data.get("like_count",0)
    reactions=[ReactionCount(type=ReactionType.LIKE,count=nbrec)] if nbrec>0 else []
    comments=list_comments(raw_data)
    time=raw_data.get("timestamp","")
    return FeedbackRequest(id=iden,data_type="instagram_post",post_reactions=reactions,comments=comments,timestamp=time)
