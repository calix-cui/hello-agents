from operator import call
import os
import requests
from dotenv import load_dotenv
from typing import Dict, Any

load_dotenv()


def search(query: str) -> str:
    """
    使用 SerpBase API 进行网络搜索，并返回搜索结果的摘要。
    """
    print(f"🔍 正在执行网页搜索: {query}")
    try:
        api_key = os.getenv("WEB_SEARCH_API_KEY")
        if not api_key:
            return "错误:WEB_SEARCH_API_KEY 未在 .env 文件中配置。"
        params = {
            "device": "desktop",
            "q": query,
            "gl": "cn",  # 国家代码
            "hl": "zh-cn",  # 语言代码
        }
        url = os.getenv("WEB_SEARCH_URL")
        session = requests.Session()

        session.trust_env = False
        res = session.post(
            url,
            headers={"X-API-Key": api_key},
            json=params,
        )
        data = res.json()
        # 提取自然搜索结果
        organic = data.get("organic", [])

        results = []

        for item in organic:
            results.append(
                {
                    "rank": item.get("rank"),
                    "title": item.get("title"),
                    "url": item.get("url") or item.get("link"),
                    "snippet": item.get("snippet", ""),
                }
            )

        if organic:
            return {
                "query": data.get("query", query),
                "results": results,
                "related_searches": data.get("related_searches", []),
                "request_id": data.get("request_id"),
            }
        else:
            return f"对不起，没有找到关于 '{query}' 的信息。"
    except Exception as e:
        print(f"❌ 网页搜索失败: {e}")

class ToolExecutor:
  """
  一个工具执行器，负责管理和执行工具
  """
  def __init__(self):
    self.tools: Dict[str, Dict[str, Any]] = {}
    
  def registerTool(self, name: str, description: str, func: callable):
    """
    注册一个工具
    """
    if name in self.tools:
      print(f"⚠️ 工具 '{name}' 已存在，将被覆盖。")
    self.tools[name] = {
      "description": description,
      "func": func
    }
    print(f"✅ 工具 '{name}' 已注册。")
  
  def getTool(self, name: str) -> callable:
    """
    根据名称获取工具的执行函数
    """
    tool = self.tools.get(name)
    if not tool:
      print(f"❌ 工具 '{name}' 未找到。")
      return None
    return tool["func"]
  
  def getAvailableTools(self) -> str:
    """
    获取所有可用工具的描述
    """
    return "\n".join([
        f"- {name}: {info['description']}" 
        for name, info in self.tools.items()
    ])

# 测试工具执行器
if __name__ == '__main__':
    # 1. 初始化工具执行器
    toolExecutor = ToolExecutor()

    # 2. 注册我们的实战搜索工具
    search_description = "一个网页搜索引擎。当你需要回答关于时事、事实以及在你的知识库中找不到的信息时，应使用此工具。"
    toolExecutor.registerTool("Search", search_description, search)
    
    # 3. 打印可用的工具
    print("\n--- 可用的工具 ---")
    print(toolExecutor.getAvailableTools())

    # 4. 智能体的Action调用，这次我们问一个实时性的问题
    print("\n--- 执行 Action: Search['英伟达最新的GPU型号是什么'] ---")
    tool_name = "Search"
    tool_input = "英伟达最新的GPU型号是什么"

    tool_function = toolExecutor.getTool(tool_name)
    if tool_function:
        observation = tool_function(tool_input)
        print("--- 观察 (Observation) ---")
        print(observation)
    else:
        print(f"错误:未找到名为 '{tool_name}' 的工具。")
        