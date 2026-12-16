from needed_modules import *
def list_reactions(raw_data:dict)->list[ReactionCount]:
    reactions=[]
    for r in ["like","love","haha","care","wow","sad","angry"]:
        x=raw_data.get(r,{})
        if(x.get("summary",{}).get("total_count",0)!=0):
            reactions.append(ReactionCount(type=ReactionType(r),count=x.get("summary",{}).get("total_count",0)))
    return(reactions)

def list_comments(raw_data:dict)->list[CommentPayload]:
    comments=[]
    for com in raw_data.get("comments",{}).get("data",[]):
        text=com.get("message","")
        reactions=list_reactions(com)
        if not reactions and com.get("like_count",0)>0:
            reactions.append(ReactionCount(type=ReactionType.LIKE,count=com["like_count"]))
        comments.append(CommentPayload(text=text,reactions=reactions))
    return comments

def facebook_to_feedback_request(raw_data:dict)->FeedbackRequest:
    iden=raw_data.get("id","")
    reactions=list_reactions(raw_data)
    comments=list_comments(raw_data)
    time=raw_data.get("created_time","")
    return(FeedbackRequest(id=iden,data_type="facebook_post",post_reactions=reactions,comments=comments,timestamp=time))



