from flask import Flask, request, jsonify, render_template, Response
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import os
import requests
import json
import logging
from config import Config

# 创建Flask应用实例
app = Flask(__name__)

# 加载配置
app.config.from_object(Config)

# 配置日志
if not os.path.exists(app.config['LOG_DIR']):
    os.makedirs(app.config['LOG_DIR'])

logging.basicConfig(
    filename=app.config['AI_RESPONSE_LOG_FILE'],
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    encoding='utf-8' # 明确指定UTF-8编码
)

# 初始化数据库
db = SQLAlchemy(app)

# 定义对话记录模型
class ChatMessage(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    role = db.Column(db.String(50), nullable=False)  # 'user' 或 'assistant'
    content = db.Column(db.Text, nullable=False)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    session_id = db.Column(db.String(100), nullable=False)  # 用于区分不同用户的会话

    def to_dict(self):
        return {
            'id': self.id,
            'role': self.role,
            'content': self.content,
            'timestamp': self.timestamp.isoformat(),
            'session_id': self.session_id
        }

# 创建数据库表
with app.app_context():
    db.create_all()

# API路由：保存消息
@app.route('/api/save_message', methods=['POST'])
def save_message():
    try:
        data = request.get_json()
        role = data.get('role')
        content = data.get('content')
        session_id = data.get('session_id')
        
        if not all([role, content, session_id]):
            return jsonify({'error': 'Missing required fields'}), 400
        
        message = ChatMessage(
            role=role,
            content=content,
            session_id=session_id
        )
        
        db.session.add(message)
        db.session.commit()
        
        return jsonify({'success': True, 'message': 'Message saved successfully'})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# API路由：获取对话历史
@app.route('/api/get_history/<session_id>', methods=['GET'])
def get_history(session_id):
    try:
        messages = ChatMessage.query.filter_by(session_id=session_id).order_by(ChatMessage.timestamp).all()
        return jsonify({
            'success': True,
            'messages': [msg.to_dict() for msg in messages]
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# API路由：清除对话历史
@app.route('/api/clear_history/<session_id>', methods=['DELETE'])
def clear_history(session_id):
    try:
        ChatMessage.query.filter_by(session_id=session_id).delete()
        db.session.commit()
        return jsonify({'success': True, 'message': 'History cleared successfully'})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# API路由：获取AI响应
@app.route('/api/get_ai_response', methods=['POST'])
def get_ai_response():
    try:
        data = request.get_json()
        messages = data.get('messages', [])
        session_id = data.get('session_id')
        
        # 准备API请求数据
        api_data = {
            "max_tokens": 4096,
            "top_k": 4,
            "temperature": 0.5,
            "messages": messages,
            "model": "4.0Ultra",
            "stream": True
        }
        
        # 设置请求头
        headers = {
            "Authorization": "Bearer " + app.config['API_KEY']
        }
        
        # 向讯飞星火API发送请求
        url = app.config['API_URL']
        
        def generate():
            try:
                response = requests.post(url, headers=headers, json=api_data, stream=True)
                response.encoding = "utf-8"
                
                # 保存完整响应到数据库
                full_response = ""
                
                for line in response.iter_lines(decode_unicode=True):
                    if line:
                        logging.info(f"AI Raw Chunk: {line}") # 记录每个原始数据块
                        # 移除"data:"前缀
                        if line.startswith("data: "):
                            data_str = line[6:]  # 移除"data: "前缀
                            if data_str != "[DONE]":
                                try:
                                    data_json = json.loads(data_str)
                                    if 'choices' in data_json and len(data_json['choices']) > 0:
                                        delta = data_json['choices'][0].get('delta', {})
                                        content = delta.get('content', '')
                                        full_response += content
                                except json.JSONDecodeError as e:
                                    logging.error(f"JSON Decode Error: {e} - Data: {data_str}") # 记录JSON解析错误
                        yield line + "\n"
                
                # 将完整响应保存到数据库并记录到日志
                if full_response:
                    logging.info(f"AI Full Response: {full_response}") # 记录完整的AI响应
                    with app.app_context(): # 确保在应用上下文中执行数据库操作
                        message = ChatMessage(
                            role="assistant",
                            content=full_response,
                            session_id=session_id
                        )
                        db.session.add(message)
                        db.session.commit()
                    
            except Exception as e:
                logging.error(f"Stream Generation Error: {e}") # 记录流生成错误
                yield f"data: {json.dumps({'error': str(e)})}\n\n"
        
        return Response(generate(), mimetype='text/plain')
        
    except Exception as e:
        logging.error(f"API Response Error: {e}") # 记录API响应函数错误
        return jsonify({'error': str(e)}), 500

# 主页路由
@app.route('/')
def index():
    return render_template('index.html')

if __name__ == '__main__':
    app.run(debug=True)