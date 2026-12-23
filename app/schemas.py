from enum import Enum
from pydantic import BaseModel,Field,ConfigDict,SecretStr,field_validator,model_validator,computed_field
from typing import Optional,Literal
from datetime import datetime,UTC
from functools import partial
class ReactionType(str,Enum):
    LIKE="like"
    LOVE="love"
    HAHA="haha"
    CARE="care"
    WOW="wow"
    SAD="sad"
    ANGRY="angry"
class AspectCategory(str,Enum):
    FOOD="food"
    SERVICE="service"
    PRICE="price"
    HYGIENE="hygiene"
    OTHER="other"
class SentimentLabel(str,Enum):
    POSITIVE="positive"
    NEGATIVE="negative"
    NEUTRAL="neutral"
class ReactionCount(BaseModel):
    type : ReactionType
    count: int = Field(ge=0)
class CommentPayload(BaseModel):
    text:str=Field(min_length=1)
    language:str="unknown"
    feeling:Optional[str]=None
    reactions: list[ReactionCount]=Field(default_factory=list)
    
    @field_validator("text",mode="after")
    @classmethod
    def clean_text(cls,v:str)->str:
        cleaned=v.strip()
        if not cleaned:
            raise ValueError("comment cannot be empty")
        return cleaned
class FeedbackRequest(BaseModel):
    model_config=ConfigDict(populate_by_name=True)
    id: str
    data_type:str=Field(default="social_post",alias="type")
    post_reactions:list[ReactionCount]=Field(default_factory=list)
    comments:list[CommentPayload]=Field(default_factory=list)
    timestamp: datetime = Field(default_factory=partial(datetime.now,tz=UTC))

class AspectFeedback(BaseModel):
    category: AspectCategory 
    prob_pos:float=Field(ge=0.0,le=1.0)
    prob_neu:float=Field(ge=0.0,le=1.0)
    prob_neg:float=Field(ge=0.0,le=1.0)

    @model_validator(mode="after")
    def validate_probabilities(self):
        total=self.prob_pos+self.prob_neu+self.prob_neg
        if not (0.98<=total<=1.02):
            raise ValueError("The sum of the probabilities must be equal to 1.0")
        return self
    @computed_field(return_type=float)
    @property
    def sentiment(self) -> Literal["positive","negative","neutral"]:
        probs={"positive":self.prob_pos,
               "negative":self.prob_neg,
               "neutral":self.prob_neu
                }
        return max(probs,key=probs.get)
    @computed_field(return_type=float)
    @property
    def confidence(self):
        return round(max(self.prob_pos,self.prob_neu,self.prob_neg),4)

class AnalysisDetails(BaseModel):
    overall_sentiment : SentimentLabel
    satisfaction_score: float =Field(ge=0.0,le=100.0)
    confidence:float=Field(ge=0.0,le=1.0)
    aspects:list[AspectFeedback]=Field(default_factory=list)
    strengths:list[AspectCategory]=Field(default_factory=list)
    for_improving:list[AspectCategory]=Field(default_factory=list)
class PredictionResult(BaseModel):
    status: str
    platform:str
    model_version:str
    comments_received:int
    comments_used:int
    request_id: Optional[str]=None
    prediction:Optional[AnalysisDetails]=None
    execution_time_ms:float
    created_at:datetime =Field(default_factory=partial(datetime.now,tz=UTC))
    error_message:Optional[str]=None
class ApppConfig(BaseModel):
    model_name:str
    batch_size:int=Field(ge=0)
    api_key:SecretStr
    created_at:datetime=Field(default_factory=partial(datetime.now,tz=UTC))
