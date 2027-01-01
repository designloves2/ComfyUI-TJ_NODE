# nodes/llm/llm_chat.py
"""LLM Chat (TJ): a chat window for LLM (TJ). One wire: LLM (TJ) text -> LLM Chat (TJ) text.

web/llm_chat_tj.js keeps the conversation as JSON in the hidden `messages` input and queues only the chat node (and with it the
LLM) for every message. A wire back to the LLM would be a loop, so LLM (TJ) looks up the chat behind its text output with
chat_of() and answers that conversation instead of its prompt box."""
import json
import time

import comfy.model_management
from server import PromptServer

from ._llm_utils import TJ_LLM_CATEGORY

CHAT_EVENT = "tj_llm_chat"
NODE = "TJ_LLMChat"
_answers = {}          # message id -> answer, from LLM (TJ) to the chat node that runs right after it


def read_messages(text):
    """[{"id", "role", "content"}, ...] of the messages input, without what is not a message."""
    try:
        listed = json.loads(text or "[]")
    except (TypeError, ValueError):
        return []
    return [{"id": str(m.get("id") or ""), "role": m["role"], "content": m["content"]}
            for m in (listed if isinstance(listed, list) else [])
            if isinstance(m, dict) and m.get("role") in ("user", "assistant") and isinstance(m.get("content"), str)]


def in_turns(messages):
    """User first, then in turns, as many chat templates demand: an unanswered message becomes one with the next."""
    turns = []
    for m in messages:
        if turns and turns[-1]["role"] == m["role"]:
            turns[-1]["content"] += "\n\n" + m["content"]
        elif turns or m["role"] == "user":
            turns.append({"role": m["role"], "content": m["content"]})
    return turns


class Talk:
    """The conversation an LLM has to go on with. `answered` is the last answer when there is nothing new to say."""

    def __init__(self, messages):
        self.id, self.started = messages[-1]["id"], time.time()
        self.answered = messages[-1]["content"] if messages[-1]["role"] == "assistant" else None
        turns = in_turns(messages)
        self.history, self.prompt = turns[:-1], turns[-1]["content"] if turns else ""

    def tell(self, state, **more):
        PromptServer.instance.send_sync(CHAT_EVENT, {"id": self.id, "state": state, **more})

    def done(self, text, info, images, cut):
        answer = {"id": self.id, "text": text, "info": info, "images": images, "cut": cut}
        while len(_answers) >= 50:
            _answers.pop(next(iter(_answers)))
        _answers[self.id] = answer
        self.tell("done", **answer)

    def failed(self, exc):
        stopped = isinstance(exc, comfy.model_management.InterruptProcessingException)
        self.tell("stopped" if stopped else "error", error="" if stopped else str(exc))


def chat_of(dynprompt, unique_id):
    """The Talk of the chat connected to this node's text output; None without one, or when nothing was said yet."""
    talks = []
    for node_id in dynprompt.all_node_ids() if dynprompt is not None else ():
        node = dynprompt.get_node(node_id)
        link = node["inputs"].get("text")
        if node["class_type"] == NODE and isinstance(link, list) and str(link[0]) == str(unique_id) and link[1] == 0:
            messages = read_messages(node["inputs"].get("messages"))
            if messages:
                talks.append(Talk(messages))
    return next((t for t in talks if t.answered is None), talks[0] if talks else None)


class TJ_LLMChat:
    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {},
            "optional": {
                "text": ("STRING", {"forceInput": True, "tooltip": "Connect the text output of LLM (TJ). The chat then uses its model, system prompt and images."}),
                "get_name": (["(none)"], {"default": "(none)"}),
                "auto_set": ("BOOLEAN", {"default": False, "tooltip": "On: registers the output as a Set name based on setnode_name."}),
                "setnode_name": ("STRING", {"default": "Chat"}),
                "messages": ("STRING", {"default": "[]", "tooltip": "The conversation (filled by the chat panel, saved in the workflow)."}),
            },
        }

    RETURN_TYPES = ("STRING",)
    RETURN_NAMES = ("text",)
    OUTPUT_TOOLTIPS = ("The last answer.",)
    FUNCTION = "run"
    OUTPUT_NODE = True
    CATEGORY = TJ_LLM_CATEGORY
    DESCRIPTION = "A chat window for LLM (TJ): connect its text output here."

    @classmethod
    def VALIDATE_INPUTS(cls, **kwargs):
        return True

    def run(self, text="", get_name="(none)", auto_set=False, setnode_name="Chat", messages="[]"):
        said = read_messages(messages)
        if not said:
            return {"result": (text or "",)}
        if said[-1]["role"] == "assistant":
            return {"result": (said[-1]["content"],)}
        answer = _answers.pop(said[-1]["id"], None)
        if answer is None:
            raise RuntimeError("This message was not answered. Connect text to the text output of LLM (TJ), use one chat for each LLM (TJ), "
                               "and turn off its cache_same_input.")
        return {"ui": {"tj_chat": [answer]}, "result": (answer["text"],)}
