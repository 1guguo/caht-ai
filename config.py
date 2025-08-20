import os

class Config:
    # 基础目录
    basedir = os.path.abspath(os.path.dirname(__file__))
    
    # 日志配置
    LOG_DIR = os.path.join(basedir, 'logs')
    AI_RESPONSE_LOG_FILE = os.path.join(LOG_DIR, 'ai_responses.log')

    # 数据库配置
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or \
        'sqlite:///' + os.path.join(basedir, 'chat_history.db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # 安全配置
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key-for-chat-app'
    
    # API配置
    API_KEY = os.environ.get('API_KEY') or 'FXkwkHoBuZcFbELxCQhU:aUrsiugmjpwdHODGWlfv'
    API_URL = 'https://spark-api-open.xf-yun.com/v1/chat/completions'