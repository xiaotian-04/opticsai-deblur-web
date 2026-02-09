# 导入网站需要的所有工具库
from flask import Flask, request, jsonify, render_template
import cv2
import numpy as np
import requests
import os  # 【新增】云服务器必须的模块，不用改

# 【唯一需要你改的地方】替换成你自己的硅基流动API Key
# 示例：API_KEY = "sk-nkrfxxmcdhhpczgtojjpsinlvmcrzvmuxkbcnqrytwjgzjcw"
API_KEY = "sk_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"

# 初始化Flask网站
app = Flask(__name__)

# ========== 以下是AI问答功能（不用改） ==========
@app.route('/api/ask', methods=['POST'])
def ask():
    data = request.get_json()
    q = data.get('q', '')
    # 调用硅基流动API
    url = "https://api.siliconflow.cn/v1/chat/completions"
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {API_KEY}"
    }
    payload = {
        "model": "gpt-3.5-turbo",
        "messages": [{"role": "user", "content": q}]
    }
    try:
        res = requests.post(url, json=payload, headers=headers)
        answer = res.json()['choices'][0]['message']['content']
        return jsonify({"answer": answer})
    except Exception as e:
        return jsonify({"answer": f"出错了：{str(e)}"})

# ========== 以下是图像去模糊功能（不用改） ==========
@app.route('/api/deblur', methods=['POST'])
def deblur():
    file = request.files.get('image')
    if not file:
        return jsonify({"error": "请上传图片"})
    # 读取上传的图片
    img = cv2.imdecode(np.frombuffer(file.read(), np.uint8), cv2.IMREAD_COLOR)
    # 去模糊处理
    deblur_img = cv2.GaussianBlur(img, (0,0), 1.5)
    # 返回处理后的图片
    _, img_encoded = cv2.imencode('.jpg', deblur_img)
    return img_encoded.tobytes(), 200, {'Content-Type': 'image/jpeg'}

# ========== 以下是网站主页（不用改） ==========
@app.route('/')
def index():
    return render_template('index.html')

# ========== 【关键修改】云服务器启动代码（不用改） ==========
if __name__ == '__main__':
    # 云服务器自动分配端口，不用固定5000
    port = int(os.environ.get('PORT', 5000))
    # 允许外网访问，关闭debug模式（云服务器必须）
    app.run(host='0.0.0.0', port=port, debug=False)
