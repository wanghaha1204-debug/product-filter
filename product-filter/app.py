from flask import Flask, request, jsonify, render_template
from flask_cors import CORS

app = Flask(__name__)
CORS(app)  # 解决跨域问题

# 商品数据（后端存储）
products = [
    {"name": "冰箱", "category": "家电", "price": 2999, "free_shipping": True,"image": "https://dsdcp.smartmidea.net/mcsp/prod/20210422/1619027397408.jpg"},
    {"name": "耳机", "category": "家电", "price": 199, "free_shipping": True},
    {"name": "洗衣机", "category": "家电", "price": 1599, "free_shipping": False},
    {"name": "T恤", "category": "服装", "price": 99, "free_shipping": False},
    {"name": "牛仔裤", "category": "服装", "price": 259, "free_shipping": True},
    {"name": "运动鞋", "category": "服装", "price": 699, "free_shipping": True},
    {"name": "饼干", "category": "食品", "price": 29, "free_shipping": True},
    {"name": "巧克力", "category": "食品", "price": 59, "free_shipping": False},
    {"name": "牛肉干", "category": "食品", "price": 129, "free_shipping": True},
    {"name": "笔记本电脑", "category": "家电", "price": 5999, "free_shipping": True},
    {"name": "连衣裙", "category": "服装", "price": 399, "free_shipping": False},
    {"name": "坚果礼盒", "category": "食品", "price": 199, "free_shipping": True}
]

# 首页路由（返回前端页面）
@app.route('/')
def index():
    return render_template('index.html')

# 筛选接口（处理集合运算）
@app.route('/filter', methods=['GET'])
def filter_products():
    categories = request.args.getlist('category')
    price_range = request.args.get('price_range', '')
    shipping = request.args.get('shipping', '')

    all_ids = set(range(len(products)))  # 全集合（用索引标识商品）

    # 处理类别筛选（并集）
    category_ids = set()
    if categories:
        for i, p in enumerate(products):
            if p['category'] in categories:
                category_ids.add(i)
    else:
        category_ids = all_ids

    # 处理价格筛选
    price_ids = set()
    if price_range == '0-100':
        price_ids = {i for i, p in enumerate(products) if 0 <= p['price'] <= 100}
    elif price_range == '100-500':
        price_ids = {i for i, p in enumerate(products) if 100 < p['price'] <= 500}
    elif price_range == '500+':
        price_ids = {i for i, p in enumerate(products) if p['price'] > 500}
    else:
        price_ids = all_ids

    # 处理包邮筛选（补集）
    shipping_ids = set()
    if shipping == 'yes':
        shipping_ids = {i for i, p in enumerate(products) if p['free_shipping']}
    elif shipping == 'no':
        shipping_ids = all_ids - {i for i, p in enumerate(products) if p['free_shipping']}
    else:
        shipping_ids = all_ids

    # 计算结果（交集）
    result_ids = category_ids & price_ids & shipping_ids
    result_products = [products[i] for i in result_ids]

    # 生成集合表达式
    expr_parts = []
    if categories:
        expr_parts.append(categories[0] + "集合" if len(categories)==1 else f"({'+'.join(categories)}集合的并集)")
    if price_range:
        expr_parts.append(f"{price_range}元集合")
    if shipping == 'yes':
        expr_parts.append("包邮集合")
    elif shipping == 'no':
        expr_parts.append("非包邮集合（补集）")
    expression = " ∩ ".join(expr_parts) if expr_parts else "全部商品集合"

    return jsonify({
        'products': result_products,
        'expression': expression,
        'all_products': products
    })

if __name__ == '__main__':
    app.run(debug=True)