# 智能对话助手后端

这是一个基于Flask的简单后端服务，用于存储和管理智能对话助手的聊天记录，并集成讯飞星火大模型API。

## 功能特性

- 保存用户和AI的对话记录
- 按会话ID检索历史记录
- 清除特定会话的对话历史
- 使用SQLite数据库存储数据
- 集成讯飞星火大模型API获取真实AI响应

## 安装和运行

1. 克隆或下载项目代码

2. 创建虚拟环境（推荐）：
   ```bash
   python -m venv venv
   # Windows
   venv\Scripts\activate
   # macOS/Linux
   source venv/bin/activate
   ```

3. 安装依赖：
   ```bash
   pip install -r requirements.txt
   ```

4. 配置API密钥（可选）：
   ```bash
   # Windows (cmd)
   set API_KEY=your_api_key_here
   
   # Windows (PowerShell)
   $env:API_KEY="your_api_key_here"
   
   # macOS/Linux
   export API_KEY=your_api_key_here
   ```
   
   或者直接修改 [config.py](file://c:\Python_Code\chat-ai\config.py) 文件中的API_KEY值。

5. 运行应用：
   ```bash
   python app.py
   ```

6. 访问应用：
   打开浏览器访问 `http://localhost:5000`

## API接口

### 保存消息
- **URL**: `/api/save_message`
- **方法**: `POST`
- **参数**:
  ```
  {
    "role": "user|assistant",
    "content": "消息内容",
    "session_id": "会话标识"
  }
  ```

### 获取历史记录
- **URL**: `/api/get_history/<session_id>`
- **方法**: `GET`

### 清除历史记录
- **URL**: `/api/clear_history/<session_id>`
- **方法**: `DELETE`

### 获取AI响应
- **URL**: `/api/get_ai_response`
- **方法**: `POST`
- **参数**:
  ```
  {
    "messages": [
      {"role": "user", "content": "问题1"},
      {"role": "assistant", "content": "回答1"},
      {"role": "user", "content": "问题2"}
    ],
    "session_id": "会话标识"
  }
  ```

## 技术栈

- Python 3.x
- Flask
- Flask-SQLAlchemy
- SQLite
- 讯飞星火大模型API

## 数据库结构

使用简单的SQLite数据库存储聊天记录，包含以下字段：
- `id`: 消息ID
- `role`: 发送者角色（user/assistant）
- `content`: 消息内容
- `timestamp`: 时间戳
- `session_id`: 会话ID

## 注意事项

1. 会话ID由前端生成，用于区分不同用户的对话
2. 数据库存储在本地文件 `chat_history.db` 中
3. 应用默认运行在5000端口
4. 默认使用示例API密钥，建议替换为自己的密钥
5. 前端支持流式响应显示，提供更好的用户体验