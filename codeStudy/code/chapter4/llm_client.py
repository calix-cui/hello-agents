import os
from openai import OpenAI
from dotenv import load_dotenv
from typing import List, Dict

load_dotenv()

class LLM_Client:
    """
    一个用于调用任何兼容OpenAI接口的LLM服务的客户端。
    """
    def __init__(self, model: str = None, apiKey: str = None, baseUrl: str = None, timeout: int = None):
      """
      初始化客户端，优先使用传入参数，如果未传入，则从环境变量中读取
      """
      self.model = model or os.getenv("MODEL_NAME")
      apiKey = apiKey or os.getenv("API_KEY")
      baseUrl = baseUrl or os.getenv("BASE_URL")
      timeout = timeout or int(os.getenv("LLM_TIMEOUT", 60))
      if not all([apiKey, baseUrl, self.model]):
          raise ValueError("模型ID、API密钥和服务地址必须被提供")
      self.client = OpenAI(api_key=apiKey, base_url=baseUrl, timeout=timeout)

    def think(self, messages: List[Dict[str, str]], temperature: float = 0) -> str:
      """
      调用大模型进行思考，并返回其响应
      """
      print(f"🧠 正在调用{self.model}模型...")
      try:
        response = self.client.chat.completions.create(
          model = self.model,
          messages=messages,
          temperature=temperature,
          stream=True
        )
        
        # 处理流式响应
        print("✅ 模型响应成功:")
        collected_content = []
        for chunk in response:
          if not chunk.choices:
            continue
          content = chunk.choices[0].delta.content or ""
          print(content, end="", flush=True)
          collected_content.append(content)
        print("\n✅ 模型输出结束\n")
        return "".join(collected_content)
      except Exception as e:
        print(f"❌ 调用大模型时出现错误: {e}")
        return None