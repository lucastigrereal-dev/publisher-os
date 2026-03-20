"""Publisher OS — POST /api/comments/reply"""
import logging
from fastapi import APIRouter
from pydantic import BaseModel
from typing import Optional, List

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/comments", tags=["comments"])


class CommentRequest(BaseModel):
    comment_text: str
    post_context: str = ""
    platform: str = "instagram"
    commenter_name: str = ""


class CommentBatchRequest(BaseModel):
    comments: List[dict]
    post_context: str = ""


@router.post("/reply")
@router.post("/reply/")
async def reply_comment(req: CommentRequest):
    """Gera resposta para comentário no tom da marca Família Tigre."""
    from skills.publishing.comment_responder import CommentResponder
    cr = CommentResponder()
    return cr.reply(req.comment_text, req.post_context, req.platform, req.commenter_name)


@router.post("/reply-batch")
@router.post("/reply-batch/")
async def reply_comments_batch(req: CommentBatchRequest):
    """Processa múltiplos comentários de uma vez."""
    from skills.publishing.comment_responder import CommentResponder
    cr = CommentResponder()
    return cr.reply_batch(req.comments, req.post_context)
