# This file is the implementation of custom LLM cerebras-chat-plugin
from dataiku.llm.python import BaseLLM
from cerebras.cloud.sdk import Cerebras, AsyncCerebras
import sys

class CerebrasLLM(BaseLLM):
    def __init__(self):
        pass

    def set_config(self, config: dict, plugin_config: dict) -> None:
        self.config = config
        self.model = config.get("model", "gpt-oss-120b")
        self.api_key = config.get('api_key').get('cerebras_set_api_key')
        self.client = Cerebras(api_key=self.api_key)
        self.async_client = AsyncCerebras(api_key=self.api_key)

    def process(self, query, settings, trace):

        prompt = ''
        system_prompt = ''
        for q in query["messages"]:
            if q["role"] == "user":
                prompt = q["content"]
            elif q["role"] == "system":
                system_prompt = q["content"]

        # Add code here, for LLM completion, tool execution, etc...
        
        messages = [{"role": "user", "content": prompt}]
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})

        response = self.client.chat.completions.create(
            model=self.model,
            messages=messages,           
        )

        response_json = {}
        additional_info_dict = {}
        
        choice = response.choices[0].message
        response_json["text"] = choice.content
        if hasattr(choice, "reasoning"):
            additional_info_dict["reasoning"] = choice.reasoning
        response_json["toolCalls"] = choice.tool_calls
        additional_info_dict["choices_message_role"] = choice.role
        
        response_json["promptTokens"] = response.usage.prompt_tokens # Optional
        response_json["completionTokens"] = response.usage.completion_tokens # Optional

        additional_info_dict["time_info_total_time"] = response.time_info.total_time
        additional_info_dict["response_created"] = response.created
        additional_info_dict["response_id"] = response.id
        additional_info_dict["response_system_fingerprint"] = response.system_fingerprint
        
        response_json["additionalInformation"] = additional_info_dict
        
        return response_json    

    async def aprocess(self, query, settings, trace):

        prompt = ''
        system_prompt = ''
        for q in query["messages"]:
            if q["role"] == "user":
                prompt = q["content"]
            elif q["role"] == "system":
                system_prompt = q["content"]

        # Add code here, for LLM completion, tool execution, etc...
        
        messages = [{"role": "user", "content": prompt}]
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
           
        
        response = await self.async_client.chat.completions.create(
            model=self.model,
            messages=[{"role": "user", "content": prompt}],            
        )

        response_json = {}
        additional_info_dict = {}
        
        choice = response.choices[0].message
        response_json["text"] = choice.content
        if hasattr(choice, "reasoning"):
            additional_info_dict["reasoning"] = choice.reasoning
        response_json["toolCalls"] = choice.tool_calls
        additional_info_dict["choices_message_role"] = choice.role
        
        response_json["promptTokens"] = response.usage.prompt_tokens # Optional
        response_json["completionTokens"] = response.usage.completion_tokens # Optional

        additional_info_dict["time_info_total_time"] = response.time_info.total_time
        additional_info_dict["response_created"] = response.created
        additional_info_dict["response_id"] = response.id
        additional_info_dict["response_model"] = response.model
        additional_info_dict["response_system_fingerprint"] = response.system_fingerprint
        
        response_json["additionalInformation"] = additional_info_dict
        
        return response_json
    
    def process_stream(self, query, settings, trace):

        prompt = ''
        system_prompt = ''
        for q in query["messages"]:
            if q["role"] == "user":
                prompt = q["content"]
            elif q["role"] == "system":
                system_prompt = q["content"]

        # Add code here, for LLM completion, tool execution, etc...
        
        messages = [{"role": "user", "content": prompt}]
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        
        response = self.client.chat.completions.create(
            model=self.model,
            messages=[{"role": "user", "content": prompt}],
            stream=True            
        )
        
        for chunk in response:
            
            choice = chunk.choices[0].delta
            tool_calls = []
            if choice.tool_calls:
                tool_calls = choice.tool_calls
                
            response_json = {
                "type": "content",
                "text": choice.content,
                "promptTokens": chunk.usage.prompt_tokens, # Optional
                "completionTokens": chunk.usage.completion_tokens, # Optional
                "toolCalls": tool_calls,
            }
            yield response_json

    async def aprocess_stream(self, query, settings, trace):

        prompt = ''
        system_prompt = ''
        for q in query["messages"]:
            if q["role"] == "user":
                prompt = q["content"]
            elif q["role"] == "system":
                system_prompt = q["content"]

        # Add code here, for LLM completion, tool execution, etc...
        
        messages = [{"role": "user", "content": prompt}]
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        
        response = await self.async_client.chat.completions.create(
            model=self.model,
            messages=[{"role": "user", "content": prompt}],
            stream=True            
        )
        
        for chunk in response:
            
            choice = chunk.choices[0].delta
            tool_calls = []
            if choice.tool_calls:
                tool_calls = choice.tool_calls
                
            response_json = {
                "type": "content",
                "text": choice.content,
                "promptTokens": chunk.usage.prompt_tokens, # Optional
                "completionTokens": chunk.usage.completion_tokens, # Optional
                "toolCalls": choice.tool_calls,
            }
            yield response_json
